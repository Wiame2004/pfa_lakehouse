# TP 11 - Bilan
Parcours mobile : React Native (Expo)      Appareil : navigateur / emulateur / telephone

## Contrat
| Champ envoye | Type | Bornes | | Champ renvoye | Type |
|---|---|---|---|---|---|
| product | texte | 8 produits du catalogue | | prix | nombre |
| country | texte | 2 a 60 caracteres | | version_modele | texte |
| quantity | entier | 1 a 100 | | id_requete | texte |
| month | entier | 1 a 12 | | | |
| dayofweek | entier | 0 a 6 | | | |

## Flask et Django
| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Laptop, France, 2, 11, 2 | 1662.03 | 1662.03 | 1662.03 |
| quantite = -5 | 1657.26 (accepte !) | refuse | refuse par le formulaire |
| API arretee | (sans objet) | (sans objet) | "Service de prediction indisponible, reessayez plus tard." |

## Plan de tests
| # | Test | Message attendu | Obtenu | Capture |
|---|---|---|---|---|
| 1 | cas du cours | prix 1662.03, version, reference | | |
| 2 | quantite = -5 | Donnees saisies invalides. | | |
| 3 | mauvaise cle | Application non autorisee. | | |
| 4 | conteneur arrete | Pas de connexion / Service indisponible | | |
| 5 | API muette | Le service ne repond pas, reessayez. | | |
| 6 | sans CORS (web) | Pas de connexion au service. | | |
| 7 | Django, quantite -5 | refuse, aucune ligne dans le journal | | |
| 8 | mode avion (tel.) | Pas de connexion au service. | | |

## Trace
Reference application : ........  Reference Django : ........  Lignes du journal : ....
