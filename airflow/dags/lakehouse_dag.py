from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

default_args = {
    "owner": "pfa_lakehouse",
    "start_date": datetime(2026, 4, 1),
}

with DAG(
    dag_id="lakehouse_pipeline",
    default_args=default_args,
    schedule=None,
    catchup=False,
    description="Pipeline Data Lakehouse Bronze Silver Gold ML Smart Pricing",
) as dag:

    bronze = BashOperator(
        task_id="bronze_ingestion",
        bash_command="echo 'Ingestion des données dans la couche Bronze'"
    )

    silver = BashOperator(
        task_id="silver_transformation",
        bash_command="echo 'Nettoyage et transformation des données Silver'"
    )

    gold = BashOperator(
        task_id="gold_aggregation",
        bash_command="echo 'Création des tables Gold analytiques'"
    )

    ml = BashOperator(
        task_id="machine_learning_training",
        bash_command="echo 'Entraînement du modèle Machine Learning'"
    )

    smart_pricing = BashOperator(
        task_id="smart_pricing",
        bash_command="echo 'Génération du prix recommandé'"
    )

    dashboard = BashOperator(
        task_id="dashboard_streamlit",
        bash_command="echo 'Alimentation du dashboard Streamlit'"
    )

    bronze >> silver >> gold >> ml >> smart_pricing >> dashboard