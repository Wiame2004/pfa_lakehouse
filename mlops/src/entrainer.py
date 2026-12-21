"""Etape 2 : entraine le modele sur train.csv (ne refait JAMAIS le decoupage)."""
import os

import joblib
import pandas as pd
import yaml

from config import CIBLE, VARIABLES
from modele import construire_modele

p = yaml.safe_load(open("params.yaml"))["entrainement"]
tr = pd.read_csv("donnees/prepare/train.csv")                       # entree : sortie de l'etape 1
m = construire_modele(p["n_estimators"], p["max_depth"]).fit(tr[VARIABLES], tr[CIBLE])
os.makedirs("models", exist_ok=True)
joblib.dump(m, "models/model.pkl")                                  # sortie : l'artefact modele
print("entrainement : modele ecrit dans models/model.pkl")
