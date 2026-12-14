# Rapport final - Customer Churn Prediction

## 1. Probleme metier

Le churn correspond au depart d'un client. Pour une entreprise telecom, ce
depart reduit le revenu recurrent, augmente le besoin d'acquisition de nouveaux
clients et peut signaler un probleme d'experience client.

L'objectif du projet est de predire les clients qui risquent de partir afin de
les prioriser dans des actions de retention.

La sortie attendue du modele est:

- une probabilite de churn;
- un niveau de risque;
- une action recommandee.

## 2. Dataset

Le projet utilise le dataset Telco Customer Churn.

Fichier brut:

```text
data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv
```

Fichier nettoye:

```text
data/processed/telco_churn_cleaned.csv
```

Le dataset contient `7043` clients et `21` colonnes apres nettoyage.

La variable cible est:

```text
Churn
```

Elle contient deux valeurs:

- `Yes`: le client a quitte l'entreprise;
- `No`: le client n'a pas quitte l'entreprise.

Repartition de la cible:

| Churn | count | percentage |
| --- | ---: | ---: |
| No | 5174 | 73.46% |
| Yes | 1869 | 26.54% |

## 3. Nettoyage et feature engineering

Le nettoyage a corrige les problemes principaux du fichier brut:

- suppression des espaces inutiles dans les colonnes texte;
- verification des doublons;
- conversion de `TotalCharges` en variable numerique;
- remplacement des 11 valeurs vides de `TotalCharges` par `0`;
- verification des valeurs manquantes;
- conservation de la cible `Churn`.

Pourquoi remplacer `TotalCharges` par `0`:

Les valeurs vides correspondaient a des clients avec `tenure = 0`. Ce sont des
clients tres recents. Leur montant total facture peut donc etre considere comme
`0` au moment de l'observation.

Pour l'entrainement du modele:

- `customerID` est retire des variables explicatives;
- les variables categorielles sont encodees avec OneHotEncoder;
- les variables numeriques sont standardisees;
- le train/test split est stratifie pour garder la repartition du churn.

## 4. Analyse exploratoire

Les principales observations EDA sont:

- le churn global est de `26.54%`;
- les contrats mensuels sont beaucoup plus risques que les contrats longs;
- les clients avec faible anciennete churnent davantage;
- le paiement par electronic check est associe a un fort churn;
- l'absence de support technique est un signal de risque;
- les clients fibre optique ont un churn eleve dans ce dataset.

Exemples de churn rate:

| segment | churn rate |
| --- | ---: |
| Month-to-month | 42.71% |
| One year | 11.27% |
| Two year | 2.83% |
| Electronic check | 45.29% |
| 0-12 months tenure | 47.44% |

## 5. Modeles compares

Deux modeles ont ete entraines:

| modele | role |
| --- | --- |
| Logistic Regression | baseline interpretable |
| Random Forest | modele non lineaire plus flexible |

Les deux modeles utilisent `class_weight="balanced"` afin de tenir compte du
desequilibre entre churners et non churners.

## 6. Evaluation

Les resultats sur le jeu de test sont:

| model | accuracy | precision | recall | f1 | roc_auc |
| --- | ---: | ---: | ---: | ---: | ---: |
| random_forest | 0.7715 | 0.5524 | 0.7326 | 0.6299 | 0.8420 |
| logistic_regression | 0.7381 | 0.5043 | 0.7834 | 0.6136 | 0.8416 |

Le meilleur modele retenu est:

```text
Random Forest
```

## 7. Justification du choix du modele

Le Random Forest est retenu car il obtient le meilleur ROC AUC:

```text
0.8420
```

Il obtient aussi le meilleur F1-score:

```text
0.6299
```

Le ROC AUC mesure la capacite du modele a separer les churners des non churners
sur l'ensemble des seuils. Le F1-score mesure l'equilibre entre precision et
rappel.

Dans un cas de churn, le rappel est important car un faux negatif correspond a
un client a risque non detecte.

