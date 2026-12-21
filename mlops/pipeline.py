"""TP 2 : pipeline en 3 etapes, journalise dans MLflow, avec regle de validation."""
import json
import subprocess
import sys

import joblib
import mlflow
import mlflow.sklearn
import yaml

sys.path.insert(0, "src")
from config import URI  # noqa: E402

P = yaml.safe_load(open("params.yaml"))
mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp2-pipeline")

with mlflow.start_run(run_name="pipeline"):                          # execution parente
    for etape in ["valider", "preparer", "entrainer", "evaluer"]:
        with mlflow.start_run(run_name=etape, nested=True):          # execution enfant
            subprocess.run([sys.executable, f"src/{etape}.py"], check=True)
    mets = json.load(open("reports/metrics.json"))
    mlflow.log_params({**P["preparation"], **P["entrainement"]})
    mlflow.log_metrics(mets)
    mlflow.log_artifact("reports/evaluation.png")
    seuil = P["validation"]["seuil_r2"]
    if mets["r2"] >= seuil:                                          # regle de validation
        mlflow.sklearn.log_model(joblib.load("models/model.pkl"), name="model",
                                 registered_model_name="prix-tp2",
                                 serialization_format="cloudpickle")
        print(f"modele accepte (R2 {mets['r2']} >= {seuil}) et enregistre")
    else:
        mlflow.set_tag("statut", "refuse")
        raise SystemExit(f"modele refuse : R2 {mets['r2']} < seuil {seuil}")
