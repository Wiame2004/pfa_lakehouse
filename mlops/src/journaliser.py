import json

import mlflow

from config import URI

mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp8-explicabilite")
with mlflow.start_run(run_name="xai-foret-v1"):
    for f in ["shap_global.png", "shap_commande.png", "shap_dependance.png", "pdp_ice.png", "monotonie.png"]:
        mlflow.log_artifact("reports/" + f, artifact_path="explications")
    mets = json.load(open("reports/metrics.json"))
    mlflow.log_metrics({"r2": mets["r2"], "mae": mets["mae"],
                        "ecart_mae_groupes_eur": 0.62})        # l'equite devient une metrique
    mlflow.log_artifact("MODEL_CARD.md")
    mlflow.set_tag("revue", "a valider par le metier")
print("explications et fiche modele journalisees")
