"""TP 3 - etape 4 : pilote le cycle de vie par alias."""
import mlflow
from mlflow import MlflowClient

from config import URI

mlflow.set_tracking_uri(URI)
c = MlflowClient()
c.set_registered_model_alias("prix", "staging", 2)        # v2 en pre-production
c.set_registered_model_alias("prix", "production", 1)     # v1 en production
c.update_model_version("prix", 1, description="validee par le metier")
for a in ["staging", "production"]:
    v = c.get_model_version_by_alias("prix", a)
    print(a, "-> version", v.version)
