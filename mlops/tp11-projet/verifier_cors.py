"""Simule la pre-verification d'un navigateur (requete OPTIONS) pour chaque origine web."""
import sys

import requests

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000") + "/v1/predict"
for origine in ["http://localhost:8081", "http://localhost:8082", "http://localhost:8090", "http://site-pirate.example"]:
    r = requests.options(URL, headers={"Origin": origine, "Access-Control-Request-Method": "POST",
                                       "Access-Control-Request-Headers": "content-type,x-api-key"})
    autorise = r.headers.get("access-control-allow-origin")
    print(f"{origine:30} -> {r.status_code}  {'AUTORISE' if autorise else 'REFUSE'}")
