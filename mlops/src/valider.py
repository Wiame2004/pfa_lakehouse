"""Defi 3 / etape 0 : verifie les donnees avant toute preparation."""
import sys

import pandas as pd

PRODUITS = {"Laptop", "Smartphone", "Tablet", "Headphones", "Monitor", "Keyboard", "Mouse", "Printer"}
COLONNES = ["product", "country", "quantity", "month", "dayofweek", "price"]

fichier = sys.argv[1] if len(sys.argv) > 1 else "donnees/prix.csv"
df = pd.read_csv(fichier)
erreurs = []

manquantes = [c for c in COLONNES if c not in df.columns]
if manquantes:
    erreurs.append(f"colonnes absentes : {manquantes}")
else:
    nb_na = int(df[COLONNES].isna().sum().sum())
    if nb_na:
        erreurs.append(f"valeurs manquantes : {nb_na}")
    if (df["price"] <= 0).any():
        erreurs.append(f"prix <= 0 : {int((df['price'] <= 0).sum())} lignes")
    if (df["quantity"] < 1).any():
        erreurs.append(f"quantite < 1 : {int((df['quantity'] < 1).sum())} lignes")
    if not df["month"].between(1, 12).all():
        erreurs.append("month doit etre compris entre 1 et 12")
    if not df["dayofweek"].between(0, 6).all():
        erreurs.append("dayofweek doit etre compris entre 0 et 6")
    inconnus = set(df["product"].dropna()) - PRODUITS
    if inconnus:
        erreurs.append(f"produits inconnus : {sorted(inconnus)}")
    if not (10 <= df["price"].mean() <= 2000):
        erreurs.append(f"prix moyen invraisemblable : {df['price'].mean():.1f}")

if erreurs:
    print("VALIDATION ECHOUEE")
    for e in erreurs:
        print(" -", e)
    sys.exit(1)
print(f"validation OK : {len(df)} lignes, prix moyen {df.price.mean():.2f}")
