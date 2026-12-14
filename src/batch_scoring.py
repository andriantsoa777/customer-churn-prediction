import argparse
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

try:
    from src.predict import ChurnPredictor, PredictionConfig
except ModuleNotFoundError:
    from predict import ChurnPredictor, PredictionConfig


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class BatchScoringConfig:
    input_data_path: Path = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
    output_predictions_path: Path = PROJECT_ROOT / "data" / "processed" / "phase_09_churn_scoring.csv"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_09_batch_scoring.md"
    model_path: Path = PROJECT_ROOT / "models" / "phase_08_churn_model.joblib"
    id_column: str = "customerID"
    action_threshold: float = 0.45
    high_risk_threshold: float = 0.8


class CustomerChurnBatchScorer:
    def __init__(self, config: BatchScoringConfig) -> None:
        self.config = config
        prediction_config = PredictionConfig(
            model_path=config.model_path,
            decision_threshold=config.action_threshold,
        )
        self.predictor = ChurnPredictor(prediction_config)

    def load_customers(self) -> pd.DataFrame:
        return pd.read_csv(self.config.input_data_path)

    def score_customers(self, customers: pd.DataFrame) -> pd.DataFrame:
        predictions = self.predictor.predict(customers)
        scored_customers = predictions.copy()

        scored_customers["risk_segment"] = scored_customers["churn_probability"].apply(self.get_risk_segment)
        scored_customers["action_required"] = scored_customers["churn_probability"] >= self.config.action_threshold
        scored_customers["recommended_action"] = scored_customers["risk_segment"].apply(self.get_recommended_action)

        context_columns = [
            column
            for column in ["Contract", "tenure", "MonthlyCharges", "TotalCharges", "PaymentMethod", "InternetService"]
            if column in customers.columns
        ]
        if context_columns:
            scored_customers = scored_customers.join(customers[context_columns])

        return scored_customers.sort_values("churn_probability", ascending=False).reset_index(drop=True)

    def get_risk_segment(self, probability: float) -> str:
        if probability >= self.config.high_risk_threshold:
            return "very_high"
        if probability >= self.config.action_threshold:
            return "high"
        if probability >= 0.3:
            return "medium"
        return "low"

    def get_recommended_action(self, risk_segment: str) -> str:
        actions = {
            "very_high": "Appel prioritaire et offre de retention personnalisee",
            "high": "Contacter le client et proposer une action de retention",
            "medium": "Surveiller le client et analyser les signaux faibles",
            "low": "Pas d'action immediate",
        }
        return actions[risk_segment]

    def save_predictions(self, scored_customers: pd.DataFrame) -> None:
        self.config.output_predictions_path.parent.mkdir(parents=True, exist_ok=True)
        scored_customers.to_csv(self.config.output_predictions_path, index=False)

    def get_summary(self, scored_customers: pd.DataFrame) -> pd.DataFrame:
        total_customers = len(scored_customers)
        action_required = int(scored_customers["action_required"].sum())

        return pd.DataFrame(
            {
                "metric": [
                    "total_customers",
                    "action_threshold",
                    "high_risk_threshold",
                    "customers_to_contact",
                    "customers_to_contact_percentage",
                    "average_churn_probability",
                    "maximum_churn_probability",
                ],
                "value": [
                    total_customers,
                    self.config.action_threshold,
                    self.config.high_risk_threshold,
                    action_required,
                    round(action_required / total_customers * 100, 2) if total_customers else 0,
                    round(scored_customers["churn_probability"].mean(), 4),
                    round(scored_customers["churn_probability"].max(), 4),
                ],
            }
        )

    def get_risk_distribution(self, scored_customers: pd.DataFrame) -> pd.DataFrame:
        distribution = (
            scored_customers["risk_segment"]
            .value_counts()
            .rename_axis("risk_segment")
            .reset_index(name="count")
        )
        distribution["percentage"] = (distribution["count"] / len(scored_customers) * 100).round(2)
        return distribution


