"""Etape 3 : evalue le modele sur test.csv, ecrit les metriques et un graphique."""
import json
import os

import joblib
import matplotlib
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from config import CIBLE, VARIABLES

matplotlib.use("Agg")                                               # pas de fenetre graphique
import matplotlib.pyplot as plt  # noqa: E402

te = pd.read_csv("donnees/prepare/test.csv")
m = joblib.load("models/model.pkl")
pred = m.predict(te[VARIABLES])
y = te[CIBLE]

mets = {
    "r2": round(float(r2_score(y, pred)), 4),
    "mae": round(float(mean_absolute_error(y, pred)), 2),
    "rmse": round(float(mean_squared_error(y, pred) ** 0.5), 2),
}
os.makedirs("reports", exist_ok=True)
json.dump(mets, open("reports/metrics.json", "w"), indent=2)

fig, ax = plt.subplots(figsize=(5, 5))
ax.scatter(y, pred, s=8, alpha=0.5)
lim = [0, max(y.max(), pred.max()) * 1.03]
ax.plot(lim, lim, "--", color="tab:orange")
ax.set_xlabel("Prix reel"); ax.set_ylabel("Prix predit"); ax.set_title("Prix reel vs predit")
fig.savefig("reports/evaluation.png", dpi=110, bbox_inches="tight")
print("evaluation :", mets)
