# Phase 8 - Entrainement et evaluation du modele

## Objectif

Cette phase entraine plusieurs modeles de classification pour predire le churn.
Le meilleur modele est selectionne avec le ROC AUC, puis le F1-score en cas
d'egalite.

## Fichier utilise

`data/processed/telco_churn_cleaned.csv`

## Donnees

| metric | value |
| --- | --- |
| rows | 7043 |
| columns | 21 |
| train_rows | 5634 |
| test_rows | 1409 |
| test_size | 0.2 |

## Pretraitement modele

- Suppression de `customerID` pour eviter d'apprendre un identifiant client.
- Separation de `Churn` comme variable cible.
- Encodage OneHot des variables categorielles.
- Standardisation des variables numeriques.
- Split train/test stratifie pour garder la meme repartition du churn.

## Modeles testes

| model | accuracy | precision | recall | f1 | roc_auc |
| --- | --- | --- | --- | --- | --- |
| random_forest | 0.7715 | 0.5524 | 0.7326 | 0.6299 | 0.842 |
| logistic_regression | 0.7381 | 0.5043 | 0.7834 | 0.6136 | 0.8416 |

## Meilleur modele

| metric | value |
| --- | --- |
| model | random_forest |
| accuracy | 0.7715 |
| precision | 0.5524 |
| recall | 0.7326 |
| f1 | 0.6299 |
| roc_auc | 0.842 |

## Matrice de confusion du meilleur modele

| actual | predicted_No | predicted_Yes |
| --- | --- | --- |
| actual_No | 813 | 222 |
| actual_Yes | 100 | 274 |

## Variables les plus importantes

| feature | importance_type | value |
| --- | --- | --- |
| numeric__tenure | importance | 0.12563882216975772 |
| categorical__Contract_Month-to-month | importance | 0.12290800720929289 |
| numeric__TotalCharges | importance | 0.10636313941164377 |
| numeric__MonthlyCharges | importance | 0.07646550945146584 |
| categorical__OnlineSecurity_No | importance | 0.06073626962696795 |
| categorical__Contract_Two year | importance | 0.06036442842378975 |
| categorical__TechSupport_No | importance | 0.04796551068884389 |
| categorical__InternetService_Fiber optic | importance | 0.04669155179752321 |
| categorical__PaymentMethod_Electronic check | importance | 0.03580430588133302 |
| categorical__Contract_One year | importance | 0.020574166582905475 |
| categorical__OnlineBackup_No | importance | 0.019426124384343834 |
| categorical__InternetService_DSL | importance | 0.015616112490517205 |
| categorical__OnlineSecurity_Yes | importance | 0.013797517490230896 |
| categorical__PaperlessBilling_No | importance | 0.012006275247656203 |
| categorical__PaperlessBilling_Yes | importance | 0.011794895226361929 |

## Artefact sauvegarde

`models/phase_08_churn_model.joblib`
