# TP 11 - Smart pricing : modele + API REST + applications web et mobile
## API (dossier api/, port 8000)
    cd api
    # charger .env (API_KEY, ORIGINES_WEB) dans l'environnement puis :
    uvicorn api.main:app --port 8000
ou dans un conteneur :
    docker build -t prix-api:tp11 api
    docker run -d --name prix-tp11 -p 8000:8000 --env-file api/.env prix-api:tp11
api/.env (non commite) contient API_KEY et ORIGINES_WEB (pages web autorisees, separees par des virgules).
Apres toute modification de .env : redemarrer l'API. Verification : python verifier_cors.py
## Applications web (depuis ce dossier)
    Flask  (modele dans le site) : flask --app web_flask/app run --port 5000
    Django (appelle l'API)       : cd web_django ; python manage.py migrate ; python manage.py runserver 8080
    Historique Django            : http://localhost:8080/admin/  (python manage.py createsuperuser)
## Application mobile
Parcours choisi : React Native (Expo) : app_mobile/
    cd app_mobile ; npm install ; npm run web     (port 8081)
Adresse et cle de l'API : src/config.js. Test sans ecran : node essai.mjs (+ python muet.py pour le cas 5).
## Contrat
POST /v1/predict, en-tete X-API-Key
envoi   : {product, country, quantity, month, dayofweek}
reponse : {prix, version_modele, id_requete}
Test : Laptop, France, 2, 11, 2 -> 1662.03
## Ports
8000 API   5000 Flask   8080 Django   8081 Expo web   8998 serveur muet
