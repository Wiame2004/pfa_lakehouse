import pandas as pd
import random
import json
import zlib
from pathlib import Path
from faker import Faker
from datetime import datetime, timedelta

SEED = 42
random.seed(SEED)
Faker.seed(SEED)
fake = Faker()

# -------------------------------
# CONFIGURATION
# -------------------------------
NUM_CUSTOMERS = 500
NUM_ORDERS = 5000

# Les fichiers sont écrits directement dans data/bronze/ (à la racine du projet)
BRONZE_DIR = Path(__file__).resolve().parents[1] / "data" / "bronze"
OUTPUT_CUSTOMERS = BRONZE_DIR / "bronze_customers.csv"
OUTPUT_ORDERS = BRONZE_DIR / "bronze_orders.jsonl"

# -------------------------------
# GÉNÉRATION DES CLIENTS
# -------------------------------
def generate_customers(n):
    customers = []
    for i in range(1, n + 1):
        customers.append({
            "customer_id": i,
            "name": fake.name(),
            "email": fake.email(),
            "country": fake.country(),
            "signup_date": fake.date_between(start_date="-2y", end_date="today")
        })
    return pd.DataFrame(customers)

# -------------------------------
# GÉNÉRATION DES COMMANDES
# -------------------------------
PRODUCTS = [
    "Laptop", "Smartphone", "Tablet", "Headphones",
    "Monitor", "Keyboard", "Mouse", "Printer"
]

STATUS = ["completed", "pending", "cancelled"]

# Prix de base réaliste par produit (fourchette min, max)
BASE_PRICE = {
    "Laptop": (800, 1800), "Smartphone": (400, 1200), "Tablet": (250, 800),
    "Headphones": (40, 300), "Monitor": (120, 600), "Keyboard": (20, 150),
    "Mouse": (10, 80), "Printer": (80, 400),
}
# Les prix de base sont fixes pour tout le jeu de données (un prix "catalogue" par produit)
CATALOG = {p: round(random.uniform(*r), 2) for p, r in BASE_PRICE.items()}


def country_factor(country):
    """Coefficient stable par pays : de -10 % à +10 % (même pays = même coefficient)."""
    return ((zlib.crc32(country.encode()) % 201) - 100) / 1000


def compute_price(product, country, quantity, order_date):
    price = CATALOG[product]
    price *= 1 + country_factor(country)            # pays plus ou moins cher
    price *= 1 - 0.03 * (quantity - 1)              # remise de 3 % par unité en plus
    price *= 1.15 if order_date.month in (11, 12) else 1.0   # hausse en fin d'année
    price *= 0.95 if order_date.weekday() >= 5 else 1.0      # promo le week-end
    price *= random.gauss(1, 0.05)                  # petit bruit aléatoire (5 %)
    return round(price, 2)

def generate_orders(n, customers_df):
    country_of = dict(zip(customers_df['customer_id'], customers_df['country']))
    customer_ids = customers_df['customer_id'].tolist()
    orders = []
    for i in range(1, n + 1):
        order_date = fake.date_time_between(start_date="-1y", end_date="now")
        customer_id = random.choice(customer_ids)
        product = random.choice(PRODUCTS)
        quantity = random.randint(1, 5)
        price = compute_price(product, country_of[customer_id], quantity, order_date)

        orders.append({
            "order_id": i,
            "customer_id": customer_id,
            "product": product,
            "quantity": quantity,
            "price": price,
            "order_date": order_date.isoformat(),
            "status": random.choice(STATUS)
        })
    return orders

# -------------------------------
# SAUVEGARDE DES DONNÉES
# -------------------------------
def save_customers(df, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"✅ Customers saved to {path}")

def save_orders_jsonl(orders, path):
    with open(path, "w", encoding="utf-8") as f:
        for order in orders:
            f.write(json.dumps(order) + "\n")
    print(f"✅ Orders saved to {path}")

# -------------------------------
# MAIN
# -------------------------------
def main():
    print(" Génération des données e-commerce...")

    # Générer clients
    customers_df = generate_customers(NUM_CUSTOMERS)
    save_customers(customers_df, OUTPUT_CUSTOMERS)

    # Générer commandes
    orders = generate_orders(NUM_ORDERS, customers_df)
    save_orders_jsonl(orders, OUTPUT_ORDERS)

    print("\n Génération terminée !")
    print(f" Fichiers générés :")
    print(f" - {OUTPUT_CUSTOMERS}")
    print(f" - {OUTPUT_ORDERS}")

if __name__ == "__main__":
    main()