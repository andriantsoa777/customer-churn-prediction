import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class PredictionConfig:
    model_path: Path = PROJECT_ROOT / "models" / "churn_model.pkl"
    positive_label: str = "Yes"
    decision_threshold: float | None = None


class ChurnPredictor:
    def __init__(self, config: PredictionConfig) -> None:
        self.config = config
        self.artifact = self._load_artifact()
        self.pipeline = self.artifact["pipeline"]
        self.feature_columns = self.artifact["feature_columns"]
        self.id_column = self.artifact["id_column"]
        self.positive_label = self.artifact.get("positive_label", config.positive_label)
        self.risk_thresholds = self.artifact.get(
            "risk_thresholds",
            {
                "medium": 0.30,
                "high": config.decision_threshold or 0.45,
                "critical": 0.80,
            },
        )
        self.recommended_actions = self.artifact.get(
            "recommended_actions",
            {
                "faible": "Pas d'action immediate",
                "moyen": "Surveiller le client et analyser les signaux faibles",
                "eleve": "Contacter le client et proposer une action de retention",
                "critique": "Appel prioritaire et offre de retention personnalisee",
            },
        )
        self.decision_threshold = config.decision_threshold
        if self.decision_threshold is None and "high" in self.risk_thresholds:
            self.decision_threshold = self.risk_thresholds["high"]

    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        features = self._prepare_features(df)
        probabilities = self._predict_positive_probability(features)
        rounded_probabilities = probabilities.round(4)
        predictions = self._predict_classes(features, rounded_probabilities)
        risk_levels = rounded_probabilities.apply(self.get_risk_level)

        result = pd.DataFrame(
            {
                "predicted_churn": predictions,
                "churn_probability": rounded_probabilities,
                "risk_level": risk_levels,
                "recommended_action": risk_levels.apply(self.get_recommended_action),
            },
            index=df.index,
        )

        if self.id_column in df.columns:
            result.insert(0, self.id_column, df[self.id_column].values)

        return result

    def predict_customer(self, customer: dict[str, Any]) -> dict[str, Any]:
        customer_df = pd.DataFrame([customer])
        prediction = self.predict(customer_df).iloc[0]
        return {
            "churn_probability": float(prediction["churn_probability"]),
            "risk_level": str(prediction["risk_level"]),
            "recommended_action": str(prediction["recommended_action"]),
        }

    def get_risk_level(self, churn_probability: float) -> str:
        if churn_probability >= self.risk_thresholds["critical"]:
            return "critique"
        if churn_probability >= self.risk_thresholds["high"]:
            return "eleve"
        if churn_probability >= self.risk_thresholds["medium"]:
            return "moyen"
        return "faible"

    def get_recommended_action(self, risk_level: str) -> str:
        return self.recommended_actions[risk_level]

    def _load_artifact(self) -> dict[str, Any]:
        if not self.config.model_path.exists():
            raise FileNotFoundError(
                f"Modele introuvable: {self.config.model_path}. "
                "Lance d'abord `python src/save_model.py`."
            )

        return joblib.load(self.config.model_path)

    def _prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        missing_columns = [column for column in self.feature_columns if column not in df.columns]
        if missing_columns:
            raise ValueError(f"Colonnes manquantes pour la prediction: {missing_columns}")

        return df[self.feature_columns]

    def _predict_positive_probability(self, features: pd.DataFrame) -> pd.Series:
        model = self.pipeline.named_steps["model"]
        positive_index = list(model.classes_).index(self.positive_label)
        return pd.Series(self.pipeline.predict_proba(features)[:, positive_index], index=features.index)

    def _predict_classes(self, features: pd.DataFrame, probabilities: pd.Series) -> pd.Series:
        if self.decision_threshold is None:
            return pd.Series(self.pipeline.predict(features), index=features.index)

        return pd.Series(
            probabilities >= self.decision_threshold,
            index=features.index,
        ).map({True: self.positive_label, False: "No"})


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Predire le churn avec le modele entraine.")
    parser.add_argument("--input-csv", help="Chemin du fichier CSV a scorer.")
    parser.add_argument("--output-csv", help="Chemin du fichier de sortie avec les predictions.")
    parser.add_argument(
        "--customer-json",
        help="Client a predire sous forme de dictionnaire JSON.",
    )
    parser.add_argument(
        "--customer-json-file",
        help="Fichier JSON contenant un dictionnaire client.",
    )
    parser.add_argument(
        "--model-path",
        default=str(PredictionConfig.model_path),
        help="Chemin du modele joblib.",
    )
    parser.add_argument(
        "--decision-threshold",
        type=float,
        help="Seuil de decision pour classer un client en churn. Par defaut, utilise le seuil du modele.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = PredictionConfig(model_path=Path(args.model_path), decision_threshold=args.decision_threshold)
    predictor = ChurnPredictor(config)

    if args.customer_json or args.customer_json_file:
        customer = load_customer_from_args(args)
        prediction = predictor.predict_customer(customer)
        print(json.dumps(prediction, indent=2, ensure_ascii=False))
        return

    if not args.input_csv:
        raise ValueError("Ajoute --input-csv ou --customer-json pour faire une prediction.")

    input_df = pd.read_csv(args.input_csv)
    predictions = predictor.predict(input_df)

    if args.output_csv:
        output_path = Path(args.output_csv)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        predictions.to_csv(output_path, index=False)
        print(f"Predictions sauvegardees: {output_path}")
    else:
        print(predictions.head(20).to_string(index=False))


def load_customer_from_args(args: argparse.Namespace) -> dict[str, Any]:
    if args.customer_json_file:
        return json.loads(Path(args.customer_json_file).read_text(encoding="utf-8"))
    return json.loads(args.customer_json)


if __name__ == "__main__":
    main()
