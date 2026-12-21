# TP 4 - DVC : versionner les donnees et le pipeline.
# A lancer depuis le dossier mlops, dans le depot Git pfa_lakehouse.
$ErrorActionPreference = "Continue"
dvc init --subdir
New-Item -ItemType Directory -Force C:\dvcstore | Out-Null
dvc remote add -d stockage C:\dvcstore
dvc add donnees\prix.csv
git add donnees\prix.csv.dvc donnees\.gitignore .dvc .dvcignore
git commit -m "TP4 : donnees v1 sous DVC"
git tag v1-donnees
dvc repro
git add dvc.yaml dvc.lock params.yaml reports\metrics.json .gitignore donnees\.gitignore models\.gitignore reports\.gitignore
git commit -m "TP4 : pipeline DVC v1"
git tag v1-modele
dvc push
dvc metrics show
Write-Host "--- cache : on relance, rien ne doit s'executer ---"
dvc repro
Write-Host "--- version 2 des donnees ---"
python src\creer_v2.py
dvc repro
dvc metrics diff
dvc add donnees\prix.csv
git add donnees\prix.csv.dvc dvc.lock reports\metrics.json; git commit -m "TP4 : donnees v2"; git tag v2-donnees
dvc push
Write-Host "--- retour a la v1 ---"
git checkout v1-modele
dvc checkout
(Get-Content donnees\prix.csv | Measure-Object -Line).Lines
git checkout -   # retour sur votre branche
dvc checkout
Write-Host "--- experiences ---"
dvc exp run -S entrainement.max_depth=6
dvc exp run -S entrainement.max_depth=20
dvc exp show
