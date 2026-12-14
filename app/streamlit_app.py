from dataclasses import dataclass
from pathlib import Path
from typing import Any
import sys

import joblib
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.predict import ChurnPredictor, PredictionConfig  # noqa: E402


@dataclass
class StreamlitAppConfig:
    default_data_path: Path = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
    model_path: Path = PROJECT_ROOT / "models" / "churn_model.pkl"
    fallback_model_path: Path = PROJECT_ROOT / "models" / "phase_08_churn_model.joblib"
    page_title: str = "Customer Churn Dashboard"


class ChurnDashboardService:
    def __init__(self, config: StreamlitAppConfig) -> None:
        self.config = config
        self.model_path = self._resolve_model_path()
        self.predictor = ChurnPredictor(PredictionConfig(model_path=self.model_path))
        self.artifact = joblib.load(self.model_path)

    def load_default_data(self) -> pd.DataFrame:
        return pd.read_csv(self.config.default_data_path)

    def score_customers(self, customers: pd.DataFrame) -> pd.DataFrame:
        predictions = self.predictor.predict(customers)
        scored_customers = customers.merge(predictions, on=self.predictor.id_column, how="left")
        scored_customers["is_at_risk"] = scored_customers["risk_level"].isin(["eleve", "critique"])
        scored_customers["monthly_revenue_at_risk"] = scored_customers["MonthlyCharges"].where(
            scored_customers["is_at_risk"],
            0,
        )

        if "Churn" in scored_customers.columns:
            scored_customers["is_churn"] = scored_customers["Churn"].eq("Yes")
        else:
            scored_customers["is_churn"] = False

        scored_customers["tenure_group"] = pd.cut(
            scored_customers["tenure"],
            bins=[-1, 6, 12, 24, 48, 72],
            labels=["0-6", "7-12", "13-24", "25-48", "49-72"],
        ).astype(str)
        scored_customers["monthly_charge_band"] = pd.cut(
            scored_customers["MonthlyCharges"],
            bins=[0, 35, 70, 100, 130],
            labels=["0-35", "35-70", "70-100", "100+"],
            include_lowest=True,
        ).astype(str)

        return scored_customers.sort_values("churn_probability", ascending=False).reset_index(drop=True)

    def predict_customer(self, customer: dict[str, Any]) -> dict[str, Any]:
        return self.predictor.predict_customer(customer)

    def get_feature_importance(self, limit: int = 20) -> pd.DataFrame:
        pipeline = self.artifact["pipeline"]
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

        importance = pd.DataFrame(
            {
                "feature": feature_names,
                "importance_type": importance_type,
                "value": values,
            }
        )
        return importance.sort_values("value", ascending=False).head(limit).reset_index(drop=True)

    def explain_customer(self, customer: pd.Series) -> list[str]:
        reasons = []
        if customer.get("Contract") == "Month-to-month":
            reasons.append("Contrat mensuel")
        if customer.get("tenure", 999) <= 6:
            reasons.append("Anciennete faible")
        if customer.get("PaymentMethod") == "Electronic check":
            reasons.append("Paiement par electronic check")
        if customer.get("TechSupport") == "No":
            reasons.append("Pas de support technique")
        if customer.get("InternetService") == "Fiber optic":
            reasons.append("Service internet fibre")
        if customer.get("MonthlyCharges", 0) >= 80:
            reasons.append("Charges mensuelles elevees")
        if not reasons:
            reasons.append("Aucun signal metier simple dominant")
        return reasons

    def convert_to_csv(self, df: pd.DataFrame) -> bytes:
        return df.to_csv(index=False).encode("utf-8")

    def _resolve_model_path(self) -> Path:
        if self.config.model_path.exists():
            return self.config.model_path
        return self.config.fallback_model_path


