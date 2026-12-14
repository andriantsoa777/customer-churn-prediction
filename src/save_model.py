import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class ModelPersistenceConfig:
    source_model_path: Path = PROJECT_ROOT / "models" / "phase_08_churn_model.joblib"
    threshold_config_path: Path = PROJECT_ROOT / "models" / "phase_11_threshold_config.json"
    output_model_path: Path = PROJECT_ROOT / "models" / "churn_model.pkl"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_12_model_persistence.md"
    default_action_threshold: float = 0.45
    medium_risk_threshold: float = 0.30
    critical_risk_threshold: float = 0.80


class ChurnModelPersistence:
    def __init__(self, config: ModelPersistenceConfig) -> None:
        self.config = config

    def run(self) -> dict[str, Any]:
        artifact = self._load_source_model()
        action_threshold = self._load_action_threshold()
        deployment_artifact = self._build_deployment_artifact(artifact, action_threshold)

        self.config.output_model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(deployment_artifact, self.config.output_model_path)

        loaded_model = joblib.load(self.config.output_model_path)
        self._validate_loaded_model(loaded_model)
        self._save_report(deployment_artifact)
        return deployment_artifact

    def _load_source_model(self) -> dict[str, Any]:
        if not self.config.source_model_path.exists():
            raise FileNotFoundError(
                f"Modele source introuvable: {self.config.source_model_path}. "
                "Lance d'abord `python src/train_model.py`."
            )
        return joblib.load(self.config.source_model_path)

    def _load_action_threshold(self) -> float:
        if not self.config.threshold_config_path.exists():
            return self.config.default_action_threshold

        threshold_config = json.loads(self.config.threshold_config_path.read_text(encoding="utf-8"))
        return float(threshold_config.get("action_threshold", self.config.default_action_threshold))

    def _build_deployment_artifact(self, artifact: dict[str, Any], action_threshold: float) -> dict[str, Any]:
        return {
            "model_name": artifact["model_name"],
            "pipeline": artifact["pipeline"],
            "feature_columns": artifact["feature_columns"],
            "target_column": artifact["target_column"],
            "id_column": artifact["id_column"],
            "positive_label": artifact.get("positive_label", "Yes"),
            "metrics": artifact.get("metrics", {}),
            "risk_thresholds": {
                "medium": self.config.medium_risk_threshold,
                "high": action_threshold,
                "critical": self.config.critical_risk_threshold,
            },
            "recommended_actions": {
                "faible": "Pas d'action immediate",
                "moyen": "Surveiller le client et analyser les signaux faibles",
                "eleve": "Contacter le client et proposer une action de retention",
                "critique": "Appel prioritaire et offre de retention personnalisee",
            },
        }

    def _validate_loaded_model(self, loaded_model: dict[str, Any]) -> None:
        required_keys = ["pipeline", "feature_columns", "positive_label", "risk_thresholds", "recommended_actions"]
        missing_keys = [key for key in required_keys if key not in loaded_model]
        if missing_keys:
            raise ValueError(f"Modele sauvegarde incomplet. Cles manquantes: {missing_keys}")

    def _save_report(self, deployment_artifact: dict[str, Any]) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.report_path.write_text(self._build_report(deployment_artifact), encoding="utf-8")

    def _build_report(self, deployment_artifact: dict[str, Any]) -> str:
        thresholds = deployment_artifact["risk_thresholds"]
        return f"""# Phase 12 - Sauvegarde du modele

## Objectif

Cette phase prepare un fichier modele simple a reutiliser pour la prediction:
`models/churn_model.pkl`.

## Pourquoi creer ce fichier

Le modele de la phase 8 est sauvegarde dans `models/phase_08_churn_model.joblib`.
Pour la phase 13, on cree une version de deploiement avec le pipeline, les
colonnes attendues et les seuils metier dans un seul fichier.

## Code principal

```python
import joblib

joblib.dump(deployment_artifact, "models/churn_model.pkl")
model = joblib.load("models/churn_model.pkl")
```

## Contenu sauvegarde

| element | role |
| --- | --- |
| pipeline | pretraitement + modele entraine |
| feature_columns | colonnes attendues pour predire |
| positive_label | classe positive du churn |
| risk_thresholds | seuils faible, moyen, eleve, critique |
| recommended_actions | action recommandee selon le niveau de risque |

## Seuils sauvegardes

| niveau | condition |
| --- | --- |
| faible | churn_probability < {thresholds["medium"]} |
| moyen | churn_probability >= {thresholds["medium"]} et < {thresholds["high"]} |
| eleve | churn_probability >= {thresholds["high"]} et < {thresholds["critical"]} |
| critique | churn_probability >= {thresholds["critical"]} |
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sauvegarder le modele de churn pour la prediction.")
    parser.add_argument("--source-model", default=str(ModelPersistenceConfig.source_model_path))
    parser.add_argument("--threshold-config", default=str(ModelPersistenceConfig.threshold_config_path))
    parser.add_argument("--output-model", default=str(ModelPersistenceConfig.output_model_path))
    parser.add_argument("--report-path", default=str(ModelPersistenceConfig.report_path))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = ModelPersistenceConfig(
        source_model_path=Path(args.source_model),
        threshold_config_path=Path(args.threshold_config),
        output_model_path=Path(args.output_model),
        report_path=Path(args.report_path),
    )
    artifact = ChurnModelPersistence(config).run()

    print(f"Modele sauvegarde: {display_path(config.output_model_path)}")
    print(f"Modele recharge avec joblib: OK")
    print(f"Modele utilise: {artifact['model_name']}")
    print(f"Seuil risque eleve: {artifact['risk_thresholds']['high']}")
    print(f"Rapport genere: {display_path(config.report_path)}")


def display_path(path: Path) -> str:
    resolved_path = path.resolve()
    try:
        return str(resolved_path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(resolved_path)


if __name__ == "__main__":
    main()
