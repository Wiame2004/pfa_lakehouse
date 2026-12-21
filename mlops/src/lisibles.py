import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeRegressor, export_text

from xai_commun import CAS, NOMS_ENC, Xte, Xtr, encoder, m, pre, ytr, yte

Ztr, Zte, Zc = encoder(Xtr), encoder(Xte), encoder(CAS)
for nom, mod in [("prix brut", LinearRegression()),
                 ("log(prix)", TransformedTargetRegressor(LinearRegression(), func=np.log, inverse_func=np.exp))]:
    mod.fit(Ztr, ytr)
    p = mod.predict(Zte)
    print(f"lineaire, cible {nom:10s} R2 = {r2_score(yte, p):.4f} | MAE = {mean_absolute_error(yte, p):.2f}")
lin = LinearRegression().fit(Ztr, ytr)
coef = dict(zip(NOMS_ENC, lin.coef_))
print("coefficients (EUR) :", {k: round(v, 1) for k, v in coef.items() if k in ("quantity", "month", "dayofweek")},
      "| product_Laptop", round(coef["product_Laptop"], 1), "| product_Mouse", round(coef["product_Mouse"], 1))
for p in [2, 3, 4, 6, None]:
    t = DecisionTreeRegressor(max_depth=p, random_state=0).fit(Ztr, ytr)
    print(f"arbre profondeur {str(p):4s}: {t.get_n_leaves():3d} feuilles, R2 = {r2_score(yte, t.predict(Zte)):.4f}")
t3 = DecisionTreeRegressor(max_depth=3, random_state=0).fit(Ztr, ytr)
print(export_text(t3, feature_names=NOMS_ENC, decimals=1))
print("Commande du cours : feuille", t3.apply(Zc)[0], "| prix =", round(float(t3.predict(Zc)[0]), 1))
print("foret     : R2 =", round(r2_score(yte, m.predict(Xte)), 4), "| MAE =", round(mean_absolute_error(yte, m.predict(Xte)), 2))
