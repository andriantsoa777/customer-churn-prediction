# Phase 4 - Explication du notebook

Ce document explique a quoi sert chaque partie du notebook
`notebooks/phase_04_data_understanding.ipynb`.

Le but de cette phase n'est pas encore de nettoyer les donnees, ni de creer un
modele. Le but est de comprendre ce qu'on a entre les mains.

Avant de construire un modele de prediction du churn, on doit savoir :

- quelles donnees on utilise ;
- combien de clients sont dans le fichier ;
- quelles colonnes existent ;
- quelle colonne on veut predire ;
- quels problemes sont visibles dans les donnees ;
- quelles actions il faudra faire dans la phase suivante.

## Pourquoi cette phase est importante

Un modele de machine learning apprend a partir des donnees. Si on ne comprend
pas les donnees, on risque de construire un modele faux, inutile ou difficile a
expliquer.

Dans un projet de churn, l'entreprise veut savoir quels clients risquent de
partir. Pour faire cela correctement, il faut d'abord comprendre le fichier
client : contrat, anciennete, facturation, services utilises, montant paye et
statut de churn.

## Partie 1 - Importer les classes

Dans le notebook, on commence par importer les classes de la phase 4 :

- `DataUnderstandingConfig`
- `CustomerChurnDataLoader`
- `CustomerChurnDataUnderstanding`
- `DataUnderstandingReport`

Ces classes sont dans `src/data_understanding.py`.

A quoi ca sert ?

Ca permet au notebook de ne pas contenir tout le code directement. Le notebook
sert a executer et observer les resultats, tandis que le vrai code reste range
dans `src/`.

Pourquoi c'est utile ?

En entreprise, on veut eviter que toute la logique importante soit bloquee dans
un notebook. Le notebook est pratique pour apprendre, mais le code dans `src/`
est plus propre et reutilisable.

## Partie 2 - Creer la configuration

La configuration contient les chemins et les noms importants :

- le chemin du fichier CSV ;
- le chemin du rapport ;
- le nom de la colonne cible : `Churn` ;
- le nom de la colonne identifiant client : `customerID`.

A quoi ca sert ?

Ca evite d'ecrire les memes chemins partout dans le code. Si le fichier change
de place, on modifie seulement la configuration.

Pourquoi c'est utile ?

Un projet propre centralise les parametres importants. C'est plus facile a
maintenir, plus facile a expliquer et moins risque.

## Partie 3 - Charger le dataset

On utilise la classe `CustomerChurnDataLoader` pour lire le fichier CSV et le
mettre dans un DataFrame pandas appele `df`.

A quoi ca sert ?

Le DataFrame est le tableau de donnees avec lequel on va travailler.

Pourquoi c'est utile ?

Avant d'analyser, nettoyer ou entrainer un modele, il faut d'abord charger les
donnees. Sans cette etape, on n'a rien a analyser.

## Partie 4 - Afficher les premieres lignes

On utilise `df.head()` pour afficher les premieres lignes du fichier.

A quoi ca sert ?

Ca permet de voir rapidement a quoi ressemble le dataset :

- noms des colonnes ;
- types de valeurs ;
- exemples de clients ;
- presence de texte, nombres, categories.

Pourquoi c'est utile ?

Les premieres lignes donnent une premiere intuition. Par exemple, on voit que
`Churn` contient `Yes` ou `No`, que `Contract` contient des types de contrat,
et que `MonthlyCharges` contient des montants.

## Partie 5 - Voir la taille du dataset

On utilise `df.shape`.

Dans notre projet, le dataset contient :

- 7043 lignes ;
- 21 colonnes.

A quoi ca sert ?

Les lignes representent les clients. Les colonnes representent les informations
sur ces clients.

Pourquoi c'est utile ?

On doit savoir si le dataset est petit, moyen ou grand. Ici, 7043 clients, c'est
suffisant pour apprendre, mais ce n'est pas enorme. Il faudra donc evaluer le
modele avec attention.

## Partie 6 - Voir les colonnes disponibles

On utilise `df.columns.tolist()`.

A quoi ca sert ?

Ca affiche toutes les variables disponibles dans le fichier.

Pourquoi c'est utile ?

Pour predire le churn, on doit savoir quelles informations peuvent aider le
modele. Par exemple :

- `tenure` : anciennete du client ;
- `Contract` : type de contrat ;
- `MonthlyCharges` : montant mensuel ;
- `InternetService` : service internet utilise ;
- `PaymentMethod` : methode de paiement.

Ces colonnes peuvent influencer le risque de churn.

## Partie 7 - Creer l'analyseur

On cree un objet `CustomerChurnDataUnderstanding`.

A quoi ca sert ?

Cette classe regroupe les methodes qui analysent le dataset :

- resume general ;
- types des colonnes ;
- valeurs manquantes ;
- premieres observations.

