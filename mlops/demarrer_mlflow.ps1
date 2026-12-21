# Demarre le serveur MLflow du module (a laisser ouvert dans son propre terminal).
# Port par defaut 5002 ; pour un autre port :  $env:MLFLOW_PORT = "5004"
$port = if ($env:MLFLOW_PORT) { $env:MLFLOW_PORT } else { "5002" }
mlflow server --host 127.0.0.1 --port $port --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
