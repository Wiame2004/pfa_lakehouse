"""TP 3 - etape 5 : retour arriere = deplacer l'alias, sans toucher au code client."""
import mlflow
import pandas as pd
from mlflow import MlflowClient

from config import EXEMPLE, URI

mlflow.set_tracking_uri(URI)
c = MlflowClient()
X = pd.DataFrame([EXEMPLE])


def servi():
    return round(float(mlflow.pyfunc.load_model("models:/prix@production").predict(X)[0]), 2)


c.set_registered_model_alias("prix", "production", 2)     # on promeut la v2
print("production = v2, prix servi :", servi())
c.set_registered_model_alias("prix", "production", 1)     # retour arriere immediat
print("production = v1, prix servi :", servi())
