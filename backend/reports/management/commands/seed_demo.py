"""
Signalements de démonstration pour le pitch (en plus de « seed », qui crée la configuration et les comptes).

    python manage.py seed_demo             # crée les signalements de démo s'ils n'existent pas
    python manage.py seed_demo --reset     # efface puis recrée les signalements de démo
    python manage.py seed_demo --if-empty  # ne fait rien si la démo existe déjà (utilisé au démarrage sur Render)

Contenu : ~25 signalements dans de vrais quartiers, dont une zone de 6 signalements proches,
2 dossiers en retard et 8 dossiers réglés avec photo avant / après.

Photos : illustrations générées, marquées « Illustration de démonstration ». Pour utiliser de vraies photos,
déposez des fichiers .jpg dans backend/demo_photos/<categorie>/ (proprete, eclairage, voie) et, pour les
photos « après », dans backend/demo_photos/apres/. Une photo propre à un signalement se déclare dans
REPORT_PHOTOS (fichier dans backend/demo_photos/signalements/).
Aucune analyse IA n'est inventée : les suggestions viennent des mots-clés ; l'agent peut cliquer sur
« Réanalyser avec l'IA » pendant la démo.
"""

import io
import random
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from accounts.models import User
from communes.models import Category, Neighborhood
from reports.models import Confirmation, Report, ReportEvent
from reports.services.ai import keyword_analysis

PHOTOS_DIR = Path(settings.BASE_DIR) / "demo_photos"
DEMO_REPORTER_PHONES = ["770000011", "770000012", "770000013"]
NEIGHBOR_PHONES = [f"7700001{n:02d}" for n in range(1, 16)]  # 15 habitants qui confirment

# (catégorie, description, repère, quartier, décalage nord m, décalage est m, âge en jours, statut,
#  jours avant résolution, confirmations)
NEW, ASSIGNED, IN_PROGRESS, RESOLVED = (s.value for s in Report.Status)
REPORTS = [
    # --- Zone de 6 signalements proches autour du marché Tilène (Médina) ---
    ("proprete", "Grand dépôt sauvage d'ordures qui bloque l'entrée du marché", "entrée du marché Tilène", "Médina", 0, 0, 2, NEW, None, 14),
    ("proprete", "Poubelle débordante, les sacs sont éventrés", "à côté de la pharmacie", "Médina", 30, 25, 1.5, NEW, None, 6),
    ("proprete", "Tas d'ordures brûlé, la fumée gêne les passants", "rue 11 x 22", "Médina", -35, 20, 1, NEW, None, 3),
    ("proprete", "Sacs d'ordures déposés contre le mur depuis hier", "derrière les étals de poisson", "Médina", 45, -30, 0.8, NEW, None, 2),
    ("proprete", "Déchets du marché laissés sur le trottoir", "sortie côté boulevard", "Médina", -20, -45, 0.5, NEW, None, 1),
    ("proprete", "Sachets plastiques et déchets éparpillés sur la chaussée", "devant la boutique de tissus", "Médina", 60, 40, 0.3, NEW, None, 0),
    # --- 2 dossiers en retard (plus de 72 h sans résolution) ---
    ("eclairage", "Poteau électrique penché avec des fils qui pendent, danger pour les enfants", "près de l'école élémentaire", "HLM", 0, 0, 5, IN_PROGRESS, None, 9),
    ("voie", "Épave de voiture abandonnée sur le trottoir depuis des semaines", "avenue Cheikh Anta Diop", "Fann", 0, 0, 4.5, ASSIGNED, None, 4),
    # --- Dossiers en cours / affectés ---
    ("eclairage", "Lampadaire éteint, la rue est noire le soir", "rue 10", "Point E", 0, 0, 2.5, IN_PROGRESS, None, 5),
    ("voie", "Car rapide garé sur le trottoir, les piétons marchent sur la route", "arrêt de bus", "Colobane", 0, 0, 1.2, IN_PROGRESS, None, 7),
    ("proprete", "Dépôt de gravats et de déchets de chantier", "terrain vague", "Grand Yoff", 0, 0, 2, ASSIGNED, None, 2),
    ("equipements", "Banc public cassé, une planche est tombée", "place du marché", "Sicap Liberté", 0, 0, 1.8, ASSIGNED, None, 1),
    ("voie", "Étal installé sur toute la largeur du trottoir", "rond-point", "Parcelles Assainies", 0, 0, 1, ASSIGNED, None, 3),
    ("eclairage", "Trois lampadaires en panne sur la corniche", "corniche ouest", "Ouakam", 0, 0, 0.6, IN_PROGRESS, None, 8),
    # --- Nouveaux ---
    ("voie", "Camion stationné devant le passage piéton", "carrefour", "Plateau", 0, 0, 0.4, NEW, None, 1),
    ("inondation", "Caniveau bouché, l'eau stagne et ça sent mauvais", "près de la mosquée", "Yoff", 0, 0, 0.2, NEW, None, 2),
    ("eclairage", "Lampadaire qui clignote toute la nuit", "rue principale", "Fass", 0, 0, 0.7, NEW, None, 0),
    # --- Réglés, avec photo avant / après ---
    ("proprete", "Dépôt sauvage près de l'arrêt de bus", "arrêt de bus", "Plateau", 0, 0, 12, RESOLVED, 1.5, 6),
    ("eclairage", "Lampadaire tombé après l'orage", "rue 7", "Point E", 0, 0, 15, RESOLVED, 2.5, 11),
    ("voie", "Voiture garée sur le trottoir devant l'école", "devant l'école", "Sicap Liberté", 0, 0, 8, RESOLVED, 0.8, 3),
    ("inondation", "Caniveau obstrué par du sable", "avenue Blaise Diagne", "Médina", 400, 300, 20, RESOLVED, 4, 5),
    ("proprete", "Ordures accumulées au bord de la plage", "plage", "Yoff", 0, 0, 18, RESOLVED, 5.5, 9),
    ("eclairage", "Fils électriques à nu sur un poteau", "marché", "Grand Yoff", 0, 0, 10, RESOLVED, 1, 12),
    ("voie", "Étals qui bloquent le passage des piétons", "marché", "HLM", 0, 0, 6, RESOLVED, 2, 2),
    ("proprete", "Poubelle débordante devant la clinique", "devant la clinique", "Fann", 0, 0, 25, RESOLVED, 3, 4),
]

