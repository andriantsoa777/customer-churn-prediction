# Phase 4 - Comprehension des donnees

## Objectif

Cette phase sert a comprendre le fichier brut avant de nettoyer ou de modeliser.
On cherche surtout a repondre a ces questions :

- Combien de lignes et colonnes contient le dataset ?
- Quelles sont les variables disponibles ?
- Quelle est la variable cible ?
- Y a-t-il des valeurs manquantes, doublons ou colonnes mal typees ?
- Quels points faudra-t-il traiter en phase 5 ?

## Source des donnees

- Fichier analyse : `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`
- Variable cible : `Churn`
- Unite d'observation : un client telecom

## Resume rapide

- Nombre de lignes : 7043
- Nombre de colonnes : 21
- Doublons exacts : 0
- Valeurs manquantes detectees par pandas : 0
- Cases vides dans `TotalCharges` : 11

## Repartition de la cible

| Churn | Nombre | Pourcentage |
|---|---:|---:|
| No | 5174 | 73.46% |
| Yes | 1869 | 26.54% |

Interpretation : la classe `No` est majoritaire. Le dataset est donc desequilibre,
ce qui sera important au moment de l'evaluation du modele.

## Colonnes et types

| column | type |
| --- | --- |
| customerID | str |
| gender | str |
| SeniorCitizen | int64 |
| Partner | str |
| Dependents | str |
| tenure | int64 |
| PhoneService | str |
| MultipleLines | str |
| InternetService | str |
| OnlineSecurity | str |
| OnlineBackup | str |
| DeviceProtection | str |
| TechSupport | str |
| StreamingTV | str |
| StreamingMovies | str |
| Contract | str |
| PaperlessBilling | str |
| PaymentMethod | str |
| MonthlyCharges | float64 |
| TotalCharges | str |
| Churn | str |

## Valeurs manquantes par colonne

| column | missing_values |
| --- | --- |
| customerID | 0 |
| gender | 0 |
| SeniorCitizen | 0 |
| Partner | 0 |
| Dependents | 0 |
| tenure | 0 |
| PhoneService | 0 |
| MultipleLines | 0 |
| InternetService | 0 |
| OnlineSecurity | 0 |
| OnlineBackup | 0 |
| DeviceProtection | 0 |
| TechSupport | 0 |
| StreamingTV | 0 |
| StreamingMovies | 0 |
| Contract | 0 |
| PaperlessBilling | 0 |
| PaymentMethod | 0 |
| MonthlyCharges | 0 |
| TotalCharges | 0 |
| Churn | 0 |

## Apercu des 5 premieres lignes

| customerID | gender | SeniorCitizen | Partner | Dependents | tenure | PhoneService | MultipleLines | InternetService | OnlineSecurity | OnlineBackup | DeviceProtection | TechSupport | StreamingTV | StreamingMovies | Contract | PaperlessBilling | PaymentMethod | MonthlyCharges | TotalCharges | Churn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7590-VHVEG | Female | 0 | Yes | No | 1 | No | No phone service | DSL | No | Yes | No | No | No | No | Month-to-month | Yes | Electronic check | 29.85 | 29.85 | No |
| 5575-GNVDE | Male | 0 | No | No | 34 | Yes | No | DSL | Yes | No | Yes | No | No | No | One year | No | Mailed check | 56.95 | 1889.5 | No |
| 3668-QPYBK | Male | 0 | No | No | 2 | Yes | No | DSL | Yes | Yes | No | No | No | No | Month-to-month | Yes | Mailed check | 53.85 | 108.15 | Yes |
| 7795-CFOCW | Male | 0 | No | No | 45 | No | No phone service | DSL | Yes | No | Yes | Yes | No | No | One year | No | Bank transfer (automatic) | 42.3 | 1840.75 | No |
| 9237-HQITU | Female | 0 | No | No | 2 | Yes | No | Fiber optic | No | No | No | No | No | No | Month-to-month | Yes | Electronic check | 70.7 | 151.65 | Yes |

## Points importants observes

- `customerID` identifie chaque client, mais ne doit pas servir directement a predire.
- `Churn` est la cible : `Yes` signifie que le client a quitte l'entreprise.
- `TotalCharges` devrait etre numerique, mais il est lu comme texte car 11 lignes ont une valeur vide.
- `SeniorCitizen` est code en 0/1, mais c'est une variable categorielle binaire.
- Beaucoup de colonnes sont categorielles et devront etre encodees avant l'entrainement.

## Prochaine phase

Phase 5 : nettoyage des donnees.
Les actions principales seront :

- convertir `TotalCharges` en nombre ;
- traiter les 11 valeurs vides de `TotalCharges` ;
- verifier les categories ;
- separer proprement les variables explicatives et la cible.
