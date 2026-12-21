"""TP 1 - etape 5 : enregistre la meilleure execution et pose l'alias production."""
import mlflow
from mlflow import MlflowClient

from config import URI

mlflow.set_tracking_uri(URI)
exp = mlflow.get_experiment_by_name("tp1-decouverte")
meilleur = mlflow.search_runs([exp.experiment_id], order_by=["metrics.r2_test DESC"]).iloc[0]
print("meilleure execution :", meilleur["tags.mlflow.runName"], "R2 =", round(meilleur["metrics.r2_test"], 4))

mv = mlflow.register_model(f"runs:/{meilleur.run_id}/model", "prix-tp1")
MlflowClient().set_registered_model_alias("prix-tp1", "production", mv.version)
print("version", mv.version, "promue en production")
