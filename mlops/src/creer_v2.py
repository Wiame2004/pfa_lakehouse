"""TP 4 : fabrique la version 2 du jeu de donnees (+2 000 commandes simulees par re-echantillonnage)."""
import numpy as np
import pandas as pd

df = pd.read_csv("donnees/prix.csv")
rng = np.random.default_rng(7)
extra = df.sample(2000, replace=True, random_state=7).copy()
extra["price"] = (extra["price"] * rng.normal(1.0, 0.05, len(extra))).round(2)   # bruit de 5 %
pd.concat([df, extra]).reset_index(drop=True).to_csv("donnees/prix.csv", index=False)
print("donnees/prix.csv : version 2 ecrite,", len(df) + len(extra), "lignes")
