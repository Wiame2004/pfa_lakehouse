import pandas as pd
import random
import json
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()

# -------------------------------
# CONFIGURATION
# -------------------------------
NUM_CUSTOMERS = 500
NUM_ORDERS = 5000

OUTPUT_CUSTOMERS = "bronze_customers.csv"
OUTPUT_ORDERS = "bronze_orders.jsonl"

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

def generate_orders(n, customer_ids):
    orders = []
    for i in range(1, n + 1):
        order_date = fake.date_time_between(start_date="-1y", end_date="now")
        amount = round(random.uniform(10, 2000), 2)

        orders.append({
            "order_id": i,
            "customer_id": random.choice(customer_ids),
            "product": random.choice(PRODUCTS),
            "quantity": random.randint(1, 5),
            "price": round(amount, 2),
            "order_date": order_date.isoformat(),
            "status": random.choice(STATUS)
        })
    return orders

# -------------------------------
# SAUVEGARDE DES DONNÉES
# -------------------------------
def save_customers(df, path):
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
    customer_ids = customers_df["customer_id"].tolist()
    orders = generate_orders(NUM_ORDERS, customer_ids)
    save_orders_jsonl(orders, OUTPUT_ORDERS)

    print("\n Génération terminée !")
    print(f" Fichiers générés :")
    print(f" - {OUTPUT_CUSTOMERS}")
    print(f" - {OUTPUT_ORDERS}")

if __name__ == "__main__":
    main()