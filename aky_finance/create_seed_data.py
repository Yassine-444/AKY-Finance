import os
import django
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aky_finance.settings')
django.setup()

from core.models import User, Client
from facturation.models import Facture, Devis, Paiement
from comptabilite.models import Exercice, Compte, Ecriture, Journal
from django.utils import timezone

# Get or create admin user
admin_user = User.objects.get(username='admin')

# Create sample clients
clients_data = [
    {
        'prenom': 'SARL',
        'nom': 'Tech Solutions',
        'email': 'contact@techsolutions.com',
        'telephone': '+33123456789',
        'adresse': '123 Rue de la Tech, 75001 Paris',
        'ville': 'Paris',
        'code_postal': '75001'
    },
    {
        'prenom': 'Consulting',
        'nom': 'Pro',
        'email': 'info@consultingpro.com',
        'telephone': '+33198765432',
        'adresse': '456 Avenue des Affaires, 69000 Lyon',
        'ville': 'Lyon',
        'code_postal': '69000'
    },
    {
        'prenom': 'Innovation',
        'nom': 'Factory',
        'email': 'hello@innovationfactory.com',
        'telephone': '+33556667777',
        'adresse': '789 Chemin de l\'Innovation, 13000 Marseille',
        'ville': 'Marseille',
        'code_postal': '13000'
    }
]

clients = []
for client_data in clients_data:
    if not Client.objects.filter(prenom=client_data['prenom'], nom=client_data['nom']).exists():
        client = Client.objects.create(**client_data)
        clients.append(client)
        print(f"✓ Client '{client.full_name}' created")
    else:
        clients.append(Client.objects.get(prenom=client_data['prenom'], nom=client_data['nom']))
        print(f"✓ Client '{client_data['prenom']} {client_data['nom']}' already exists")

# Create current accounting year
current_year = timezone.now().year
if not Exercice.objects.filter(annee=current_year).exists():
    exercice = Exercice.objects.create(
        annee=current_year,
        date_debut=datetime(current_year, 1, 1).date(),
        date_fin=datetime(current_year, 12, 31).date()
    )
    print(f"✓ Accounting year {current_year} created")
else:
    exercice = Exercice.objects.get(annee=current_year)
    print(f"✓ Accounting year {current_year} already exists")

# Create accounting accounts (Chart of Accounts)
accounts = [
    {'numero': '400000', 'libelle': 'Clients', 'type_compte': 'actif'},
    {'numero': '411000', 'libelle': 'Clients - Factures à recevoir', 'type_compte': 'actif'},
    {'numero': '512000', 'libelle': 'Banque', 'type_compte': 'actif'},
    {'numero': '701000', 'libelle': 'Ventes de services', 'type_compte': 'produit'},
    {'numero': '706000', 'libelle': 'Prestations de services', 'type_compte': 'produit'},
]

account_objs = {}
for account_data in accounts:
    if not Compte.objects.filter(numero=account_data['numero']).exists():
        account = Compte.objects.create(**account_data)
        account_objs[account_data['numero']] = account
        print(f"✓ Account '{account.libelle}' created")
    else:
        account = Compte.objects.get(numero=account_data['numero'])
        account_objs[account_data['numero']] = account
        print(f"✓ Account '{account.libelle}' already exists")

# Create journals
if not Journal.objects.filter(code='VT').exists():
    Journal.objects.create(code='VT', libelle='Ventes', type_journal='vente')
    print("✓ Sales journal created")

if not Journal.objects.filter(code='TR').exists():
    Journal.objects.create(code='TR', libelle='Trésorerie', type_journal='banque')
    print("✓ Treasury journal created")

# Create sample invoices
invoice_data = [
    {
        'numero': 'FAC-2026-001',
        'client': clients[0],
        'montant_ht': 2000.00,
        'statut': 'payee',
        'date_emission': timezone.now() - timedelta(days=30),
        'notes': 'Développement application web'
    },
    {
        'numero': 'FAC-2026-002',
        'client': clients[1],
        'montant_ht': 1500.00,
        'statut': 'payee',
        'date_emission': timezone.now() - timedelta(days=15),
        'notes': 'Conseil en stratégie digitale'
    },
    {
        'numero': 'FAC-2026-003',
        'client': clients[2],
        'montant_ht': 2500.00,
        'statut': 'brouillon',
        'date_emission': timezone.now() - timedelta(days=5),
        'notes': 'Formation et accompagnement'
    }
]

for inv_data in invoice_data:
    if not Facture.objects.filter(numero=inv_data['numero']).exists():
        facture = Facture.objects.create(
            **inv_data
        )
        print(f"✓ Invoice '{facture.numero}' created - €{facture.montant_ttc}")

# Create sample quotes
if not Devis.objects.filter(numero='DEV-2026-001').exists():
    Devis.objects.create(
        numero='DEV-2026-001',
        client=clients[0],
        montant_ht=3500.00,
        statut='accepte',
        notes='Refonte site web complet'
    )
    print("✓ Quote 'DEV-2026-001' created")

# Create sample payments
factures_to_pay = Facture.objects.filter(statut='payee')
for facture in factures_to_pay:
    if not Paiement.objects.filter(facture=facture).exists():
        Paiement.objects.create(
            facture=facture,
            montant=facture.montant_ttc,
            date_paiement=facture.date_emission + timedelta(days=7),
            mode_paiement='virement'
        )
        print(f"✓ Payment for '{facture.numero}' created")

# Create sample accounting entries
ventes_account = account_objs.get('701000')
banque_account = account_objs.get('512000')
vente_journal = Journal.objects.get(code='VT')

if ventes_account and banque_account:
    # Create debit entry
    if not Ecriture.objects.filter(libelle='Vente service - January 2026 (Débit)').exists():
        Ecriture.objects.create(
            date=timezone.now().date(),
            compte=banque_account,
            libelle='Vente service - January 2026 (Débit)',
            montant=4300.00,
            type_ecriture='debit',
            created_by=admin_user
        )
        # Create credit entry
        Ecriture.objects.create(
            date=timezone.now().date(),
            compte=ventes_account,
            libelle='Vente service - January 2026 (Crédit)',
            montant=4300.00,
            type_ecriture='credit',
            created_by=admin_user
        )
        print("✓ Accounting entries for January sales created")

print("\n✅ Seed data generation completed!")
print("\nLogin credentials:")
print("  Admin: admin / admin123")
print("  Comptable: comptable / demo123")
print("  Collaborateur: collaborateur / demo123")
