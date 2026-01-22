from django.core.management.base import BaseCommand
from core.models import Client
from random import choice

class Command(BaseCommand):
    help = "Ajouter des clients de test (seed) dans la base"

    def handle(self, *args, **kwargs):

        data = [
            {
                "prenom": "Omar",
                "nom": "Zin",
                "email": "omarzin@gmail.com",
                "telephone": "0607763545",
                "adresse": "Rue Yarmouk Hay Amal Berkane Numéro 32",
                "ville": "Berkane",
                "code_postal": "63300",
                "statut": "en_attente",
            },
            {
                "prenom": "Khalil",
                "nom": "hh",
                "email": "khalilhh@gmail.com",
                "telephone": "0640971996",
                "adresse": "3 rue charles de coulomb 165",
                "ville": "Orléans",
                "code_postal": "45000",
                "statut": "nouveau",
            },
            {
                "prenom": "Yassine",
                "nom": "HAMDAOUI",
                "email": "yhamdaoui49@gmail.com",
                "telephone": "0607763545",
                "adresse": "32 BD EL YARMOUK HAY EL AMAL BERKANE",
                "ville": "BERKANE",
                "code_postal": "63300",
                "statut": "complete",
            },
            {
                "prenom": "Wayne",
                "nom": "Kelley",
                "email": "wayne.kelley@gmail.com",
                "telephone": "0612345678",
                "adresse": "10 rue de Paris",
                "ville": "Lyon",
                "code_postal": "69000",
                "statut": choice(["nouveau", "en_attente", "complete", "refuse"]),
            },
            {
                "prenom": "Emma",
                "nom": "Wilson",
                "email": "emma.wilson@gmail.com",
                "telephone": "0698765432",
                "adresse": "25 avenue République",
                "ville": "Marseille",
                "code_postal": "13000",
                "statut": choice(["nouveau", "en_attente", "complete", "refuse"]),
            },
        ]

        # Ajouter 20 clients minimum
        for i in range(20):
            c = choice(data)

            Client.objects.create(
                prenom=c["prenom"],
                nom=c["nom"],
                email=c["email"],
                telephone=c["telephone"],
                adresse=c["adresse"],
                ville=c["ville"],
                code_postal=c["code_postal"],
                statut=c["statut"],
            )

        self.stdout.write(self.style.SUCCESS("✅ Clients ajoutés avec succès !"))
