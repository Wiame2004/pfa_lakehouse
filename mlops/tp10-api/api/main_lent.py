# VERSION LENTE (etape 6) : copie de api/main.py avec UNE seule difference,
# le modele est recharge a chaque requete dans predict(). Ne pas deployer.
import logging
import time
import uuid
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

VERSION_MODELE = "1.0.0"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("prix-api")
modele = joblib.load("models/model.pkl")              # charge une seule fois, au demarrage
app = FastAPI(title="API de prix Smart pricing", version=VERSION_MODELE)

PRODUITS = Literal["Headphones", "Keyboard", "Laptop", "Monitor", "Mouse", "Printer", "Smartphone", "Tablet"]


class Commande(BaseModel):                            # ce que l'API accepte
    model_config = ConfigDict(extra="forbid")         # champ inconnu = requete refusee
    product: PRODUITS = Field(description="produit du catalogue")
    country: str = Field(min_length=2, max_length=60, description="pays du client")
    quantity: int = Field(ge=1, le=100, description="quantite commandee")
    month: int = Field(ge=1, le=12, description="mois de la commande")
    dayofweek: int = Field(ge=0, le=6, description="jour de la semaine (0 = lundi)")


class Prediction(BaseModel):                          # ce que l'API renvoie
    prix: float
    version_modele: str
    id_requete: str


@app.get("/health")
def health():
    return {"statut": "ok", "modele_charge": modele is not None}


@app.get("/v1/model-info")
def model_info():
    return {"version_modele": VERSION_MODELE, "variables": list(modele.feature_names_in_)}


@app.post("/v1/predict", response_model=Prediction)
def predict(c: Commande):
    debut = time.perf_counter()
    X = pd.DataFrame([c.model_dump()])
    m = joblib.load("models/model.pkl")       # ERREUR VOLONTAIRE : recharge a CHAQUE requete
    p = float(m.predict(X)[0])
    rid = uuid.uuid4().hex[:8]
    duree = (time.perf_counter() - debut) * 1000
    journal.info("prediction id=%s version=%s prix=%.2f duree_ms=%.1f",
                 rid, VERSION_MODELE, p, duree)       # aucune donnee personnelle
    return Prediction(prix=round(p, 2), version_modele=VERSION_MODELE, id_requete=rid)
