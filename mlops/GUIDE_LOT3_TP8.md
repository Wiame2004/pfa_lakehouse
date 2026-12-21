# Lot 3 — TP8 : explicabilité (XAI), adapté au Smart pricing

Le TP original parle de fraude (Mme Benali, classification). Ici c'est un **prix** (régression) : la « cliente du cours »
devient la commande d'un **ordinateur portable, France, quantité 2, novembre, mercredi**. Les chiffres ci-dessous sont les miens ;
les tiens doivent être très proches (ils servent de points de contrôle). Depuis `mlops`, venv activé :

```powershell
pip install -r requirements.txt          # ajoute shap, lime, interpret, fairlearn
dvc repro                                # si models\model.pkl n'existe pas
.\run_tp8.ps1                            # étapes 1 à 10, dans l'ordre
```

## Ce qui change par rapport au TP (classification → régression)
- Sortie en **euros** (pas en probabilité). SHAP : « moyenne du modèle + contributions = prix prédit ».
- Importance par permutation avec le **R²** (pas le F1). Les variables texte (`product`, `country`) sont regroupées : une contribution par variable d'origine (`agreger`).
- LIME en mode `regression`. Contrefactuels : « quel mois / quelle quantité ramène le prix sous tel seuil ? ».
- Fuite de données : colonne `prix_facture` (connue seulement après la vente). Équité : biais et erreur par groupe (pas de taux de fausses alertes).
- Garde-fou Prefect : la règle « une variable écrase les autres » ne marche pas ici (le produit explique 98 % du prix, c'est normal). Je l'ai remplacée par une règle « R² > 0,999 = suspect ».

## Étapes 1 à 10 : résultats attendus

| Étape | Script | Ce que tu dois retrouver |
|---|---|---|
| 1 | `xai_importance.py` | prix prédit **1662,03 €** ; permutation : product 1,993 ≫ month 0,010 ≈ quantity 0,010 > dayofweek 0,002 > country 0,001. MDI : product 0,982, month 0,007, **country 0,005** (la MDI gonfle `country`, 210 modalités) |
| 2 | `xai_pdp.py` | PDP quantité 350 → 399 €, mois 365 → 424 €, produit 69 → 1 381 € ; `reports/pdp_ice.png` |
| 3 | `xai_local.py` | moyenne 372,67 ; product **+1116,62**, month +126,73, quantity +39,44, dayofweek +12,26, country −5,69 ; somme = prédiction = 1662,03 ; `shap_commande.png` |
| 4 | `xai_global.py` | |SHAP| moyen : product 268,1, quantity 15,9, month 13,7, dayofweek 6,9, country 1,6 ; `shap_global.png`, `shap_dependance.png` |
| 5 | `xai_lime.py` | règles : `product=Laptop`, `month > 9`, `quantity <= 2`, `country=France`, `1 < dayofweek <= 3`. `product` stable (+1113 à +1168), `month` et `quantity` presque (+29 à +82, +27 à +41). **`country`** varie de +11 à +147 (500 voisins), **`dayofweek`** change de signe avec 2000 voisins (−12 / +22) |
| 6 | `contrefactuel.py` | réel 1662 € ; même commande en **octobre** 1370 € ; quantité 5 : 1519 € ; quantité 5 et octobre : 1333 € ; Monitor : 544 € ; prix < 1600 € dès la quantité 3 (1557 €) |
| 7 | `fuite.py` | R² **0,9998** avec la colonne ; permutation : `prix_facture` 1,207 ≫ product 0,119 |
| 8 | `lisibles.py` | linéaire R² 0,9843 (MAE 32,1) ; sur log(prix) **0,9913** (MAE 20,4) ; quantité −12,9 € par unité ; arbre profondeur 2 → 0,888 (4 feuilles), 3 → 0,930 (8), 4 → 0,987 (16), 6 → 0,988 (59), sans limite → 0,985 (3732 feuilles) ; feuille 13 pour la commande du cours = 1649,6 € ; forêt 0,9893 |
| 9 | `ebm_monotonie.py` | EBM R² 0,9855 ; commande du cours : product +1007,5, month +48,5, quantity +12,0, dayofweek +6,3, country −5,6, constante 372,4 → **1441,1 €** (≠ 1662 € de la forêt : l'EBM est additif, il ne voit pas l'interaction produit × mois) ; boosting sans contrainte 0,9888, avec contrainte (quantité décroissante) 0,9893 ; substitut profondeur 3 fidélité 0,940 (écart moyen 44,8 € sur les commandes > 1000 €), profondeur 5 fidélité 0,9986 (écart 19,8 €) |
| 10 | `equite.py` | groupe A : MAE 23,62 €, biais +0,75 € ; groupe B : MAE 24,24 €, biais −0,09 € ; écart de MAE 0,62 € → **pas d'écart notable** (le groupe est fictif) |

Pour l'étape 8, réécris l'arbre de profondeur 3 en 3 règles « SI … ALORS prix ≈ … » puis suis le chemin de la commande du cours jusqu'à la feuille 13 (Laptop, mois > 10,5, quantité ≤ 2,5 → 1649,6 €).

## Étape 11 : fiche modèle et MLflow

1. Complète `MODEL_CARD.md`, rubrique « Limites connues » (j'ai mis un brouillon) et « Auteurs ».
2. `python src\journaliser.py` (expérience `tp8-explicabilite`, 5 images + la fiche).
3. `git add src MODEL_CARD.md reports/*.png` puis `git commit -m "xai: explications et fiche modele"` (n'utilise pas `git add -A`).

## Étape 12 : Orange (Explain), sans code

1. Orange > Options > Add-ons : coche **Explain**, OK, redémarre Orange.
2. Prépare `orange\commande.csv` (éditeur de texte, 2 lignes, mêmes en-têtes que `tp5_prix.csv`, y compris les types) :
```
D#product,D#country,C#quantity,C#month,C#dayofweek,cC#price
Laptop,France,2,11,2,?
```
3. File `tp5_prix.csv` → Data Sampler (75 %, replicable) → Random Forest (100 arbres, Replicable training) comme au TP5.
4. Explain : **Feature Importance**, **Explain Model** et **ICE** reçoivent le Model de la forêt et la *Remaining Data*. **Explain Prediction** reçoit le Model, *Background Data* = Data Sample, et *Data* = un second File lisant `commande.csv`.
5. Variable pour ICE : `quantity` (et refais avec `month`).
6. Relève : classement de Feature Importance, la prédiction et les contributions d'Explain Prediction pour la commande, l'allure de l'ICE. Enregistre dans `workflows\explication-tp8.ows`.

Chez Orange, les variables texte sont expliquées modalité par modalité (`product=Laptop`...) : additionne-les à la main pour comparer avec Python.
**Captures** : TP8-11 workflow, TP8-12 Feature Importance, TP8-13 Explain Prediction, TP8-14 ICE.

## Étape 13 : H2O (terminal 1 : H2O lancé comme au TP6)

```powershell
python src\h2o_xai.py
```
Ma sortie : modèle expliqué `XGBoost_3_…` ; importance : product 0,984, country 0,0075, quantity 0,0037, month 0,0031, dayofweek 0,0014 ; commande du cours (EUR) : product +1093,3, month +107,0, quantity +33,0, dayofweek +6,5, country +1,9, BiasTerm 374,1 → prix **1615,7 €** (la somme fait bien 1615,8). Le Stacked Ensemble ne donne pas de SHAP : on explique le meilleur XGBoost, comme dans le TP. Graphique : `reports\h2o_shap.png`. Le script affiche aussi beaucoup de lignes de progression H2O : c'est normal.

## Étape 14 : garde-fou Prefect

```powershell
python src\flow_xai.py                                          # modèle du TP3 : Completed
python src\flow_xai.py models\model_fuite.pkl donnees\prix_fuite.csv   # doit ECHOUER
```
Ma sortie : 1er lancement `product en tête (99%), R2 0.9893` → Completed ; 2e lancement `variables non autorisees : ['prix_facture']` → Failed.
Le garde-fou est aussi branché dans `flow_mlops.py` (nouveau fichier fourni) : entre la validation R² et la notification. Relance `python flow_mlops.py` avec le serveur Prefect pour voir les deux tâches.
**Captures** : TP8-15 sorties des deux lancements, TP8-16 Prefect Runs (un vert, un rouge).

## Étape 15 : même commande, cinq outils (à remplir avec tes valeurs)

| Outil | Prix | Causes principales | Forme | Exactitude | Code |
|---|---|---|---|---|---|
| Forêt + SHAP (Python) | 1662,0 | product +1117, month +127 | euros | exacte | oui |
| Forêt + LIME (Python) | 1662,0 | product ≈ +1140, month ≈ +40 | règle + poids | approchée (country, dayofweek instables) | oui |
| EBM (InterpretML) | 1441,1 | product +1008, month +48 | euros (additif) | exacte, mais modèle plus simple | oui |
| Orange, Explain | à relever | à relever | contributions par modalité | approchée (échantillonnage) | non |
| H2O XGBoost | 1615,7 | product +1093, month +107 | euros | exacte | oui |

**Captures du lot** : TP8-01 `xai_importance` (tableau), TP8-02 `pdp_ice.png`, TP8-03 `shap_commande.png`, TP8-04 `shap_global.png`, TP8-05 tableau LIME, TP8-06 contrefactuels, TP8-07 fuite, TP8-08 arbre profondeur 3, TP8-09 EBM + monotonie, TP8-10 équité, TP8-17 MLflow `tp8-explicabilite` (Artifacts) et la fiche modèle.

## Brouillons de réponses

1. **Phrase pour le client** : « Votre ordinateur portable est proposé à 1 662 € : c'est surtout le type de produit (un ordinateur portable coûte environ 1 100 € de plus que le prix moyen de la gamme), et un peu le mois de novembre (+127 €). » Contrefactuel : « La même commande en octobre coûterait environ 1 370 €, et dès 3 unités le prix unitaire passe sous 1 600 €. » On ne propose pas « changez de produit » (Monitor à 544 €) : le client veut un portable, ce n'est pas actionnable.
2. **Classements** : tous placent le produit en tête. Le pays : MDI 0,005 mais permutation 0,001 et SHAP 1,6 € : la MDI gonfle les variables à nombreuses modalités (210 pays), la permutation montre qu'en réalité elles n'aident pas à prédire sur des données nouvelles.
3. **LIME** : stables : le produit (toujours > +1100) et, avec 2000 voisins, le mois et la quantité. Instables : `country` (+11 à +147) et `dayofweek` (change de signe). Règle : relancer avec plusieurs graines, plus de voisins, et ne communiquer que ce qui reste stable ; SHAP donne ici −5,7 € pour le pays, preuve que LIME le surévalue.
4. **Fuite** : l'importance par permutation : `prix_facture` écrase tout (1,207 contre 0,119 pour le produit). Un R² de 0,9998 est trop beau : le modèle sait presque déjà la réponse.
5. **Production** : forêt (R² 0,9893), linéaire sur log(prix) (0,9913, plus lisible) ou EBM (0,9855) ? Le linéaire sur log(prix) fait mieux que la forêt ici, et on peut l'expliquer en une ligne : c'est le meilleur choix pour un prix qu'il faut justifier.
6. **Équité** : sur le groupe fictif on ne mesure presque pas d'écart (MAE 23,6 € contre 24,2 €) : le modèle ne voit pas le groupe et l'erreur est comparable. Métrique : l'**erreur relative** et le **biais** par groupe, car un prix 5 € trop haut n'a pas le même poids sur un souris (70 €) que sur un portable (1 400 €). Si un écart apparaissait, il viendrait d'une variable proxy (ici la quantité).
7. **Comparer des outils** : ramener tout dans la même unité (euros) et regrouper les modalités par variable d'origine ; comparer les rangs et les signes plutôt que les valeurs exactes ; vérifier qu'on explique le même modèle (même découpage, même graine).
8. **Colonne `montant_verifie` (ici `prix_verifie`)** : le garde-fou 1 (nom inconnu) ne la voit plus si elle est dans la liste autorisée ; le garde-fou 2 (R² > 0,999) la détecte encore. Part de la variable en tête avec fuite : 1,207 / (1,207 + 0,119) ≈ 91 % (sans fuite, `product` fait déjà 99 % : cette règle seule ne suffirait donc pas ici).
9. **Reconstituer la décision dans 6 mois** : version des données (DVC, tag), version du modèle (registre MLflow, alias), `params.yaml` et la graine, le commit Git, les explications journalisées (SHAP, PDP) et la fiche modèle, les versions des bibliothèques.
