# Phase 13 - Fonction de prediction

## Objectif

Cette phase ajoute une fonction de prediction pour un seul client. Le client est
fourni sous forme de dictionnaire Python ou de JSON, puis la fonction retourne:

- `churn_probability`: probabilite que le client parte;
- `risk_level`: niveau de risque;
- `recommended_action`: action conseillee.

## Fichier principal

`src/predict.py`

## Pourquoi utiliser un dictionnaire client

Un dictionnaire est pratique pour predire un seul client dans une application,
une API ou un test manuel.

Exemple:

```python
customer = {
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
    "TotalCharges": 151.65,
}
```

## Regles business

| niveau | condition | interpretation | action |
| --- | --- | --- | --- |
| faible | churn_probability < 0.30 | client peu risque | pas d'action immediate |
| moyen | churn_probability >= 0.30 et < 0.45 | client a surveiller | analyser les signaux faibles |
| eleve | churn_probability >= 0.45 et < 0.80 | client a risque | proposer une action de retention |
| critique | churn_probability >= 0.80 | client tres prioritaire | appel prioritaire |

## Commande a lancer

Avant cette phase, lance d'abord la phase 12:

```bash
python src/save_model.py
```

Ensuite lance une prediction avec l'exemple JSON:

```bash
python src/predict.py --customer-json-file examples/sample_customer.json
```

## Sortie attendue

La sortie ressemble a ceci:

```json
{
  "churn_probability": 0.95,
  "risk_level": "critique",
  "recommended_action": "Appel prioritaire et offre de retention personnalisee"
}
```

La valeur exacte peut varier si le modele est reentraine.
