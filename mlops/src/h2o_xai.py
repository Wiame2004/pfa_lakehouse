"""TP 8 - etape 13 : expliquer le meilleur modele XGBoost de la recherche H2O (regression)."""
import h2o
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import shap
from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES

h2o.init(url="http://127.0.0.1:54321")                       # plateforme H2O du TP 6
df = pd.read_csv(FICHIER_DONNEES)
tr, te = train_test_split(df, test_size=0.25, random_state=42)
htr, hte = h2o.H2OFrame(tr), h2o.H2OFrame(te)
for f in (htr, hte):
    for c in ("product", "country"):
        f[c] = f[c].asfactor()
aml = H2OAutoML(max_models=10, seed=42, exclude_algos=["DeepLearning"], sort_metric="RMSE")
aml.train(y=CIBLE, training_frame=htr)                       # meme recherche qu'au TP 6
xgb = aml.get_best_model(algorithm="xgboost")                # SHAP : modeles a base d'arbres
print("modele explique :", xgb.model_id)
vi = xgb.varimp(use_pandas=True)                             # H2O liste une ligne par modalite (product.Laptop...)
vi["variable"] = vi["variable"].str.split(".").str[0]        # on regroupe par variable d'origine
print(vi.groupby("variable")["percentage"].sum().sort_values(ascending=False).round(4).to_string())
cas = h2o.H2OFrame(pd.DataFrame([{"product": "Laptop", "country": "France", "quantity": 2, "month": 11,
                                  "dayofweek": 2}]), column_types={"product": "enum", "country": "enum"})
contrib = xgb.predict_contributions(cas).as_data_frame()     # SHAP, directement en EUR (regression)
par_var = {}
for col in contrib.columns:
    if col == "BiasTerm":
        continue
    v = col.split(".")[0]                                    # product.Laptop -> product
    par_var[v] = par_var.get(v, 0.0) + float(contrib[col][0])
print("Commande du cours (EUR) :", {k: round(v, 1) for k, v in par_var.items()}, "| BiasTerm",
      round(float(contrib["BiasTerm"][0]), 1))
print("prix predit =", round(float(xgb.predict(cas).as_data_frame()["predict"][0]), 1), "EUR")
c = xgb.predict_contributions(hte.drop(CIBLE)).as_data_frame()
vars_ = ["product", "country", "quantity", "month", "dayofweek"]
agg = pd.DataFrame({v: c[[k for k in c.columns if k.split(".")[0] == v]].sum(axis=1) for v in vars_})
e = shap.Explanation(values=agg.values, base_values=c["BiasTerm"].values, data=te[vars_].values, feature_names=vars_)
shap.plots.bar(e, show=False)
plt.savefig("reports/h2o_shap.png", dpi=110, bbox_inches="tight")
print("graphique ecrit")
