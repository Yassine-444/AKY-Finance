from django.core.management.base import BaseCommand
from core.models import Message
from random import choice

class Command(BaseCommand):
    help = "Ajouter des messages de test dans la boîte de réception"

    def handle(self, *args, **kwargs):
        sujets = [
            "Inhac habitasse platea dictumst.",
            "elit eget elit facilisis tristique.",
            "Quisque justo turpis.",
            "Nam porttitor blandit accumsan.",
            "Fusce lorem leo, vehicula at nibh quis.",
            "Vestibulum interdum vestibulum felis.",
        ]

        noms = [
            "Wayne Kelley",
            "Joan Richardson",
            "Lauren Kennedy",
            "Kelly Moreno",
            "Lauren Peters",
            "Jordan Day",
            "Dorothy Baker",
            "Timothy Garrett",
            "Bruce Myers",
            "Juan Long",
            "Janet Palmer",
            "Austin Hopkins",
            "Emma Wilson",
        ]

        types = ["nouveau", "actualites", "promotion"]

        for _ in range(30):
            Message.objects.create(
                sender_name=choice(noms),
                subject=choice(sujets),
                content="Lorem ipsum dolor sit amet...",
                message_type=choice(types),
                is_read=False
            )

        self.stdout.write(self.style.SUCCESS("✅ Messages ajoutés avec succès !"))
