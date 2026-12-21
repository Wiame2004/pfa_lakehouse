# TP 5 - Comparatif des outils (Smart pricing, regression, jeu test 25 %)

Valeurs obtenues pendant la preparation (decoupage 75/25, graine 42). Remplace-les par TES mesures.

| Outil / modele                    | R2     | MAE   | RMSE  | Temps | Reproductible ? | Remarque |
|-----------------------------------|--------|-------|-------|-------|-----------------|----------|
| Reference : regression lineaire   | 0.9843 | 32.10 | -     | <1 s  | oui             | tres forte : le produit explique 98 % du prix |
| Manuel (TP 3) : foret 400 / 14    | 0.9894 | ~23.9 | ~42   | ~5 s  | oui (graine)    | modele de la v1 en production |
| FLAML budget 10 s                 | 0.9933 | 18.84 | -     | 10 s  | non (temps)     | LightGBM |
| FLAML budget 60 s                 | 0.9932 | 18.71 | -     | 60 s  | non (temps)     | meme famille, quasi meme score |
| FLAML budget 120 s                | a mesurer | a mesurer | - | 120 s | non       | |
| Orange : regression lineaire      | 0.9861 | 30.40 | 48.47 | - | oui (Data Sampler replicable) | |
| Orange : kNN                      | 0.9689 | 36.12 | 72.61 | - | oui | sensible a l'echelle |
| Orange : arbre                    | 0.9913 | 19.64 | 38.36 | - | oui | |
| Orange : Random Forest            | 0.9980 | 9.81  | 18.43 | - | oui | meilleur score de l'atelier |
| KNIME : (a remplir)               |        |       |       |       |                 | |
