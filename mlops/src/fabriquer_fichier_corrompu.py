"""Fabrique un fichier volontairement abime pour tester src/valider.py."""
import numpy as np
import pandas as pd

df = pd.read_csv("donnees/prix.csv")
df.loc[df.sample(40, random_state=1).index, "price"] = -df["price"]
df.loc[df.sample(25, random_state=2).index, "country"] = np.nan
df.loc[df.sample(10, random_state=3).index, "month"] = 13
df.to_csv("donnees/prix_corrompu.csv", index=False)
print("donnees/prix_corrompu.csv ecrit")
