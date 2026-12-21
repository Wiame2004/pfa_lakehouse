"""TP 1 - etape 3 : premier entrainement instrumente (autolog)."""
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES, URI, VARIABLES
from modele import construire_modele

n_estimators = int(sys.argv[1]) if len(sys.argv) > 1 else 300     # 1er argument
max_depth = int(sys.argv[2]) if len(sys.argv) > 2 else 12         # 2e argument

mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp1-decouverte")        # regroupe les executions
mlflow.sklearn.autolog()                       # capture automatique

df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)

with mlflow.start_run(run_name=f"rf-{n_estimators}-{max_depth}"):
    m = construire_modele(n_estimators, max_depth).fit(Xtr, ytr)
    r2 = r2_score(yte, m.predict(Xte))
    mlflow.log_metric("r2_test", r2)           # metrique de comparaison
    print("R2 =", round(r2, 4))
