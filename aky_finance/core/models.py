# core/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = [
        ('gerant', 'Gérant'),
        ('comptable', 'Comptable'),
        ('collaborateur', 'Collaborateur'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='collaborateur')
    phone = models.CharField(max_length=20, blank=True)
    avatar_color = models.CharField(max_length=7, default='#2563eb')
    
    class Meta:
        db_table = 'users'


class Client(models.Model):
    STATUS_CHOICES = [
        ('nouveau', 'Nouveau'),
        ('en_attente', 'En attente'),
        ('complete', 'Complété'),
        ('refuse', 'Refusé'),
    ]
    
    # Personal Information
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20)
    adresse = models.TextField()
    ville = models.CharField(max_length=100)
    code_postal = models.CharField(max_length=10)
    date_naissance = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='nouveau')
    avatar_color = models.CharField(max_length=7, default='#2563eb')
    notes = models.TextField(blank=True, default='')
    
    # Financial Information - Income
    salaire = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    prime = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    commission = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    revenus_interets = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    dividendes = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    autre_revenu = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)

    # Financial Information - Expenses
    loyer = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    taxes = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    electricite = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    eau = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    transport = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    telephone_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    internet = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    fournitures = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    fournitures_perso = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    assurance = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    divertissements = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    abonnements = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    investissement = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)

    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'clients'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.prenom} {self.nom}"
    
    @property
    def full_name(self):
        return f"{self.prenom} {self.nom}"
    
    @property
    def revenu_total(self):
        return (self.salaire + self.prime + self.commission + 
                self.revenus_interets + self.dividendes + self.autre_revenu)
    
    @property
    def revenu_mensuel(self):
        return self.revenu_total / 12
    
    @property
    def depenses_total(self):
        return (self.loyer + self.taxes + self.electricite + self.eau + 
                self.transport + self.telephone_fee + self.internet + 
                self.fournitures + self.fournitures_perso + self.assurance + 
                self.divertissements + self.abonnements + self.investissement)
    
    @property
    def net(self):
        return self.revenu_total - self.depenses_total
    
    class Meta:
        db_table = 'clients'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.prenom} {self.nom}"
    
    @property
    def full_name(self):
        return f"{self.prenom} {self.nom}"
    
    @property
    def initials(self):
        return f"{self.prenom[0]}{self.nom[0]}".upper()


class Message(models.Model):
    TYPE_CHOICES = [
        ('nouveau', 'Nouveau'),
        ('actualites', 'Actualités'),
        ('promotion', 'Promotion'),
    ]
    
    sender_name = models.CharField(max_length=100)
    subject = models.CharField(max_length=255)
    content = models.TextField()
    message_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='nouveau')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'messages'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.sender_name}: {self.subject}"


class DashboardStats(models.Model):
    """Model pour stocker les statistiques du dashboard"""
    date = models.DateField(default=timezone.now)
    sessions_actives = models.IntegerField(default=0)
    nouveaux_clients = models.IntegerField(default=0)
    total_clients = models.IntegerField(default=0)
    sessions_terminees = models.IntegerField(default=0)
    
    # Catégories financières
    sante = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    famille = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    retraite = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)
    education = models.DecimalField(max_digits=12, decimal_places=2, default=0, blank=True)

    class Meta:
        db_table = 'dashboard_stats'
        ordering = ['-date']


class ClientReport(models.Model):
    """Rapport mensuel des clients"""
    month = models.DateField()
    client_count = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'client_reports'
        ordering = ['month']