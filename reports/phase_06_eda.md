# Phase 6 - Analyse exploratoire des donnees

## Objectif

Cette phase sert a comprendre les relations entre les variables et le churn.
On utilise le fichier nettoye de la phase 5.

## Fichier utilise

`data/processed/telco_churn_cleaned.csv`

## Taille du dataset

| metric | value |
| --- | --- |
| rows | 7043 |
| columns | 21 |

## Repartition de la cible

| Churn | count | percentage |
| --- | --- | --- |
| No | 5174 | 73.46 |
| Yes | 1869 | 26.54 |

## Resume des variables numeriques

| column | count | mean | std | min | 25% | 50% | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SeniorCitizen | 7043.0 | 0.1621468124378816 | 0.3686116056100131 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 |
| tenure | 7043.0 | 32.37114865824223 | 24.55948102309446 | 0.0 | 9.0 | 29.0 | 55.0 | 72.0 |
| MonthlyCharges | 7043.0 | 64.76169246059918 | 30.090047097678493 | 18.25 | 35.5 | 70.35 | 89.85 | 118.75 |
| TotalCharges | 7043.0 | 2279.7343035638223 | 2266.7944696890213 | 0.0 | 398.55 | 1394.55 | 3786.6 | 8684.8 |

## Resume des variables categorielles

| column | unique_values | most_frequent_value | most_frequent_count |
| --- | --- | --- | --- |
| gender | 2 | Male | 3555 |
| Partner | 2 | No | 3641 |
| Dependents | 2 | No | 4933 |
| PhoneService | 2 | Yes | 6361 |
| MultipleLines | 3 | No | 3390 |
| InternetService | 3 | Fiber optic | 3096 |
| OnlineSecurity | 3 | No | 3498 |
| OnlineBackup | 3 | No | 3088 |
| DeviceProtection | 3 | No | 3095 |
| TechSupport | 3 | No | 3473 |
| StreamingTV | 3 | No | 2810 |
| StreamingMovies | 3 | No | 2785 |
| Contract | 3 | Month-to-month | 3875 |
| PaperlessBilling | 2 | Yes | 4171 |
| PaymentMethod | 4 | Electronic check | 2365 |

## Churn par type de contrat

| Contract | No | Yes |
| --- | --- | --- |
| Month-to-month | 57.29 | 42.71 |
| One year | 88.73 | 11.27 |
| Two year | 97.17 | 2.83 |

## Churn par service internet

| InternetService | No | Yes |
| --- | --- | --- |
| DSL | 81.04 | 18.96 |
| Fiber optic | 58.11 | 41.89 |
| No | 92.6 | 7.4 |

## Churn par methode de paiement

| PaymentMethod | No | Yes |
| --- | --- | --- |
| Bank transfer (automatic) | 83.29 | 16.71 |
| Credit card (automatic) | 84.76 | 15.24 |
| Electronic check | 54.71 | 45.29 |
| Mailed check | 80.89 | 19.11 |

## Churn par anciennete

| tenure_group | No | Yes |
| --- | --- | --- |
| 0-12 months | 52.56 | 47.44 |
| 13-24 months | 71.29 | 28.71 |
| 25-48 months | 79.61 | 20.39 |
| 49-72 months | 90.49 | 9.51 |
