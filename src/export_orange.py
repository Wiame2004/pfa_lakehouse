"""Exporte la table Gold fact_orders vers un CSV lisible par Orange Data Mining.

Utilisation (depuis n'importe quel dossier) :
    pip install pandas pyarrow
    python src/export_orange.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "gold" / "fact_orders"
OUTPUT = ROOT / "orange" / "smart_pricing.csv"

# 1. Lire la couche Gold (Parquet)
df = pd.read_parquet(SOURCE)

# 2. Créer les mêmes variables que dans train_smart_pricing.py
df["order_date"] = pd.to_datetime(df["order_date"])
df["month"] = df["order_date"].dt.month
df["dayofweek"] = df["order_date"].dt.day_of_week

# 3. Garder uniquement les features + la cible
#    (pas de total_amount : il contient le prix, ce serait de la triche)
colonnes = ["product", "country", "quantity", "month", "dayofweek", "price"]
df = df[colonnes].dropna()

# 4. Dire à Orange le type de chaque colonne :
#    D# = catégorie, C# = nombre, cC# = nombre ET cible à prédire
df = df.rename(columns={
    "product": "D#product",
    "country": "D#country",
    "quantity": "C#quantity",
    "month": "C#month",
    "dayofweek": "C#dayofweek",
    "price": "cC#price",
})

# 5. Sauvegarder
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT, index=False, encoding="utf-8")
print(f"✅ {len(df)} lignes exportées vers {OUTPUT}")
