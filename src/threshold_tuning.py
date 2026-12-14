import argparse
import json
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class ThresholdTuningConfig:
    cleaned_data_path: Path = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
    model_path: Path = PROJECT_ROOT / "models" / "phase_08_churn_model.joblib"
    threshold_config_path: Path = PROJECT_ROOT / "models" / "phase_11_threshold_config.json"
    metrics_path: Path = PROJECT_ROOT / "data" / "processed" / "phase_11_threshold_metrics.csv"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_11_threshold_tuning.md"
    pdf_path: Path = PROJECT_ROOT / "reports" / "phase_11_threshold_tuning.pdf"
    target_column: str = "Churn"
    id_column: str = "customerID"
    positive_label: str = "Yes"
    test_size: float = 0.2
    random_state: int = 42
    previous_action_threshold: float = 0.60
    objective_metric: str = "f1"


class CustomerChurnThresholdTuner:
    def __init__(self, config: ThresholdTuningConfig) -> None:
        self.config = config
        self.artifact = self._load_artifact()
        self.pipeline = self.artifact["pipeline"]
        self.target_column = self.artifact.get("target_column", config.target_column)
        self.id_column = self.artifact.get("id_column", config.id_column)
        self.positive_label = self.artifact.get("positive_label", config.positive_label)

    def load_data(self) -> pd.DataFrame:
        return pd.read_csv(self.config.cleaned_data_path)

    def split_test_data(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
        x = df.drop(columns=[self.target_column, self.id_column])
        y = df[self.target_column]
        _, x_test, _, y_test = train_test_split(
            x,
            y,
            test_size=self.config.test_size,
            random_state=self.config.random_state,
            stratify=y,
        )
        return x_test, y_test

    def evaluate_thresholds(self, x_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame:
        positive_probabilities = self._predict_positive_probability(x_test)
        rows = []

        for threshold in self._threshold_grid():
            y_pred = self._classify_with_threshold(positive_probabilities, threshold)
            tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=["No", self.positive_label]).ravel()
            rows.append(
                {
                    "threshold": threshold,
                    "accuracy": round(accuracy_score(y_test, y_pred), 4),
                    "precision": round(
                        precision_score(y_test, y_pred, pos_label=self.positive_label, zero_division=0),
                        4,
                    ),
                    "recall": round(
                        recall_score(y_test, y_pred, pos_label=self.positive_label, zero_division=0),
                        4,
                    ),
                    "f1": round(f1_score(y_test, y_pred, pos_label=self.positive_label, zero_division=0), 4),
                    "true_positives": int(tp),
                    "false_positives": int(fp),
                    "false_negatives": int(fn),
                    "true_negatives": int(tn),
                    "customers_to_contact": int((y_pred == self.positive_label).sum()),
                    "contact_rate": round((y_pred == self.positive_label).mean(), 4),
                }
            )

        return pd.DataFrame(rows)

    def select_best_threshold(self, metrics: pd.DataFrame) -> pd.Series:
        return metrics.sort_values(
            [self.config.objective_metric, "recall", "precision"],
            ascending=[False, False, False],
        ).iloc[0]

    def save_metrics(self, metrics: pd.DataFrame) -> None:
        self.config.metrics_path.parent.mkdir(parents=True, exist_ok=True)
        metrics.to_csv(self.config.metrics_path, index=False)

    def save_threshold_config(self, best_threshold: pd.Series) -> None:
        self.config.threshold_config_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "phase": 11,
            "objective_metric": self.config.objective_metric,
            "action_threshold": float(best_threshold["threshold"]),
            "metrics": {
                "accuracy": float(best_threshold["accuracy"]),
                "precision": float(best_threshold["precision"]),
                "recall": float(best_threshold["recall"]),
                "f1": float(best_threshold["f1"]),
                "contact_rate": float(best_threshold["contact_rate"]),
            },
            "source_model": self._display_path(self.config.model_path),
            "source_data": self._display_path(self.config.cleaned_data_path),
        }
        self.config.threshold_config_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def _load_artifact(self) -> dict[str, Any]:
        if not self.config.model_path.exists():
            raise FileNotFoundError(
                f"Modele introuvable: {self.config.model_path}. "
                "Lance d'abord `python src/train_model.py`."
            )
        return joblib.load(self.config.model_path)

    def _predict_positive_probability(self, x_test: pd.DataFrame) -> pd.Series:
        model = self.pipeline.named_steps["model"]
        positive_index = list(model.classes_).index(self.positive_label)
        return pd.Series(self.pipeline.predict_proba(x_test)[:, positive_index], index=x_test.index)

    def _classify_with_threshold(self, probabilities: pd.Series, threshold: float) -> pd.Series:
        return pd.Series(
            probabilities >= threshold,
            index=probabilities.index,
        ).map({True: self.positive_label, False: "No"})

    def _threshold_grid(self) -> list[float]:
        return [round(value / 100, 2) for value in range(10, 91, 5)]

    def _display_path(self, path: Path) -> str:
        resolved_path = path.resolve()
        try:
            return str(resolved_path.relative_to(PROJECT_ROOT))
        except ValueError:
            return str(resolved_path)


