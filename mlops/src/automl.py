"""TP 5 - etape 2 : recherche AutoML locale avec FLAML (regression, metrique R2)."""
import sys
import time

import mlflow
import pandas as pd
from flaml import AutoML
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES, URI, VARIABLES

budget = int(sys.argv[1]) if len(sys.argv) > 1 else 60            # secondes de calcul
df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)

t0 = time.time()
a = AutoML()
a.fit(Xtr, ytr, task="regression", metric="r2", time_budget=budget, verbose=0, seed=42)
duree = round(time.time() - t0, 1)
pred = a.predict(Xte)
r2, mae = r2_score(yte, pred), mean_absolute_error(yte, pred)
print("budget", budget, "s | modele", a.best_estimator, "| R2", round(r2, 4), "| MAE", round(mae, 2))
print("config :", a.best_config)

mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp5-automl")
with mlflow.start_run(run_name=f"flaml-{budget}s"):                  # on trace la recherche
    mlflow.log_params({"outil": "flaml", "budget_s": budget, "modele_retenu": a.best_estimator})
    mlflow.log_metrics({"r2": r2, "mae": mae, "duree_s": duree})
