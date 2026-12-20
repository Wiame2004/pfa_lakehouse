"""Orchestration du projet PFA Lakehouse avec Prefect.

Bronze -> Silver -> Gold -> ML (+ MLflow) -> export Orange
"""
import subprocess
import sys
from pathlib import Path

from prefect import flow, task

SRC = Path("/app/src")
DATA = Path("/app/data")


def lancer(script: str) -> None:
    """Exécute un script Python existant. Une erreur dans le script fait échouer la tâche."""
    subprocess.run([sys.executable, str(SRC / script)], check=True)


@task(name="1. Vérifier Bronze")
def verifier_bronze():
    for nom in ["bronze_customers.csv", "bronze_orders.jsonl"]:
        fichier = DATA / "bronze" / nom
        if not fichier.exists() or fichier.stat().st_size == 0:
            raise FileNotFoundError(f"Fichier manquant ou vide : {fichier}")


@task(name="2. Bronze vers Silver", retries=2, retry_delay_seconds=10)
def bronze_vers_silver():
    lancer("bronze_to_silver.py")


@task(name="3. Silver vers Gold", retries=2, retry_delay_seconds=10)
def silver_vers_gold():
    lancer("silver_to_gold.py")


@task(name="4. Entraîner le modèle")
def entrainer_modele():
    lancer("train_smart_pricing.py")


@task(name="5. Exporter vers Orange")
def exporter_orange():
    lancer("export_orange.py")


@flow(name="PFA Lakehouse", log_prints=True)
def pipeline():
    verifier_bronze()
    bronze_vers_silver()
    silver_vers_gold()
    entrainer_modele()
    exporter_orange()
    print("Pipeline terminé avec succès")


if __name__ == "__main__":
    pipeline()
