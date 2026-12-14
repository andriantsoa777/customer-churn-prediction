from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class DataCleaningConfig:
    raw_data_path: Path = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
    cleaned_data_path: Path = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_05_data_cleaning.md"
    target_column: str = "Churn"
    id_column: str = "customerID"


@dataclass
class CleaningSummary:
    rows_before: int
    rows_after: int
    columns_before: int
    columns_after: int
    duplicates_removed: int
    total_charges_blank_before: int
    total_charges_missing_after: int
    missing_values_after: int
    target_missing_after: int


class CustomerChurnDataCleaner:
    def __init__(self, config: DataCleaningConfig) -> None:
        self.config = config

    def load_raw_data(self) -> pd.DataFrame:
        return pd.read_csv(self.config.raw_data_path)

    def clean(self, df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningSummary]:
        rows_before, columns_before = df.shape
        duplicate_count = int(df.duplicated().sum())
        total_charges_blank_before = int(df["TotalCharges"].astype(str).str.strip().eq("").sum())

        cleaned_df = df.copy()
        cleaned_df = self._strip_text_columns(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates().reset_index(drop=True)
        cleaned_df = self._clean_total_charges(cleaned_df)
        cleaned_df = self._clean_target(cleaned_df)

        summary = CleaningSummary(
            rows_before=rows_before,
            rows_after=cleaned_df.shape[0],
            columns_before=columns_before,
            columns_after=cleaned_df.shape[1],
            duplicates_removed=duplicate_count,
            total_charges_blank_before=total_charges_blank_before,
            total_charges_missing_after=int(cleaned_df["TotalCharges"].isna().sum()),
            missing_values_after=int(cleaned_df.isna().sum().sum()),
            target_missing_after=int(cleaned_df[self.config.target_column].isna().sum()),
        )

        return cleaned_df, summary

    def save_cleaned_data(self, cleaned_df: pd.DataFrame) -> None:
        self.config.cleaned_data_path.parent.mkdir(parents=True, exist_ok=True)
        cleaned_df.to_csv(self.config.cleaned_data_path, index=False)

    def _strip_text_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        cleaned_df = df.copy()
        text_columns = cleaned_df.select_dtypes(include=["object", "string"]).columns

        for column in text_columns:
            cleaned_df[column] = cleaned_df[column].astype("string").str.strip()

        return cleaned_df

    def _clean_total_charges(self, df: pd.DataFrame) -> pd.DataFrame:
        cleaned_df = df.copy()
        cleaned_df["TotalCharges"] = cleaned_df["TotalCharges"].replace("", pd.NA)
        cleaned_df["TotalCharges"] = pd.to_numeric(cleaned_df["TotalCharges"], errors="coerce")

        new_customer_mask = cleaned_df["tenure"].eq(0) & cleaned_df["TotalCharges"].isna()
        cleaned_df.loc[new_customer_mask, "TotalCharges"] = 0

        return cleaned_df

    def _clean_target(self, df: pd.DataFrame) -> pd.DataFrame:
        cleaned_df = df.copy()
        cleaned_df[self.config.target_column] = cleaned_df[self.config.target_column].astype("string").str.strip()
        return cleaned_df


class DataCleaningReport:
    def __init__(self, config: DataCleaningConfig) -> None:
        self.config = config

    def build(self, cleaned_df: pd.DataFrame, summary: CleaningSummary) -> str:
        return f"""# Phase 5 - Nettoyage des donnees

## Objectif

Cette phase transforme le fichier brut en fichier propre pour la suite du projet.
On ne fait pas encore l'encodage machine learning complet : on corrige d'abord
les problemes visibles detectes en phase 4.

## Fichiers

- Donnees brutes : `{self.config.raw_data_path.relative_to(PROJECT_ROOT)}`
- Donnees nettoyees : `{self.config.cleaned_data_path.relative_to(PROJECT_ROOT)}`

## Resume du nettoyage

| Controle | Resultat |
|---|---:|
| Lignes avant nettoyage | {summary.rows_before} |
| Lignes apres nettoyage | {summary.rows_after} |
| Colonnes avant nettoyage | {summary.columns_before} |
| Colonnes apres nettoyage | {summary.columns_after} |
| Doublons supprimes | {summary.duplicates_removed} |
| Cases vides dans `TotalCharges` avant nettoyage | {summary.total_charges_blank_before} |
| Valeurs manquantes dans `TotalCharges` apres nettoyage | {summary.total_charges_missing_after} |
| Valeurs manquantes totales apres nettoyage | {summary.missing_values_after} |
| Valeurs manquantes dans la cible apres nettoyage | {summary.target_missing_after} |

## Actions realisees

- Suppression des espaces inutiles dans les colonnes texte.
- Suppression des doublons exacts si presents.
- Conversion de `TotalCharges` en colonne numerique.
- Remplacement des 11 valeurs vides de `TotalCharges` par `0`, car ces clients ont `tenure = 0`.
- Verification que la cible `Churn` reste disponible.

## Types apres nettoyage

{self._dataframe_to_markdown(self._get_columns_types(cleaned_df))}

## Valeurs manquantes apres nettoyage

{self._dataframe_to_markdown(self._get_missing_values(cleaned_df))}

## Pourquoi remplacer `TotalCharges` par 0 ?

Les 11 lignes vides de `TotalCharges` correspondent a des clients avec `tenure = 0`.
Cela signifie que ce sont des clients tres recents. Leur montant total facture
peut donc logiquement etre considere comme 0 au moment de l'observation.

## Prochaine phase

Phase 6 : analyse exploratoire des donnees.
On pourra utiliser le fichier nettoye pour comprendre les relations entre le churn
et les variables comme `Contract`, `tenure`, `MonthlyCharges` ou `InternetService`.
"""

    def save(self, cleaned_df: pd.DataFrame, summary: CleaningSummary) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.report_path.write_text(self.build(cleaned_df, summary), encoding="utf-8")

    def _get_columns_types(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.dtypes.rename("type").reset_index().rename(columns={"index": "column"})

    def _get_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        return (
            df.isna()
            .sum()
            .rename("missing_values")
            .reset_index()
            .rename(columns={"index": "column"})
        )

    def _dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        columns = [str(column) for column in df.columns]
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join("---" for _ in columns) + " |"
        rows = []

        for _, row in df.iterrows():
            values = [str(row[column]) for column in df.columns]
            rows.append("| " + " | ".join(values) + " |")

        return "\n".join([header, separator, *rows])


class Phase5DataCleaningPipeline:
    def __init__(self, config: DataCleaningConfig) -> None:
        self.config = config
        self.cleaner = CustomerChurnDataCleaner(config)
        self.report = DataCleaningReport(config)

    def run(self) -> CleaningSummary:
        raw_df = self.cleaner.load_raw_data()
        cleaned_df, summary = self.cleaner.clean(raw_df)
        self.cleaner.save_cleaned_data(cleaned_df)
        self.report.save(cleaned_df, summary)
        return summary


def main() -> None:
    config = DataCleaningConfig()
    pipeline = Phase5DataCleaningPipeline(config)
    summary = pipeline.run()

    print("Phase 5 - nettoyage des donnees")
    print(f"Lignes avant: {summary.rows_before}")
    print(f"Lignes apres: {summary.rows_after}")
    print(f"Doublons supprimes: {summary.duplicates_removed}")
    print(f"Cases vides TotalCharges avant: {summary.total_charges_blank_before}")
    print(f"Valeurs manquantes TotalCharges apres: {summary.total_charges_missing_after}")
    print(f"Valeurs manquantes totales apres: {summary.missing_values_after}")
    print(f"Fichier nettoye: {config.cleaned_data_path.relative_to(PROJECT_ROOT)}")
    print(f"Rapport genere: {config.report_path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
