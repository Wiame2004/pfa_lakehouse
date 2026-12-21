"""Attaque 1 : ecouter le reseau. Se place entre client et serveur et montre ce qu'il voit passer.
Usage : python attaques/espion.py http://localhost:8000   |   python attaques/espion.py https://localhost:8443"""
import socket
import sys
import threading
import time
import urllib.parse

import requests

cible = urllib.parse.urlparse(sys.argv[1])
port = cible.port
vu = []


def ecouter():                                         # faux "fil" : il relaie et copie tout
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 9999))
    s.listen()
    c, _ = s.accept()
    amont = socket.create_connection(("127.0.0.1", port))
    c.settimeout(2)
    donnees = c.recv(65536)
    vu.append(donnees)
    amont.sendall(donnees)
    amont.settimeout(2)
    try:
        c.sendall(amont.recv(65536))
    except Exception:
        pass
    c.close()
    amont.close()
    s.close()


threading.Thread(target=ecouter, daemon=True).start()
time.sleep(0.5)
try:
    requests.post(f"{cible.scheme}://localhost:9999/v1/predict", headers={"X-API-Key": "CLE-SECRETE-123"},
                  json={"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2},
                  timeout=3, verify="certs/client.pem" if cible.scheme == "https" else True)
except Exception:
    pass
time.sleep(1)
octets = vu[0] if vu else b""
print("Ce que voit l'espion sur le fil :")
print(octets[:300])
print("\n=> cle visible en clair :", b"CLE-SECRETE-123" in octets)
