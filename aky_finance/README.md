# AKY Finance - Système de Gestion Financière

## Description

AKY Finance est une plateforme complète de gestion financière développée avec Django et PostgreSQL. Le système permet de gérer les clients, la facturation, la comptabilité et le suivi des paiements.

## Architecture

### Technologies Utilisées

- **Backend**: Django 4.2
- **Base de données**: PostgreSQL 12+
- **Frontend**: Bootstrap 5 (via Django Crispy Forms)
- **Authentification**: Django Auth avec système de rôles personnalisé

### Structure du Projet

```
aky_finance/
├── aky_finance/          # Configuration principale Django
│   ├── settings.py       # Configuration (PostgreSQL, apps, etc.)
│   ├── urls.py           # URLs principales
│   └── wsgi.py/asgi.py   # Déploiement
├── core/                 # Module principal
│   ├── models.py         # User, Client, Message, DashboardStats
│   ├── views.py          # Vues principales (login, dashboard, clients)
│   ├── forms.py          # Formulaires
│   └── urls.py           # Routes core
├── facturation/          # Module de facturation
│   ├── models.py         # Facture, LigneFacture, Paiement, Devis
│   ├── admin.py          # Interface admin
│   └── urls.py           # Routes facturation
├── comptabilite/         # Module comptable
│   ├── models.py         # Compte, Ecriture, Journal, Exercice
│   ├── views.py          # Dashboard comptable, liste écritures
│   ├── admin.py          # Interface admin
│   └── urls.py           # Routes comptabilité
├── database.sql          # Schéma PostgreSQL complet avec seed data
├── requirements.txt      # Dépendances Python
└── setup.sh              # Script d'installation
```

## Modules Fonctionnels

### 1. Core Module
- **Gestion des utilisateurs** : Système de rôles (Gérant, Comptable, Collaborateur)
- **Gestion des clients** : CRUD complet avec statuts et recherche
- **Messages** : Système de messagerie interne
- **Dashboard** : Statistiques et graphiques

### 2. Facturation Module
- **Factures** : Création, édition, suivi des paiements
- **Lignes de facture** : Détail des prestations
- **Paiements** : Enregistrement des paiements (espèces, chèque, virement, carte)
- **Devis** : Gestion des devis clients

### 3. Comptabilité Module
- **Plan comptable** : Gestion des comptes (Actif, Passif, Produit, Charge)
- **Écritures comptables** : Journal général avec débit/crédit
- **Journaux** : Organisation par type (Achats, Ventes, Banque, Caisse, OD)
- **Exercices** : Gestion des exercices comptables annuels

## Installation

### Prérequis

- Python 3.8+
- PostgreSQL 12+
- pip

### Étapes d'Installation

1. **Cloner le projet**
```bash
cd aky_finance
```

2. **Créer l'environnement virtuel**
```bash
python3 -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer PostgreSQL**

Créer la base de données et l'utilisateur:
```bash
sudo -u postgres psql
CREATE DATABASE aky_finance;
CREATE USER aky_user WITH PASSWORD 'aky_password';
ALTER ROLE aky_user SET client_encoding TO 'utf8';
ALTER ROLE aky_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE aky_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE aky_finance TO aky_user;
\q
```

5. **Configurer les variables d'environnement**
```bash
cp .env.example .env
# Éditer .env avec vos valeurs
```

6. **Appliquer le schéma de base de données**

Option A - Via le fichier SQL:
```bash
psql -U aky_user -d aky_finance -f database.sql
```

Option B - Via Django migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

7. **Créer un superutilisateur**
```bash
python manage.py createsuperuser
```

8. **Collecter les fichiers statiques**
```bash
python manage.py collectstatic --noinput
```

9. **Lancer le serveur de développement**
```bash
python manage.py runserver
```

Le site sera accessible sur `http://127.0.0.1:8000`

## Utilisation

### Connexion

- URL: `http://127.0.0.1:8000/login/`
- Utiliser les identifiants du superutilisateur créé

### Rôles Utilisateurs

- **Gérant** : Accès complet à toutes les fonctionnalités
- **Comptable** : Accès à la comptabilité et facturation
- **Collaborateur** : Accès limité (clients, messages)

### Navigation Principale

- **Dashboard** : Vue d'ensemble avec statistiques
- **Clients** : Gestion de la base clients
- **Facturation** : Création et suivi des factures
- **Comptabilité** : Écritures comptables et journaux
- **Messages** : Boîte de réception

## Schéma de Base de Données

### Tables Principales

#### Core
- `users` : Utilisateurs avec rôles
- `clients` : Base clients
- `messages` : Messages internes
- `dashboard_stats` : Statistiques dashboard
- `client_reports` : Rapports mensuels clients

#### Facturation
- `factures` : Factures clients
- `lignes_facture` : Détail des lignes de facture
- `paiements` : Paiements reçus
- `devis` : Devis clients

#### Comptabilité
- `comptes` : Plan comptable
- `ecritures` : Écritures comptables
- `journaux` : Journaux comptables
- `exercices` : Exercices comptables

### Relations Clés

- `factures.client_id` → `clients.id`
- `factures.created_by_id` → `users.id`
- `paiements.facture_id` → `factures.id`
- `ecritures.compte_id` → `comptes.id`
- `ecritures.created_by_id` → `users.id`

### Triggers Automatiques

1. **Mise à jour automatique du montant payé** : Lors de l'ajout/modification/suppression d'un paiement, le montant payé de la facture est recalculé automatiquement.

2. **Mise à jour des montants de facture** : Lors de l'ajout/modification/suppression d'une ligne de facture, les montants HT, TVA et TTC sont recalculés.

### Vues SQL

- `v_balance_comptes` : Balance des comptes avec totaux débit/crédit
- `v_factures_impayees` : Liste des factures en attente de paiement

## Développement

### Créer des Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Tests

```bash
python manage.py test
```

### Accès Admin Django

- URL: `http://127.0.0.1:8000/admin/`
- Utiliser les identifiants du superutilisateur

## Production

### Configuration Recommandée

1. **Sécurité**
   - `DEBUG = False`
   - `SECRET_KEY` fort et unique
   - `ALLOWED_HOSTS` configuré correctement
   - HTTPS activé

2. **Base de données**
   - PostgreSQL avec backups réguliers
   - Connexions poolées

3. **Statiques**
   - `python manage.py collectstatic`
   - Servir via Nginx ou CDN

4. **WSGI/ASGI**
   - Utiliser Gunicorn ou uWSGI pour WSGI
   - Utiliser Daphne pour ASGI (si WebSockets)

## Données de Test

Le fichier `database.sql` contient des données de seed pour:
- 3 utilisateurs (admin, comptable, collaborateur)
- 3 clients d'exemple
- Plan comptable de base
- Journaux comptables standards
- Exercices 2024 et 2025
- Statistiques dashboard

## Support et Contribution

Pour toute question ou contribution, veuillez consulter la documentation Django et PostgreSQL.

## Licence

Propriétaire - Tous droits réservés