class BatchScoringReport:
    def __init__(self, config: BatchScoringConfig, scorer: CustomerChurnBatchScorer) -> None:
        self.config = config
        self.scorer = scorer

    def save(self, scored_customers: pd.DataFrame) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.report_path.write_text(self.build(scored_customers), encoding="utf-8")

    def build(self, scored_customers: pd.DataFrame) -> str:
        summary = self.scorer.get_summary(scored_customers)
        risk_distribution = self.scorer.get_risk_distribution(scored_customers)
        top_customers = scored_customers.head(20)

        return f"""# Phase 9 - Scoring batch des clients

## Objectif

Cette phase applique le modele entraine en phase 8 a une liste de clients.
Le but est de produire une liste priorisee des clients les plus a risque de
churn, avec une action recommandee.

## Fichiers

| type | path |
| --- | --- |
| donnees d'entree | `{self._display_path(self.config.input_data_path)}` |
| modele utilise | `{self._display_path(self.config.model_path)}` |
| predictions sauvegardees | `{self._display_path(self.config.output_predictions_path)}` |

## Regles de decision

La colonne `predicted_churn` utilise le meme seuil que `action_required`.

| segment | condition | interpretation |
| --- | --- | --- |
| very_high | churn_probability >= {self.config.high_risk_threshold} | Client tres prioritaire |
| high | churn_probability >= {self.config.action_threshold} | Client a contacter |
| medium | churn_probability >= 0.3 | Client a surveiller |
| low | churn_probability < 0.3 | Pas d'action immediate |

## Resume

{self._dataframe_to_markdown(summary)}

## Distribution du risque

{self._dataframe_to_markdown(risk_distribution)}

## Top 20 clients les plus a risque

{self._dataframe_to_markdown(top_customers)}
"""

    def _dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        columns = [str(column) for column in df.columns]
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join("---" for _ in columns) + " |"
        rows = []

        for _, row in df.iterrows():
            values = [str(row[column]) for column in df.columns]
            rows.append("| " + " | ".join(values) + " |")

        return "\n".join([header, separator, *rows])

    def _display_path(self, path: Path) -> str:
        resolved_path = path.resolve()
        try:
            return str(resolved_path.relative_to(PROJECT_ROOT))
        except ValueError:
            return str(resolved_path)


class Phase9BatchScoringPipeline:
    def __init__(self, config: BatchScoringConfig) -> None:
        self.config = config
        self.scorer = CustomerChurnBatchScorer(config)
        self.report = BatchScoringReport(config, self.scorer)

    def run(self) -> pd.DataFrame:
        customers = self.scorer.load_customers()
        scored_customers = self.scorer.score_customers(customers)
        self.scorer.save_predictions(scored_customers)
        self.report.save(scored_customers)
        return scored_customers


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scorer une liste de clients avec le modele de churn.")
    parser.add_argument("--input-csv", default=str(BatchScoringConfig.input_data_path))
    parser.add_argument("--output-csv", default=str(BatchScoringConfig.output_predictions_path))
    parser.add_argument("--report-path", default=str(BatchScoringConfig.report_path))
    parser.add_argument("--model-path", default=str(BatchScoringConfig.model_path))
    parser.add_argument("--action-threshold", type=float, default=BatchScoringConfig.action_threshold)
    parser.add_argument("--high-risk-threshold", type=float, default=BatchScoringConfig.high_risk_threshold)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = BatchScoringConfig(
        input_data_path=Path(args.input_csv),
        output_predictions_path=Path(args.output_csv),
        report_path=Path(args.report_path),
        model_path=Path(args.model_path),
        action_threshold=args.action_threshold,
        high_risk_threshold=args.high_risk_threshold,
    )
    pipeline = Phase9BatchScoringPipeline(config)
    scored_customers = pipeline.run()

    customers_to_contact = int(scored_customers["action_required"].sum())
    print(f"Clients scores: {len(scored_customers)}")
    print(f"Clients a contacter: {customers_to_contact}")
    print(f"Predictions sauvegardees: {display_path(config.output_predictions_path)}")
    print(f"Rapport genere: {display_path(config.report_path)}")


def display_path(path: Path) -> str:
    resolved_path = path.resolve()
    try:
        return str(resolved_path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(resolved_path)


if __name__ == "__main__":
    main()
