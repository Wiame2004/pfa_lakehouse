import pandas as pd
from sklearn.inspection import permutation_importance

from xai_commun import CAS, X, Xte, ORIGINE, VARIABLES, foret, m, yte

print("Prix predit pour la commande du cours :", round(float(m.predict(CAS)[0]), 2), "EUR")
r = permutation_importance(m, Xte, yte, scoring="r2", n_repeats=10, random_state=0)   # sur les colonnes BRUTES
mdi = pd.Series(foret.feature_importances_).groupby(ORIGINE).sum()                     # MDI regroupee par variable
t = pd.DataFrame({"MDI (foret)": mdi.reindex(VARIABLES).values, "permutation": r.importances_mean,
                  "ecart-type": r.importances_std}, index=X.columns).round(4)
print(t.sort_values("permutation", ascending=False).to_string())
