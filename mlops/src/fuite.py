import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config import CATEGORIELLES, CIBLE, FICHIER_DONNEES, NUMERIQUES, VARIABLES

df = pd.read_csv(FICHIER_DONNEES)
rng = np.random.default_rng(1)                               # prix facture, connu seulement APRES la vente
df["prix_facture"] = df[CIBLE] * (1 + rng.normal(0, 0.01, len(df)))
X, y = df[VARIABLES + ["prix_facture"]], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
                         ("num", "passthrough", NUMERIQUES + ["prix_facture"])])
m = Pipeline([("preprocessor", pre), ("model", RandomForestRegressor(300, max_depth=12, random_state=42))]).fit(Xtr, ytr)
print("R2 avec la colonne :", round(r2_score(yte, m.predict(Xte)), 4))
r = permutation_importance(m, Xte, yte, scoring="r2", n_repeats=5, random_state=0)
print(pd.Series(r.importances_mean, index=X.columns).sort_values(ascending=False).round(3).to_string())
joblib.dump(m, "models/model_fuite.pkl")
df.to_csv("donnees/prix_fuite.csv", index=False)
print("modele et donnees avec fuite ecrits")
