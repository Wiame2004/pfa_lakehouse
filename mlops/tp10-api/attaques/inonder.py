"""Attaque 4 : inonder l'API. Usage : python attaques/inonder.py URL CLE [N]"""
import os
if os.path.exists("certs/client.pem"):          # fait confiance a notre certificat local pour HTTPS
    os.environ["REQUESTS_CA_BUNDLE"] = "certs/client.pem"
import collections
import sys

import requests

URL = sys.argv[1] + "/v1/predict"
ENT = {"X-API-Key": sys.argv[2]}
N = int(sys.argv[3]) if len(sys.argv) > 3 else 100
CORPS = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}
codes = collections.Counter(requests.post(URL, json=CORPS, headers=ENT).status_code for _ in range(N))
print(f"{N} requetes -> {dict(codes)}")
