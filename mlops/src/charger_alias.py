"""TP 1 - etape 6 : recharge le modele par son ALIAS (geste du service d'inference)."""
import mlflow
import pandas as pd

from config import EXEMPLE, URI

mlflow.set_tracking_uri(URI)
m = mlflow.pyfunc.load_model("models:/prix-tp1@production")      # chargement par ALIAS
print("prix predit :", round(float(m.predict(pd.DataFrame([EXEMPLE]))[0]), 2))
