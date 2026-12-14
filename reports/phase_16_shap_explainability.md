# Phase 16 - Explicabilite avec SHAP

## Objectif

Cette phase explique le modele de churn avec SHAP.

Le notebook cree permet de:

- afficher les variables les plus importantes;
- expliquer une prediction individuelle;
- traduire l'explication technique en phrases business.

## Notebook

```text
notebooks/04_explainability.ipynb
```

## Logique

Le notebook charge le modele sauvegarde, applique le preprocesseur aux donnees,
puis utilise SHAP pour mesurer l'impact des variables sur les predictions.

## Explication business

Une sortie technique SHAP est transformee en phrase lisible, par exemple:

```text
Le client est a risque a cause de : contrat mensuel, faible tenure,
charges mensuelles elevees.
```

Cette phrase est plus utile pour une equipe metier qu'une liste brute de valeurs
SHAP.

## Dependances

Si necessaire:

```bash
pip install shap matplotlib
```
