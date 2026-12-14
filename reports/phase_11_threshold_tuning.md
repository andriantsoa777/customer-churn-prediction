# Phase 11 - Ajustement du seuil de decision

## Objectif

Cette phase ajuste le seuil utilise pour transformer la probabilite de churn en
decision metier. Le modele de la phase 8 produit une probabilite; le seuil
decide a partir de quelle probabilite un client devient prioritaire.

## Pourquoi cette phase est necessaire

Le seuil par defaut d'un modele de classification est souvent `0.50`, mais ce
n'est pas toujours le meilleur choix metier. Dans le churn, un faux negatif
correspond a un client qui risque de partir mais qui n'est pas contacte. Un faux
positif correspond a un client contacte alors qu'il ne serait probablement pas
parti. L'ajustement du seuil permet donc de choisir un compromis plus coherent
entre precision, rappel et volume de clients a contacter.

## Methode

- Reutilisation du modele sauvegarde en phase 8.
- Reconstruction du meme jeu de test que pendant l'entrainement:
  `test_size=0.2` et `random_state=42`.
- Calcul de la probabilite de churn pour chaque client du jeu de test.
- Test des seuils de `0.10` a `0.90` par pas de `0.05`.
- Selection du seuil qui maximise le F1-score.

## Explication du code realise

Le fichier principal de cette phase est `src/threshold_tuning.py`. Il a ete
cree pour separer l'optimisation du seuil du reste du projet. Cela evite de
modifier directement le modele entraine en phase 8: le modele reste le meme,
seule la regle de decision change.

### 1. Configuration

La classe `ThresholdTuningConfig` regroupe tous les chemins et parametres
utilises par la phase 11:

- `cleaned_data_path`: fichier nettoye utilise pour refaire le jeu de test.
- `model_path`: modele entraine en phase 8.
- `threshold_config_path`: fichier JSON qui garde le seuil recommande.
- `metrics_path`: CSV avec les resultats de tous les seuils testes.
- `report_path` et `pdf_path`: rapports lisibles par l'utilisateur.
- `test_size=0.2` et `random_state=42`: memes valeurs que la phase 8 pour
  reconstruire le meme jeu de test.
- `objective_metric="f1"`: metrique utilisee pour choisir le meilleur seuil.

### 2. Chargement du modele et des donnees

La classe `CustomerChurnThresholdTuner` charge l'artefact
`models/phase_08_churn_model.joblib`. Cet artefact contient le pipeline complet:
pretraitement des variables, modele entraine, colonnes attendues et label
positif `Yes`.

Le script recharge ensuite `data/processed/telco_churn_cleaned.csv`, separe les
variables explicatives de la cible `Churn`, puis reconstruit le jeu de test avec
le meme split stratifie que l'entrainement. Le split stratifie garde une
proportion similaire de clients churn et non churn dans le test.

### 3. Calcul des probabilites

Le modele ne donne pas seulement une classe `Yes` ou `No`. Il donne aussi une
probabilite de churn pour chaque client. Exemple: une probabilite de `0.62`
signifie que le modele estime ce client comme assez risque. La phase 11 part de
ces probabilites pour tester plusieurs seuils.

### 4. Test de plusieurs seuils

La methode `_threshold_grid()` cree les seuils suivants:
`0.10`, `0.15`, `0.20`, ..., `0.90`.

Pour chaque seuil, le script applique la regle suivante:

```text
si churn_probability >= seuil -> predicted_churn = Yes
sinon -> predicted_churn = No
```

Ensuite il compare ces predictions avec la vraie colonne `Churn` du jeu de test
et calcule les metriques.

### 5. Choix du seuil final

La methode `select_best_threshold()` trie les seuils par F1-score. Le F1-score
est choisi parce qu'il combine precision et rappel. C'est utile ici car on ne
veut pas seulement contacter peu de clients, et on ne veut pas non plus manquer
trop de clients vraiment a risque.

### 6. Sauvegarde des resultats

Le script sauvegarde quatre sorties:

- un CSV avec toutes les metriques par seuil;
- un JSON avec le seuil recommande pour pouvoir le reutiliser;
- ce rapport Markdown;
- une version PDF du rapport.

## Fichiers generes

| type | path |
| --- | --- |
| metriques par seuil | `data/processed/phase_11_threshold_metrics.csv` |
| configuration du seuil recommande | `models/phase_11_threshold_config.json` |
| rapport Markdown | `reports/phase_11_threshold_tuning.md` |
| rapport PDF | `reports/phase_11_threshold_tuning.pdf` |

## Resultat recommande

| metric | value |
| --- | --- |
| seuil recommande | 0.45 |
| critere de selection | f1 |
| accuracy | 0.7580 |
| precision | 0.5295 |
| recall | 0.7914 |
| f1 | 0.6345 |
| clients a contacter sur le test | 559 / 1409 |
| taux de contact | 39.67% |

## Interpretation de chaque valeur

