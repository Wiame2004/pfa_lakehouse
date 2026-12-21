from django.contrib import admin

from .models import Verification


@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display = ("date", "product", "country", "quantity", "prix", "version_modele", "id_requete")
    list_filter = ("product", "version_modele")
