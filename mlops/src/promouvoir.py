"""Donne l'alias production a la derniere version d'un modele : python src/promouvoir.py prix-h2o"""
import sys

import mlflow
from mlflow import MlflowClient

from config import URI

nom = sys.argv[1]
mlflow.set_tracking_uri(URI)
c = MlflowClient()
v = max(int(m.version) for m in c.search_model_versions(f"name='{nom}'"))
c.set_registered_model_alias(nom, "production", v)
print(nom, ": version", v, "promue")
