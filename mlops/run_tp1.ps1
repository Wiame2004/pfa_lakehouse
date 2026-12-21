# TP 1 - suivi d'experiences : 5 executions, registre, alias production.
# Prerequis : demarrer_mlflow.ps1 tourne dans un AUTRE terminal.
$ErrorActionPreference = "Continue"
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5002"
if (-not (Test-Path donnees\prix.csv)) { python src\exporter_donnees.py }
foreach ($c in @("100 4","200 8","300 12","500 16","600 24")) {
    $a = $c.Split(" ")
    python src\train.py $a[0] $a[1]
}
python src\promouvoir_tp1.py
python src\charger_alias.py
Write-Host "TP1 termine -> ouvrez http://127.0.0.1:5002"
