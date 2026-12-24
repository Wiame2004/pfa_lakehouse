"""Tests automatiques de l'API : python -m pytest tests -v  (l'API tourne sur le port 8000)"""
import requests

URL = "http://localhost:8000"
OK = {"product": "Laptop", "country": "France", "quantity": 2, "month": 11, "dayofweek": 2}


def test_health():
    assert requests.get(f"{URL}/health").json()["statut"] == "ok"


def test_cas_du_cours():
    r = requests.post(f"{URL}/v1/predict", json=OK)
    assert r.status_code == 200
    assert abs(r.json()["prix"] - 1704.55) < 0.01
    assert r.json()["version_modele"] == "1.0.0"


def test_quantite_texte_refusee():
    assert requests.post(f"{URL}/v1/predict", json={**OK, "quantity": "abc"}).status_code == 422


def test_quantite_negative_refusee():
    assert requests.post(f"{URL}/v1/predict", json={**OK, "quantity": -5}).status_code == 422


def test_mois_hors_bornes_refuse():
    assert requests.post(f"{URL}/v1/predict", json={**OK, "month": 13}).status_code == 422


def test_produit_inconnu_refuse():
    assert requests.post(f"{URL}/v1/predict", json={**OK, "product": "Licorne"}).status_code == 422


def test_champ_manquant_refuse():
    corps = dict(OK)
    del corps["country"]
    assert requests.post(f"{URL}/v1/predict", json=corps).status_code == 422


def test_champ_inconnu_refuse():
    assert requests.post(f"{URL}/v1/predict", json={**OK, "admin": True}).status_code == 422
