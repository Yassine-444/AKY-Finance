import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aky_finance.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import User

# Create superuser
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        username='admin',
        email='admin@akyfinance.com',
        password='admin123',
        first_name='Admin',
        last_name='User',
        role='Gérant'
    )
    print("✓ Superuser 'admin' created successfully")
else:
    print("✓ Superuser 'admin' already exists")

# Create demo users for each role
roles = {
    'comptable': ('Comptable', 'Comptable User', 'comptable@akyfinance.com'),
    'collaborateur': ('Collaborateur', 'Collaborateur User', 'collab@akyfinance.com')
}

for username, (role, name, email) in roles.items():
    if not User.objects.filter(username=username).exists():
        User.objects.create_user(
            username=username,
            email=email,
            password='demo123',
            first_name=name.split()[0],
            last_name=name.split()[1],
            role=role
        )
        print(f"✓ User '{username}' ({role}) created successfully")
    else:
        print(f"✓ User '{username}' already exists")
