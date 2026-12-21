"""TP 3 - etape 3 : enregistre les 3 meilleures executions comme versions du modele 'prix'."""
import mlflow

from config import URI

mlflow.set_tracking_uri(URI)
exp = mlflow.get_experiment_by_name("tp3-registre")
runs = mlflow.search_runs([exp.experiment_id], order_by=["metrics.r2 DESC"])
for _, r in runs.head(3).iterrows():                                 # les 3 meilleures executions
    mv = mlflow.register_model(f"runs:/{r.run_id}/model", "prix")
    print("version", mv.version, "- R2", round(r["metrics.r2"], 4))
