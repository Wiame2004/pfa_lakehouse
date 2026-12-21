"""Appelle l'API et affiche le code HTTP puis la reponse.
Exemples :
   python appel.py GET http://localhost:8000/health
   python appel.py POST http://localhost:8000/v1/predict quantity=abc
   python appel.py POST https://localhost:8443/v1/predict --cle MA_CLE
Le corps envoye est la commande de reference (Laptop, France, 2, novembre) ; champ=valeur le modifie."""
import sys

import requests

methode, url, args = sys.argv[1].upper(), sys.argv[2], sys.argv[3:]
entetes = {}
if "--cle" in args:                                   # cle d'API dans l'en-tete X-API-Key
    i = args.index("--cle")
    entetes["X-API-Key"] = args[i + 1]
    args = args[:i] + args[i + 2:]


def valeur(texte):                                    # "2" -> 2, "abc" -> "abc"
    for conversion in (int, float):
        try:
            return conversion(texte)
        except ValueError:
            pass
    return texte


corps = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}
for a in args:
    champ, texte = a.split("=", 1)
    corps[champ] = valeur(texte)
import os
verif = "certs/client.pem" if os.path.exists("certs/client.pem") else True
r = requests.request(methode, url, headers=entetes, timeout=10, verify=verif,
                     json=corps if methode == "POST" else None)
print(r.status_code, r.reason)
print(r.text[:400])
