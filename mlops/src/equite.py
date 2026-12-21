import numpy as np
import pandas as pd
from fairlearn.metrics import MetricFrame
from sklearn.metrics import mean_absolute_error

from xai_commun import Xte, m, yte

rng = np.random.default_rng(7)                                # groupe A/B FICTIF, pour l'exercice
p_b = np.where(Xte["quantity"] <= 2, 0.75, 0.25)              # B plus frequent chez les petites commandes
groupe = pd.Series(np.where(rng.random(len(Xte)) < p_b, "B", "A"), index=Xte.index, name="groupe")
pred = m.predict(Xte)                                         # le modele ne voit JAMAIS le groupe
biais = lambda yt, yp: float(np.mean(np.asarray(yp) - np.asarray(yt)))              # > 0 : surestime le prix
erreur_rel = lambda yt, yp: float(np.mean(np.abs(np.asarray(yp) - np.asarray(yt)) / np.asarray(yt)) * 100)
mf = MetricFrame(metrics={"MAE_eur": mean_absolute_error, "biais_eur": biais, "erreur_relative_pct": erreur_rel},
                 y_true=yte, y_pred=pred, sensitive_features=groupe)
print(mf.by_group.round(3).to_string())
print("prix moyen reel :", yte.groupby(groupe).mean().round(2).to_dict())
print("ecart entre groupes :", mf.difference().round(3).to_dict())
