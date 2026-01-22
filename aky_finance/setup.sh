#!/bin/bash
# setup.sh - Script d'installation AKY Finance

echo "=== Installation AKY Finance ==="

# Créer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Créer la base de données PostgreSQL
sudo -u postgres psql << EOF
CREATE DATABASE aky_finance;
CREATE USER aky_user WITH PASSWORD 'aky_password';
ALTER ROLE aky_user SET client_encoding TO 'utf8';
ALTER ROLE aky_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE aky_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE aky_finance TO aky_user;
EOF

# Créer le fichier .env
cat > .env << EOF
SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
DEBUG=True
DB_NAME=aky_finance
DB_USER=aky_user
DB_PASSWORD=aky_password
DB_HOST=localhost
DB_PORT=5432
EOF

# Appliquer les migrations
python manage.py makemigrations core
python manage.py migrate

# Créer un superuser
python manage.py createsuperuser --noinput --username admin --email admin@aky.com

# Collecter les fichiers statiques
python manage.py collectstatic --noinput

echo "=== Installation terminée ==="
echo "Lancer le serveur: python manage.py runserver"