class ThresholdTuningReport:
    def __init__(self, config: ThresholdTuningConfig, tuner: CustomerChurnThresholdTuner) -> None:
        self.config = config
        self.tuner = tuner

    def save(self, metrics: pd.DataFrame, best_threshold: pd.Series, test_rows: int) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        markdown = self.build(metrics, best_threshold, test_rows)
        self.config.report_path.write_text(markdown, encoding="utf-8")
        SimplePdfWriter().write(markdown, self.config.pdf_path)

    def build(self, metrics: pd.DataFrame, best_threshold: pd.Series, test_rows: int) -> str:
        previous = self._row_for_threshold(metrics, self.config.previous_action_threshold)
        default_model = self._row_for_threshold(metrics, 0.50)
        top_metrics = metrics.sort_values("f1", ascending=False).head(10)
        best_threshold_value = best_threshold["threshold"]

        return f"""# Phase 11 - Ajustement du seuil de decision

## Objectif

Cette phase ajuste le seuil utilise pour transformer la probabilite de churn en
decision metier. Le modele de la phase 8 produit une probabilite; le seuil
decide a partir de quelle probabilite un client devient prioritaire.

## Pourquoi cette phase est necessaire

Le seuil par defaut d'un modele de classification est souvent `0.50`, mais ce
n'est pas toujours le meilleur choix metier. Dans le churn, un faux negatif
correspond a un client qui risque de partir mais qui n'est pas contacte. Un faux
positif correspond a un client contacte alors qu'il ne serait probablement pas
parti. L'ajustement du seuil permet donc de choisir un compromis plus coherent
entre precision, rappel et volume de clients a contacter.

## Methode

- Reutilisation du modele sauvegarde en phase 8.
- Reconstruction du meme jeu de test que pendant l'entrainement:
  `test_size={self.config.test_size}` et `random_state={self.config.random_state}`.
- Calcul de la probabilite de churn pour chaque client du jeu de test.
- Test des seuils de `0.10` a `0.90` par pas de `0.05`.
- Selection du seuil qui maximise le F1-score.

## Explication du code realise

Le fichier principal de cette phase est `src/threshold_tuning.py`. Il a ete
cree pour separer l'optimisation du seuil du reste du projet. Cela evite de
modifier directement le modele entraine en phase 8: le modele reste le meme,
seule la regle de decision change.

### 1. Configuration

La classe `ThresholdTuningConfig` regroupe tous les chemins et parametres
utilises par la phase 11:

- `cleaned_data_path`: fichier nettoye utilise pour refaire le jeu de test.
- `model_path`: modele entraine en phase 8.
- `threshold_config_path`: fichier JSON qui garde le seuil recommande.
- `metrics_path`: CSV avec les resultats de tous les seuils testes.
- `report_path` et `pdf_path`: rapports lisibles par l'utilisateur.
- `test_size=0.2` et `random_state=42`: memes valeurs que la phase 8 pour
  reconstruire le meme jeu de test.
- `objective_metric="f1"`: metrique utilisee pour choisir le meilleur seuil.

### 2. Chargement du modele et des donnees

La classe `CustomerChurnThresholdTuner` charge l'artefact
`models/phase_08_churn_model.joblib`. Cet artefact contient le pipeline complet:
pretraitement des variables, modele entraine, colonnes attendues et label
positif `Yes`.

Le script recharge ensuite `data/processed/telco_churn_cleaned.csv`, separe les
variables explicatives de la cible `Churn`, puis reconstruit le jeu de test avec
le meme split stratifie que l'entrainement. Le split stratifie garde une
proportion similaire de clients churn et non churn dans le test.

### 3. Calcul des probabilites

Le modele ne donne pas seulement une classe `Yes` ou `No`. Il donne aussi une
probabilite de churn pour chaque client. Exemple: une probabilite de `0.62`
signifie que le modele estime ce client comme assez risque. La phase 11 part de
ces probabilites pour tester plusieurs seuils.

### 4. Test de plusieurs seuils

La methode `_threshold_grid()` cree les seuils suivants:
`0.10`, `0.15`, `0.20`, ..., `0.90`.

Pour chaque seuil, le script applique la regle suivante:

```text
si churn_probability >= seuil -> predicted_churn = Yes
sinon -> predicted_churn = No
```

Ensuite il compare ces predictions avec la vraie colonne `Churn` du jeu de test
et calcule les metriques.

### 5. Choix du seuil final

La methode `select_best_threshold()` trie les seuils par F1-score. Le F1-score
est choisi parce qu'il combine precision et rappel. C'est utile ici car on ne
veut pas seulement contacter peu de clients, et on ne veut pas non plus manquer
trop de clients vraiment a risque.

### 6. Sauvegarde des resultats

Le script sauvegarde quatre sorties:

- un CSV avec toutes les metriques par seuil;
- un JSON avec le seuil recommande pour pouvoir le reutiliser;
- ce rapport Markdown;
- une version PDF du rapport.

## Fichiers generes

| type | path |
| --- | --- |
| metriques par seuil | `{self._display_path(self.config.metrics_path)}` |
| configuration du seuil recommande | `{self._display_path(self.config.threshold_config_path)}` |
| rapport Markdown | `{self._display_path(self.config.report_path)}` |
| rapport PDF | `{self._display_path(self.config.pdf_path)}` |

## Resultat recommande

| metric | value |
| --- | --- |
| seuil recommande | {best_threshold["threshold"]:.2f} |
| critere de selection | {self.config.objective_metric} |
| accuracy | {best_threshold["accuracy"]:.4f} |
| precision | {best_threshold["precision"]:.4f} |
| recall | {best_threshold["recall"]:.4f} |
| f1 | {best_threshold["f1"]:.4f} |
| clients a contacter sur le test | {int(best_threshold["customers_to_contact"])} / {test_rows} |
| taux de contact | {best_threshold["contact_rate"]:.2%} |

## Interpretation de chaque valeur

| valeur | signification | comment l'interpreter |
| --- | --- | --- |
| threshold | Seuil utilise pour convertir une probabilite en decision Yes/No. | Plus le seuil est bas, plus on contacte de clients. Plus il est haut, plus on est strict. |
| accuracy | Pourcentage total de bonnes predictions. | Utile globalement, mais peut etre trompeur si les classes sont desequilibrees. |
| precision | Parmi les clients predits churn, part de vrais churners. | Une precision haute signifie moins de contacts inutiles. |
| recall | Parmi les vrais churners, part detectee par le modele. | Un rappel haut signifie moins de clients a risque oublies. |
| f1 | Moyenne equilibree entre precision et recall. | C'est le critere retenu pour choisir un compromis entre contacts inutiles et clients rates. |
| true_positives | Clients qui churnent vraiment et que le modele detecte en Yes. | Ce sont les bons clients identifies comme prioritaires. |
| false_positives | Clients predits Yes mais qui ne churnent pas vraiment. | Ce sont des contacts potentiellement inutiles. |
| false_negatives | Clients predits No mais qui churnent vraiment. | Ce sont les clients a risque que l'on rate. |
| true_negatives | Clients non churn correctement predits No. | Ce sont les clients qu'on laisse sans action immediate a juste titre. |
| customers_to_contact | Nombre de clients predits Yes avec ce seuil. | Cela donne la charge de travail pour l'equipe commerciale. |
| contact_rate | Part du jeu de test a contacter. | Exemple: 39.67% signifie environ 4 clients sur 10 a traiter. |

## Interpretation du seuil recommande

Avec le seuil `{best_threshold_value:.2f}`, le modele detecte
{int(best_threshold["true_positives"])} vrais clients churners sur le jeu de
test. Il rate {int(best_threshold["false_negatives"])} churners, et il marque
{int(best_threshold["false_positives"])} clients comme a risque alors qu'ils ne
churnent pas dans le test.

Le recall de {best_threshold["recall"]:.2%} signifie que le modele retrouve
environ {best_threshold["recall"]:.0%} des clients qui churnent vraiment. C'est
important dans un probleme de retention, car rater un client a risque peut
faire perdre du revenu.

La precision de {best_threshold["precision"]:.2%} signifie que, parmi les
clients que l'on decide de contacter, environ {best_threshold["precision"]:.0%}
sont effectivement des churners dans le jeu de test. Le reste correspond a des
faux positifs: ce n'est pas forcement dramatique, mais cela consomme du temps
commercial.

Le taux de contact de {best_threshold["contact_rate"]:.2%} signifie qu'avec ce
seuil, on contacterait {int(best_threshold["customers_to_contact"])} clients sur
{test_rows} dans le jeu de test. Ce nombre permet de verifier si le seuil est
compatible avec la capacite de l'equipe a traiter les clients.

## Comparaison avec les seuils de reference

{self._dataframe_to_markdown(pd.DataFrame([default_model, previous, best_threshold]))}

## Lecture metier

Le seuil `{best_threshold_value:.2f}` est retenu car il obtient le meilleur
F1-score sur le jeu de test. Par rapport au seuil metier precedent `0.60`, il
augmente le rappel: le modele retrouve davantage de clients churners. En
contrepartie, il augmente le nombre de clients a contacter et reduit legerement
la precision.

Ce choix est adapte si l'objectif principal est de ne pas manquer trop de
clients a risque. Si l'equipe commerciale a une capacite de contact limitee, le
seuil `0.60` reste une option plus stricte, avec moins de contacts mais plus de
faux negatifs.

Concretement, le seuil `0.60` contacte moins de clients, mais il rate
{int(previous["false_negatives"])} churners dans le jeu de test. Le seuil
`{best_threshold_value:.2f}` en rate {int(best_threshold["false_negatives"])}.
On accepte donc plus de faux positifs pour reduire le nombre de clients a risque
oublies.

## Top 10 des seuils par F1-score

{self._dataframe_to_markdown(top_metrics)}

## Ce qui a ete fait

- Creation d'un script dedie a l'ajustement du seuil.
- Evaluation systematique des seuils sur le jeu de test.
- Sauvegarde des metriques dans un CSV pour garder une trace exploitable.
- Sauvegarde du seuil recommande dans un fichier JSON.
- Generation de ce rapport en Markdown et en PDF.
"""

    def _row_for_threshold(self, metrics: pd.DataFrame, threshold: float) -> pd.Series:
        row = metrics.loc[metrics["threshold"].round(2) == round(threshold, 2)]
        if row.empty:
            raise ValueError(f"Seuil non trouve dans la grille: {threshold}")
        return row.iloc[0]

    def _dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        columns = [str(column) for column in df.columns]
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join("---" for _ in columns) + " |"
        rows = []

        for _, row in df.iterrows():
            values = [self._format_value(row[column]) for column in df.columns]
            rows.append("| " + " | ".join(values) + " |")

        return "\n".join([header, separator, *rows])

    def _format_value(self, value: Any) -> str:
        if isinstance(value, float):
            if value.is_integer():
                return str(int(value))
            return f"{value:.4f}"
        return str(value)

    def _display_path(self, path: Path) -> str:
        resolved_path = path.resolve()
        try:
            return str(resolved_path.relative_to(PROJECT_ROOT))
        except ValueError:
            return str(resolved_path)


