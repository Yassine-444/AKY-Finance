from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Facture(models.Model):
    """Factures clients"""
    STATUS_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('envoyee', 'Envoyée'),
        ('payee', 'Payée'),
        ('impayee', 'Impayée'),
        ('annulee', 'Annulée'),
    ]
    
    TYPE_CHOICES = [
        ('acompte', 'Acompte'),
        ('solde', 'Solde'),
        ('avoir', 'Avoir'),
        ('standard', 'Standard'),
    ]
    
    numero = models.CharField(max_length=50, unique=True, db_index=True)
    client = models.ForeignKey('core.Client', on_delete=models.PROTECT, related_name='factures')
    date_emission = models.DateField(default=timezone.now, db_index=True)
    date_echeance = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='brouillon')
    type_facture = models.CharField(max_length=20, choices=TYPE_CHOICES, default='standard')
    
    # Montants
    montant_ht = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    taux_tva = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)  # Taux TVA par défaut
    montant_tva = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_ttc = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    montant_paye = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Informations additionnelles
    notes = models.TextField(blank=True)
    conditions_paiement = models.CharField(max_length=200, blank=True)
    
    # Métadonnées
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='factures_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'factures'
        ordering = ['-date_emission', '-numero']
        indexes = [
            models.Index(fields=['date_emission', 'statut']),
            models.Index(fields=['client', 'statut']),
        ]
    
    def __str__(self):
        return f"Facture {self.numero} - {self.client}"
    
    def save(self, *args, **kwargs):
        # Calcul automatique de la TVA et TTC
        self.montant_tva = (self.montant_ht * self.taux_tva) / 100
        self.montant_ttc = self.montant_ht + self.montant_tva
        super().save(*args, **kwargs)
    
    @property
    def montant_restant(self):
        """Montant restant à payer"""
        return self.montant_ttc - self.montant_paye
    
    @property
    def est_payee(self):
        """Vérifie si la facture est entièrement payée"""
        return self.montant_paye >= self.montant_ttc


class LigneFacture(models.Model):
    """Lignes de détail d'une facture"""
    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name='lignes')
    description = models.CharField(max_length=255)
    quantite = models.DecimalField(max_digits=10, decimal_places=2, default=1, validators=[MinValueValidator(0)])
    prix_unitaire_ht = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    taux_tva = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    montant_ht = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    ordre = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'lignes_facture'
        ordering = ['ordre', 'id']
    
    def __str__(self):
        return f"{self.facture.numero} - {self.description}"
    
    def save(self, *args, **kwargs):
        # Calcul automatique du montant HT
        self.montant_ht = self.quantite * self.prix_unitaire_ht
        super().save(*args, **kwargs)


class Paiement(models.Model):
    """Paiements reçus pour les factures"""
    MODE_CHOICES = [
        ('especes', 'Espèces'),
        ('cheque', 'Chèque'),
        ('virement', 'Virement'),
        ('carte', 'Carte bancaire'),
        ('autre', 'Autre'),
    ]
    
    facture = models.ForeignKey(Facture, on_delete=models.PROTECT, related_name='paiements')
    date_paiement = models.DateField(default=timezone.now, db_index=True)
    montant = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    mode_paiement = models.CharField(max_length=20, choices=MODE_CHOICES, default='virement')
    reference = models.CharField(max_length=100, blank=True)  # Numéro de chèque, référence virement, etc.
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='paiements_created')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'paiements'
        ordering = ['-date_paiement', '-created_at']
        indexes = [
            models.Index(fields=['date_paiement', 'facture']),
        ]
    
    def __str__(self):
        return f"Paiement {self.montant}€ - {self.facture.numero}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Mettre à jour le montant payé de la facture
        facture = self.facture
        facture.montant_paye = facture.paiements.aggregate(
            total=models.Sum('montant')
        )['total'] or 0
        
        # Mettre à jour le statut si nécessaire
        if facture.montant_paye >= facture.montant_ttc:
            facture.statut = 'payee'
        elif facture.montant_paye > 0:
            facture.statut = 'impayee'
        
        facture.save()


class Devis(models.Model):
    """Devis clients"""
    STATUS_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('envoye', 'Envoyé'),
        ('accepte', 'Accepté'),
        ('refuse', 'Refusé'),
        ('expire', 'Expiré'),
    ]
    
    numero = models.CharField(max_length=50, unique=True, db_index=True)
    client = models.ForeignKey('core.Client', on_delete=models.PROTECT, related_name='devis')
    date_emission = models.DateField(default=timezone.now)
    date_validite = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='brouillon')
    
    # Montants
    montant_ht = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    taux_tva = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    montant_tva = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_ttc = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    
    notes = models.TextField(blank=True)
    conditions = models.TextField(blank=True)
    
    created_by = models.ForeignKey('core.User', null=True, on_delete=models.SET_NULL, related_name='devis_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'devis'
        ordering = ['-date_emission', '-numero']
    
    def __str__(self):
        return f"Devis {self.numero} - {self.client}"
    
    def save(self, *args, **kwargs):
        self.montant_tva = (self.montant_ht * self.taux_tva) / 100
        self.montant_ttc = self.montant_ht + self.montant_tva
        super().save(*args, **kwargs)
