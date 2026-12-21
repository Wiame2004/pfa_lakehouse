"""TP 6 - etape 6 : meme chaine avec FLAML (25 essais, graine fixee)."""
import os

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from flaml import AutoML
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config import CATEGORIELLES, CIBLE, FICHIER_DONNEES, NUMERIQUES, URI, VARIABLES

df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
# FLAML ne voit que des nombres : on encode les colonnes texte nous-memes, et on garde l'encodeur
pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORIELLES),
                         ("num", "passthrough", NUMERIQUES)])
Ztr = pre.fit_transform(Xtr)
a = AutoML()
a.fit(Ztr, ytr, task="regression", metric="r2", time_budget=-1,
      max_iter=25, seed=42, verbose=0)                     # budget en essais : reproductible
modele = Pipeline([("pre", pre), ("model", a.model.estimator)])   # encodage + modele, servis ensemble
pred = modele.predict(Xte)
r2, mae = r2_score(yte, pred), mean_absolute_error(yte, pred)
print("modele retenu :", a.best_estimator, "| R2 test =", round(r2, 4), "| MAE =", round(mae, 2))
os.makedirs("models", exist_ok=True)
joblib.dump(modele, "models/model_flaml.pkl")             # pipeline complet (encodage inclus)
mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp6-automl-deploiement")
with mlflow.start_run(run_name="flaml-25-essais"):
    mlflow.log_params({"outil": "flaml", "max_iter": 25, "modele": a.best_estimator})
    mlflow.log_metrics({"r2": r2, "mae": mae})
    mlflow.sklearn.log_model(modele, name="model", input_example=Xte[:3],
                             serialization_format="cloudpickle",
                             registered_model_name="prix-flaml")
