# TP 5 : reference + FLAML (3 budgets). Lancer depuis le dossier mlops, venv active, serveur MLflow demarre.
$ErrorActionPreference = "Continue"
New-Item -ItemType Directory -Force reports | Out-Null
python src/reference.py
python src/automl.py 10
python src/automl.py 60
python src/automl.py 120
python src/flaml_historique.py
Write-Host "`nTP5 : ouvre MLflow (http://127.0.0.1:5002) > experience tp5-automl, puis fais Orange et KNIME (voir le guide)."
