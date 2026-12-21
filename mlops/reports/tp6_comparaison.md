# TP 6 - Comparaison H2O / FLAML / manuel (regression)

| Critere             | Manuel (TP 3)     | H2O AutoML                | FLAML                 |
|---------------------|-------------------|---------------------------|-----------------------|
| R2 sur le jeu test  | 0.9894            | 0.9916                    | 0.9907                |
| MAE                 | ~23.9             | 20.69                     | 22.65                 |
| Modele retenu       | foret 400 / 14    | Stacked Ensemble          | LightGBM              |
| Latence mediane     | a mesurer (port 8000) | ~460 ms (sandbox)     | ~8 ms (sandbox)       |
| Taille du modele    | 19.5 Mo           | ~10 Mo (dossier MLflow)   | 49 Ko                 |
| Dependances en prod | Python            | Python + Java + serveur H2O | Python              |
| Explicabilite       | importances (forets) | faible (ensemble de 10 modeles) | moyenne (arbres LightGBM) |

Valeurs de latence et de taille a REMPLACER par tes mesures (client.py et onglet Artifacts).
