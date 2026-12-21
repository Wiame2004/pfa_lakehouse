import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from interpret.glassbox import ExplainableBoostingRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.tree import DecisionTreeRegressor

from xai_commun import CAS, NOMS_ENC, Xte, Xtr, encoder, m, ytr, yte

# 1. EBM : une courbe par variable, explication exacte (elle gere seule les colonnes texte)
ebm = ExplainableBoostingRegressor(interactions=0, random_state=42).fit(Xtr, ytr)
pe = ebm.predict(Xte)
print("EBM            R2 =", round(r2_score(yte, pe), 4), "| MAE =", round(mean_absolute_error(yte, pe), 2))
loc = ebm.explain_local(CAS).data(0)
print("Commande du cours :", {k: round(float(v), 1) for k, v in zip(loc["names"], loc["scores"])},
      "+ constante", round(float(ebm.intercept_), 1), "-> prix =", round(float(ebm.predict(CAS)[0]), 1))

# 2. Boosting avec et sans contrainte de monotonie : plus on commande, moins le prix unitaire est eleve
Ztr, Zte = encoder(Xtr), encoder(Xte)
iq = NOMS_ENC.index("quantity")
cst = [-1 if i == iq else 0 for i in range(len(NOMS_ENC))]
fig, ax = plt.subplots(figsize=(7, 4))
for c, lab in [(None, "sans contrainte"), (cst, "avec contrainte")]:
    h = HistGradientBoostingRegressor(random_state=0, monotonic_cst=c).fit(Ztr, ytr)
    print(f"boosting {lab:16s} R2 = {r2_score(yte, h.predict(Zte)):.4f}")
    courbe = []
    for q in range(1, 6):
        Z = Zte.copy(); Z[:, iq] = q
        courbe.append(h.predict(Z).mean())
    ax.plot(range(1, 6), courbe, marker="o", label=lab)
ax.set_xlabel("quantite commandee"); ax.set_ylabel("prix moyen predit (EUR)"); ax.legend()
plt.tight_layout(); plt.savefig("reports/monotonie.png", dpi=120)

# 3. Substitut : un arbre court qui imite la foret
pf_tr, pf_te = m.predict(Xtr), m.predict(Xte)
cher = pf_te > 1000                                          # les commandes les plus cheres (ordinateurs)
for p in [3, 5]:
    s = DecisionTreeRegressor(max_depth=p, random_state=0).fit(Ztr, pf_tr)
    ps = s.predict(Zte)
    print(f"substitut prof. {p} : fidelite R2 = {r2_score(pf_te, ps):.4f} | ecart moyen sur les commandes > 1000 EUR : "
          f"{np.abs(ps[cher] - pf_te[cher]).mean():.1f} EUR")
