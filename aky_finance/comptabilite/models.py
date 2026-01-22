from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Compte(models.Model):
    """Plan comptable - Comptes généraux"""
    TYPE_CHOICES = [
        ('actif', 'Actif'),
        ('passif', 'Passif'),
        ('produit', 'Produit'),
        ('charge', 'Charge'),
    ]
    
    numero = models.CharField(max_length=10, unique=True, db_index=True)
    libelle = models.CharField(max_length=200)
    type_compte = models.CharField(max_length=20, choices=TYPE_CHOICES)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='children')
    solde_initial = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'comptes'
        ordering = ['numero']
        verbose_name = 'Compte'
        verbose_name_plural = 'Comptes'
    
    def __str__(self):
        return f"{self.numero} - {self.libelle}"


class Ecriture(models.Model):
    """Écritures comptables - Journal général"""
    TYPE_CHOICES = [
        ('debit', 'Débit'),
        ('credit', 'Crédit'),
    ]
    
    date = models.DateField(default=timezone.now, db_index=True)
    compte = models.ForeignKey(Compte, on_delete=models.PROTECT, related_name='ecritures')
    libelle = models.CharField(max_length=200)
    montant = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    type_ecriture = models.CharField(max_length=10, choices=TYPE_CHOICES)
    piece_jointe = models.CharField(max_length=100, blank=True)  # Référence pièce comptable
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='ecritures_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ecritures'
        ordering = ['-date', '-created_at']
        indexes = [
            models.Index(fields=['date', 'compte']),
            models.Index(fields=['type_ecriture']),
        ]
    
    def __str__(self):
        return f"{self.date} - {self.compte.numero} - {self.libelle}"


class Journal(models.Model):
    """Journal comptable - Regroupe les écritures"""
    TYPE_CHOICES = [
        ('achat', 'Achats'),
        ('vente', 'Ventes'),
        ('banque', 'Banque'),
        ('caisse', 'Caisse'),
        ('od', 'Opérations Diverses'),
    ]
    
    code = models.CharField(max_length=10, unique=True)
    libelle = models.CharField(max_length=100)
    type_journal = models.CharField(max_length=20, choices=TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'journaux'
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.libelle}"


class Exercice(models.Model):
    """Exercice comptable"""
    STATUS_CHOICES = [
        ('ouvert', 'Ouvert'),
        ('cloture', 'Clôturé'),
    ]
    
    annee = models.IntegerField(unique=True)
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ouvert')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'exercices'
        ordering = ['-annee']
    
    def __str__(self):
        return f"Exercice {self.annee}"
