from django.contrib import admin
from .models import Compte, Ecriture, Journal, Exercice


@admin.register(Compte)
class CompteAdmin(admin.ModelAdmin):
    list_display = ['numero', 'libelle', 'type_compte', 'solde_initial', 'parent']
    list_filter = ['type_compte']
    search_fields = ['numero', 'libelle']
    ordering = ['numero']


@admin.register(Ecriture)
class EcritureAdmin(admin.ModelAdmin):
    list_display = ['date', 'compte', 'libelle', 'montant', 'type_ecriture', 'created_by']
    list_filter = ['type_ecriture', 'date', 'compte']
    search_fields = ['libelle', 'compte__numero', 'compte__libelle']
    date_hierarchy = 'date'
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Journal)
class JournalAdmin(admin.ModelAdmin):
    list_display = ['code', 'libelle', 'type_journal']
    list_filter = ['type_journal']
    search_fields = ['code', 'libelle']


@admin.register(Exercice)
class ExerciceAdmin(admin.ModelAdmin):
    list_display = ['annee', 'date_debut', 'date_fin', 'statut']
    list_filter = ['statut']
    search_fields = ['annee']
