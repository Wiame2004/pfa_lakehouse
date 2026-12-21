import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="API de prix Smart pricing")
modele = joblib.load("models/model.pkl")                       # charge une seule fois


class Commande(BaseModel):                                     # le schema d'entree
    product: str
    country: str
    quantity: int
    month: int
    dayofweek: int


@app.get("/health")
def health():
    return {"statut": "ok"}


@app.post("/predict")
def predict(c: Commande):
    X = pd.DataFrame([c.model_dump()])
    return {"prix": round(float(modele.predict(X)[0]), 2)}
