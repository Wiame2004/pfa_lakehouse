"""TP 8 - etape 14 : garde-fou d'explicabilite dans un workflow Prefect (regression)."""
import sys

import joblib
import pandas as pd
from prefect import flow, get_run_logger, task
from sklearn.inspection import permutation_importance
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

AUTORISEES = {"product", "country", "quantity", "month", "dayofweek"}   # connues au moment du devis
R2_SUSPECT = 0.999                                                      # au-dessus, le modele est trop beau


@task
def expliquer(modele, donnees):
    m, df = joblib.load(modele), pd.read_csv(donnees)
    X, y = df.drop(columns="price"), df["price"]
    _, Xte, _, yte = train_test_split(X, y, test_size=0.25, random_state=42)
    r = permutation_importance(m, Xte, yte, scoring="r2", n_repeats=5, random_state=0)
    return pd.Series(r.importances_mean, index=X.columns).sort_values(ascending=False), r2_score(yte, m.predict(Xte))


@task
def controler(resultat):
    imp, r2 = resultat
    log = get_run_logger()
    log.info("importances : " + ", ".join(f"{k} {v:.3f}" for k, v in imp.items()))
    interdites = set(imp.index) - AUTORISEES
    if interdites:                                      # garde-fou 1 : variable inconnue au moment du devis
        raise ValueError(f"variables non autorisees : {sorted(interdites)}")
    if r2 > R2_SUSPECT:                                 # garde-fou 2 : score trop beau pour etre vrai (fuite)
        raise ValueError(f"R2 {r2:.4f} > {R2_SUSPECT} : fuite de donnees probable")
    part = imp.iloc[0] / imp.clip(lower=0).sum()
    log.info(f"explications plausibles : {imp.index[0]} en tete ({part:.0%}), R2 {r2:.4f}")


@flow(name="controle-explicabilite")
def controle(modele="models/model.pkl", donnees="donnees/prix.csv"):
    controler(expliquer(modele, donnees))


if __name__ == "__main__":
    controle(*sys.argv[1:])
