# Phase 10 - Application Streamlit

## Objectif

Cette phase ajoute une interface utilisateur pour exploiter le modele de churn
sans lancer directement les scripts Python.

L'application permet de :

- charger le dataset nettoye par defaut ;
- importer un fichier CSV client ;
- ajuster le seuil de risque ;
- visualiser les clients prioritaires ;
- voir la distribution du risque ;
- telecharger les predictions.

## Fichier principal

`app/streamlit_app.py`

## Modele utilise

`models/phase_08_churn_model.joblib`

## Commande de lancement

```bash
streamlit run app/streamlit_app.py
```

## Logique metier

L'application utilise le scorer de la phase 9. Cela evite de dupliquer la
logique de prediction et garantit que le scoring batch et l'interface utilisent
les memes regles.

Par defaut :

```text
churn_probability >= 0.45 -> client a contacter
churn_probability >= 0.80 -> client tres prioritaire
```

Le seuil `0.45` vient de l'ajustement realise en phase 11. Ces seuils peuvent
etre modifies dans la barre laterale de l'application.
