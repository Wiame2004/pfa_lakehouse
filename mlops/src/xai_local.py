import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap

from xai_commun import CAS, VARIABLES, agreger, encoder, foret, m

ex = shap.TreeExplainer(foret)                              # exact et rapide pour les arbres
sv = ex(encoder(CAS))
contrib = agreger(sv.values)[0]                             # une contribution par variable d'origine
base = float(ex.expected_value if not hasattr(ex.expected_value, "__len__") else ex.expected_value[0])
print("moyenne du modele :", round(base, 2), "EUR")
for nom, c in sorted(zip(VARIABLES, contrib), key=lambda t: -abs(t[1])):
    print(f"{nom:10s} {c:+.2f}")
print("somme             :", round(base + contrib.sum(), 2))
print("prediction        :", round(float(m.predict(CAS)[0]), 2))
e = shap.Explanation(values=contrib, base_values=base, data=CAS.iloc[0].values, feature_names=VARIABLES)
shap.plots.waterfall(e, show=False)
plt.tight_layout()
plt.savefig("reports/shap_commande.png", dpi=120)
