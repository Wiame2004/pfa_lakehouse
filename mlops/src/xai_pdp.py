import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.inspection import PartialDependenceDisplay, partial_dependence

from xai_commun import Xte as _Xte, m

Xte = _Xte.astype({"quantity": float, "month": float, "dayofweek": float})   # le PDP refuse les entiers

fig, ax = plt.subplots(1, 3, figsize=(15, 4))
PartialDependenceDisplay.from_estimator(m, Xte, ["quantity", "month"], kind="both", subsample=60,
                                        random_state=0, ax=ax[:2])
PartialDependenceDisplay.from_estimator(m, Xte, ["product"], kind="average", categorical_features=["product"],
                                        ax=ax[2])
plt.tight_layout()
plt.savefig("reports/pdp_ice.png", dpi=120)
for v in ["quantity", "month"]:
    moy = partial_dependence(m, Xte, [v], kind="average")["average"][0]
    print(f"{v:9s} PDP de {moy.min():.1f} a {moy.max():.1f} EUR")
moy = partial_dependence(m, Xte, ["product"], kind="average", categorical_features=["product"])["average"][0]
print(f"product   PDP de {moy.min():.1f} a {moy.max():.1f} EUR")
