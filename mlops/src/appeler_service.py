"""TP 3 - etapes 6 et 7 : appelle le service HTTP du modele promu (valide, puis invalide)."""
import json
import sys

import requests

from config import EXEMPLE

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/invocations"

print("--- appel valide ---")
r = requests.post(URL, json={"dataframe_records": [EXEMPLE]}, timeout=30)
print(r.status_code, r.text)

print("--- appel invalide (colonnes manquantes) ---")
r = requests.post(URL, json={"dataframe_records": [{"product": "Laptop"}]}, timeout=30)
print(r.status_code, json.dumps(r.json(), indent=2)[:600])
