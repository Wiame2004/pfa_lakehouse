"""Attaque 5 : provoquer une erreur pour lire des details internes."""
import os
if os.path.exists("certs/client.pem"):          # fait confiance a notre certificat local pour HTTPS
    os.environ["REQUESTS_CA_BUNDLE"] = "certs/client.pem"
import sys

import requests

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000") + "/v1/predict"
ENT = {"X-API-Key": sys.argv[2]} if len(sys.argv) > 2 else {"X-API-Key": "admin"}
r = requests.post(URL, headers=ENT, json={"product": "Licorne", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2})
print(r.status_code)
print(r.text[:600])
