# TP 8 (partie A) : toutes les explications, dans l'ordre. Depuis mlops, venv active, MLflow demarre.
$ErrorActionPreference = "Continue"
New-Item -ItemType Directory -Force reports | Out-Null
foreach ($s in "xai_importance","xai_pdp","xai_local","xai_global","xai_lime","contrefactuel","fuite","lisibles","ebm_monotonie","equite") {
    Write-Host "`n=== $s ===" -ForegroundColor Cyan
    python src/$s.py
}
Write-Host "`nPuis : python src/journaliser.py   (apres avoir complete MODEL_CARD.md)"