class SimplePdfWriter:
    page_width = 612
    page_height = 792
    margin = 48
    font_size = 10
    line_height = 14
    max_chars = 92

    def write(self, markdown: str, output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        pages = self._paginate(self._markdown_to_text(markdown))
        objects: list[bytes] = []

        font_object_id = 3 + len(pages) * 2
        page_object_ids = [3 + index * 2 for index in range(len(pages))]
        content_object_ids = [4 + index * 2 for index in range(len(pages))]

        objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
        kids = " ".join(f"{page_id} 0 R" for page_id in page_object_ids)
        objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode("ascii"))

        for page_object_id, content_object_id, page_lines in zip(page_object_ids, content_object_ids, pages):
            page = (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.page_width} {self.page_height}] "
                f"/Resources << /Font << /F1 {font_object_id} 0 R >> >> "
                f"/Contents {content_object_id} 0 R >>"
            )
            objects.append(page.encode("ascii"))
            stream = self._build_content_stream(page_lines)
            objects.append(
                b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream"
            )

        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

        pdf = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for object_id, payload in enumerate(objects, start=1):
            offsets.append(len(pdf))
            pdf.extend(f"{object_id} 0 obj\n".encode("ascii"))
            pdf.extend(payload)
            pdf.extend(b"\nendobj\n")

        xref_offset = len(pdf)
        pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        pdf.extend(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

        pdf.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
                f"startxref\n{xref_offset}\n%%EOF\n"
            ).encode("ascii")
        )
        output_path.write_bytes(bytes(pdf))

    def _markdown_to_text(self, markdown: str) -> list[str]:
        lines = []
        for raw_line in markdown.splitlines():
            line = raw_line.strip()
            if not line:
                lines.append("")
                continue
            if line.startswith("| ---"):
                continue
            line = line.replace("`", "")
            if line.startswith("#"):
                line = line.lstrip("#").strip().upper()
            if line.startswith("|") and line.endswith("|"):
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                line = " | ".join(cells)
            if line.startswith("- "):
                line = "* " + line[2:]
            lines.extend(textwrap.wrap(line, width=self.max_chars) or [""])
        return lines

    def _paginate(self, lines: list[str]) -> list[list[str]]:
        lines_per_page = int((self.page_height - 2 * self.margin) / self.line_height)
        return [lines[index : index + lines_per_page] for index in range(0, len(lines), lines_per_page)]

    def _build_content_stream(self, lines: list[str]) -> bytes:
        commands = [
            "BT",
            f"/F1 {self.font_size} Tf",
            f"{self.margin} {self.page_height - self.margin} Td",
            f"{self.line_height} TL",
        ]
        for line in lines:
            commands.append(f"<{self._encode_pdf_text(line)}> Tj")
            commands.append("T*")
        commands.append("ET")
        return "\n".join(commands).encode("ascii")

    def _encode_pdf_text(self, text: str) -> str:
        cleaned = text.encode("cp1252", errors="replace")
        return cleaned.hex().upper()


