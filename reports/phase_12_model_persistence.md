# Phase 12 - Sauvegarde du modele

## Objectif

Cette phase prepare un fichier modele simple a reutiliser pour la prediction:
`models/churn_model.pkl`.

## Pourquoi creer ce fichier

Le modele de la phase 8 est sauvegarde dans `models/phase_08_churn_model.joblib`.
Pour la phase 13, on cree une version de deploiement avec le pipeline, les
colonnes attendues et les seuils metier dans un seul fichier.

## Code principal

```python
import joblib

joblib.dump(deployment_artifact, "models/churn_model.pkl")
model = joblib.load("models/churn_model.pkl")
```

## Contenu sauvegarde

| element | role |
| --- | --- |
| pipeline | pretraitement + modele entraine |
| feature_columns | colonnes attendues pour predire |
| positive_label | classe positive du churn |
| risk_thresholds | seuils faible, moyen, eleve, critique |
| recommended_actions | action recommandee selon le niveau de risque |

## Seuils sauvegardes

| niveau | condition |
| --- | --- |
| faible | churn_probability < 0.3 |
| moyen | churn_probability >= 0.3 et < 0.45 |
| eleve | churn_probability >= 0.45 et < 0.8 |
| critique | churn_probability >= 0.8 |