# Vraie photo attachée à un signalement précis (dans backend/demo_photos/signalements/).
# Elle est toujours renvoyée à la réinitialisation, pour qu'un remplacement soit bien pris en compte.
REPORT_PHOTOS = {
    "Grand dépôt sauvage d'ordures qui bloque l'entrée du marché": "tilene.jpg",
}

AGENT_NOTES = {
    "proprete": "Dépôt enlevé et zone nettoyée par l'équipe de la SONAGED.",
    "inondation": "Caniveau curé par l'équipe de l'ONAS, l'eau s'écoule à nouveau.",
    "equipements": "Planche remplacée par les services techniques de la commune.",
    "eclairage": "Lampadaire réparé et poteau sécurisé par l'équipe d'éclairage de la Ville.",
    "voie": "Véhicule déplacé et passage piéton dégagé, propriétaire averti.",
}
COLORS = {"proprete": (139, 115, 85), "eclairage": (70, 80, 100), "voie": (120, 120, 115), "inondation": (60, 110, 130), "equipements": (110, 100, 80)}


def _meters_to_degrees(north_m, east_m):
    return north_m / 111_000, east_m / 107_000  # à la latitude de Dakar


def _font(size):
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def illustration(category_key, seed, after=False):
    """Illustration simple et honnête (pas une fausse photo)."""
    rng = random.Random(seed)
    img = Image.new("RGB", (1200, 900), (205, 225, 235))
    draw = ImageDraw.Draw(img)
    ground = (196, 186, 160) if not after else (214, 208, 188)
    draw.rectangle([0, 520, 1200, 900], fill=ground)
    draw.rectangle([0, 470, 1200, 520], fill=(160, 160, 155))  # trottoir
    for x in range(0, 1200, 220):  # façades
        draw.rectangle([x + 10, 180 + rng.randint(0, 80), x + 200, 470], fill=(230, 215, 190), outline=(200, 185, 160), width=4)
    if category_key == "proprete" and not after:
        for _ in range(18):
            x, y = rng.randint(250, 950), rng.randint(520, 760)
            draw.ellipse([x, y, x + rng.randint(60, 130), y + rng.randint(50, 90)], fill=(rng.randint(20, 60), rng.randint(20, 60), rng.randint(30, 70)))
    if category_key == "eclairage":
        lean = 0 if after else 70
        draw.line([(600, 760), (600 + lean, 260)], fill=(90, 90, 95), width=22)
        draw.ellipse([560 + lean, 220, 660 + lean, 290], fill=(255, 220, 90) if after else (120, 120, 120))
        if not after:
            draw.line([(670, 300), (760, 520), (720, 640)], fill=(20, 20, 20), width=6)
    if category_key == "inondation" and not after:
        draw.ellipse([180, 560, 1020, 800], fill=(110, 140, 120))  # eau stagnante
    if category_key == "voie":
        x = 380 if not after else 820
        y = 420 if not after else 600
        draw.rounded_rectangle([x, y, x + 380, y + 150], radius=30, fill=(170, 40, 40) if not after else (40, 90, 150))
        for wheel in (x + 70, x + 290):
            draw.ellipse([wheel - 35, y + 120, wheel + 35, y + 190], fill=(30, 30, 30))
    draw.rectangle([0, 840, 1200, 900], fill=(0, 0, 0))
    # Libellé centré et court : les écrans recadrent souvent les côtés de l'image.
    draw.text((600, 870), "Illustration de démo", fill=(255, 255, 255), font=_font(34), anchor="mm")
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", quality=82)
    return buffer.getvalue()


