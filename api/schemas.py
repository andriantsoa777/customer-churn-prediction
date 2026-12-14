from pydantic import BaseModel, Field


class CustomerData(BaseModel):
    customerID: str | None = Field(default=None, examples=["SAMPLE-001"])
    gender: str = Field(examples=["Female"])
    SeniorCitizen: int = Field(ge=0, le=1, examples=[0])
    Partner: str = Field(examples=["No"])
    Dependents: str = Field(examples=["No"])
    tenure: int = Field(ge=0, examples=[2])
    PhoneService: str = Field(examples=["Yes"])
    MultipleLines: str = Field(examples=["No"])
    InternetService: str = Field(examples=["Fiber optic"])
    OnlineSecurity: str = Field(examples=["No"])
    OnlineBackup: str = Field(examples=["No"])
    DeviceProtection: str = Field(examples=["No"])
    TechSupport: str = Field(examples=["No"])
    StreamingTV: str = Field(examples=["No"])
    StreamingMovies: str = Field(examples=["No"])
    Contract: str = Field(examples=["Month-to-month"])
    PaperlessBilling: str = Field(examples=["Yes"])
    PaymentMethod: str = Field(examples=["Electronic check"])
    MonthlyCharges: float = Field(ge=0, examples=[70.7])
    TotalCharges: float = Field(ge=0, examples=[151.65])


class PredictionResponse(BaseModel):
    churn_probability: float
    risk_level: str
    recommended_action: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
