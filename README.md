# Customer Churn Prediction

**🌐 Voir le projet en ligne : https://andriantsoa777.github.io/customer-churn-prediction/**


End-to-end machine learning project for predicting customer churn on the Telco
Customer Churn dataset. The project includes data cleaning, EDA, model training,
threshold tuning, batch scoring, a Streamlit dashboard, a FastAPI prediction API,
and explainability with SHAP.

## Business Problem

Customer churn happens when a customer stops using a company's service. For a
telecom company, churn directly affects recurring revenue and customer lifetime
value.

The goal of this project is to predict which customers are likely to churn so
the business can prioritize retention actions before the customer leaves.

The prediction output is used to answer:

- which customers are at risk;
- how high the risk is;
- what action should be recommended;
- which customer segments are most exposed to churn.

## Dataset

Source: Telco Customer Churn dataset.

The raw file is stored in:

```text
data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv
```

The cleaned file is stored in:

```text
data/processed/telco_churn_cleaned.csv
```

Main columns:

- `customerID`: customer identifier;
- `gender`, `SeniorCitizen`, `Partner`, `Dependents`: customer profile;
- `tenure`: number of months with the company;
- `Contract`: contract type;
- `MonthlyCharges`: monthly amount billed;
- `TotalCharges`: total amount billed;
- `InternetService`, `OnlineSecurity`, `TechSupport`: service information;
- `PaymentMethod`: payment method;
- `Churn`: target variable.

Target:

```text
Churn = Yes -> customer churned
Churn = No  -> customer did not churn
```

Dataset size after cleaning:

```text
7043 rows
21 columns
0 missing values
```

## Architecture

```text
customer-churn-prediction/
├── api/
│   ├── main.py
│   └── schemas.py
├── app/
│   └── streamlit_app.py
├── data/
│   ├── raw/
│   └── processed/
├── examples/
│   └── sample_customer.json
├── models/
│   ├── churn_model.pkl
│   ├── phase_08_churn_model.joblib
│   └── phase_11_threshold_config.json
├── notebooks/
│   ├── 04_explainability.ipynb
│   ├── phase_04_data_understanding.ipynb
│   ├── phase_05_data_cleaning.ipynb
│   └── phase_06_eda.ipynb
├── reports/
├── src/
│   ├── batch_scoring.py
│   ├── data_understanding.py
│   ├── download_data.py
│   ├── eda.py
│   ├── predict.py
│   ├── preprocessing.py
│   ├── save_model.py
│   ├── threshold_tuning.py
│   └── train_model.py
├── Dockerfile
├── requirements.txt
└── README.md
```

## EDA

Key insights from the exploratory analysis:

- Overall churn rate is about `26.54%`.
- Month-to-month contracts have much higher churn than one-year and two-year
  contracts.
- Customers with low tenure are more likely to churn.
- Fiber optic customers show a high churn rate in this dataset.
- Customers paying by electronic check have a higher churn rate than customers
  using automatic payment methods.
- Lack of technical support is associated with higher churn.

Selected EDA results:

| Segment | Churn rate |
| --- | ---: |
| Month-to-month contract | 42.71% |
| One year contract | 11.27% |
| Two year contract | 2.83% |
| Electronic check | 45.29% |
| 0-12 months tenure | 47.44% |

## Models

The project compares two classification models:

| Model | Notes |
| --- | --- |
| Logistic Regression | Linear baseline with balanced class weights |
| Random Forest | Non-linear model with balanced class weights |

Preprocessing:

- remove `customerID` from model features;
- separate `Churn` as the target;
- one-hot encode categorical variables;
- standardize numeric variables;
- stratified train/test split.

## Evaluation

The best model is selected using ROC AUC, with F1-score as a secondary criterion.

| model | accuracy | precision | recall | f1 | roc_auc |
| --- | ---: | ---: | ---: | ---: | ---: |
| random_forest | 0.7715 | 0.5524 | 0.7326 | 0.6299 | 0.8420 |
| logistic_regression | 0.7381 | 0.5043 | 0.7834 | 0.6136 | 0.8416 |

Selected model:

```text
Random Forest
```

The model is saved in:

```text
models/phase_08_churn_model.joblib
models/churn_model.pkl
```

## Threshold Tuning

The default `0.50` threshold is not always the best business decision. In churn
prediction, missing a risky customer can be costly.

Phase 11 evaluates thresholds from `0.10` to `0.90` and selects the threshold
that maximizes F1-score.

Recommended threshold:

```text
0.45
```

At this threshold:

| metric | value |
| --- | ---: |
| accuracy | 0.7580 |
| precision | 0.5295 |
| recall | 0.7914 |
| f1 | 0.6345 |

## Explainability

Explainability is handled in two ways:

1. Feature importance from the trained model.
2. SHAP explainability in `notebooks/04_explainability.ipynb`.

Most important variables from the selected model:

- `tenure`;
- `Contract_Month-to-month`;
- `TotalCharges`;
- `MonthlyCharges`;
- `OnlineSecurity_No`;
- `TechSupport_No`;
- `InternetService_Fiber optic`;
- `PaymentMethod_Electronic check`.

Business explanation example:

```text
The client is at risk because of a monthly contract, low tenure,
high monthly charges, no technical support, and electronic check payment.
```

## Dashboard / API

### Streamlit Dashboard

Run the dashboard:

```bash
streamlit run app/streamlit_app.py
```

With the virtual environment:

```bash
.venv/bin/streamlit run app/streamlit_app.py
```

Dashboard pages:

- Accueil;
- Analyse;
- Prediction;
- Clients a contacter;
- Explication.

### FastAPI

Run the API:

```bash
uvicorn api.main:app --reload
```

With the virtual environment:

```bash
.venv/bin/uvicorn api.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Main endpoint:

```text
POST /predict
```

Example request body:

```json
{
  "customerID": "SAMPLE-001",
  "gender": "Female",
  "SeniorCitizen": 0,
  "Partner": "No",
  "Dependents": "No",
  "tenure": 2,
  "PhoneService": "Yes",
  "MultipleLines": "No",
  "InternetService": "Fiber optic",
  "OnlineSecurity": "No",
  "OnlineBackup": "No",
  "DeviceProtection": "No",
  "TechSupport": "No",
  "StreamingTV": "No",
  "StreamingMovies": "No",
  "Contract": "Month-to-month",
  "PaperlessBilling": "Yes",
  "PaymentMethod": "Electronic check",
  "MonthlyCharges": 70.7,
  "TotalCharges": 151.65
}
```

Example response:

```json
{
  "churn_probability": 0.9564,
  "risk_level": "critique",
  "recommended_action": "Appel prioritaire et offre de retention personnalisee"
}
```

## How To Run

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the full project steps:

```bash
python src/download_data.py
python src/preprocessing.py
python src/eda.py
python src/train_model.py
python src/threshold_tuning.py
python src/save_model.py
python src/batch_scoring.py
```

Predict one customer:

```bash
python src/predict.py --customer-json-file examples/sample_customer.json
```

Run Streamlit:

```bash
streamlit run app/streamlit_app.py
```

Run FastAPI:

```bash
uvicorn api.main:app --reload
```

Run SHAP explainability:

```bash
jupyter lab notebooks/04_explainability.ipynb
```

## Docker

Build the API image:

```bash
docker build -t churn-api .
```

Run the API container:

```bash
docker run -p 8000:8000 churn-api
```

Open:

```text
http://localhost:8000/docs
```

## Reports

Main reports are stored in:

```text
reports/
```

Final report:

```text
reports/final_report.md
reports/final_report.pdf
```
