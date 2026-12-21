# A lancer UNE fois depuis le dossier mlops, venv active :  .\preparer_lot4.ps1
# Copie models\model.pkl dans les 3 dossiers du lot 4 et ecrit les requirements avec VOS versions exactes.
$ErrorActionPreference = "Continue"
if (-not (Test-Path models\model.pkl)) { Write-Host "models\model.pkl absent : faites d'abord dvc repro"; exit 1 }
foreach ($d in "prix-api\models", "tp10-api\models", "tp11-projet\api\models") {
  New-Item -ItemType Directory -Force $d | Out-Null
  Copy-Item models\model.pkl "$d\model.pkl" -Force
}
python generer_requirements.py prix-api\requirements.txt
Copy-Item prix-api\requirements.txt tp10-api\requirements.txt -Force
Copy-Item prix-api\requirements.txt tp11-projet\api\requirements.txt -Force
Copy-Item tp11-projet\api\.env.exemple tp11-projet\api\.env -ErrorAction SilentlyContinue
pip install requests pytest trustme flask django | Out-Null
Write-Host "Pret. model.pkl copie 3 fois (ignore par Git), requirements ecrits."