class Phase11ThresholdTuningPipeline:
    def __init__(self, config: ThresholdTuningConfig) -> None:
        self.config = config
        self.tuner = CustomerChurnThresholdTuner(config)
        self.report = ThresholdTuningReport(config, self.tuner)

    def run(self) -> pd.Series:
        df = self.tuner.load_data()
        x_test, y_test = self.tuner.split_test_data(df)
        metrics = self.tuner.evaluate_thresholds(x_test, y_test)
        best_threshold = self.tuner.select_best_threshold(metrics)

        self.tuner.save_metrics(metrics)
        self.tuner.save_threshold_config(best_threshold)
        self.report.save(metrics, best_threshold, len(y_test))

        return best_threshold


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ajuster le seuil de decision du modele de churn.")
    parser.add_argument("--input-csv", default=str(ThresholdTuningConfig.cleaned_data_path))
    parser.add_argument("--model-path", default=str(ThresholdTuningConfig.model_path))
    parser.add_argument("--metrics-csv", default=str(ThresholdTuningConfig.metrics_path))
    parser.add_argument("--threshold-config", default=str(ThresholdTuningConfig.threshold_config_path))
    parser.add_argument("--report-path", default=str(ThresholdTuningConfig.report_path))
    parser.add_argument("--pdf-path", default=str(ThresholdTuningConfig.pdf_path))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = ThresholdTuningConfig(
        cleaned_data_path=Path(args.input_csv),
        model_path=Path(args.model_path),
        metrics_path=Path(args.metrics_csv),
        threshold_config_path=Path(args.threshold_config),
        report_path=Path(args.report_path),
        pdf_path=Path(args.pdf_path),
    )
    pipeline = Phase11ThresholdTuningPipeline(config)
    best_threshold = pipeline.run()

    print(f"Seuil recommande: {best_threshold['threshold']:.2f}")
    print(f"F1-score: {best_threshold['f1']:.4f}")
    print(f"Rapport Markdown: {display_path(config.report_path)}")
    print(f"Rapport PDF: {display_path(config.pdf_path)}")


def display_path(path: Path) -> str:
    resolved_path = path.resolve()
    try:
        return str(resolved_path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(resolved_path)


if __name__ == "__main__":
    main()
