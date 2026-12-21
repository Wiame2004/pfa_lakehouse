import os
from pathlib import Path

import requests
from django.shortcuts import render

from .forms import CommandeForm
from .models import Verification


def lire_env():                                   # la cle vient de api/.env, jamais du code
    chemin = Path(__file__).resolve().parents[2] / "api" / ".env"
    valeurs = {}
    if chemin.exists():
        for ligne in chemin.read_text().splitlines():
            if "=" in ligne:
                k, v = ligne.split("=", 1)
                valeurs[k.strip()] = v.strip()
    return valeurs


ENV = lire_env()
API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", ENV.get("API_KEY", ""))


def accueil(request):
    resultat, erreur = None, None
    form = CommandeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            r = requests.post(f"{API_URL}/v1/predict", json=form.cleaned_data,
                              headers={"X-API-Key": API_KEY}, timeout=5)
            if r.ok:
                d = r.json()
                Verification.objects.create(**form.cleaned_data, prix=d["prix"],
                                            version_modele=d["version_modele"], id_requete=d["id_requete"])
                resultat = d
            else:
                erreur = f"Erreur du service ({r.status_code})."
        except requests.RequestException:
            erreur = "Service de prediction indisponible, reessayez plus tard."
    return render(request, "prix/accueil.html", {"form": form, "resultat": resultat, "erreur": erreur})
