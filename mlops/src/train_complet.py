"""TP 3 - etape 1 : une execution complete (reglages, metriques, tags, artefacts, modele packagé)."""
import json
import subprocess
import sys

import matplotlib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES, URI, VARIABLES
from modele import construire_modele

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

n_estimators = int(sys.argv[1])
max_depth = int(sys.argv[2])
mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp3-registre")

df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)

with mlflow.start_run(run_name=f"rf-{n_estimators}-{max_depth}"):
    m = construire_modele(n_estimators, max_depth).fit(Xtr, ytr)
    pred = m.predict(Xte)
    r2 = r2_score(yte, pred)
    mlflow.log_params({"n_estimators": n_estimators, "max_depth": max_depth})
    mlflow.log_metrics({"r2": r2,
                        "mae": mean_absolute_error(yte, pred),
                        "rmse": mean_squared_error(yte, pred) ** 0.5})
    commit = subprocess.getoutput("git rev-parse --short HEAD")      # tracabilite
    mlflow.set_tags({"auteur": "Yousra", "commit": commit,
                     "jeu_de_donnees": "prix.csv (Gold fact_orders) v1"})

    fig, ax = plt.subplots(figsize=(5, 5))                           # artefact 1
    ax.scatter(yte, pred, s=8, alpha=0.5)
    lim = [0, max(yte.max(), pred.max()) * 1.03]
    ax.plot(lim, lim, "--", color="tab:orange")
    ax.set_xlabel("Prix reel"); ax.set_ylabel("Prix predit")
    fig.savefig("reports/evaluation.png", dpi=110, bbox_inches="tight")
    mlflow.log_artifact("reports/evaluation.png")

    rf = m.named_steps["model"]                                      # artefact 2 : importances par variable
    noms = m.named_steps["preprocessor"].get_feature_names_out()
    imp = {}
    for nom, v in zip(noms, rf.feature_importances_):
        base = nom.split("__")[1]
        base = base.split("_")[0] if nom.startswith("cat__") else base
        imp[base] = round(imp.get(base, 0) + float(v), 4)
    json.dump(imp, open("reports/importances.json", "w"), indent=2)
    mlflow.log_artifact("reports/importances.json")

    mlflow.sklearn.log_model(m, name="model", input_example=Xte[:3],  # signature + environnement
                             serialization_format="cloudpickle")
    print("R2 =", round(r2, 4))
