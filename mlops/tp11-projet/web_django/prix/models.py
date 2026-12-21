from django.db import models


class Verification(models.Model):                 # une ligne par demande de prix : l'historique du site
    date = models.DateTimeField(auto_now_add=True)
    product = models.CharField(max_length=30)
    country = models.CharField(max_length=60)
    quantity = models.IntegerField()
    month = models.IntegerField()
    dayofweek = models.IntegerField()
    prix = models.FloatField()
    version_modele = models.CharField(max_length=20)
    id_requete = models.CharField(max_length=20)   # reference qui relie la ligne au journal de l'API

    def __str__(self):
        return f"{self.product} x{self.quantity} -> {self.prix} EUR ({self.id_requete})"
