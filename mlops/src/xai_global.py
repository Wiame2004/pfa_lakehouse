import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from xai_commun import VARIABLES, Xte, agreger, encoder, foret

Xs = Xte.sample(400, random_state=0)
sv = shap.TreeExplainer(foret)(encoder(Xs))
agg = agreger(sv.values)                                    # 400 explications, une colonne par variable
imp = pd.Series(np.abs(agg).mean(0), index=VARIABLES)
print(imp.sort_values(ascending=False).round(2).to_string())
e = shap.Explanation(values=agg, base_values=np.full(len(Xs), float(np.ravel(sv.base_values)[0])),
                     data=Xs.values, feature_names=VARIABLES)
shap.plots.bar(e, show=False)
plt.tight_layout(); plt.savefig("reports/shap_global.png", dpi=120); plt.close("all")
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].scatter(Xs["month"] + np.random.default_rng(0).uniform(-.2, .2, len(Xs)), agg[:, VARIABLES.index("month")], s=10)
ax[0].set_xlabel("mois"); ax[0].set_ylabel("contribution SHAP du mois (EUR)")
ax[1].scatter(Xs["quantity"] + np.random.default_rng(1).uniform(-.2, .2, len(Xs)), agg[:, VARIABLES.index("quantity")], s=10)
ax[1].set_xlabel("quantite"); ax[1].set_ylabel("contribution SHAP de la quantite (EUR)")
plt.tight_layout(); plt.savefig("reports/shap_dependance.png", dpi=120)
print("graphiques ecrits")
