# Phase 15 - API FastAPI

## Objectif

Cette phase expose le modele de churn via une API. Au lieu de lancer une
prediction uniquement avec un script Python, on peut envoyer un client en JSON
et recevoir une prediction.

## Fichiers

| fichier | role |
| --- | --- |
| `api/schemas.py` | definit les modeles Pydantic d'entree et de sortie |
| `api/main.py` | cree l'application FastAPI et les endpoints |
| `src/predict.py` | contient la logique de prediction reutilisee par l'API |

## Endpoints

| endpoint | methode | role |
| --- | --- | --- |
| `/` | GET | verifier que l'API repond |
| `/health` | GET | verifier que l'API repond et si le modele existe |
| `/predict` | POST | predire le churn pour un client |

## Commande

```bash
uvicorn api.main:app --reload
```

Puis ouvrir:

```text
http://127.0.0.1:8000/docs
```

## Pourquoi Pydantic

Pydantic valide les donnees envoyees a l'API. Si une colonne manque ou si une
valeur numerique est invalide, FastAPI peut retourner une erreur claire avant de
lancer le modele.