def real_photo(folder, index):
    """Vraie photo déposée par l'utilisateur, s'il y en a (sinon None)."""
    photos = sorted((PHOTOS_DIR / folder).glob("*.jp*g")) if (PHOTOS_DIR / folder).is_dir() else []
    return photos[index % len(photos)].read_bytes() if photos else None


class Command(BaseCommand):
    help = "Crée les signalements de démonstration (zone, retards, avant / après)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Efface puis recrée les signalements de démo.")
        parser.add_argument("--if-empty", action="store_true", help="Ne fait rien si la démo existe déjà.")

    def handle(self, *args, reset=False, if_empty=False, **options):
        call_command("seed", stdout=self.stdout)  # configuration et comptes de démo
        # Les signalements de démo sont reconnus à leur contenu exact : ceux créés à la main
        # (même avec un compte de démo) ne sont jamais effacés.
        demo_reports = Report.objects.filter(
            reporter__phone__in=DEMO_REPORTER_PHONES, description__in=[row[1] for row in REPORTS]
        )

        if if_empty and demo_reports.exists():
            self.stdout.write("Démo déjà présente : rien à faire.")
            return
        # Les photos déjà envoyées (Cloudinary) sont réutilisées : la réinitialisation reste rapide.
        self.reuse = self._existing_photos(demo_reports)
        if reset or demo_reports.exists():
            count = demo_reports.count()
            demo_reports.delete()
            self.stdout.write(f"{count} signalements de démo effacés.")

        with transaction.atomic():
            created = self._create_all()
        self.stdout.write(self.style.SUCCESS(f"Démo prête : {created} signalements."))

    def _create_all(self):
        now = timezone.now()
        reporters = list(User.objects.filter(phone__in=DEMO_REPORTER_PHONES).order_by("phone"))
        agents = {a.service_id: a for a in User.objects.filter(role=User.Role.AGENT)}
        admin = User.objects.filter(role=User.Role.ADMIN).first()
        neighbors = self._neighbors()

        for index, (key, description, landmark, quartier, north, east, age, status, resolve_after, confirmations) in enumerate(REPORTS):
            category = Category.objects.get(key=key)
            neighborhood = Neighborhood.objects.get(name=quartier)
            d_lat, d_lng = _meters_to_degrees(north, east)
            created_at = now - timedelta(days=age)
            reporter = reporters[index % len(reporters)]
            service = category.default_service
            agent = agents.get(service.pk) or admin

            report = Report(
                reporter=reporter,
                category=category,
                description=description,
                landmark=landmark,
                neighborhood=neighborhood,
                latitude=neighborhood.center_lat + d_lat,
                longitude=neighborhood.center_lng + d_lng,
                created_at=created_at,
                confirmations_count=confirmations,
            )
            report.apply_analysis(keyword_analysis(key, description, landmark))
            specific = PHOTOS_DIR / "signalements" / REPORT_PHOTOS.get(description, "")
            if description in REPORT_PHOTOS and specific.is_file():
                report.photo.save(f"demo-{index}.jpg", ContentFile(specific.read_bytes()), save=False)
            elif self.reuse.get(description, {}).get("photo"):
                report.photo.name = self.reuse[description]["photo"]
            else:
                photo = real_photo(key, index) or illustration(key, index)
                report.photo.save(f"demo-{index}.jpg", ContentFile(photo), save=False)
            report.refresh_priority(now)
            report.save()

            for neighbor in neighbors[:confirmations]:
                Confirmation.objects.create(report=report, user=neighbor)
            self._history(report, reporter, agent, service, status, created_at, resolve_after, index)

            report.status = status
            if status == RESOLVED:
                report.resolved_at = created_at + timedelta(days=resolve_after)
            if status != NEW:
                report.assigned_agent = agent
            report.refresh_priority(now)
            report.save()
        return len(REPORTS)

    @staticmethod
    def _existing_photos(demo_reports):
        """{description: {"photo": nom, "proof": nom}} des signalements de démo existants."""
        reuse = {}
        for report in demo_reports.prefetch_related("events"):
            proofs = [e for e in report.events.all() if e.type == ReportEvent.Type.PROOF_ADDED and e.photo]
            reuse[report.description] = {
                "photo": report.photo.name,
                "proof": proofs[0].photo.name if proofs else None,  # la preuve d'origine, pas celle d'une répétition
            }
        return reuse

    def _neighbors(self):
        neighbors = []
        for i, phone in enumerate(NEIGHBOR_PHONES, start=1):
            user, created = User.objects.get_or_create(
                phone=phone, defaults={"full_name": f"Habitant démo {i}", "phone_verified": True}
            )
            if created:
                user.set_unusable_password()  # ces comptes servent seulement aux confirmations
                user.save()
            neighbors.append(user)
        return neighbors

    def _history(self, report, reporter, agent, service, status, created_at, resolve_after, index):
        """Historique crédible : signalé → affecté → en cours → réglé (avec preuve)."""
        def event(hours, **kwargs):
            ReportEvent.objects.create(report=report, created_at=created_at + timedelta(hours=hours), **kwargs)

        event(0, actor=reporter, type=ReportEvent.Type.CREATED, to_status=NEW)
        if status == NEW:
            return
        event(3, actor=agent, type=ReportEvent.Type.ASSIGNED, from_status=NEW, to_status=ASSIGNED, comment=f"Affecté à {service.name}")
        if status == ASSIGNED:
            return
        event(8, actor=agent, type=ReportEvent.Type.STATUS_CHANGED, from_status=ASSIGNED, to_status=IN_PROGRESS)
        event(9, actor=agent, type=ReportEvent.Type.COMMENT, comment="Intervention programmée par l'équipe.")
        if status == IN_PROGRESS:
            return
        done = resolve_after * 24
        proof = ReportEvent(
            report=report, actor=agent, type=ReportEvent.Type.PROOF_ADDED,
            comment=AGENT_NOTES[report.category.key], created_at=created_at + timedelta(hours=done - 0.5),
        )
        if self.reuse.get(report.description, {}).get("proof"):
            proof.photo.name = self.reuse[report.description]["proof"]
        else:
            after = real_photo("apres", index) or illustration(report.category.key, index, after=True)
            proof.photo.save(f"demo-apres-{index}.jpg", ContentFile(after), save=False)
        proof.save()
        event(done, actor=agent, type=ReportEvent.Type.STATUS_CHANGED, from_status=IN_PROGRESS, to_status=RESOLVED)
        if index % 2 == 0:  # la moitié des citoyens a confirmé la résolution
            event(done + 5, actor=reporter, type=ReportEvent.Type.CITIZEN_CONFIRMED_RESOLVED)
