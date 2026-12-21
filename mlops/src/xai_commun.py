"""TP 8 - module commun : modele, donnees, decoupage habituel et dossier du cours (adapte au Smart pricing)."""
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES, VARIABLES

m = joblib.load("models/model.pkl")                       # pipeline TP 2/3 : encodage + foret (300 arbres, prof. 12)
df = pd.read_csv(FICHIER_DONNEES)
X, y = df[VARIABLES], df[CIBLE]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)   # meme decoupage que partout
# Le dossier du cours : une commande d'ordinateur portable en France, en novembre
CAS = pd.DataFrame([{"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}])

pre, foret = m.named_steps["preprocessor"], m.named_steps["model"]


def encoder(d):
    """Donnees brutes -> matrice dense encodee (celle que voit reellement la foret)."""
    z = pre.transform(d)
    return z.toarray() if hasattr(z, "toarray") else np.asarray(z)


NOMS_ENC = [n.split("__", 1)[1] for n in pre.get_feature_names_out()]
ORIGINE = [next(v for v in VARIABLES if n == v or n.startswith(v + "_")) for n in NOMS_ENC]


def agreger(contrib):
    """Somme les contributions des colonnes encodees par variable d'origine (product_Laptop + ... -> product)."""
    c = np.atleast_2d(contrib)
    return np.column_stack([c[:, [i for i, o in enumerate(ORIGINE) if o == v]].sum(axis=1) for v in VARIABLES])
