from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class EDAConfig:
    cleaned_data_path: Path = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_06_eda.md"
    target_column: str = "Churn"
    id_column: str = "customerID"


class CustomerChurnEDA:
    def __init__(self, config: EDAConfig) -> None:
        self.config = config

    def load_cleaned_data(self) -> pd.DataFrame:
        return pd.read_csv(self.config.cleaned_data_path)

    def get_dataset_shape(self, df: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "metric": ["rows", "columns"],
                "value": [df.shape[0], df.shape[1]],
            }
        )

    def get_target_distribution(self, df: pd.DataFrame) -> pd.DataFrame:
        counts = df[self.config.target_column].value_counts()
        percentages = df[self.config.target_column].value_counts(normalize=True).mul(100).round(2)

        return pd.DataFrame(
            {
                self.config.target_column: counts.index,
                "count": counts.values,
                "percentage": percentages.values,
            }
        )

    def get_numeric_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        numeric_columns = df.select_dtypes(include=["number"]).columns
        return df[numeric_columns].describe().transpose().reset_index().rename(columns={"index": "column"})

    def get_categorical_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        categorical_columns = [
            column
            for column in df.select_dtypes(include=["object", "string"]).columns
            if column not in [self.config.id_column, self.config.target_column]
        ]

        rows = []
        for column in categorical_columns:
            rows.append(
                {
                    "column": column,
                    "unique_values": df[column].nunique(dropna=False),
                    "most_frequent_value": df[column].mode(dropna=False).iloc[0],
                    "most_frequent_count": int(df[column].value_counts(dropna=False).iloc[0]),
                }
            )

        return pd.DataFrame(rows)

    def get_churn_by_category(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        table = pd.crosstab(
            df[column],
            df[self.config.target_column],
            normalize="index",
        ).mul(100).round(2)

        table = table.reset_index()
        return table

    def get_average_numeric_by_churn(self, df: pd.DataFrame) -> pd.DataFrame:
        numeric_columns = [
            column
            for column in df.select_dtypes(include=["number"]).columns
            if column != self.config.target_column
        ]

        return (
            df.groupby(self.config.target_column)[numeric_columns]
            .mean()
            .round(2)
            .reset_index()
        )

    def get_churn_rate_by_contract(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.get_churn_by_category(df, "Contract")

    def get_churn_rate_by_internet_service(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.get_churn_by_category(df, "InternetService")

    def get_churn_rate_by_payment_method(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.get_churn_by_category(df, "PaymentMethod")

    def get_tenure_groups(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        result["tenure_group"] = pd.cut(
            result["tenure"],
            bins=[-1, 12, 24, 48, 72],
            labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"],
        )
        return result

    def get_churn_rate_by_tenure_group(self, df: pd.DataFrame) -> pd.DataFrame:
        df_with_groups = self.get_tenure_groups(df)
        return self.get_churn_by_category(df_with_groups, "tenure_group")


class EDAReport:
    def __init__(self, config: EDAConfig, eda: CustomerChurnEDA) -> None:
        self.config = config
        self.eda = eda

    def build(self, df: pd.DataFrame) -> str:
        return f"""# Phase 6 - Analyse exploratoire des donnees

## Objectif

Cette phase sert a comprendre les relations entre les variables et le churn.
On utilise le fichier nettoye de la phase 5.

## Fichier utilise

`{self.config.cleaned_data_path.relative_to(PROJECT_ROOT)}`

## Taille du dataset

{self._dataframe_to_markdown(self.eda.get_dataset_shape(df))}

## Repartition de la cible

{self._dataframe_to_markdown(self.eda.get_target_distribution(df))}

## Resume des variables numeriques

{self._dataframe_to_markdown(self.eda.get_numeric_summary(df))}

## Resume des variables categorielles

{self._dataframe_to_markdown(self.eda.get_categorical_summary(df))}

## Churn par type de contrat

{self._dataframe_to_markdown(self.eda.get_churn_rate_by_contract(df))}

## Churn par service internet

{self._dataframe_to_markdown(self.eda.get_churn_rate_by_internet_service(df))}

## Churn par methode de paiement

{self._dataframe_to_markdown(self.eda.get_churn_rate_by_payment_method(df))}

## Churn par anciennete

{self._dataframe_to_markdown(self.eda.get_churn_rate_by_tenure_group(df))}
"""

    def save(self, df: pd.DataFrame) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.report_path.write_text(self.build(df), encoding="utf-8")

    def _dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        columns = [str(column) for column in df.columns]
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join("---" for _ in columns) + " |"
        rows = []

        for _, row in df.iterrows():
            values = [str(row[column]) for column in df.columns]
            rows.append("| " + " | ".join(values) + " |")

        return "\n".join([header, separator, *rows])


class Phase6EDAPipeline:
    def __init__(self, config: EDAConfig) -> None:
        self.config = config
        self.eda = CustomerChurnEDA(config)
        self.report = EDAReport(config, self.eda)

    def run(self) -> None:
        df = self.eda.load_cleaned_data()
        self.report.save(df)


def main() -> None:
    config = EDAConfig()
    pipeline = Phase6EDAPipeline(config)
    pipeline.run()
    print(f"Rapport genere: {config.report_path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
