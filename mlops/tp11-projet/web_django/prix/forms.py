from django import forms

PRODUITS = ["Headphones", "Keyboard", "Laptop", "Monitor", "Mouse", "Printer", "Smartphone", "Tablet"]


class CommandeForm(forms.Form):                   # le formulaire controle les bornes AVANT tout appel
    product = forms.ChoiceField(choices=[(p, p) for p in PRODUITS], initial="Laptop", label="Produit")
    country = forms.CharField(min_length=2, max_length=60, initial="France", label="Pays")
    quantity = forms.IntegerField(min_value=1, max_value=100, initial=2, label="Quantite")
    month = forms.IntegerField(min_value=1, max_value=12, initial=11, label="Mois")
    dayofweek = forms.IntegerField(min_value=0, max_value=6, initial=2, label="Jour (0 = lundi)")
