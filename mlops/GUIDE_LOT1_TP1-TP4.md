# Lot 1 — TP1 à TP4 adaptés à ton PFA lakehouse (Smart pricing)

Tout est dans le dossier `pfa_lakehouse\mlops\`. Le jeu de données du TP (fraude) est remplacé par
**tes commandes Gold** : `product, country, quantity, month, dayofweek` → **price** (régression).
Les métriques « F1 / rappel » deviennent **R² / MAE / RMSE**, et le seuil F1 devient `seuil_r2`.

## 0. Préparation (une seule fois)

```powershell
cd C:\...\pfa_lakehouse\mlops
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src\exporter_donnees.py      # Gold -> donnees\prix.csv (5000 lignes)
python src\valider.py               # doit afficher : validation OK : 5000 lignes
```
> Le dossier s'appelle `donnees` (et non `data`) car le `.gitignore` de ton projet ignore `data/`,
> ce qui cacherait les fichiers `.dvc` du TP4.

**Terminal A (laisser ouvert)** : `.\demarrer_mlflow.ps1` → interface sur http://127.0.0.1:5002
(5000 était déjà pris chez toi, 5001 = MLflow Docker). Si 5002 est pris : `$env:MLFLOW_PORT="5004"` avant, et
`$env:MLFLOW_TRACKING_URI="http://127.0.0.1:5004"` dans le terminal B.

**Terminal B** : le venv activé, dans `mlops`. Lance ensuite `.\run_tp1.ps1`, `.\run_tp2.ps1`, `.\run_tp3.ps1`, `.\run_tp4.ps1`
(si PowerShell refuse : `Set-ExecutionPolicy -Scope Process Bypass`).

Résultats mesurés chez moi (ils seront très proches chez toi) : voir « Résultats de référence » de chaque TP.

---
## TP1 — Suivi d'expériences et registre (`run_tp1.ps1`)

| Étape du TP | Fichier |
|---|---|
| 5 exécutions autolog `100 4 … 600 24` | `src\train.py` |
| enregistrer la meilleure + alias `production` | `src\promouvoir_tp1.py` |
| recharger par alias | `src\charger_alias.py` |

**Résultats de référence** : R² = 0,9869 (100 arbres, prof. 4) puis 0,9893 pour les 4 autres combinaisons.
Modèle `prix-tp1` v1 → alias `production`. Prix prédit pour 2 Laptop, France, novembre, mercredi ≈ 1 660 €.

**Captures à faire**
1. `TP1-01-liste-executions.png` : http://127.0.0.1:5002 → expérience `tp1-decouverte`, tableau des 5 runs (colonnes n_estimators, max_depth, r2_test visibles).
2. `TP1-02-comparaison.png` : cocher les 5 runs → **Compare** (graphique parallel coordinates ou scatter).
3. `TP1-03-detail-run.png` : ouvrir un run → onglet Overview (paramètres + métriques) et onglet Artifacts (modèle).
4. `TP1-04-registre.png` : menu **Models** → `prix-tp1` → alias `production` visible sur la v1.
5. `TP1-05-terminal.png` : sortie PowerShell de `run_tp1.ps1` (fin : « prix predit : … »).

**Compte rendu — brouillon (à reformuler avec tes mots)**
- *Pourquoi un serveur de suivi plutôt que des fichiers de notes ?* Chaque exécution enregistre automatiquement paramètres, métriques, modèle et environnement ; on peut comparer, retrouver et recharger n'importe quel essai. Sans cela, on ne sait plus quel réglage a produit quel modèle.
- *Quelle combinaison est la meilleure ?* 200/8 déjà à 0,9893 ; au-delà, le R² ne bouge plus (0,9893). La plus petite configuration qui atteint le plateau est donc la plus intéressante : plus d'arbres/de profondeur coûte en taille et en latence sans gain (voir défi 1 du TP2).
- *À quoi sert l'alias `production` ?* C'est un pointeur : le code d'inférence charge `models:/prix-tp1@production` et ne change jamais ; on change seulement la version pointée.
- *Intérêt du registre ?* Versions numérotées, description, alias, historique : on sait quel modèle est en service et on peut revenir en arrière.

---
## TP2 — Pipeline reproductible (`run_tp2.ps1`)

Étapes : `valider → preparer → entrainer → evaluer` (scripts `src\*.py`), réglages dans `params.yaml`
(`preparation`, `entrainement`, `validation.seuil_r2 = 0.97`), orchestrées par `pipeline.py` (run parent + 4 runs enfants imbriqués),
lancé aussi par `mlflow run . --env-manager local` grâce à `MLproject`.

**Résultats de référence**
- Pipeline normal : R² 0,9893 · MAE 23,90 € · RMSE 41,95 € → *modèle accepté et enregistré* (`prix-tp2`).
- Test de refus (`max_depth: 2`) : R² 0,888 < 0,97 → *modèle refusé*, run marqué `statut = refuse`, rien enregistré.
- **Défi 1 (contraintes)** : 300 arbres/prof. 12 = 19,5 Mo, ~45 ms ✗ ; **40 arbres/prof. 8 = 0,82 Mo, ~10 ms, R² 0,9893** ✓ (seuils `taille_max_mo: 5`, `latence_max_ms: 30` dans `params.yaml`; `python src\mesurer.py`). Les chiffres de latence dépendent de ton PC : adapte le seuil.
- **Défi 2 (seuil de coût)** : `src\seuil_cout.py` — prix trop haut (vente perdue) coûte 2,5 €/€ d'écart, prix trop bas (marge perdue) 1 €/€. Coefficient optimal ≈ **0,84** : coût 261 477 € → 229 108 € (−12,4 %). Ces coûts sont des hypothèses : dis-le dans ton compte rendu et modifie-les dans le fichier.
- **Défi 3 (validation des données)** : `src\valider.py` accepte `prix.csv` ; sur `prix_corrompu.csv` il échoue (25 valeurs manquantes, 40 prix ≤ 0, mois = 13) avec code retour 1.

**Captures à faire**
1. `TP2-01-pipeline-terminal.png` : sortie « modele accepte (R2 0.9893 >= 0.97) ».
2. `TP2-02-runs-imbriques.png` : expérience `tp2-pipeline`, run `pipeline` déplié avec ses 4 enfants.
3. `TP2-03-run-parent.png` : run parent (paramètres, métriques r2/mae/rmse, artefact `evaluation.png`).
4. `TP2-04-refus.png` : terminal « modele refuse : R2 0.888 < seuil 0.97 » **et** le run en échec (tag statut=refuse).
5. `TP2-05-mesures.png` : sortie de `mesurer.py` (OK/ECHEC) avant et après réduction.
6. `TP2-06-seuil-cout.png` et `TP2-07-validation-echec.png` : sorties des défis 2 et 3.

**Compte rendu — brouillon**
- *Pourquoi séparer préparation/entraînement/évaluation ?* Chaque étape a ses entrées/sorties (fichiers) ; on ne refait que ce qui change et on isole les erreurs. `entrainer.py` ne redécoupe jamais les données : sinon test et train seraient mélangés d'une exécution à l'autre.
- *Rôle de `params.yaml` ?* Tous les réglages au même endroit, versionnés dans Git, relus par chaque étape et journalisés dans MLflow → reproductibilité.
- *Que garantit le seuil ?* Qu'aucun modèle sous 0,97 de R² n'arrive au registre. Le test à `max_depth: 2` (R² 0,888) prouve que la règle bloque réellement.
- *Défi 1 :* le modèle de production tient en moins d'1 Mo pour la même qualité : « plus gros » ≠ « meilleur ».
- *Défi 2 :* le seuil purement statistique (R²) n'est pas forcément celui qui minimise le coût métier ; ici viser un prix 16 % sous la prédiction réduit le coût pour un ratio de coûts de 2,5:1.
- *Défi 3 :* valider les données avant de s'entraîner évite d'apprendre sur des données corrompues (échec rapide, message clair).

---
## TP3 — Modèle versionné, alias, service (`run_tp3.ps1`)

`src\train_complet.py` : paramètres, métriques (R², MAE, RMSE), **tags** (auteur, commit Git, jeu de données), artefacts
(`evaluation.png`, `importances.json`), modèle avec **signature** et exemple d'entrée. Trois exécutions (50/6, 150/10, 400/14),
trois versions du modèle `prix`, alias `staging` (v2) et `production` (v1), retour arrière par déplacement d'alias.

**Résultats de référence** : v1 R² 0,9894 · v2 0,9893 · v3 0,9890. Importances : `product` 98,1 % (le produit explique presque tout le prix), month 0,7 %, quantity 0,5 %, country 0,4 %, dayofweek 0,2 %.
Retour arrière : `production = v2` puis `v1` → le prix servi change (≈1 665 € puis ≈1 659 €) **sans modifier une ligne de code client**.
Signature : 5 entrées obligatoires (2 string, 3 long), sortie double.

**Service** (terminal C) :
```powershell
$env:MLFLOW_TRACKING_URI="http://127.0.0.1:5002"
mlflow models serve -m "models:/prix@production" -p 8000 --env-manager local
python src\appeler_service.py     # terminal B
```
Appel valide → `200 {"predictions": [1658.87…]}` ; appel avec seulement `product` → **`400 SCHEMA_ENFORCEMENT_FAILED`**
(« Model is missing inputs ['country', 'quantity', 'month', 'dayofweek'] »).
Si le port 8000 est pris, change `-p` et passe l'URL en argument de `appeler_service.py`.

**Captures à faire**
1. `TP3-01-runs.png` : expérience `tp3-registre`, 3 runs avec métriques.
2. `TP3-02-run-complet.png` : un run — onglet Overview (tags auteur/commit/jeu_de_donnees) + Artifacts (`MLmodel`, `evaluation.png`, `importances.json`).
3. `TP3-03-MLmodel.png` : fichier `MLmodel` ouvert dans l'interface (section `signature`).
4. `TP3-04-registre-versions.png` : modèle `prix` avec ses 3 versions et alias `staging`/`production`.
5. `TP3-05-retour-arriere.png` : sortie terminal de `tp3_retour.py`.
6. `TP3-06-service-ok-ko.png` : sortie de `appeler_service.py` (200 puis 400).

**Compte rendu — brouillon**
- *Que contient un « modèle » MLflow ?* Le modèle sérialisé, la **signature** (types d'entrées/sorties), l'exemple d'entrée, l'environnement (conda/pip), `MLmodel`. C'est ce qui permet de le servir sans le code d'entraînement.
- *Pourquoi les tags (commit, jeu de données) ?* Traçabilité : retrouver exactement le code et les données à l'origine d'une version.
- *Pourquoi les alias plutôt que des numéros dans le code ?* Promotion/rollback = changer un pointeur ; le service ne change pas. Démontré : production v2 → v1 en une commande.
- *Que prouve l'erreur 400 ?* La signature est appliquée à l'entrée : une requête incomplète est refusée avant d'atteindre le modèle, au lieu de produire un prix absurde.
- *Lecture des importances :* `product` domine (98 %) — cohérent avec le catalogue de prix par produit du générateur ; le pays pèse peu (±10 %).

---
## TP4 — DVC : données et pipeline versionnés (`run_tp4.ps1`)

Prérequis : `pip install dvc` (déjà dans `requirements.txt`). Le dépôt Git est celui de `pfa_lakehouse` ; DVC est initialisé dans `mlops` (`dvc init --subdir`).
Le pipeline `dvc.yaml` a 3 étapes (`preparer`, `entrainer`, `evaluer`) avec dépendances, paramètres suivis (`params.yaml`) et métriques (`reports\metrics.json`).
Remote DVC : dossier local `C:\dvcstore`.

**Résultats de référence (testés)**
- `dvc repro` exécute 3 étapes ; relancé, il répond « didn't change, skipping » → cache.
- Version 2 des données (+2 000 commandes, 7 000 lignes via `src\creer_v2.py`) : seul ce qui dépend du fichier est recalculé ; R² 0,9893 → **0,9913**, MAE 23,9 → **21,0**, RMSE 41,95 → 37,49.
- `git checkout v1-modele` + `dvc checkout` : le fichier revient à 5 001 lignes (en-tête compris), les métriques de la v1 reviennent ; retour sur `master` → v2.
- `dvc exp run -S entrainement.max_depth=6` : expérience sans toucher à `params.yaml` committé ; `dvc exp show` compare.
- Clone propre + `dvc pull` : le CSV est restitué, **empreinte md5 identique** à celle du `.dvc` ; `dvc repro` répond « skipping » (reproductibilité).

**Test « gros fichier avec Git »** (demandé par le TP) : crée un fichier de 100 Mo (`fsutil file createnew gros.bin 104857600`), `git add`/`commit`, modifie-le, recommence → le dépôt `.git` grossit à chaque version, alors que `.dvc` ne pèse que quelques lignes. Mesure `.git` avec `(Get-ChildItem .git -Recurse | Measure-Object Length -Sum).Sum / 1MB` avant/après, puis **supprime le fichier et annule le commit** (`git reset --hard HEAD~1`).

**Captures à faire**
1. `TP4-01-dvc-init-remote.png` : `dvc init`, `dvc remote list`.
2. `TP4-02-dvc-add.png` : `dvc add` + contenu de `donnees\prix.csv.dvc` (md5, size).
3. `TP4-03-repro.png` : `dvc repro` (3 étapes) puis relance (skipping).
4. `TP4-04-metrics-diff.png` : `dvc metrics diff` v1 → v2.
5. `TP4-05-dvc-dag.png` : `dvc dag`.
6. `TP4-06-exp-show.png` : `dvc exp show`.
7. `TP4-07-git-log-tags.png` : `git log --oneline --decorate` (tags v1-donnees, v1-modele, v2-donnees).
8. `TP4-08-clone-pull.png` : clone dans un dossier temporaire, `dvc pull`, comparaison des md5.

**Compte rendu — brouillon**
- *Pourquoi pas Git pour les données ?* Git garde chaque version complète de chaque gros fichier (le dépôt gonfle) ; DVC ne met dans Git qu'un pointeur (`.dvc`, md5) et range les données dans un cache/remote.
- *Que fait `dvc repro` ?* Compare les empreintes des dépendances (code, données, params) et ne relance que les étapes dont une entrée a changé.
- *Lien Git ↔ DVC :* un tag Git (`v1-modele`) + `dvc checkout` restitue code, données et métriques d'un instant donné.
- *Apport pour le PFA :* la couche Gold change à chaque régénération ; DVC permet de dire « ce modèle (R² 0,9893) vient de ces 5 000 commandes » et de le prouver.

---
## Ce qui change par rapport aux TP d'origine
| TP (fraude) | Ton PFA (smart pricing) |
|---|---|
| classification, F1, rappel | régression, R², MAE, RMSE |
| `seuil_f1` | `seuil_r2` (0,97) |
| matrice de confusion | prix réel vs prédit (`evaluation.png`) |
| seuil de décision coût FP/FN | coefficient de prix, coût prix trop haut/bas |
| `transactions.csv` | `donnees\prix.csv` exporté de la couche Gold |

## Limites honnêtes
- Je n'ai pas pu exécuter les fichiers `.ps1` eux-mêmes (pas de PowerShell sur mon poste de test) : j'ai exécuté chaque commande Python/MLflow/DVC qu'ils contiennent, dans le même ordre, avec MLflow 3.18.2 et DVC 3.67. Si une ligne PowerShell se comporte autrement chez toi, envoie-moi la sortie.
- Les latences (ms) et le port libre dépendent de ton PC.
