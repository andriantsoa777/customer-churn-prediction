from functools import lru_cache
from pathlib import Path
import sys

from fastapi import FastAPI, HTTPException

from api.schemas import CustomerData, HealthResponse, PredictionResponse


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.predict import ChurnPredictor, PredictionConfig  # noqa: E402


MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pkl"

app = FastAPI(
    title="Customer Churn Prediction API",
    description="API FastAPI pour predire la probabilite de churn d'un client.",
    version="1.0.0",
)


@lru_cache(maxsize=1)
def get_predictor() -> ChurnPredictor:
    return ChurnPredictor(PredictionConfig(model_path=MODEL_PATH))


@app.get("/", response_model=HealthResponse)
def root() -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=MODEL_PATH.exists())


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", model_loaded=MODEL_PATH.exists())


@app.post("/predict", response_model=PredictionResponse)
def predict_churn(customer: CustomerData) -> PredictionResponse:
    try:
        customer_payload = customer.model_dump() if hasattr(customer, "model_dump") else customer.dict()
        prediction = get_predictor().predict_customer(customer_payload)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Modele introuvable. Lance d'abord `python src/save_model.py`. Detail: {exc}",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return PredictionResponse(**prediction)
