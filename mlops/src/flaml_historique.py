"""TP 5 - etape 3 : inspecter ce que FLAML a reellement essaye (trace d'audit)."""
import os

import pandas as pd
from flaml import AutoML
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES, VARIABLES

os.makedirs("reports", exist_ok=True)
df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
a = AutoML()
a.fit(Xtr, ytr, task="regression", metric="r2", time_budget=60, verbose=0, seed=42,
      log_file_name="reports/flaml.log")
print("modeles essayes :", a.estimator_list)
print("meilleure config :", a.best_config)
print("temps du meilleur essai :", round(a.best_config_train_time, 2), "s")
print("essais journalises :", sum(1 for _ in open("reports/flaml.log")))
