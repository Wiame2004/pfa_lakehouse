"""Cree une autorite locale + un certificat pour localhost dans certs/ (pour tester HTTPS)."""
import os

import trustme

os.makedirs("certs", exist_ok=True)
ca = trustme.CA()
cert = ca.issue_cert("localhost", "127.0.0.1")
cert.private_key_pem.write_to_path("certs/serveur.key")
cert.cert_chain_pems[0].write_to_path("certs/serveur.pem")
ca.cert_pem.write_to_path("certs/client.pem")          # a donner aux clients pour verifier le serveur
print("certs/serveur.key, certs/serveur.pem, certs/client.pem crees")
