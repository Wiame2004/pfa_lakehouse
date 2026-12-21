# TP 6 (partie FLAML) : lancer depuis mlops, venv active, MLflow demarre.
$ErrorActionPreference = "Continue"
python src/flaml_automl.py
python src/promouvoir.py prix-flaml
Write-Host "`nPuis dans un AUTRE terminal (venv active) :"
Write-Host '  $env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5002"'
Write-Host "  mlflow models serve -m 'models:/prix-flaml@production' -p 8101 --env-manager local"
Write-Host "Et ici : python src/client.py 8101"
