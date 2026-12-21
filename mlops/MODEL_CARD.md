# Fiche modele - prix-smart-pricing (foret du TP 3)

## Usage prevu
Proposer un prix de vente a partir du produit, du pays, de la quantite, du mois et du jour. Un humain valide les prix hors norme.

## Usages exclus
Fixer un prix individuel sans controle humain pour un client donne. Toute decision qui discrimine selon le pays d'un client sans justification commerciale.

## Donnees
prix.csv, 5 000 lignes exportees de la couche Gold (fact_orders), version DVC du TP 4. Prix moyen 373 EUR.

## Performances (test, 1 250 commandes)
R2 0.9893 - MAE 23.9 EUR - RMSE 41.95 EUR.

## Explicabilite
SHAP (TreeExplainer) par decision, regroupe par variable ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : produit (de tres loin), puis quantite, mois, jour. Le pays pese tres peu.

## Equite (groupe A/B fictif du TP)
Erreur absolue moyenne : A 23.6 EUR ; B 24.2 EUR. Biais : A +0.75 EUR ; B -0.09 EUR. Pas d'ecart notable mesure.

## Alternatives interpretables mesurees
Lineaire sur log(prix) : R2 0.9913. EBM : R2 0.9855. Arbre de profondeur 4 : R2 0.9866.

## Limites connues
A COMPLETER : le modele ne connait que 8 produits et 5 quantites (1 a 5) ; il extrapole mal au-dela. Les donnees sont
simulees (Gold du PFA) ; le produit explique ~98 % du prix, donc les autres variables ont peu de marge d'explication.
Verifier aussi : dependance au mois (saisonnalite), absence de variable connue seulement apres la vente.

## Revue
Auteurs : ... - revue prevue dans 6 mois.
