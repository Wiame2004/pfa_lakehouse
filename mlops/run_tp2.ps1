# TP 2 - pipeline reproductible + regle de validation + test de refus.
$ErrorActionPreference = "Continue"
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5002"
Write-Host "=== 1. pipeline normal (max_depth 12) ==="
python pipeline.py
Write-Host "=== 2. test de refus (max_depth 2) ==="
Copy-Item params.yaml params.sauvegarde.yaml
(Get-Content params.yaml) -replace "max_depth: 12", "max_depth: 2" | Set-Content params.yaml
try { python pipeline.py } catch { Write-Host "refus attendu" }
Move-Item params.sauvegarde.yaml params.yaml -Force
python pipeline.py        # on retablit le bon modele dans models\
Write-Host "=== defi 1 : poids et latence ==="; python src\mesurer.py
Write-Host "=== defi 2 : seuil de cout ===";    python src\seuil_cout.py
Write-Host "=== defi 3 : validation des donnees ==="
python src\fabriquer_fichier_corrompu.py
python src\valider.py donnees\prix_corrompu.csv
Write-Host "(echec attendu ci-dessus)"
Write-Host "=== mlflow run ==="
mlflow run . --env-manager local --experiment-name tp2-pipeline
