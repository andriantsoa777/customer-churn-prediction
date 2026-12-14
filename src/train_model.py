from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class ModelTrainingConfig:
    cleaned_data_path: Path = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
    model_path: Path = PROJECT_ROOT / "models" / "phase_08_churn_model.joblib"
    report_path: Path = PROJECT_ROOT / "reports" / "phase_08_model_training.md"
    target_column: str = "Churn"
    id_column: str = "customerID"
    positive_label: str = "Yes"
    test_size: float = 0.2
    random_state: int = 42


@dataclass
class TrainedModelResult:
    model_name: str
    pipeline: Pipeline
    metrics: dict[str, float]
    confusion_matrix: pd.DataFrame


class CustomerChurnModelTrainer:
    def __init__(self, config: ModelTrainingConfig) -> None:
        self.config = config

    def load_data(self) -> pd.DataFrame:
        return pd.read_csv(self.config.cleaned_data_path)

    def split_features_and_target(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
        x = df.drop(columns=[self.config.target_column, self.config.id_column])
        y = df[self.config.target_column]
        return x, y

    def train_test_split(self, x: pd.DataFrame, y: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        return train_test_split(
            x,
            y,
            test_size=self.config.test_size,
            random_state=self.config.random_state,
            stratify=y,
        )

    def train_candidates(self, x_train: pd.DataFrame, y_train: pd.Series) -> dict[str, Pipeline]:
        candidates = {
            "logistic_regression": LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=self.config.random_state,
            ),
            "random_forest": RandomForestClassifier(
                n_estimators=300,
                min_samples_leaf=5,
                class_weight="balanced",
                random_state=self.config.random_state,
                n_jobs=-1,
            ),
        }

        trained_pipelines = {}
        for model_name, estimator in candidates.items():
            pipeline = Pipeline(
                steps=[
                    ("preprocessor", self._build_preprocessor(x_train)),
                    ("model", estimator),
                ]
            )
            pipeline.fit(x_train, y_train)
            trained_pipelines[model_name] = pipeline

        return trained_pipelines

    def evaluate_candidates(
        self,
        pipelines: dict[str, Pipeline],
        x_test: pd.DataFrame,
        y_test: pd.Series,
    ) -> list[TrainedModelResult]:
        results = []
        for model_name, pipeline in pipelines.items():
            y_pred = pipeline.predict(x_test)
            y_proba = self._predict_positive_probability(pipeline, x_test)
            metrics = self._compute_metrics(y_test, y_pred, y_proba)
            matrix = self._build_confusion_matrix(y_test, y_pred)

            results.append(
                TrainedModelResult(
                    model_name=model_name,
                    pipeline=pipeline,
                    metrics=metrics,
                    confusion_matrix=matrix,
                )
            )

        return results

    def select_best_model(self, results: list[TrainedModelResult]) -> TrainedModelResult:
        return sorted(
            results,
            key=lambda result: (result.metrics["roc_auc"], result.metrics["f1"]),
            reverse=True,
        )[0]

    def build_model_artifact(
        self,
        best_result: TrainedModelResult,
        x_columns: list[str],
        all_results: list[TrainedModelResult],
    ) -> dict[str, Any]:
        return {
            "model_name": best_result.model_name,
            "pipeline": best_result.pipeline,
            "feature_columns": x_columns,
            "target_column": self.config.target_column,
            "id_column": self.config.id_column,
            "positive_label": self.config.positive_label,
            "metrics": best_result.metrics,
            "all_candidate_metrics": {
                result.model_name: result.metrics for result in all_results
            },
        }

    def save_model(self, artifact: dict[str, Any]) -> None:
        self.config.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(artifact, self.config.model_path)

    def get_feature_importance(self, pipeline: Pipeline, limit: int = 15) -> pd.DataFrame:
        model = pipeline.named_steps["model"]
        preprocessor = pipeline.named_steps["preprocessor"]
        feature_names = preprocessor.get_feature_names_out()

        if hasattr(model, "feature_importances_"):
            values = model.feature_importances_
            importance_type = "importance"
        elif hasattr(model, "coef_"):
            values = abs(model.coef_[0])
            importance_type = "absolute_coefficient"
        else:
            return pd.DataFrame(columns=["feature", "importance_type", "value"])

        rows = pd.DataFrame(
            {
                "feature": feature_names,
                "importance_type": importance_type,
                "value": values,
            }
        )
        return rows.sort_values("value", ascending=False).head(limit).reset_index(drop=True)

    def _build_preprocessor(self, x: pd.DataFrame) -> ColumnTransformer:
        numeric_columns = x.select_dtypes(include=["number"]).columns.tolist()
        categorical_columns = x.select_dtypes(include=["object", "string"]).columns.tolist()

        return ColumnTransformer(
            transformers=[
                ("numeric", StandardScaler(), numeric_columns),
                ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_columns),
            ]
        )

    def _predict_positive_probability(self, pipeline: Pipeline, x: pd.DataFrame) -> pd.Series:
        model = pipeline.named_steps["model"]
        positive_index = list(model.classes_).index(self.config.positive_label)
        return pd.Series(pipeline.predict_proba(x)[:, positive_index], index=x.index)

    def _compute_metrics(self, y_true: pd.Series, y_pred: pd.Series, y_proba: pd.Series) -> dict[str, float]:
        return {
            "accuracy": round(accuracy_score(y_true, y_pred), 4),
            "precision": round(precision_score(y_true, y_pred, pos_label=self.config.positive_label), 4),
            "recall": round(recall_score(y_true, y_pred, pos_label=self.config.positive_label), 4),
            "f1": round(f1_score(y_true, y_pred, pos_label=self.config.positive_label), 4),
            "roc_auc": round(roc_auc_score((y_true == self.config.positive_label).astype(int), y_proba), 4),
        }

    def _build_confusion_matrix(self, y_true: pd.Series, y_pred: pd.Series) -> pd.DataFrame:
        labels = ["No", "Yes"]
        matrix = confusion_matrix(y_true, y_pred, labels=labels)
        return pd.DataFrame(
            matrix,
            index=[f"actual_{label}" for label in labels],
            columns=[f"predicted_{label}" for label in labels],
        )


