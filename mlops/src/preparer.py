"""Etape 1 du pipeline : lit les donnees brutes, decoupe, ecrit train.csv et test.csv."""
import os

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

from config import FICHIER_DONNEES

p = yaml.safe_load(open("params.yaml"))["preparation"]              # lit les reglages
df = pd.read_csv(FICHIER_DONNEES)
tr, te = train_test_split(df, test_size=p["test_size"], random_state=p["random_state"])
os.makedirs("donnees/prepare", exist_ok=True)
tr.to_csv("donnees/prepare/train.csv", index=False)                 # sortie 1
te.to_csv("donnees/prepare/test.csv", index=False)                  # sortie 2
print("preparation :", len(tr), "lignes train /", len(te), "lignes test")
