# Phase 5 - Nettoyage des donnees

## Objectif

Cette phase transforme le fichier brut en fichier propre pour la suite du projet.
On ne fait pas encore l'encodage machine learning complet : on corrige d'abord
les problemes visibles detectes en phase 4.

## Fichiers

- Donnees brutes : `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`
- Donnees nettoyees : `data/processed/telco_churn_cleaned.csv`

## Resume du nettoyage

| Controle | Resultat |
|---|---:|
| Lignes avant nettoyage | 7043 |
| Lignes apres nettoyage | 7043 |
| Colonnes avant nettoyage | 21 |
| Colonnes apres nettoyage | 21 |
| Doublons supprimes | 0 |
| Cases vides dans `TotalCharges` avant nettoyage | 11 |
| Valeurs manquantes dans `TotalCharges` apres nettoyage | 0 |
| Valeurs manquantes totales apres nettoyage | 0 |
| Valeurs manquantes dans la cible apres nettoyage | 0 |

## Actions realisees

- Suppression des espaces inutiles dans les colonnes texte.
- Suppression des doublons exacts si presents.
- Conversion de `TotalCharges` en colonne numerique.
- Remplacement des 11 valeurs vides de `TotalCharges` par `0`, car ces clients ont `tenure = 0`.
- Verification que la cible `Churn` reste disponible.

## Types apres nettoyage

| column | type |
| --- | --- |
| customerID | string |
| gender | string |
| SeniorCitizen | int64 |
| Partner | string |
| Dependents | string |
| tenure | int64 |
| PhoneService | string |
| MultipleLines | string |
| InternetService | string |
| OnlineSecurity | string |
| OnlineBackup | string |
| DeviceProtection | string |
| TechSupport | string |
| StreamingTV | string |
| StreamingMovies | string |
| Contract | string |
| PaperlessBilling | string |
| PaymentMethod | string |
| MonthlyCharges | float64 |
| TotalCharges | Float64 |
| Churn | string |

## Valeurs manquantes apres nettoyage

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

## Pourquoi remplacer `TotalCharges` par 0 ?

Les 11 lignes vides de `TotalCharges` correspondent a des clients avec `tenure = 0`.
Cela signifie que ce sont des clients tres recents. Leur montant total facture
peut donc logiquement etre considere comme 0 au moment de l'observation.

## Prochaine phase

Phase 6 : analyse exploratoire des donnees.
On pourra utiliser le fichier nettoye pour comprendre les relations entre le churn
et les variables comme `Contract`, `tenure`, `MonthlyCharges` ou `InternetService`.