class ChurnPredictionDashboard:
    def __init__(self, config: StreamlitAppConfig) -> None:
        self.config = config
        self.service = ChurnDashboardService(config)

    def render(self) -> None:
        st.set_page_config(page_title=self.config.page_title, layout="wide")
        st.title("Customer Churn Dashboard")

        customers = self._load_customers()
        scored_customers = self.service.score_customers(customers)
        selected_page = self._render_sidebar(scored_customers)

        if selected_page == "Accueil":
            self._render_home(scored_customers)
        elif selected_page == "Analyse":
            self._render_analysis(scored_customers)
        elif selected_page == "Prediction":
            self._render_prediction_form(customers)
        elif selected_page == "Clients a contacter":
            self._render_contact_list(scored_customers)
        else:
            self._render_explanation(scored_customers)

    def _render_sidebar(self, scored_customers: pd.DataFrame) -> str:
        st.sidebar.header("Navigation")
        page = st.sidebar.radio(
            "Page",
            ["Accueil", "Analyse", "Prediction", "Clients a contacter", "Explication"],
        )

        st.sidebar.divider()
        st.sidebar.caption(f"Modele utilise: `{self.service.model_path.relative_to(PROJECT_ROOT)}`")
        st.sidebar.caption(f"Clients charges: {len(scored_customers):,}")
        return page

    def _load_customers(self) -> pd.DataFrame:
        uploaded_file = st.sidebar.file_uploader("Importer un CSV clients", type=["csv"])
        if uploaded_file is not None:
            return pd.read_csv(uploaded_file)

        st.sidebar.caption("Aucun fichier importe : utilisation du dataset nettoye.")
        return self.service.load_default_data()

    def _render_home(self, scored_customers: pd.DataFrame) -> None:
        st.subheader("Accueil")
        total_customers = len(scored_customers)
        churn_rate = scored_customers["is_churn"].mean() if "is_churn" in scored_customers.columns else 0
        customers_at_risk = int(scored_customers["is_at_risk"].sum())
        revenue_at_risk = scored_customers["monthly_revenue_at_risk"].sum()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total clients", f"{total_customers:,}")
        col2.metric("Churn rate", f"{churn_rate:.1%}")
        col3.metric("Clients a risque", f"{customers_at_risk:,}")
        col4.metric("Revenu a risque", f"${revenue_at_risk:,.0f}")

        left, right = st.columns(2)
        with left:
            risk_distribution = scored_customers["risk_level"].value_counts().rename_axis("risk_level").reset_index(name="count")
            st.bar_chart(risk_distribution.set_index("risk_level"))
        with right:
            contract_risk = self._build_grouped_metrics(scored_customers, "Contract")
            st.dataframe(contract_risk, use_container_width=True, hide_index=True)

    def _render_analysis(self, scored_customers: pd.DataFrame) -> None:
        st.subheader("Analyse")
        tabs = st.tabs(["Contrat", "Tenure", "Monthly charges", "Support", "Paiement"])
        dimensions = [
            ("Contract", tabs[0]),
            ("tenure_group", tabs[1]),
            ("monthly_charge_band", tabs[2]),
            ("TechSupport", tabs[3]),
            ("PaymentMethod", tabs[4]),
        ]

        for dimension, tab in dimensions:
            with tab:
                metrics = self._build_grouped_metrics(scored_customers, dimension)
                chart_data = metrics.set_index(dimension)[["churn_rate", "average_churn_probability"]]
                st.bar_chart(chart_data)
                st.dataframe(metrics, use_container_width=True, hide_index=True)

    def _render_prediction_form(self, customers: pd.DataFrame) -> None:
        st.subheader("Prediction")
        options = self._build_form_options(customers)

        with st.form("customer_prediction_form"):
            col1, col2, col3 = st.columns(3)
            with col1:
                gender = st.selectbox("Gender", options["gender"])
                senior_citizen = st.selectbox("SeniorCitizen", [0, 1])
                partner = st.selectbox("Partner", options["Partner"])
                dependents = st.selectbox("Dependents", options["Dependents"])
                tenure = st.number_input("Tenure", min_value=0, max_value=72, value=2, step=1)
                phone_service = st.selectbox("PhoneService", options["PhoneService"])
            with col2:
                multiple_lines = st.selectbox("MultipleLines", options["MultipleLines"])
                internet_service = st.selectbox("InternetService", options["InternetService"])
                online_security = st.selectbox("OnlineSecurity", options["OnlineSecurity"])
                online_backup = st.selectbox("OnlineBackup", options["OnlineBackup"])
                device_protection = st.selectbox("DeviceProtection", options["DeviceProtection"])
                tech_support = st.selectbox("TechSupport", options["TechSupport"])
            with col3:
                streaming_tv = st.selectbox("StreamingTV", options["StreamingTV"])
                streaming_movies = st.selectbox("StreamingMovies", options["StreamingMovies"])
                contract = st.selectbox("Contract", options["Contract"])
                paperless_billing = st.selectbox("PaperlessBilling", options["PaperlessBilling"])
                payment_method = st.selectbox("PaymentMethod", options["PaymentMethod"])
                monthly_charges = st.number_input("MonthlyCharges", min_value=0.0, max_value=130.0, value=70.7, step=0.05)
                total_charges = st.number_input("TotalCharges", min_value=0.0, max_value=9000.0, value=151.65, step=0.05)

            submitted = st.form_submit_button("Predire le churn")

        if submitted:
            customer = {
                "gender": gender,
                "SeniorCitizen": senior_citizen,
                "Partner": partner,
                "Dependents": dependents,
                "tenure": tenure,
                "PhoneService": phone_service,
                "MultipleLines": multiple_lines,
                "InternetService": internet_service,
                "OnlineSecurity": online_security,
                "OnlineBackup": online_backup,
                "DeviceProtection": device_protection,
                "TechSupport": tech_support,
                "StreamingTV": streaming_tv,
                "StreamingMovies": streaming_movies,
                "Contract": contract,
                "PaperlessBilling": paperless_billing,
                "PaymentMethod": payment_method,
                "MonthlyCharges": monthly_charges,
                "TotalCharges": total_charges,
            }
            prediction = self.service.predict_customer(customer)
            col1, col2, col3 = st.columns(3)
            col1.metric("Probabilite de churn", f"{prediction['churn_probability']:.1%}")
            col2.metric("Niveau de risque", prediction["risk_level"])
            col3.write(prediction["recommended_action"])

    def _render_contact_list(self, scored_customers: pd.DataFrame) -> None:
        st.subheader("Clients a contacter")
        contact_customers = scored_customers.loc[scored_customers["is_at_risk"]].copy()
        display_columns = [
            "customerID",
            "churn_probability",
            "risk_level",
            "recommended_action",
            "MonthlyCharges",
            "monthly_revenue_at_risk",
            "Contract",
            "tenure",
            "PaymentMethod",
            "TechSupport",
            "InternetService",
        ]
        display_columns = [column for column in display_columns if column in contact_customers.columns]

        st.dataframe(contact_customers[display_columns], use_container_width=True, hide_index=True)
        csv_bytes = self.service.convert_to_csv(contact_customers[display_columns])
        st.download_button(
            "Telecharger les clients a contacter",
            data=csv_bytes,
            file_name="clients_a_contacter.csv",
            mime="text/csv",
        )

    def _render_explanation(self, scored_customers: pd.DataFrame) -> None:
        st.subheader("Explication")
        importance = self.service.get_feature_importance()
        left, right = st.columns([1, 1])

        with left:
            st.bar_chart(importance.set_index("feature")["value"])
            st.dataframe(importance, use_container_width=True, hide_index=True)

        with right:
            customer_ids = scored_customers["customerID"].tolist()
            selected_customer_id = st.selectbox("Client", customer_ids)
            selected_customer = scored_customers.loc[
                scored_customers["customerID"] == selected_customer_id
            ].iloc[0]

            st.metric("Probabilite de churn", f"{selected_customer['churn_probability']:.1%}")
            st.metric("Niveau de risque", selected_customer["risk_level"])
            st.write(selected_customer["recommended_action"])
            reasons = self.service.explain_customer(selected_customer)
            st.dataframe(pd.DataFrame({"facteur": reasons}), use_container_width=True, hide_index=True)

    def _build_grouped_metrics(self, scored_customers: pd.DataFrame, dimension: str) -> pd.DataFrame:
        grouped = (
            scored_customers.groupby(dimension, dropna=False)
            .agg(
                total_clients=("customerID", "count"),
                churn_rate=("is_churn", "mean"),
                customers_at_risk=("is_at_risk", "sum"),
                average_churn_probability=("churn_probability", "mean"),
                revenue_at_risk=("monthly_revenue_at_risk", "sum"),
            )
            .reset_index()
        )
        grouped["churn_rate"] = grouped["churn_rate"].round(4)
        grouped["average_churn_probability"] = grouped["average_churn_probability"].round(4)
        grouped["revenue_at_risk"] = grouped["revenue_at_risk"].round(2)
        return grouped.sort_values("churn_rate", ascending=False)

    def _build_form_options(self, customers: pd.DataFrame) -> dict[str, list[Any]]:
        option_columns = [
            "gender",
            "Partner",
            "Dependents",
            "PhoneService",
            "MultipleLines",
            "InternetService",
            "OnlineSecurity",
            "OnlineBackup",
            "DeviceProtection",
            "TechSupport",
            "StreamingTV",
            "StreamingMovies",
            "Contract",
            "PaperlessBilling",
            "PaymentMethod",
        ]
        return {
            column: sorted(customers[column].dropna().unique().tolist())
            for column in option_columns
            if column in customers.columns
        }


def main() -> None:
    app = ChurnPredictionDashboard(StreamlitAppConfig())
    app.render()


if __name__ == "__main__":
    main()
