"""Defi 1 : mesure le poids du modele et sa latence de prediction."""
import json
import os
import statistics
import time

import joblib
import pandas as pd
import yaml

from config import VARIABLES

m = joblib.load("models/model.pkl")
X = pd.read_csv("donnees/prepare/test.csv")[VARIABLES]
taille = os.path.getsize("models/model.pkl") / 1e6                  # taille en Mo
m.predict(X)                                                        # premier appel : chauffe
t = []
for _ in range(20):                                                 # 20 mesures, on garde la mediane
    d = time.perf_counter(); m.predict(X); t.append((time.perf_counter() - d) * 1000)
latence = statistics.median(t)
json.dump({"taille_mo": round(taille, 2), "latence_ms": round(latence, 1)},
          open("reports/mesures.json", "w"), indent=2)
print(f"taille : {taille:.2f} Mo | latence : {latence:.1f} ms pour {len(X)} lignes")

c = yaml.safe_load(open("params.yaml"))["defi"]
ok_t, ok_l = taille <= c["taille_max_mo"], latence <= c["latence_max_ms"]
print(f"contrainte taille   <= {c['taille_max_mo']} Mo : {'OK' if ok_t else 'ECHEC'}")
print(f"contrainte latence  <= {c['latence_max_ms']} ms : {'OK' if ok_l else 'ECHEC'}")
