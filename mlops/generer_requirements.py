"""Ecrit un requirements.txt avec les versions EXACTES de votre environnement (celles qui ont entraine le modele).
Usage : python generer_requirements.py prix-api\requirements.txt [paquet_en_plus ...]"""
import sys
from importlib.metadata import PackageNotFoundError, version

sortie = sys.argv[1]
paquets = ["fastapi", "uvicorn", "scikit-learn", "pandas", "numpy", "joblib", "scipy"] + sys.argv[2:]
lignes = []
for p in paquets:
    try:
        lignes.append(f"{p}=={version(p)}")
    except PackageNotFoundError:
        print("absent de l'environnement :", p)
open(sortie, "w", newline="\n").write("\n".join(lignes) + "\n")
print(open(sortie).read())
