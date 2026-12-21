"""Site Flask : le modele est charge DANS le site (pas d'API). Version 1 : sans controle ; version 2 : avec bornes."""
import os

import joblib
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)
MODELE = joblib.load(os.getenv("MODELE", "api/models/model.pkl"))
PRODUITS = ["Headphones", "Keyboard", "Laptop", "Monitor", "Mouse", "Printer", "Smartphone", "Tablet"]
VERSION = os.getenv("VERSION_SITE", "2")            # "1" = sans controle, "2" = avec bornes


def controler(f):
    erreurs = []
    if f["product"] not in PRODUITS:
        erreurs.append("Produit inconnu.")
    if not 2 <= len(f["country"].strip()) <= 60:
        erreurs.append("Pays : 2 a 60 caracteres.")
    for champ, bas, haut in [("quantity", 1, 100), ("month", 1, 12), ("dayofweek", 0, 6)]:
        try:
            if not bas <= int(f[champ]) <= haut:
                erreurs.append(f"{champ} doit etre entre {bas} et {haut}.")
        except ValueError:
            erreurs.append(f"{champ} doit etre un entier.")
    return erreurs


@app.route("/", methods=["GET", "POST"])
def accueil():
    prix, erreurs = None, []
    if request.method == "POST":
        f = request.form
        if VERSION == "2":
            erreurs = controler(f)
        if not erreurs:
            X = pd.DataFrame([{"product": f["product"], "country": f["country"], "quantity": int(f["quantity"]),
                               "month": int(f["month"]), "dayofweek": int(f["dayofweek"])}])
            prix = round(float(MODELE.predict(X)[0]), 2)
    return render_template("index.html", prix=prix, erreurs=erreurs, produits=PRODUITS, version=VERSION)
