from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class DataUnderstandingConfig:
    data_path: Path = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_04_data_understanding.md"
    target_column: str = "Churn"
    id_column: str = "customerID"


@dataclass
class DataOverview:
    rows: int
    columns: int
    duplicates: int
    missing_values: int
    total_charges_blank: int
    churn_counts: pd.Series
    churn_rates: pd.Series


class CustomerChurnDataLoader:
    def __init__(self, config: DataUnderstandingConfig) -> None:
        self.config = config

    def load(self) -> pd.DataFrame:
        return pd.read_csv(self.config.data_path)


class CustomerChurnDataUnderstanding:
    def __init__(self, df: pd.DataFrame, config: DataUnderstandingConfig) -> None:
        self.df = df
        self.config = config

    def get_overview(self) -> DataOverview:
        total_charges_blank = self.df["TotalCharges"].astype(str).str.strip().eq("").sum()
        churn_counts = self.df[self.config.target_column].value_counts(dropna=False)
        churn_rates = (
            self.df[self.config.target_column]
            .value_counts(normalize=True, dropna=False)
            .mul(100)
            .round(2)
        )

        return DataOverview(
            rows=self.df.shape[0],
            columns=self.df.shape[1],
            duplicates=int(self.df.duplicated().sum()),
            missing_values=int(self.df.isna().sum().sum()),
            total_charges_blank=int(total_charges_blank),
            churn_counts=churn_counts,
            churn_rates=churn_rates,
        )

    def get_columns_types(self) -> pd.DataFrame:
        return self.df.dtypes.rename("type").reset_index().rename(columns={"index": "column"})

    def get_missing_values(self) -> pd.DataFrame:
        return (
            self.df.isna()
            .sum()
            .rename("missing_values")
            .reset_index()
            .rename(columns={"index": "column"})
        )

    def get_sample_rows(self, n: int = 5) -> pd.DataFrame:
        return self.df.head(n)

    def get_key_findings(self) -> list[str]:
        return [
            f"`{self.config.id_column}` identifie chaque client, mais ne doit pas servir directement a predire.",
            f"`{self.config.target_column}` est la cible : `Yes` signifie que le client a quitte l'entreprise.",
            "`TotalCharges` devrait etre numerique, mais il est lu comme texte car 11 lignes ont une valeur vide.",
            "`SeniorCitizen` est code en 0/1, mais c'est une variable categorielle binaire.",
            "Beaucoup de colonnes sont categorielles et devront etre encodees avant l'entrainement.",
        ]


class DataUnderstandingReport:
    def __init__(self, analyzer: CustomerChurnDataUnderstanding) -> None:
        self.analyzer = analyzer
        self.config = analyzer.config

    def build(self) -> str:
        overview = self.analyzer.get_overview()

        return f"""# Phase 4 - Comprehension des donnees

## Objectif

Cette phase sert a comprendre le fichier brut avant de nettoyer ou de modeliser.
On cherche surtout a repondre a ces questions :

- Combien de lignes et colonnes contient le dataset ?
- Quelles sont les variables disponibles ?
- Quelle est la variable cible ?
- Y a-t-il des valeurs manquantes, doublons ou colonnes mal typees ?
- Quels points faudra-t-il traiter en phase 5 ?

## Source des donnees

- Fichier analyse : `{self.config.data_path.relative_to(PROJECT_ROOT)}`
- Variable cible : `{self.config.target_column}`
- Unite d'observation : un client telecom

## Resume rapide

- Nombre de lignes : {overview.rows}
- Nombre de colonnes : {overview.columns}
- Doublons exacts : {overview.duplicates}
- Valeurs manquantes detectees par pandas : {overview.missing_values}
- Cases vides dans `TotalCharges` : {overview.total_charges_blank}

## Repartition de la cible

| Churn | Nombre | Pourcentage |
|---|---:|---:|
{self._format_churn_rows(overview)}

Interpretation : la classe `No` est majoritaire. Le dataset est donc desequilibre,
ce qui sera important au moment de l'evaluation du modele.

## Colonnes et types

{self._dataframe_to_markdown(self.analyzer.get_columns_types())}

## Valeurs manquantes par colonne

{self._dataframe_to_markdown(self.analyzer.get_missing_values())}

## Apercu des 5 premieres lignes

{self._dataframe_to_markdown(self.analyzer.get_sample_rows())}

## Points importants observes

{self._format_key_findings()}

## Prochaine phase

Phase 5 : nettoyage des donnees.
Les actions principales seront :

- convertir `TotalCharges` en nombre ;
- traiter les 11 valeurs vides de `TotalCharges` ;
- verifier les categories ;
- separer proprement les variables explicatives et la cible.
"""

    def save(self) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.report_path.write_text(self.build(), encoding="utf-8")

    def _format_churn_rows(self, overview: DataOverview) -> str:
        rows = []
        for label, count in overview.churn_counts.items():
            rows.append(f"| {label} | {count} | {overview.churn_rates[label]:.2f}% |")
        return "\n".join(rows)

    def _format_key_findings(self) -> str:
        return "\n".join(f"- {finding}" for finding in self.analyzer.get_key_findings())

    def _dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        columns = [str(column) for column in df.columns]
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join("---" for _ in columns) + " |"
        rows = []

        for _, row in df.iterrows():
            values = [str(row[column]) for column in df.columns]
            rows.append("| " + " | ".join(values) + " |")

        return "\n".join([header, separator, *rows])


class Phase4DataUnderstandingPipeline:
    def __init__(self, config: DataUnderstandingConfig) -> None:
        self.config = config
        self.loader = CustomerChurnDataLoader(config)

    def run(self) -> DataOverview:
        df = self.loader.load()
        analyzer = CustomerChurnDataUnderstanding(df, self.config)
        report = DataUnderstandingReport(analyzer)
        report.save()
        return analyzer.get_overview()


def main() -> None:
    config = DataUnderstandingConfig()
    pipeline = Phase4DataUnderstandingPipeline(config)
    overview = pipeline.run()

    print("Phase 4 - comprehension des donnees")
    print(f"Lignes: {overview.rows}")
    print(f"Colonnes: {overview.columns}")
    print(f"Doublons: {overview.duplicates}")
    print(f"Valeurs manquantes pandas: {overview.missing_values}")
    print(f"Cases vides dans TotalCharges: {overview.total_charges_blank}")
    print(f"Rapport genere: {config.report_path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
