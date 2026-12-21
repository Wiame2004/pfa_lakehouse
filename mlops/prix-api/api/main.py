import socket

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

VERSION = "1.0"                                                          # version du service
HOTE = socket.gethostname()                                              # nom du conteneur qui repond
modele = joblib.load("models/model.pkl")                                 # charge une seule fois, au demarrage
app = FastAPI(title="API de prix Smart pricing")


class Commande(BaseModel):                                               # les 5 entrees attendues
    product: str
    country: str
    quantity: int
    month: int
    dayofweek: int


@app.get("/health")
def health():                                        # le service est-il pret ?
    return {"statut": "ok", "version": VERSION, "hote": HOTE}


@app.post("/predict")
def predict(c: Commande):
    X = pd.DataFrame([c.model_dump()])
    p = float(modele.predict(X)[0])
    return {"prix": round(p, 2), "version": VERSION, "hote": HOTE}
