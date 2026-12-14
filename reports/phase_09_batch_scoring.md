# Phase 9 - Scoring batch des clients

## Objectif

Cette phase applique le modele entraine en phase 8 a une liste de clients.
Le but est de produire une liste priorisee des clients les plus a risque de
churn, avec une action recommandee.

## Fichiers

| type | path |
| --- | --- |
| donnees d'entree | `data/processed/telco_churn_cleaned.csv` |
| modele utilise | `models/phase_08_churn_model.joblib` |
| predictions sauvegardees | `data/processed/phase_09_churn_scoring.csv` |

## Regles de decision

La colonne `predicted_churn` utilise le meme seuil que `action_required`.

| segment | condition | interpretation |
| --- | --- | --- |
| very_high | churn_probability >= 0.8 | Client tres prioritaire |
| high | churn_probability >= 0.45 | Client a contacter |
| medium | churn_probability >= 0.3 | Client a surveiller |
| low | churn_probability < 0.3 | Pas d'action immediate |

## Resume

| metric | value |
| --- | --- |
| total_customers | 7043.0 |
| action_threshold | 0.45 |
| high_risk_threshold | 0.8 |
| customers_to_contact | 2755.0 |
| customers_to_contact_percentage | 39.12 |
| average_churn_probability | 0.3702 |
| maximum_churn_probability | 0.9704 |

## Distribution du risque

| risk_segment | count | percentage |
| --- | --- | --- |
| low | 3468 | 49.24 |
| high | 2008 | 28.51 |
| medium | 820 | 11.64 |
| very_high | 747 | 10.61 |

## Top 20 clients les plus a risque

| customerID | predicted_churn | churn_probability | risk_segment | action_required | recommended_action | Contract | tenure | MonthlyCharges | TotalCharges | PaymentMethod | InternetService |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7024-OHCCK | Yes | 0.9704 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 2 | 93.85 | 170.85 | Electronic check | Fiber optic |
| 8149-RSOUN | Yes | 0.9697 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 93.85 | 93.85 | Electronic check | Fiber optic |
| 4910-GMJOT | Yes | 0.9683 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 94.6 | 94.6 | Electronic check | Fiber optic |
| 9497-QCMMS | Yes | 0.9677 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 93.55 | 93.55 | Electronic check | Fiber optic |
| 7851-WZEKY | Yes | 0.9675 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 2 | 95.15 | 196.9 | Electronic check | Fiber optic |
| 9300-AGZNL | Yes | 0.967 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 94.0 | 94.0 | Electronic check | Fiber optic |
| 3158-MOERK | Yes | 0.9654 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 2 | 96.0 | 174.8 | Electronic check | Fiber optic |
| 8098-LLAZX | Yes | 0.963 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 4 | 95.45 | 396.1 | Electronic check | Fiber optic |
| 0295-PPHDO | Yes | 0.9622 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 95.45 | 95.45 | Electronic check | Fiber optic |
| 4424-TKOPW | Yes | 0.9617 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 2 | 93.85 | 196.75 | Electronic check | Fiber optic |
| 8603-IJWDN | Yes | 0.9608 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 86.6 | 86.6 | Electronic check | Fiber optic |
| 1069-XAIEM | Yes | 0.9606 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 85.05 | 85.05 | Electronic check | Fiber optic |
| 2720-WGKHP | Yes | 0.9604 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 2 | 94.0 | 181.7 | Electronic check | Fiber optic |
| 9681-OXGVC | Yes | 0.9603 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 5 | 100.5 | 514.0 | Electronic check | Fiber optic |
| 7254-IQWOZ | Yes | 0.9601 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 69.65 | 69.65 | Electronic check | Fiber optic |
| 1374-DMZUI | Yes | 0.96 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 4 | 94.3 | 424.45 | Electronic check | Fiber optic |
| 6502-MJQAE | Yes | 0.9579 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 69.6 | 69.6 | Electronic check | Fiber optic |
| 9282-IZGQK | Yes | 0.9577 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 85.0 | 85.0 | Electronic check | Fiber optic |
| 0495-RVCBF | Yes | 0.9571 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 1 | 79.7 | 79.7 | Electronic check | Fiber optic |
| 2545-EBUPK | Yes | 0.9564 | very_high | True | Appel prioritaire et offre de retention personnalisee | Month-to-month | 2 | 84.05 | 186.05 | Electronic check | Fiber optic |
