from xai_commun import CAS, m

p = lambda d: float(m.predict(d)[0])
print("situation reelle                 : prix =", round(p(CAS), 1), "EUR")
mois = {k: p(CAS.assign(month=k)) for k in range(1, 13)}
mm = min(mois, key=mois.get)
print(f"meme commande au mois {mm:2d}          : prix =", round(mois[mm], 1), "EUR")
print("meme commande, quantite 5        : prix =", round(p(CAS.assign(quantity=5)), 1), "EUR")
print(f"quantite 5 ET mois {mm:2d}            : prix =", round(p(CAS.assign(quantity=5, month=mm)), 1), "EUR")
print("meme commande pour un Monitor    : prix =", round(p(CAS.assign(product="Monitor")), 1), "EUR")
for q in range(2, 6):                                                  # quelle quantite pour passer sous 1 600 EUR ?
    if p(CAS.assign(quantity=q)) < 1600:
        print(f"prix < 1600 EUR des la quantite {q} : prix =", round(p(CAS.assign(quantity=q)), 1), "EUR")
        break
