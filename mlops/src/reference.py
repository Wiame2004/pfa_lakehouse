"""TP 5 - etape 1 : la reference. Un modele lineaire simple, pour donner un sens aux scores de l'AutoML."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config import CATEGORIELLES, CIBLE, FICHIER_DONNEES, NUMERIQUES, VARIABLES

df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
                         ("num", "passthrough", NUMERIQUES)])
m = Pipeline([("pre", pre), ("model", LinearRegression())]).fit(Xtr, ytr)    # modele de reference
p = m.predict(Xte)
print("reference R2 =", round(r2_score(yte, p), 4), "| MAE =", round(mean_absolute_error(yte, p), 2))
