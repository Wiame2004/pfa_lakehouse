"""Construction du modele de prix : encodage des variables texte + Random Forest.
C'est le meme modele que src/train_smart_pricing.py du pipeline Spark.
"""
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config import CATEGORIELLES, NUMERIQUES


def construire_modele(n_estimators, max_depth):
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
        ("num", "passthrough", NUMERIQUES),
    ])
    rf = RandomForestRegressor(n_estimators=n_estimators, max_depth=max_depth, random_state=42)
    return Pipeline([("preprocessor", pre), ("model", rf)])
