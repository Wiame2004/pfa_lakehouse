# Lot 2 — TP5, TP6, TP7 (Smart pricing, régression)

Tout se lance depuis le dossier `mlops`, venv activé. Les chiffres ci-dessous viennent de mes essais :
**remplace-les par les tiens** (surtout FLAML, dont le résultat dépend du temps de calcul de ton PC).

## 0. Installation (une seule fois)

```powershell
cd C:\Users\Lenovo\Downloads\pfa_lakehouse_final2\pfa_lakehouse\mlops
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Attention H2O** : la dernière version de H2O (3.48) exige une licence et refuse de démarrer. Le fichier
`requirements.txt` fixe `h2o==3.46.0.12`, la version du TP. Ne la mets pas à jour.

Autres installations :
- **Java 17** (pour H2O, TP6) : `java -version` doit afficher 17 (ou 11). Sinon : `winget install EclipseAdoptium.Temurin.17.JDK`, puis rouvre PowerShell. Avec Java 21, H2O dit « Only Java versions 8-17 are supported » : installe le 17.
- **Orange** : orangedatamining.com (installateur Windows).
- **KNIME Analytics Platform 5** : knime.com, rubrique Download (gratuit, plusieurs centaines de Mo : télécharge-le tout de suite).
- **Node.js LTS** (TP7) : nodejs.org, puis `npm install -g node-red`.

Le serveur MLflow doit tourner (`.\demarrer_mlflow.ps1`, port 5002).

---

## TP5 — FLAML, Orange, KNIME

### A. FLAML (script)

```powershell
.\run_tp5.ps1
```

Il fait : référence (régression linéaire), FLAML avec budgets 10 / 60 / 120 s (expérience MLflow `tp5-automl`), puis `reports/flaml.log`.
Valeurs obtenues chez moi : référence R² 0,9843 / MAE 32,10 ; FLAML 10 s R² 0,9933 / MAE 18,84 (LightGBM) ; 60 s R² 0,9932 / MAE 18,71 (le budget ×6 n'apporte presque rien) ; `flaml.log` : 8 essais, modèles testés lgbm, rf, xgboost, extra_tree, xgb_limitdepth, sgd.

**Captures**
- TP5-01 : terminal avec les 3 lignes `budget … | modele … | R2 …`.
- TP5-02 : MLflow, expérience `tp5-automl`, 3 runs, colonnes `r2`, `mae`, `duree_s`.
- TP5-03 : MLflow, compare des 3 runs (ou graphique r2 en fonction de `budget_s`).
- TP5-04 : `reports/flaml.log` ouvert dans VS Code.

### B. Orange

1. Ouvre Orange, **File > Open**, choisis `orange\tp5_comparaison.ows`.
2. Double-clique le widget **Données Gold** et choisis `orange\tp5_prix.csv` (même données que MLflow : 5000 lignes, cible `price`).
3. Le widget **Découpage 75 / 25** (Data Sampler) est réglé : proportion fixe 75 %, **Replicable (use seed)** coché. Vérifie-le en double-cliquant.
4. **Comparer sur le test** (Test and Score) est réglé sur « Test on test data » : il évalue 4 modèles sur les 25 % non vus.
5. Pour le kNN, vérifie dans son widget que **Normalize data** est coché (c'est le « Preprocess normaliser » du TP). Décoche, regarde R² / MAE, puis recoche : c'est la capture « avant / après ».
6. **Sauver le modèle** : clique le widget, bouton de sauvegarde, enregistre dans `workflows\prix-rf.pkcls` (c'est le modèle Random Forest).
7. Enregistre le workflow dans `workflows\prix-tp5.ows` (**File > Save as**).

Résultats de mon exécution (test 25 %) :

| Modèle | R² | MAE | RMSE |
|---|---|---|---|
| Régression linéaire | 0,9861 | 30,40 | 48,47 |
| kNN (normalisé) | 0,9689 | 36,12 | 72,61 |
| Arbre | 0,9913 | 19,64 | 38,36 |
| Random Forest | 0,9980 | 9,81 | 18,43 |

**Captures**
- TP5-05 : le workflow complet dans Orange.
- TP5-06 : Test and Score avec les 4 lignes (cible `price`, colonnes R², MAE, RMSE visibles).
- TP5-07 : le widget Data Sampler (75 %, replicable coché).
- TP5-08 : Test and Score kNN **sans** normalisation, puis **avec** (avant / après).
- TP5-09 : widget Predictions (valeurs prédites vs réelles).

### C. KNIME (même chaîne, en régression)

Dans KNIME il n'y a pas de matrice de confusion : la cible est numérique, on évalue avec R² / MAE / RMSE.
1. **File > New > Workflow**, nomme-le `prix-tp5`.
2. Nœuds : **CSV Reader** (`mlops\donnees\prix.csv`) → **Table Partitioner** (75 %, Random seed 42) → trois paires **Learner / Predictor** : *Linear Regression*, *Random Forest (Regression)*, *Gradient Boosted Trees (Regression)* → **Numeric Scorer** (colonne de référence `price`, colonne prédite `Prediction (price)`) pour chacun.
3. Le nœud *Number to String* du TP n'est pas utile ici : il sert à rendre une cible classe catégorielle, et notre cible `price` est un nombre à prédire. `product` et `country` sont déjà du texte.
4. Ajoute le **composant AutoML (Regression)** de la KNIME Community Hub, branché sur la partition d'apprentissage. Note le modèle choisi et son R².
5. **Workflow Writer** : exporte en `workflows\prix-tp5.knwf` (File > Export KNIME Workflow).

**Captures** : TP5-10 workflow complet (nœuds verts), TP5-11 les 3 Numeric Scorer (clic droit > Statistics), TP5-12 le résultat du composant AutoML.

Remplis ta ligne KNIME dans `reports/comparatif.md` (le tableau final : ajoute aussi une ligne par modèle).

### Brouillons de réponses (à reformuler)

1. **kNN et normalisation.** Le kNN prédit à partir des voisins les plus proches, donc il dépend des distances. Sans normalisation, `month` (1 à 12) pèse bien plus que les indicateurs produit / pays (0 ou 1), alors que le produit explique ~98 % du prix : les voisins choisis sont les mauvais. Avec normalisation, chaque variable compte à l'échelle. Chez moi, avec normalisation, le kNN reste le moins bon des 4 modèles (R² 0,9689). *(Mesure ton avant / après et cite tes chiffres : le TP parle de F1 en classification, ici c'est R² / MAE.)*
2. **Replicable training.** Sans graine, la forêt change d'une exécution à l'autre : impossible de comparer deux versions du modèle ni de reproduire un résultat, donc impossible de dire si une amélioration est réelle. Équivalents : `random_state` / `seed=42` dans scikit-learn et FLAML, « Use static random seed » dans KNIME.
3. **Coût des erreurs (adapté).** En pricing, deux erreurs opposées : sous-estimer le prix fait perdre de la marge (coût du TP2 défi 2 : 1,0 par euro), le surestimer fait perdre la vente (coût 2,5). La seconde coûte plus cher ; on peut déplacer l'équilibre en décalant le seuil / le coefficient de prix, comme dans `seuil_cout.py` (meilleur coefficient 0,950, 18,3 % d'économie).
4. **Number to String.** KNIME traite un nombre comme une valeur numérique : pour une classification il faut convertir la cible en texte, sinon KNIME fait de la régression. Dans Orange le geste équivalent est de définir la variable comme *categorical* dans le widget File. Ici nous faisons une régression : la cible reste numérique, on n'en a pas besoin.
5. **AutoML KNIME vs FLAML.** Les deux automatisent le choix du modèle et de ses réglages. À ta charge : le jeu de données, la métrique, le découpage, la lecture critique. FLAML laisse une trace dans `flaml.log` + MLflow ; KNIME garde la trace dans le workflow (nœuds et tableau de résultats), sans journal d'essais exploitable ailleurs.
6. **Versionnage.** `.ows`, `.knwf` et `.pkcls` sont des fichiers : le `.ows` est du texte, donc diff Git possible ; `.knwf` (zip) et `.pkcls` (binaire) se versionnent avec DVC. Ni Orange ni KNIME Analytics Platform ne sait servir le modèle derrière une API ni le surveiller en production.
7. **Low-code.** Sur ce jeu, Random Forest dans Orange fait mieux que mon réglage manuel (R² 0,9980 contre 0,9894), alors que FLAML gagne sur le manuel : le low-code n'est pas moins performant. Il se justifie pour l'exploration rapide, les profils métier et la pédagogie ; il ne remplace pas un pipeline versionné et déployable.

---

## TP6 — H2O AutoML + déploiement

Terminal 1 (laisser ouvert) :

```powershell
cd ...\mlops; .\.venv\Scripts\Activate.ps1
$JAR = (python -c "import h2o, os; print(os.path.dirname(h2o.__file__))") + "\backend\bin\h2o.jar"
java -jar $JAR -port 54321
```

Ouvre http://127.0.0.1:54321 (H2O Flow).

Terminal 2 :

```powershell
python src\h2o_automl.py
python src\promouvoir.py prix-h2o
.\run_tp6_flaml.ps1          # entraîne FLAML (prix-flaml) et lui donne l'alias production
```

Terminal 3 (service H2O) et terminal 4 (service FLAML), venv activé, dans `mlops` :

```powershell
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5002"
mlflow models serve -m 'models:/prix-h2o@production' -p 8100 --env-manager local
```
```powershell
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5002"
mlflow models serve -m 'models:/prix-flaml@production' -p 8101 --env-manager local
```

Terminal 2 : `python src\client.py 8100`, puis `python src\client.py 8101`.
Pour le modèle manuel : lance le service du TP3 sur le port 8000 et fais `python src\client.py 8000`.

Panne contrôlée (étape 7) : Ctrl+C dans le terminal 1, relance `java -jar $JAR -port 54321`, puis `python src\client.py 8100` → erreur `Object '…' not found`. Ensuite `python src\client.py 8101` marche toujours.

Mes résultats : H2O R² 0,9916 / MAE 20,69 (Stacked Ensemble tête du classement, devant XGBoost_3 RMSE 38,48 contre 35,49) ; FLAML R² 0,9907 / MAE 22,65 (LightGBM) ; latence médiane H2O ≈ 462 ms, p95 ≈ 489 ms, FLAML ≈ 8,0 ms, p95 ≈ 10,8 ms ; modèle H2O ≈ 10 Mo, FLAML ≈ 49 Ko. Remplis `reports/tp6_comparaison.md` avec **tes** mesures.

Point de détail : le service FLAML sert un pipeline `OneHotEncoder + LightGBM`, parce que les colonnes `product` et `country` sont du texte. Sans cet encodage, le service répond 400 « categorical_feature do not match » (l'exemple du TP n'a que des nombres).

**Captures**
- TP6-01 : H2O Flow, classement (`getLeaderboard "AutoML_…@@prix_train"`, remplace par ton nom de projet).
- TP6-02 : fiche de XGBoost (ou GBM) : importance des variables (tu dois voir `product` loin devant).
- TP6-03 : MLflow, registre : `prix-h2o` et `prix-flaml` avec l'alias `production`.
- TP6-04 : sorties de `client.py` sur 8100 et 8101 (médiane, p95).
- TP6-05 : l'erreur de l'étape 7 (port 8100) et la réponse OK sur 8101.
- TP6-06 : `reports/tp6_comparaison.md` rempli.

### Brouillons de réponses

1. **Stacked Ensemble** : un méta-modèle combine les prédictions de tous les autres modèles. Il gagne quelques millièmes de RMSE, mais pour justifier un prix à un client il faudrait remonter dans une dizaine de modèles : l'explication est difficile.
2. **max_models, seed, sans Deep Learning** : pour que deux exécutions donnent la même réponse. Avec `max_runtime_secs=60`, le nombre de modèles essayés dépend de la vitesse de la machine : deux exécutions, deux scores.
3. **Écart de latence (~50×)** : H2O envoie le tableau au serveur Java (conversion, appel réseau, prédiction d'un ensemble de modèles) ; FLAML appelle directement un LightGBM en mémoire. Pour une décision en temps réel (prix à afficher à la volée) : FLAML.
4. **« Object not found »** : le modèle vit dans la mémoire du serveur H2O, pas dans le service : le service dépend d'un second processus. On le détecte avec une sonde de santé (TP7 : Node-RED toutes les 10 s) et on alerte.
5. **Production** : le manuel a le plus mauvais R² ici mais est le plus simple (Python seul). Choix selon : latence, dépendances, explicabilité, coût d'exploitation, reproductibilité, et pas seulement l'erreur. Je choisirais FLAML (ou le modèle manuel) pour la production ; H2O seulement avec son serveur supervisé.
6. **À conserver** : le script, les données versionnées (DVC), la graine, les versions exactes de H2O (3.46.0.12) et de Java.

---

## TP7 — Prefect et Node-RED

Prérequis : TP4 terminé, `params.yaml` à `n_estimators: 300` et `max_depth: 12`, service `prix-flaml` sur le port 8101.
Seuil de qualité : `seuil_r2` dans `params.yaml` (0,97).

**Terminal 1** : `prefect server start` (interface : http://127.0.0.1:4200).
**Terminal 2** (mlops, venv) :

```powershell
prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api
Select-String -Path params.yaml -Pattern 'n_estimators|max_depth'
python flow_mlops.py                      # doit finir en Completed, R2 0.9893 >= 0.97 : modele accepte
```

Arrêt automatique sur la règle de qualité :

```powershell
(Get-Content params.yaml) -replace 'max_depth: 12', 'max_depth: 2' | Set-Content -Encoding ascii params.yaml
python flow_mlops.py                      # doit ECHOUER : R2 0.888 < seuil 0.97 : modele refuse
(Get-Content params.yaml) -replace 'max_depth: 2', 'max_depth: 12' | Set-Content -Encoding ascii params.yaml
python flow_mlops.py                      # DVC reprend le cache, repasse au vert
```

Planification (le worker, terminal 3, venv activé, dans `mlops`) :

```powershell
prefect work-pool create --type process pool-tp
prefect --no-prompt deploy flow_mlops.py:reentrainement --name hebdomadaire --pool pool-tp --cron '0 6 * * 1'
```
```powershell
prefect worker start --pool pool-tp
```

Dans l'interface : Deployments → `hebdomadaire` → Run → Quick run.

**Node-RED** (terminal 4, dans `mlops`) : `node-red` (si PowerShell refuse : `node-red.cmd`), puis http://127.0.0.1:1880.
Menu (trois traits) > **Import** > choisis `nodered\flows.json` > Import > **Deploy**. Les deux onglets sont créés :
- **Réentraîner d'un clic** : clique le carré à gauche du nœud inject. Le flux cherche lui-même le déploiement `reentrainement-prix/hebdomadaire` (pas d'identifiant à copier), crée une exécution, et affiche « Exécution … créée, état : Scheduled ». Le worker doit tourner.
- **Surveiller le modèle** : toutes les 10 s, appelle le service sur le port 8101. Prix > 0 → « Service OK : prix prédit … ». Prix ≤ 0 → alerte. Service arrêté → une ligne horodatée dans `reports\alertes.log`.

Test de panne : Ctrl+C dans le terminal du service 8101, attends 30 s, ouvre `reports\alertes.log` (ligne `… ALERTE service du modele indisponible : … ECONNREFUSED 127.0.0.1:8101`). Relance le service : les alertes cessent.

Si tu veux le construire à la main comme dans le TP, les deux flux sont décrits aux étapes 7 et 8 du TP ; l'import te donne le même résultat, et tu peux regarder chaque nœud en double-cliquant.

Export / versionnage (étape 9) : menu > Export > all flows > Download, enregistre sous `nodered\flows.json` (il remplace mon fichier), puis :

```powershell
git add flow_mlops.py nodered/flows.json reports/tp7_synthese.md
git commit -m "auto: workflow Prefect et flux Node-RED"
```

Écris `reports/tp7_synthese.md` : tableau Prefect / Node-RED / CI (GitHub Actions) sur : déclencheur, qui modifie, échec, versionnage, type de tâche.

**Captures**
- TP7-01 : tableau de bord Prefect avec une exécution Completed et une Failed (vert et rouge dans Runs).
- TP7-02 : détail de l'exécution échouée : tâche `valider` rouge, message `R2 0.888 < seuil 0.97`.
- TP7-03 : onglet Deployments avec la prochaine exécution planifiée (lundi 6 h).
- TP7-04 : terminal du worker pendant l'exécution déclenchée.
- TP7-05 : Node-RED flux 1 après le clic (barre Debug).
- TP7-06 : Node-RED flux 2 en fonctionnement normal.
- TP7-07 : Node-RED flux 2 pendant la panne.
- TP7-08 : `reports/alertes.log`.
- TP7-09 : `git log --oneline` avec le commit `auto: workflow Prefect et flux Node-RED`.

### Brouillons de réponses

1. **Rôles** : Prefect orchestre et surveille des traitements Python récurrents (ordre, réessais, planning, journaux). Node-RED relie des événements (bouton, minuterie, erreur) à des actions sans code. Une chaîne CI valide le **code** à chaque modification (tests, qualité), pas les données.
2. **Échec à 6 h lundi** : l'équipe le sait par une notification (à brancher : e-mail, Slack, ou un flux Node-RED qui interroge l'API Prefect) ; elle trouve l'exécution rouge, la tâche fautive (`valider`) et le message `R2 … < seuil … : modele refuse`. Aucun modèle n'a été promu.
3. **Réessais** : le pipeline peut échouer pour une raison passagère (fichier verrouillé, réseau) : réessayer a du sens. La validation échoue pour une raison de fond (le modèle est mauvais) : un réessai donnerait le même résultat, il vaut mieux s'arrêter et alerter.
4. **Risques du bouton** : n'importe qui relance un entraînement (coût de calcul, remplacement du modèle, abus). Protections : authentification sur Node-RED, rôle limité, la règle de qualité qui bloque la promotion, une validation humaine avant la mise en production, journaux d'audit.
5. **« otherwise »** : en panne, le nœud http transmet aussi un message contenant le texte de l'erreur, qui tombait dans `otherwise` et s'affichait comme normal. Leçon : une surveillance doit tester le cas de panne, et on liste les cas valides au lieu d'un « sinon ». Chez moi la règle 2 est `≤ 0` et le catch traite la panne à part.
6. **Interface vs fichier versionné** : rapide et visuel, mais non relu, difficile à comparer, facile à changer sans trace. L'export JSON règle le versionnage du flux, mais pas les secrets, les droits d'accès, les tests ni qui a déployé quoi.
7. **Autres déclencheurs** : l'arrivée de nouvelles données (un nouveau `prix.csv.dvc`), ou une dérive détectée (l'erreur du modèle en production dépasse un seuil). On la détecte en comparant les prédictions aux prix réels, ou la distribution des entrées à celle de l'entraînement.