| valeur | signification | comment l'interpreter |
| --- | --- | --- |
| threshold | Seuil utilise pour convertir une probabilite en decision Yes/No. | Plus le seuil est bas, plus on contacte de clients. Plus il est haut, plus on est strict. |
| accuracy | Pourcentage total de bonnes predictions. | Utile globalement, mais peut etre trompeur si les classes sont desequilibrees. |
| precision | Parmi les clients predits churn, part de vrais churners. | Une precision haute signifie moins de contacts inutiles. |
| recall | Parmi les vrais churners, part detectee par le modele. | Un rappel haut signifie moins de clients a risque oublies. |
| f1 | Moyenne equilibree entre precision et recall. | C'est le critere retenu pour choisir un compromis entre contacts inutiles et clients rates. |
| true_positives | Clients qui churnent vraiment et que le modele detecte en Yes. | Ce sont les bons clients identifies comme prioritaires. |
| false_positives | Clients predits Yes mais qui ne churnent pas vraiment. | Ce sont des contacts potentiellement inutiles. |
| false_negatives | Clients predits No mais qui churnent vraiment. | Ce sont les clients a risque que l'on rate. |
| true_negatives | Clients non churn correctement predits No. | Ce sont les clients qu'on laisse sans action immediate a juste titre. |
| customers_to_contact | Nombre de clients predits Yes avec ce seuil. | Cela donne la charge de travail pour l'equipe commerciale. |
| contact_rate | Part du jeu de test a contacter. | Exemple: 39.67% signifie environ 4 clients sur 10 a traiter. |

## Interpretation du seuil recommande

Avec le seuil `0.45`, le modele detecte
296 vrais clients churners sur le jeu de
test. Il rate 78 churners, et il marque
263 clients comme a risque alors qu'ils ne
churnent pas dans le test.

Le recall de 79.14% signifie que le modele retrouve
environ 79% des clients qui churnent vraiment. C'est
important dans un probleme de retention, car rater un client a risque peut
faire perdre du revenu.

La precision de 52.95% signifie que, parmi les
clients que l'on decide de contacter, environ 53%
sont effectivement des churners dans le jeu de test. Le reste correspond a des
faux positifs: ce n'est pas forcement dramatique, mais cela consomme du temps
commercial.

Le taux de contact de 39.67% signifie qu'avec ce
seuil, on contacterait 559 clients sur
1409 dans le jeu de test. Ce nombre permet de verifier si le seuil est
compatible avec la capacite de l'equipe a traiter les clients.

## Comparaison avec les seuils de reference

| threshold | accuracy | precision | recall | f1 | true_positives | false_positives | false_negatives | true_negatives | customers_to_contact | contact_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.5000 | 0.7715 | 0.5524 | 0.7326 | 0.6299 | 274 | 222 | 100 | 813 | 496 | 0.3520 |
| 0.6000 | 0.7906 | 0.6037 | 0.6150 | 0.6093 | 230 | 151 | 144 | 884 | 381 | 0.2704 |
| 0.4500 | 0.7580 | 0.5295 | 0.7914 | 0.6345 | 296 | 263 | 78 | 772 | 559 | 0.3967 |

## Lecture metier

Le seuil `0.45` est retenu car il obtient le meilleur
F1-score sur le jeu de test. Par rapport au seuil metier precedent `0.60`, il
augmente le rappel: le modele retrouve davantage de clients churners. En
contrepartie, il augmente le nombre de clients a contacter et reduit legerement
la precision.

Ce choix est adapte si l'objectif principal est de ne pas manquer trop de
clients a risque. Si l'equipe commerciale a une capacite de contact limitee, le
seuil `0.60` reste une option plus stricte, avec moins de contacts mais plus de
faux negatifs.

Concretement, le seuil `0.60` contacte moins de clients, mais il rate
144 churners dans le jeu de test. Le seuil
`0.45` en rate 78.
On accepte donc plus de faux positifs pour reduire le nombre de clients a risque
oublies.

## Top 10 des seuils par F1-score

| threshold | accuracy | precision | recall | f1 | true_positives | false_positives | false_negatives | true_negatives | customers_to_contact | contact_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.4500 | 0.7580 | 0.5295 | 0.7914 | 0.6345 | 296 | 263 | 78 | 772 | 559 | 0.3967 |
| 0.5000 | 0.7715 | 0.5524 | 0.7326 | 0.6299 | 274 | 222 | 100 | 813 | 496 | 0.3520 |
| 0.4000 | 0.7381 | 0.5041 | 0.8209 | 0.6246 | 307 | 302 | 67 | 733 | 609 | 0.4322 |
| 0.5500 | 0.7786 | 0.5705 | 0.6711 | 0.6167 | 251 | 189 | 123 | 846 | 440 | 0.3123 |
| 0.3500 | 0.7168 | 0.4809 | 0.8422 | 0.6122 | 315 | 340 | 59 | 695 | 655 | 0.4649 |
| 0.6000 | 0.7906 | 0.6037 | 0.6150 | 0.6093 | 230 | 151 | 144 | 884 | 381 | 0.2704 |
| 0.3000 | 0.6920 | 0.4582 | 0.8797 | 0.6026 | 329 | 389 | 45 | 646 | 718 | 0.5096 |
| 0.6500 | 0.7999 | 0.6447 | 0.5481 | 0.5925 | 205 | 113 | 169 | 922 | 318 | 0.2257 |
| 0.2500 | 0.6558 | 0.4302 | 0.9144 | 0.5851 | 342 | 453 | 32 | 582 | 795 | 0.5642 |
| 0.2000 | 0.6118 | 0.4009 | 0.9358 | 0.5613 | 350 | 523 | 24 | 512 | 873 | 0.6196 |

## Ce qui a ete fait

- Creation d'un script dedie a l'ajustement du seuil.
- Evaluation systematique des seuils sur le jeu de test.
- Sauvegarde des metriques dans un CSV pour garder une trace exploitable.
- Sauvegarde du seuil recommande dans un fichier JSON.
- Generation de ce rapport en Markdown et en PDF.
