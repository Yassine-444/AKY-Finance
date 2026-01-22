from django.contrib import admin
from .models import Facture, LigneFacture, Paiement, Devis


@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ['numero', 'client', 'date_emission', 'montant_ttc', 'statut', 'montant_restant']
    list_filter = ['statut', 'type_facture', 'date_emission']
    search_fields = ['numero', 'client__nom', 'client__prenom']
    readonly_fields = ['montant_tva', 'montant_ttc', 'created_at', 'updated_at']
    date_hierarchy = 'date_emission'


@admin.register(LigneFacture)
class LigneFactureAdmin(admin.ModelAdmin):
    list_display = ['facture', 'description', 'quantite', 'prix_unitaire_ht', 'montant_ht']
    list_filter = ['facture__statut']


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ['facture', 'date_paiement', 'montant', 'mode_paiement']
    list_filter = ['mode_paiement', 'date_paiement']
    date_hierarchy = 'date_paiement'


@admin.register(Devis)
class DevisAdmin(admin.ModelAdmin):
    list_display = ['numero', 'client', 'date_emission', 'montant_ttc', 'statut']
    list_filter = ['statut', 'date_emission']
    search_fields = ['numero', 'client__nom', 'client__prenom']