Pourquoi c'est utile ?

Au lieu d'ecrire du code disperse partout, on regroupe la logique d'analyse dans
une classe. C'est plus propre et plus facile a reutiliser.

## Partie 8 - Resume general

On utilise `analyzer.get_overview()`.

Cette etape calcule :

- le nombre de lignes ;
- le nombre de colonnes ;
- le nombre de doublons ;
- le nombre de valeurs manquantes ;
- le nombre de cases vides dans `TotalCharges` ;
- la repartition de la cible `Churn`.

A quoi ca sert ?

Ca donne une vue rapide de la qualite du dataset.

Pourquoi c'est utile ?

Avant de nettoyer les donnees, on doit savoir quels problemes existent. Ici, on
voit deja que `TotalCharges` a 11 valeurs vides.

## Partie 9 - Types des colonnes

On utilise `analyzer.get_columns_types()`.

A quoi ca sert ?

Ca montre si chaque colonne est lue comme texte, nombre entier ou nombre decimal.

Pourquoi c'est utile ?

Le machine learning ne peut pas utiliser directement du texte brut. Les colonnes
texte devront etre encodees plus tard.

Cette etape revele aussi un probleme important :

`TotalCharges` est lu comme texte, alors que cette colonne devrait etre
numerique.

## Partie 10 - Valeurs manquantes

On utilise `analyzer.get_missing_values()`.

A quoi ca sert ?

Ca montre le nombre de valeurs manquantes par colonne.

Pourquoi c'est utile ?

Les valeurs manquantes peuvent bloquer l'entrainement du modele ou fausser les
resultats.

Dans notre cas, pandas indique 0 valeur manquante. Mais attention : `TotalCharges`
contient 11 cases vides sous forme de texte. Donc elles ne sont pas detectees
comme des `NaN` classiques.

## Partie 11 - Repartition de la cible Churn

On regarde combien de clients ont churn et combien n'ont pas churn.

Dans notre dataset :

- `No` : 5174 clients ;
- `Yes` : 1869 clients.

Cela donne environ :

- 73.46 % de clients qui ne churn pas ;
- 26.54 % de clients qui churn.

A quoi ca sert ?

Ca permet de comprendre l'equilibre entre les classes.

Pourquoi c'est utile ?

Si la classe `No` est beaucoup plus presente, un modele peut etre tente de
predire souvent `No`. Il faut donc evaluer le modele avec des metriques adaptees,
pas seulement l'accuracy.

## Partie 12 - Probleme detecte sur TotalCharges

On cherche les lignes ou `TotalCharges` est vide.

A quoi ca sert ?

Ca permet de voir les clients concernes par le probleme.

Pourquoi c'est utile ?

Dans la phase 5, il faudra corriger ce probleme. On pourra convertir
`TotalCharges` en nombre et decider quoi faire avec les 11 valeurs vides.

Sans cette correction, certains traitements ou modeles peuvent echouer.

## Partie 13 - Points importants observes

On affiche les conclusions principales :

- `customerID` est un identifiant, pas une variable predictive utile ;
- `Churn` est la colonne a predire ;
- `TotalCharges` doit etre corrige ;
- `SeniorCitizen` est une categorie codee en 0/1 ;
- plusieurs colonnes texte devront etre encodees.

A quoi ca sert ?

Ca transforme l'observation technique en decisions pour la suite.

Pourquoi c'est utile ?

Un projet data science avance par decisions. On ne regarde pas les donnees pour
le plaisir : on les regarde pour savoir quoi faire ensuite.

## Partie 14 - Generer le rapport

La derniere cellule cree le fichier :

`reports/phase_04_data_understanding.md`

A quoi ca sert ?

Ca garde une trace ecrite de ce qu'on a compris pendant la phase 4.

Pourquoi c'est utile ?

En entreprise, il faut pouvoir expliquer son travail. Un rapport permet a un
manager, un recruteur ou un autre data scientist de comprendre rapidement ce qui
a ete observe.

## Resume tres simple

Le notebook sert a comprendre les donnees et a apprendre cellule par cellule.

Le fichier Python dans `src/` sert a garder le code propre et reutilisable.

Le rapport sert a garder une trace de ce qu'on a trouve.

La phase 4 prepare la phase 5, qui sera le nettoyage des donnees.

## Ce qu'il faut retenir

Dans cette phase, on ne cherche pas encore a faire un modele.

On cherche a repondre a cette question :

"Est-ce que je comprends assez bien mon dataset pour commencer a le nettoyer ?"

Pour notre projet, la reponse est oui, car on sait maintenant :

- la taille du dataset ;
- la cible a predire ;
- les colonnes disponibles ;
- la repartition du churn ;
- le probleme de `TotalCharges` ;
- les prochaines actions a faire.
