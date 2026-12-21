# Lot 4 - TP9 (Docker + Kubernetes), TP10 (API securisee), TP11 (CORS, Flask/Django, mobile)

Adaptation Smart pricing : le cas du cours Mme Benali (0.8899) devient
**Laptop, France, quantite 2, mois 11, jour 2 -> 1662.03 EUR**. Ce chiffre est ton point de controle partout.

## Ce qui a ete teste et ce qui ne l'a PAS ete
| Partie | Teste ici ? |
|---|---|
| API TP9, TP10, TP11 (uvicorn), pytest (8 tests OK), charge, attaques, HTTPS, 429, CORS | OUI, resultats ci-dessous |
| Flask v1/v2, Django (formulaire, base, admin, panne API), couche service Node (5 cas) | OUI |
| Dockerfile, docker run, kind, deployment.yaml / service.yaml, rollout | **NON** (pas de Docker ici). Ecrits avec soin. Si une commande echoue, colle-moi le message exact. |
| Appli Expo sur ecran / telephone (App.js) | **NON** (la couche service, elle, est testee) |

## 0. Preparation (une fois, dans mlops, venv active)
    .\preparer_lot4.ps1
Copie `models\model.pkl` dans prix-api, tp10-api, tp11-projet\api (ignore par Git, 19 Mo) et ecrit les `requirements.txt`
avec **tes** versions de scikit-learn, pandas, numpy... (sinon le modele charge dans Docker avec d'autres versions peut echouer).
Prerequis : Docker Desktop lance, `kind`, `kubectl`, Node.js (pour TP11). Verifie : `docker version`, `kind version`, `kubectl version --client`, `node -v`.

---
## TP9 - Docker puis Kubernetes (dossier prix-api)
### A. Image Docker
    cd prix-api
    uvicorn api.main:app --port 8000          # test sans Docker, 2e terminal :
    curl.exe http://localhost:8000/health
    python -c "import requests;print(requests.post('http://localhost:8000/predict',json={'product':'Laptop','country':'France','quantity':2,'month':11,'dayofweek':2}).json())"
Attendu : `{'prix': 1662.03, 'version': '1.0', 'hote': '...'}`. Arrete uvicorn (Ctrl+C), puis :
    docker build -t prix-api:1.0 .
    docker images prix-api
    docker run -d --name prix -p 8000:8000 prix-api:1.0
    docker logs prix
    (meme appel que ci-dessus -> 1662.03, "hote" = identifiant du conteneur)
    docker rm -f prix
Montre aussi `Dockerfile.mauvais` (COPY . . avant pip) : modifie une ligne de api/main.py, rebuild les deux, compare
"Using cache" : le bon Dockerfile ne refait pas pip install.
### B. Kubernetes (kind)
    kind create cluster --name tp-mlops
    kubectl cluster-info --context kind-tp-mlops
    kind load docker-image prix-api:1.0 --name tp-mlops
    kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
    kubectl get pods -o wide                     # 2 pods Running, 1/1 READY
    kubectl get deployments,services
    kubectl port-forward service/prix-api 8080:80    # 2e terminal ; puis appel sur http://localhost:8080/predict
    kubectl run client --rm -it --image=prix-api:1.0 --image-pull-policy=Never -- python /app/api/client.py 10
(le client tourne DANS le cluster et appelle http://prix-api : il affiche les pods qui repondent)
### C. Experiences (captures a chaque fois)
1. Scale : `kubectl scale deployment prix-api --replicas=4` -> `kubectl get pods`
2. Panne : `kubectl delete pod <un nom>` -> un nouveau pod apparait, le client ne perd presque rien
3. Mise a jour sans coupure : change `VERSION = "2.0"` dans api/main.py, `docker build -t prix-api:2.0 .`,
   `kind load docker-image prix-api:2.0 --name tp-mlops`, `kubectl set image deployment/prix-api api=prix-api:2.0`,
   `kubectl rollout status deployment/prix-api` (client lance en parallele : v1.0 puis v2.0, **0 erreur**)
4. Version cassee : mets un mauvais chemin de modele (`models/modele_absent.pkl`), build `prix-api:2.1`, load, set image :
   les nouveaux pods ne deviennent jamais Ready, les anciens continuent a repondre (readinessProbe). Retour : `kubectl rollout undo deployment/prix-api`
5. Nettoyage : `kubectl delete -f k8s/` ; `kind delete cluster --name tp-mlops`
### Captures TP9
TP9-01 `docker images` ; 02 curl 1662.03 en conteneur ; 03 `docker logs` ; 04 `kubectl get pods -o wide` (2 pods) ;
05 sortie du client (repartition par pod) ; 06 scale 4 ; 07 pod supprime puis recree ; 08 rollout 2.0 (versions melangees puis v2.0) ;
09 rollout 2.1 bloque (pods non Ready) ; 10 `rollout undo`.
### Reponses (brouillon, reformule-les)
- *Pourquoi charger le modele une seule fois ?* Le chargement coute des centaines de ms (modele 19 Mo) ; au demarrage il est fait 1 fois, chaque requete ne fait que predire.
- *Pourquoi requirements avec versions exactes ?* Un modele pickle n'est garanti que dans la version de scikit-learn qui l'a produit.
- *Role du Service ?* Adresse stable (`http://prix-api`) qui repartit le trafic entre les pods par l'etiquette `app: prix-api`, meme quand les pods changent.
- *readinessProbe ?* Pas de trafic vers un pod tant que `/health` ne repond pas : c'est ce qui sauve le rollout 2.1.
- *requests vs limits ?* requests = reserve garantie pour le placement (0,1 coeur, 256 Mo) ; limits = plafond (0,5 coeur, 512 Mo).
- *preStop sleep 5 ?* Laisse 5 s pour finir les requetes en cours et sortir le pod du Service avant l'arret.

---
## TP10 - API securisee (dossier tp10-api)
### Resultats mesures ici (a comparer avec les tiens)
| Mesure | Resultat |
|---|---|
| tests/test_api.py | 8 passed (cas du cours = 1662.03, 7 entrees refusees en 422) |
| Charge 200 requetes, 10 en parallele, modele charge 1 fois | 25 req/s, mediane 390 ms |
| Meme charge, modele recharge a chaque requete (`main_lent`) | 7 req/s, mediane 1338 ms (3,5x plus lent) |
| Flask vs FastAPI, `quantity="abc"` | Flask : 500 (plantage) ; FastAPI : 422 (refus propre) |
(ta machine donnera d'autres chiffres, c'est normal : compare les rapports.)
### Parcours
    cd tp10-api
    # 1) Flask vs FastAPI
    flask --app flask_app run --port 5001      /     uvicorn fastapi_app:app --port 8001
    python appel.py POST http://localhost:5001/predict quantity=abc      # puis 8001
    # 2) API finale + tests + charge
    $env:API_KEY="n-importe-quoi-ici"  (pour main.py non securisee, inutile)
    uvicorn api.main:app --port 8000
    python -m pytest tests -v
    python tests/charge.py
    uvicorn api.main_lent:app --port 8000   ->  python tests/charge.py        # le contraste
    # 3) Brouillon vulnerable + attaques (dans cet ordre)
    uvicorn api.brouillon:app --port 8000
    python attaques/espion.py http://localhost:8000          # la cle apparait en clair
    python attaques/deviner_cle.py                           # cle "admin" trouvee
    python attaques/entrees_piegees.py http://localhost:8000 # 500 + traces, valeurs absurdes (quantite -5 acceptee)
    python attaques/provoquer_erreur.py                      # trace interne
    (regarde le terminal de l'API : la cle est ecrite dans le journal)
    # 4) API securisee en HTTPS
    python certificats.py
    $env:API_KEY="cle-forte-" + [guid]::NewGuid().ToString("N")
    uvicorn api.main_securisee:app --port 8443 --ssl-keyfile certs/serveur.key --ssl-certfile certs/serveur.pem
    python attaques/espion.py https://localhost:8443         # octets chiffres, cle invisible
    python attaques/deviner_cle.py https://localhost:8443    # 401 partout
    python attaques/entrees_piegees.py https://localhost:8443 $env:API_KEY   # 422 partout (sauf "injection" = simple texte inoffensif : 200)
    python attaques/inonder.py https://localhost:8443 $env:API_KEY 100      # 200 puis 429
    python attaques/provoquer_erreur.py https://localhost:8443 $env:API_KEY # message court
    # 5) Conteneurs
    docker build -t prix-securise:good .      docker build -f Dockerfile.mauvais -t prix-securise:bad .
    docker history prix-securise:bad          docker inspect prix-securise:bad  (ENV API_KEY=admin visible !)
    docker run -d -p 8000:8000 -e API_KEY=cle-forte-123 prix-securise:good
    docker exec <conteneur> whoami             # app (et root pour :bad)
Attention : une fois les certs crees, `appel.py` et les attaques utilisent `certs/client.pem` automatiquement.
Les 8 pratiques corrigees (voir `bilan-tp10.md`) : HTTPS, cle forte, cle hors du code (variable d'environnement),
schema strict (Pydantic, `extra="forbid"`, bornes), limite de debit (429), erreurs sobres, utilisateur non root, aucun secret dans le journal/l'image.
### Captures TP10
TP10-01 Flask 500 vs FastAPI 422 ; 02 pytest 8 passed ; 03 charge normale vs lente ; 04 espion HTTP (cle visible) ;
05 deviner_cle (admin trouvee) ; 06 entrees piegees sur le brouillon ; 07 espion HTTPS ; 08 deviner_cle 401 ;
09 entrees piegees 422 ; 10 inonder 429 ; 11 docker history/inspect (cle visible) ; 12 `whoami` ; 13 bilan-tp10.md rempli.
### Reponses (brouillon)
- *Pourquoi FastAPI plutot que Flask ?* Schema d'entree declare (Pydantic) : mauvaises entrees refusees en 422 avant le modele ; documentation /docs automatique ; Flask laisse passer `"abc"` jusqu'au modele (500).
- *Pourquoi une cle dans `.env` et pas dans le code ?* Le code finit dans Git/images ; la cle doit rester hors du depot et changeable sans rebuild.
- *Pourquoi `secrets.compare_digest` ?* Comparaison a temps constant : on ne peut pas deviner la cle caractere par caractere en mesurant les temps de reponse.
- *Pourquoi la limite de debit ?* Elle freine devinettes de cle et saturation (60/min/cle puis 429).
- *Pourquoi `USER app` ?* Si l'API est compromise, l'attaquant n'est pas root dans le conteneur.
- *Pourquoi la quantite est bornee a 100 alors que le jeu va de 1 a 5 ?* Une quantite hors de ce que le modele a vu = extrapolation sans valeur ; on borne large mais fini (honnete : on pourrait resserrer a 1-5).
- *Limite honnete :* le texte "injection" passe (200) car `country` est juste une valeur categorielle ; le modele l'ignore (OneHot handle_unknown). Aucun SQL n'est execute.

---
## TP11 - CORS, Flask, Django, application mobile (dossier tp11-projet)
Parcours mobile choisi : **React Native (Expo)**, car Node est testable ; Flutter demande le SDK Flutter + Dart (meme couche service a reecrire en Dart avec `.timeout()`). Dis-moi si ton prof impose Flutter.
### 1. API avec CORS
    cd tp11-projet\api
    Copy-Item .env.exemple .env          # contient API_KEY=cle-app-mobile-tp11 et ORIGINES_WEB (8081, 8082)
    (charge .env : Get-Content .env | % { $k,$v=$_ -split '=',2; Set-Item "env:$k" $v })
    uvicorn api.main:app --port 8000
    cd .. ; python verifier_cors.py
Attendu (mesure) : 8081 AUTORISE, 8082 AUTORISE, 8090 REFUSE (400), site-pirate REFUSE.
Si une nouvelle page tourne sur 8090 : ajouter `http://localhost:8090` dans ORIGINES_WEB **dans .env de l'API**, redemarrer l'API (jamais cote application).
### 2. Flask (modele dans le site)
    $env:VERSION_SITE="1"; flask --app web_flask/app run --port 5000     # v1 : aucun controle
    $env:VERSION_SITE="2"; flask --app web_flask/app run --port 5000     # v2 : bornes
Mesure : v1 quantite -5 -> prix **1657.26** (le modele ne proteste pas) ; v2 -> "quantity doit etre entre 1 et 100."
### 3. Django (appelle l'API)
    cd web_django ; python manage.py migrate ; python manage.py createsuperuser ; python manage.py runserver 8080
Mesures : cas du cours 1662.03 + reference ; quantite -5 refusee par le formulaire (aucun appel, aucune ligne en base) ;
API arretee -> "Service de prediction indisponible, reessayez plus tard." ; chaque demande = 1 ligne dans /admin/ avec `id_requete`.
### 4. Application mobile
    cd app_mobile ; npm install
    # couche service sans ecran (4e terminal : python muet.py)
    node --no-warnings essai.mjs
Mesure ici :
    1. cas du cours -> prix=1662.03 version=1.0.0 ref=...   (~100 ms)
    2. quantite -5  -> "Donnees saisies invalides."
    3. mauvaise cle -> "Application non autorisee."
    4. API arretee  -> "Pas de connexion au service."
    5. API muette   -> "Le service ne repond pas, reessayez."  (3004 ms)
Puis l'ecran : `npm run web` (http://localhost:8081). Les 4 etats : saisie, attente (bouton grise), resultat, erreur.
Emulateur Android : `src/config.js` -> `http://10.0.2.2:8000` ; vrai telephone : `http://IP_DU_POSTE:8000` (+ ajouter l'origine si web).
Si l'ecran Expo ne demarre pas, c'est ma partie non testee : colle-moi l'erreur.
### 5. Conteneur, trace, plan de tests
    docker build -t prix-api:tp11 api
    docker run -d --name prix-tp11 -p 8000:8000 --env-file api/.env prix-api:tp11
(les applications ne changent pas : meme URL.) Trace : note `id_requete` affiche par l'appli, retrouve-le dans `docker logs prix-tp11` ;
meme chose avec la reference Django et la ligne /admin/. Joue ensuite les 8 tests de `bilan-tp11.md`
(test 6 : relancer le conteneur sans `-e ORIGINES_WEB` -> erreur CORS dans la console F12 ; ici `docker logs` montre `OPTIONS ... 400` et "origines web autorisees (CORS) : AUCUNE").
Fin : `git add tp11-projet README.md ...` puis `git status --short | Select-String 'env|sqlite'` ne doit rien afficher.
### Captures TP11
TP11-01 verifier_cors.py ; 02 Flask v1 quantite -5 ; 03 Flask v2 refus ; 04 Django cas du cours ; 05 Django -5 ; 06 Django API arretee ;
07 admin Django (historique) ; 08 essai.mjs (5 cas) ; 09-12 ecran mobile : 4 etats ; 13 trace id_requete (appli / docker logs / admin) ;
14-21 plan de tests (une capture par ligne) ; 22 erreur CORS en console F12 ; 23 git status propre.
### Reponses (brouillon)
1. *Pourquoi -5 donne un prix ?* Un modele predit toujours : il ne sait pas qu'une quantite negative est absurde. On controle donc aux bords : formulaire (Django), Flask v2, schema Pydantic de l'API, et l'appli.
2. *Flask (model.pkl dans le site) vs Django (appelle l'API) pour une nouvelle version ?* Flask : redeployer chaque site avec le nouveau fichier. Django : on remplace le modele une fois dans l'API, tous les clients en profitent ; contrepartie : dependance reseau (panne -> message clair).
3. *Django :* models.py = tables (Verification) ; forms.py = champs et bornes ; views.py = logique (appel API, enregistrement) ; urls.py = routes ; admin.py = interface d'historique. La base garde la demande saisie et la date, cote site ; le journal de l'API ne garde que reference, version, prix, duree, sans donnees saisies.
4. *CORS :* seul un navigateur applique la politique "meme origine" ; Django appelle l'API de serveur a serveur et un telephone n'est pas un navigateur. Port 8090 : l'ajouter a ORIGINES_WEB et redemarrer l'API.
5. *localhost de l'emulateur Android* = l'emulateur lui-meme ; 10.0.2.2 = le poste hote. Dans Chrome (web) 10.0.2.2 n'existe pas ; vrai telephone : IP du poste sur le wifi.
6. *Tester la couche service avant l'ecran :* on isole la communication ; sans delai d'attente, le cas 5 figerait l'ecran indefiniment.
7. *4 etats :* saisie, attente, resultat, erreur ; bouton desactive pendant l'appel pour eviter les doubles envois.
8. *uvicorn -> conteneur sans toucher aux applis :* le contrat (URL, `/v1/predict`, JSON, en-tete) ne change pas.
9. *Cle dans l'appli mobile :* elle n'est secrete que cote serveur (Django lit .env). Dans une appli publique elle est extractible : prevoir connexion par utilisateur, jetons a duree courte, cle par appareil/revocable.
10. *HTTP en clair :* mettre l'API en HTTPS (certificat valide) et retirer l'autorisation du trafic non chiffre dans l'application.
