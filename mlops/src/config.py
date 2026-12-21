"""Reglages communs a tous les scripts du dossier mlops."""
import os

# Adresse du serveur MLflow. Port 5002 par defaut (5000 = autre projet, 5001 = MLflow Docker). Si 5002 est pris sur votre PC :
#   $env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5003"
# (et lancez demarrer_mlflow.ps1 avec le meme port)
URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5002")

FICHIER_DONNEES = "donnees/prix.csv"
CIBLE = "price"
CATEGORIELLES = ["product", "country"]
NUMERIQUES = ["quantity", "month", "dayofweek"]
VARIABLES = CATEGORIELLES + NUMERIQUES

# Exemple de commande a predire (utilise dans les TP 1 et 3)
EXEMPLE = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}
