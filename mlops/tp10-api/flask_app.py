import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)
modele = joblib.load("models/model.pkl")                       # charge une seule fois
CHAMPS = ["product", "country", "quantity", "month", "dayofweek"]


@app.get("/health")
def health():
    return jsonify(statut="ok")


@app.post("/predict")
def predict():
    donnees = request.get_json()                      # le corps JSON de la requete
    X = pd.DataFrame([donnees])[CHAMPS]
    p = float(modele.predict(X.astype({"quantity": float}))[0])
    return jsonify(prix=round(p, 2))