## 8. Ajustement du seuil

Le seuil par defaut `0.50` n'est pas forcement le meilleur choix metier. La
phase 11 teste plusieurs seuils entre `0.10` et `0.90`.

Le seuil recommande est:

```text
0.45
```

Avec ce seuil:

| metric | value |
| --- | ---: |
| accuracy | 0.7580 |
| precision | 0.5295 |
| recall | 0.7914 |
| f1 | 0.6345 |

Ce seuil augmente la capacite a detecter les clients a risque, au prix d'un
nombre plus eleve de clients a contacter.

## 9. Facteurs principaux du churn

Les variables les plus importantes du modele sont:

- `tenure`;
- contrat mensuel;
- `TotalCharges`;
- `MonthlyCharges`;
- absence de OnlineSecurity;
- contrat deux ans;
- absence de TechSupport;
- service internet fibre;
- paiement par electronic check.

Lecture metier:

Un client est plus a risque lorsqu'il a une faible anciennete, un contrat
mensuel, des charges mensuelles elevees, peu de services de support ou un mode
de paiement associe a un churn plus important.

## 10. Explicabilite

Le projet utilise deux niveaux d'explication:

1. Feature importance globale du modele;
2. SHAP dans le notebook `notebooks/04_explainability.ipynb`.

SHAP permet d'expliquer une prediction individuelle en montrant quelles
variables poussent la prediction vers plus ou moins de churn.

Exemple d'explication business:

```text
Le client est a risque a cause du contrat mensuel, faible tenure,
charges elevees, absence de support technique et paiement par electronic check.
```

## 11. Dashboard et API

Le dashboard Streamlit permet de visualiser:

- les KPI globaux;
- les analyses EDA;
- un formulaire de prediction;
- les clients a contacter;
- les variables importantes et l'explication d'un client.

Commande:

```bash
streamlit run app/streamlit_app.py
```

L'API FastAPI expose le modele via HTTP.

Commande:

```bash
uvicorn api.main:app --reload
```

Documentation interactive:

```text
http://127.0.0.1:8000/docs
```

## 12. Strategie de retention proposee

La strategie recommandee est de prioriser les clients selon leur niveau de
risque:

| niveau | action |
| --- | --- |
| faible | pas d'action immediate |
| moyen | surveillance et analyse des signaux faibles |
| eleve | contact client et proposition de retention |
| critique | appel prioritaire et offre personnalisee |

Actions concretes possibles:

- proposer une remise temporaire aux clients critiques;
- encourager le passage d'un contrat mensuel vers un contrat annuel;
- offrir un support technique proactif;
- surveiller les nouveaux clients pendant les premiers mois;
- traiter en priorite les clients avec revenu mensuel eleve.

## 13. Limites du projet

Les principales limites sont:

- le dataset est statique;
- le modele n'est pas connecte a des donnees temps reel;
- les couts business ne sont pas explicitement modelises;
- les offres de retention ne sont pas testees avec un A/B test;
- l'explication client business reste simplifiee;
- les performances peuvent changer sur de nouvelles donnees.

## 14. Ameliorations futures

Ameliorations possibles:

- ajouter une validation croisee;
- tester XGBoost, LightGBM ou CatBoost;
- calibrer les probabilites;
- optimiser le seuil selon le cout business;
- ajouter SHAP directement dans l'API;
- historiser les predictions;
- deployer l'API avec Docker;
- connecter le dashboard a une base de donnees;
- suivre la derive des donnees et des performances.

## 15. Conclusion

Le projet fournit une chaine complete de prediction du churn:

- donnees nettoyees;
- analyse exploratoire;
- modele entraine et sauvegarde;
- seuil ajuste;
- scoring batch;
- dashboard Streamlit;
- API FastAPI;
- explicabilite SHAP;
- Dockerfile pour deploiement API.

Le modele retenu permet d'identifier les clients a risque et de transformer une
prediction technique en action de retention exploitable par une equipe metier.
