# TP 10 - Bilan
| Attaque | Brouillon (resultat) | API securisee (resultat) | Bonne pratique |
|---|---|---|---|
| 1 ecoute reseau (espion.py) | cle visible en clair | contenu chiffre (TLS) | HTTPS |
| 2 cle devinee (deviner_cle.py) | cle "admin" trouvee | 401 partout | cle forte, secrete |
| 3 entrees piegees | 500 + trace ou valeurs absurdes acceptees | 422 | validation du schema |
| 4 inondation | 100 x 200 | 200 puis 429 | limite de debit |
| 5 erreur provoquee | trace interne | message court | pas de details |
Conteneur : mauvais (cle dans l'image, root) / bon (cle a l'execution, USER app).
