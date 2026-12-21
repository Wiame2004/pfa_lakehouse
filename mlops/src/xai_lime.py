import pandas as pd
from lime.lime_tabular import LimeTabularExplainer

from xai_commun import CAS, VARIABLES, Xtr, m

CATS = ["product", "country"]
noms = {c: sorted(Xtr[c].unique()) for c in CATS}                       # code -> libelle
code = lambda d: d.assign(**{c: d[c].map({v: i for i, v in enumerate(noms[c])}) for c in CATS})


def predire(a):                                                        # LIME envoie des nombres, on redonne du texte
    d = pd.DataFrame(a, columns=VARIABLES)
    for c in CATS:
        d[c] = d[c].astype(int).map(dict(enumerate(noms[c])))
    return m.predict(d)


def lime(graine):
    return LimeTabularExplainer(code(Xtr).values.astype(float), feature_names=VARIABLES, mode="regression",
                                categorical_features=[VARIABLES.index(c) for c in CATS],
                                categorical_names={VARIABLES.index(c): noms[c] for c in CATS}, random_state=graine)


x = code(CAS).values[0].astype(float)
print("regles :", [k for k, _ in lime(0).explain_instance(x, predire, num_features=5).as_list()])
for n in [500, 2000]:                                                  # taille du voisinage
    print(f"--- {n} voisins       product   month  quantity  dayofweek  country")
    for graine in range(5):                                            # 5 tirages : l'explication est-elle stable ?
        e = lime(graine).explain_instance(x, predire, num_features=5, num_samples=n).as_list()
        w = {v: next(val for k, val in e if v in k) for v in VARIABLES}
        print(f"graine {graine}        {w['product']:+9.1f} {w['month']:+8.1f} {w['quantity']:+8.1f} "
              f"{w['dayofweek']:+9.1f} {w['country']:+8.1f}")