class ModelTrainingReport:
    def __init__(self, config: ModelTrainingConfig, trainer: CustomerChurnModelTrainer) -> None:
        self.config = config
        self.trainer = trainer

    def save(
        self,
        df: pd.DataFrame,
        x_train: pd.DataFrame,
        x_test: pd.DataFrame,
        all_results: list[TrainedModelResult],
        best_result: TrainedModelResult,
    ) -> None:
        self.config.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.report_path.write_text(
            self.build(df, x_train, x_test, all_results, best_result),
            encoding="utf-8",
        )

    def build(
        self,
        df: pd.DataFrame,
        x_train: pd.DataFrame,
        x_test: pd.DataFrame,
        all_results: list[TrainedModelResult],
        best_result: TrainedModelResult,
    ) -> str:
        metrics_table = pd.DataFrame(
            [{"model": result.model_name, **result.metrics} for result in all_results]
        ).sort_values(["roc_auc", "f1"], ascending=False)
        feature_importance = self.trainer.get_feature_importance(best_result.pipeline)

        return f"""# Phase 8 - Entrainement et evaluation du modele

## Objectif

Cette phase entraine plusieurs modeles de classification pour predire le churn.
Le meilleur modele est selectionne avec le ROC AUC, puis le F1-score en cas
d'egalite.

## Fichier utilise

`{self.config.cleaned_data_path.relative_to(PROJECT_ROOT)}`

## Donnees

| metric | value |
| --- | --- |
| rows | {df.shape[0]} |
| columns | {df.shape[1]} |
| train_rows | {x_train.shape[0]} |
| test_rows | {x_test.shape[0]} |
| test_size | {self.config.test_size} |

## Pretraitement modele

- Suppression de `{self.config.id_column}` pour eviter d'apprendre un identifiant client.
- Separation de `{self.config.target_column}` comme variable cible.
- Encodage OneHot des variables categorielles.
- Standardisation des variables numeriques.
- Split train/test stratifie pour garder la meme repartition du churn.

## Modeles testes

{self._dataframe_to_markdown(metrics_table)}

## Meilleur modele

| metric | value |
| --- | --- |
| model | {best_result.model_name} |
| accuracy | {best_result.metrics["accuracy"]} |
| precision | {best_result.metrics["precision"]} |
| recall | {best_result.metrics["recall"]} |
| f1 | {best_result.metrics["f1"]} |
| roc_auc | {best_result.metrics["roc_auc"]} |

## Matrice de confusion du meilleur modele

{self._dataframe_to_markdown(best_result.confusion_matrix.reset_index().rename(columns={"index": "actual"}))}

## Variables les plus importantes

{self._dataframe_to_markdown(feature_importance)}

## Artefact sauvegarde

`{self.config.model_path.relative_to(PROJECT_ROOT)}`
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


class Phase8ModelTrainingPipeline:
    def __init__(self, config: ModelTrainingConfig) -> None:
        self.config = config
        self.trainer = CustomerChurnModelTrainer(config)
        self.report = ModelTrainingReport(config, self.trainer)

    def run(self) -> TrainedModelResult:
        df = self.trainer.load_data()
        x, y = self.trainer.split_features_and_target(df)
        x_train, x_test, y_train, y_test = self.trainer.train_test_split(x, y)
        pipelines = self.trainer.train_candidates(x_train, y_train)
        results = self.trainer.evaluate_candidates(pipelines, x_test, y_test)
        best_result = self.trainer.select_best_model(results)
        artifact = self.trainer.build_model_artifact(best_result, x.columns.tolist(), results)

        self.trainer.save_model(artifact)
        self.report.save(df, x_train, x_test, results, best_result)

        return best_result


def main() -> None:
    config = ModelTrainingConfig()
    pipeline = Phase8ModelTrainingPipeline(config)
    best_result = pipeline.run()

    print(f"Meilleur modele: {best_result.model_name}")
    print(f"ROC AUC: {best_result.metrics['roc_auc']}")
    print(f"F1-score: {best_result.metrics['f1']}")
    print(f"Modele sauvegarde: {config.model_path.relative_to(PROJECT_ROOT)}")
    print(f"Rapport genere: {config.report_path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
