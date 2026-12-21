import logging
import os
import secrets
import time
import uuid
from collections import defaultdict, deque
from typing import Literal

import joblib
import pandas as pd
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field

VERSION_MODELE = "1.0.0"
CLE_API = os.environ["API_KEY"]                       # secret lu dans l'environnement
LIMITE = int(os.getenv("LIMITE_PAR_MINUTE", "60"))    # requetes par minute et par cle
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("prix-api")
modele = joblib.load("models/model.pkl")              # charge une seule fois, au demarrage
app = FastAPI(title="API de prix Smart pricing", version=VERSION_MODELE)

# CORS : pages web autorisees a appeler l'API depuis un navigateur (liste lue dans .env)
ORIGINES = [o.strip() for o in os.getenv("ORIGINES_WEB", "").split(",") if o.strip()]
print("origines web autorisees (CORS) :", ORIGINES or "AUCUNE", flush=True)
app.add_middleware(CORSMiddleware, allow_origins=ORIGINES, allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type", "X-API-Key"])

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


schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False)            # cle dans l'en-tete X-API-Key


def verifier_cle(cle: str | None = Security(schema_cle)):
    if not cle or not secrets.compare_digest(cle, CLE_API):      # comparaison a temps constant
        raise HTTPException(status_code=401, detail="cle d'API absente ou invalide")
    return cle


appels = defaultdict(deque)                                    # heures des derniers appels, par cle


def limiter_debit(cle: str = Depends(verifier_cle)):
    maintenant = time.time()
    fenetre = appels[cle]
    while fenetre and maintenant - fenetre[0] > 60:    # on oublie les appels > 1 minute
        fenetre.popleft()
    if len(fenetre) >= LIMITE:
        raise HTTPException(status_code=429, detail="trop de requetes, reessayez dans une minute")
    fenetre.append(maintenant)


@app.get("/health")
def health():
    return {"statut": "ok", "modele_charge": modele is not None}


@app.get("/v1/model-info", dependencies=[Depends(limiter_debit)])
def model_info():
    return {"version_modele": VERSION_MODELE, "variables": list(modele.feature_names_in_)}


@app.post("/v1/predict", response_model=Prediction, dependencies=[Depends(limiter_debit)])
def predict(c: Commande):
    debut = time.perf_counter()
    X = pd.DataFrame([c.model_dump()])
    p = float(modele.predict(X)[0])
    rid = uuid.uuid4().hex[:8]
    duree = (time.perf_counter() - debut) * 1000
    journal.info("prediction id=%s version=%s prix=%.2f duree_ms=%.1f",
                 rid, VERSION_MODELE, p, duree)       # aucune donnee personnelle
    return Prediction(prix=round(p, 2), version_modele=VERSION_MODELE, id_requete=rid)
