# TP 3 - modele versionne : 3 executions completes, 3 versions, alias, retour arriere.
$ErrorActionPreference = "Continue"
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5002"
foreach ($c in @("50 6","150 10","400 14")) { $a = $c.Split(" "); python src\train_complet.py $a[0] $a[1] }
python src\tp3_versions.py
python src\tp3_alias.py
python src\tp3_retour.py
Write-Host "Pour servir le modele (autre terminal) :"
Write-Host '  $env:MLFLOW_TRACKING_URI="http://127.0.0.1:5002"; mlflow models serve -m "models:/prix@production" -p 8000 --env-manager local'
Write-Host "puis :  python src\appeler_service.py"
