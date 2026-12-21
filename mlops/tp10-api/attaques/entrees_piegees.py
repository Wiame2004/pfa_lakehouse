"""Attaque 3 : entrees piegees. Usage : python attaques/entrees_piegees.py URL [CLE]"""
import os
if os.path.exists("certs/client.pem"):          # fait confiance a notre certificat local pour HTTPS
    os.environ["REQUESTS_CA_BUNDLE"] = "certs/client.pem"
import sys

import requests

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000") + "/v1/predict"
ENT = {"X-API-Key": sys.argv[2]} if len(sys.argv) > 2 else {"X-API-Key": "admin"}
OK = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}
CAS = {
    "quantite texte": {**OK, "quantity": "abc"},
    "quantite negative": {**OK, "quantity": -5},
    "quantite enorme": {**OK, "quantity": 10 ** 12},
    "mois 13": {**OK, "month": 13},
    "produit inconnu": {**OK, "product": "Licorne"},
    "injection": {**OK, "country": "'; DROP TABLE prix; --"},
    "pays gigantesque": {**OK, "country": "A" * 100000},
    "champ en trop": {**OK, "admin": True},
    "champ manquant": {k: v for k, v in OK.items() if k != "country"},
    "null": {**OK, "quantity": None},
}
for nom, corps in CAS.items():
    r = requests.post(URL, json=corps, headers=ENT, timeout=10)
    print(f"{nom:20} -> {r.status_code}  {r.text[:110]}")
