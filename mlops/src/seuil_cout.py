"""Defi 2 (adapte au smart pricing) : le facteur de prix qui coute le moins cher.

Fixer un prix trop bas fait perdre de la marge ; fixer un prix trop haut fait perdre
des ventes. Les deux erreurs ne coutent pas pareil. On cherche le coefficient k tel que
prix_recommande = k x prix_predit minimise le cout total sur le jeu de test.
"""
import joblib
import numpy as np
import pandas as pd

from config import CIBLE, VARIABLES

COUT_SOUS_ESTIMATION = 1.0     # prix trop bas  : 1,00 EUR perdu par EUR d'ecart (marge manquee)
COUT_SUR_ESTIMATION = 2.5      # prix trop haut : 2,50 EUR perdus par EUR d'ecart (vente perdue)

te = pd.read_csv("donnees/prepare/test.csv")
m = joblib.load("models/model.pkl")
pred = m.predict(te[VARIABLES])
reel = te[CIBLE].to_numpy()


def cout(k):
    ecart = pred * k - reel                                    # > 0 : prix trop haut
    return float(np.where(ecart > 0, COUT_SUR_ESTIMATION * ecart, -COUT_SOUS_ESTIMATION * ecart).sum())


base = cout(1.0)
print(f"coefficient 1.000 : cout {base:,.0f} EUR")
ks = np.arange(0.80, 1.201, 0.005)
meilleur = min(ks, key=cout)
c = cout(meilleur)
print(f"meilleur coefficient : {meilleur:.3f} -> cout {c:,.0f} EUR")
print(f"economie : {base - c:,.0f} EUR ({(base - c) / base:.1%}) sur {len(te)} commandes")
