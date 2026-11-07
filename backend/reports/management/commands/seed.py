"""
Données initiales de démonstration : commune, quartiers, services, catégories et comptes.

    python manage.py seed

La commande est idempotente : on peut la relancer sans créer de doublons.
Les signalements de démo seront ajoutés dans une phase suivante.
"""

import os

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from communes.models import Category, Commune, Neighborhood, Service
from reports.models import Report

COMMUNE_NAME = "Dakar (prototype)"

# Centres approximatifs des quartiers, suffisants pour pré-remplir le quartier depuis le GPS.
NEIGHBORHOODS = [
    ("Plateau", 14.6692, -17.4380),
    ("Médina", 14.6810, -17.4500),
    ("Fass", 14.6845, -17.4560),
    ("Colobane", 14.6930, -17.4470),
    ("Point E", 14.6950, -17.4620),
    ("Fann", 14.6880, -17.4680),
    ("HLM", 14.7110, -17.4450),
    ("Sicap Liberté", 14.7180, -17.4610),
    ("Grand Yoff", 14.7330, -17.4580),
    ("Ouakam", 14.7240, -17.4930),
    ("Yoff", 14.7560, -17.4720),
    ("Parcelles Assainies", 14.7600, -17.4400),
]

# Qui traite quoi à Dakar (d'après un directeur de la Ville, 7 nov. 2026) : la Ville de Dakar
# ne gère que l'éclairage public ; la propreté relève de la SONAGED, l'assainissement de l'ONAS,
# et le reste des communes. Chaque structure affecte ensuite ses propres agents.
SERVICES = [
    "SONAGED",
    "Ville de Dakar · Éclairage public",
    "ONAS",
    "Commune · Voirie",
    "Commune · Équipements",
    "Commune · Accueil et orientation",
]

# Anciens noms génériques (avant le 7 nov.) : leurs dossiers et agents passent à la vraie structure.
RENAMED_SERVICES = {
    "Service propreté": "SONAGED",
    "Service éclairage": "Ville de Dakar · Éclairage public",
    "Service voirie": "Commune · Voirie",
    "Service assainissement": "ONAS",
    "Service équipements": "Commune · Équipements",
    "Accueil et orientation": "Commune · Accueil et orientation",
}

CATEGORIES = [
    {
        "key": "proprete",
        "label": "Propreté : ordures, dépôts sauvages, poubelles",
        "short_label": "Propreté",
        "service": "SONAGED",
        "base_priority": 1,
        "urgent_keywords": "",
        "sla_hours": 72,
    },
    {
        "key": "eclairage",
        "label": "Éclairage public",
        "short_label": "Éclairage",
        "service": "Ville de Dakar · Éclairage public",
        "base_priority": 2,
        "urgent_keywords": "instable, tombé, fils, danger",
        "sla_hours": 72,
    },
    {
        "key": "voie",
        "label": "Stationnement gênant et occupation de la voie publique",
        "short_label": "Voie",
        "service": "Commune · Voirie",
        "base_priority": 1,
        "urgent_keywords": "",
        "sla_hours": 72,
    },
    {
        "key": "inondation",
        "label": "Assainissement : caniveaux bouchés, eaux usées, inondations",
        "short_label": "Assainissement",
        "service": "ONAS",
        "base_priority": 2,
        "urgent_keywords": "maison, école, enfant, bloqué, monte, moustique",
        "sla_hours": 48,
    },
    {
        "key": "chaussee",
        "label": "Chaussée et trottoirs abîmés (nids-de-poule, regards ouverts)",
        "short_label": "Chaussée",
        "service": "Commune · Voirie",
        "base_priority": 1,
        "urgent_keywords": "regard, profond, accident, enfant, danger",
        "sla_hours": 120,
    },
    {
        "key": "equipements",
        "label": "Équipements publics (écoles, marchés, terrains, bancs)",
        "short_label": "Équipements",
        "service": "Commune · Équipements",
        "base_priority": 1,
        "urgent_keywords": "danger, effondr, fissur, enfant",
        "sla_hours": 120,
    },
    {
        # Ce que la mairie ne gère pas (eau, électricité, téléphone) : on oriente l'habitant
        # vers le bon organisme, et la mairie garde une trace des problèmes de sa commune.
        "key": "hors_mairie",
        "label": "Autres organismes : eau, électricité, téléphone",
        "short_label": "Autres",
        "service": "Commune · Accueil et orientation",
        "base_priority": 1,
        "urgent_keywords": "fils, danger, inond",
        "sla_hours": 168,
    },
]

# Comptes de démonstration (mot de passe commun, uniquement pour la démo).
USERS = [
    {"phone": "770000001", "full_name": "Admin JokkoCité", "role": User.Role.ADMIN, "service": None},
    {"phone": "770000002", "full_name": "Moussa Ndiaye", "role": User.Role.AGENT, "service": "SONAGED"},
    {"phone": "770000003", "full_name": "Fatou Sarr", "role": User.Role.AGENT, "service": "Ville de Dakar · Éclairage public"},
    {"phone": "770000011", "full_name": "Awa Diop", "role": User.Role.CITIZEN, "service": None},
    {"phone": "770000012", "full_name": "Ibrahima Fall", "role": User.Role.CITIZEN, "service": None},
    {"phone": "770000013", "full_name": "Mariama Ba", "role": User.Role.CITIZEN, "service": None},
]


class Command(BaseCommand):
    help = "Crée les données initiales de démonstration (idempotent)."

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.getenv("DEMO_PASSWORD") or "jokko2026"  # variable vide = valeur par défaut

        commune, _ = Commune.objects.get_or_create(name=COMMUNE_NAME)

        for name, lat, lng in NEIGHBORHOODS:
            Neighborhood.objects.update_or_create(
                commune=commune, name=name, defaults={"center_lat": lat, "center_lng": lng}
            )

        for old_name, new_name in RENAMED_SERVICES.items():
            old = Service.objects.filter(commune=commune, name=old_name).first()
            if old is None:
                continue
            new = Service.objects.filter(commune=commune, name=new_name).first()
            if new is None:
                old.name = new_name
                old.save(update_fields=["name"])
            else:
                Report.objects.filter(assigned_service=old).update(assigned_service=new)
                User.objects.filter(service=old).update(service=new)
                Category.objects.filter(default_service=old).update(default_service=new)
                old.delete()

        services = {}
        for name in SERVICES:
            services[name], _ = Service.objects.get_or_create(commune=commune, name=name)

        for data in CATEGORIES:
            data = dict(data)
            service = services[data.pop("service")]
            Category.objects.update_or_create(key=data.pop("key"), defaults={**data, "default_service": service})

        for data in USERS:
            is_admin = data["role"] == User.Role.ADMIN
            user, created = User.objects.update_or_create(
                phone=data["phone"],
                defaults={
                    "full_name": data["full_name"],
                    "role": data["role"],
                    "commune": commune if data["role"] != User.Role.CITIZEN else None,
                    "service": services.get(data["service"]),
                    "phone_verified": True,
                    "is_staff": is_admin,
                    "is_superuser": is_admin,
                },
            )
            # Nouveau compte, ou compte créé avec un DEMO_PASSWORD vide (connexion impossible) : on (re)définit.
            if created or user.check_password("") or not user.has_usable_password():
                user.set_password(password)
                user.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed terminé : {len(NEIGHBORHOODS)} quartiers, {len(SERVICES)} services, "
                f"{len(CATEGORIES)} catégories, {len(USERS)} comptes."
            )
        )
