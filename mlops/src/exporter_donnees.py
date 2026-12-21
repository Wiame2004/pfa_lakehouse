"""Etape 0 : sort de la couche Gold (Parquet) le jeu de donnees du module MLOps.

Lit  : ../data/gold/fact_orders   (produit par le pipeline Spark / Prefect)
Ecrit : donnees/prix.csv          (5 000 lignes, 5 variables + le prix a predire)
"""
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[2]           # dossier pfa_lakehouse
SOURCE = RACINE / "data" / "gold" / "fact_orders"
SORTIE = Path(__file__).resolve().parents[1] / "donnees" / "prix.csv"

df = pd.read_parquet(SOURCE)
df["order_date"] = pd.to_datetime(df["order_date"])
df["month"] = df["order_date"].dt.month
df["dayofweek"] = df["order_date"].dt.day_of_week
df = df.sort_values("order_id")[["product", "country", "quantity", "month", "dayofweek", "price"]].dropna()

SORTIE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(SORTIE, index=False)
print(f"donnees/prix.csv ecrit : {len(df)} lignes, prix moyen {df.price.mean():.2f}")
