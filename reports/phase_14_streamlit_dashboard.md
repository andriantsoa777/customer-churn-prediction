# Phase 14 - Dashboard Streamlit

## Objectif

Cette phase transforme l'application Streamlit en dashboard complet pour
exploiter le modele de churn.

Le dashboard contient cinq pages:

- Accueil;
- Analyse;
- Prediction;
- Clients a contacter;
- Explication.

## Fichier principal

`app/streamlit_app.py`

## Pourquoi Streamlit

Streamlit permet de creer une interface interactive directement en Python. C'est
coherent avec le reste du projet, car le modele, les donnees et les fonctions de
prediction sont deja en Python.

Contrairement a Power BI, il n'y a pas besoin d'importer manuellement des CSV
dans un outil externe. Le dashboard charge les donnees, applique le modele et
affiche les resultats directement.

## Structure du code

Le fichier est organise en trois blocs principaux:

| bloc | role |
| --- | --- |
| `StreamlitAppConfig` | chemins du dataset, du modele et titre de page |
| `ChurnDashboardService` | chargement donnees, scoring, KPI, explications |
| `ChurnPredictionDashboard` | affichage Streamlit et navigation |

## `StreamlitAppConfig`

Cette classe regroupe les chemins importants:

- `default_data_path`: dataset nettoye;
- `model_path`: modele sauvegarde `models/churn_model.pkl`;
- `fallback_model_path`: ancien modele de phase 8 si le modele de phase 12
  n'existe pas encore;
- `page_title`: titre de l'application.

Le fallback permet a l'application de rester utilisable meme si la phase 12 n'a
pas encore ete relancee.

## `ChurnDashboardService`

Cette classe contient la logique metier. Elle evite de melanger les calculs avec
l'affichage Streamlit.

### Chargement du modele

Le service utilise:

```python
ChurnPredictor(PredictionConfig(model_path=self.model_path))
```

Cela permet de reutiliser la fonction de prediction creee en phase 13. On evite
donc de dupliquer la logique de prediction.

### Scoring des clients

La methode `score_customers`:

1. applique le modele a tous les clients;
2. ajoute `churn_probability`;
3. ajoute `risk_level`;
4. ajoute `recommended_action`;
5. calcule si le client est a risque;
6. calcule le revenu mensuel a risque;
7. cree des groupes pour l'analyse.

Les clients a risque sont ceux dont le niveau est:

```text
eleve ou critique
```

Le revenu a risque est calcule comme:

```text
MonthlyCharges si le client est a risque, sinon 0
```

## Page Accueil

Cette page donne une vue globale du portefeuille client.

KPI affiches:

| KPI | calcul | interpretation |
| --- | --- | --- |
| Total clients | nombre de clients charges | taille du portefeuille |
| Churn rate | clients Churn=Yes / total clients | churn historique |
| Clients a risque | clients avec risque eleve ou critique | volume a traiter |
| Revenu a risque | somme MonthlyCharges des clients a risque | revenu mensuel expose |

La page affiche aussi une distribution des niveaux de risque et un resume par
type de contrat.

## Page Analyse

Cette page reprend les analyses EDA les plus utiles dans un dashboard.

Elle contient cinq onglets:

- contrat;
- tenure;
- monthly charges;
- support;
- paiement.

Pour chaque dimension, l'application affiche:

- le nombre de clients;
- le churn rate;
- le nombre de clients a risque;
- la probabilite moyenne de churn;
- le revenu a risque.

Cette page sert a comprendre quels segments clients sont les plus sensibles au
churn.

## Page Prediction

Cette page contient un formulaire de saisie client.

L'utilisateur renseigne les caracteristiques du client:

- contrat;
- anciennete;
- charges mensuelles;
- support technique;
- paiement;
- services internet;
- autres variables du dataset.

Quand on clique sur `Predire le churn`, l'application appelle:

```python
self.service.predict_customer(customer)
```

Le resultat affiche:

- la probabilite de churn;
- le niveau de risque;
- l'action recommandee.

Cette page sert a tester un client manuellement, sans preparer un fichier CSV.

## Page Clients a contacter

Cette page filtre uniquement les clients a risque:

```text
risk_level = eleve ou critique
```

Le tableau est trie par probabilite de churn decroissante. Les clients les plus
urgents apparaissent donc en haut.

Colonnes principales:

- `customerID`;
- `churn_probability`;
- `risk_level`;
- `recommended_action`;
- `MonthlyCharges`;
- `monthly_revenue_at_risk`;
- `Contract`;
- `tenure`;
- `PaymentMethod`;
- `TechSupport`.

Un bouton permet de telecharger la liste des clients a contacter au format CSV.

## Page Explication

Cette page aide a comprendre le modele et les predictions.

Elle contient deux parties:

1. importance globale des variables;
2. explication simple d'un client selectionne.

L'importance globale des variables vient du modele:

- `feature_importances_` pour Random Forest;
- coefficients absolus si le modele est une regression logistique.

L'explication client est volontairement metier et lisible. Elle signale des
facteurs comme:

- contrat mensuel;
- faible anciennete;
- paiement par electronic check;
- absence de support technique;
- charges mensuelles elevees.

Ce n'est pas une explication SHAP mathematique, mais une aide a la lecture pour
comprendre rapidement pourquoi un client peut etre prioritaire.

## Commande

Lancer le dashboard:

```bash
streamlit run app/streamlit_app.py
```

Avec l'environnement virtuel du projet:

```bash
.venv/bin/streamlit run app/streamlit_app.py
```

## Ce qui a ete fait

- Suppression des livrables Power BI de la phase 14.
- Reconstruction de `app/streamlit_app.py`.
- Ajout d'une navigation multi-pages.
- Ajout des KPI d'accueil.
- Ajout des graphiques d'analyse EDA.
- Ajout d'un formulaire de prediction client.
- Ajout d'un tableau des clients a contacter.
- Ajout d'une page d'explication globale et client.
- Creation de ce rapport Markdown et d'un PDF explicatif.
