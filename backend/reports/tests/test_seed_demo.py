import shutil
import tempfile
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings

from accounts.models import User
from communes.models import Category
from reports.management.commands.seed_demo import PHOTOS_DIR, REPORT_PHOTOS
from reports.models import Confirmation, Report
from reports.services.zones import find_zones

from .test_api import jpeg

MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class SeedDemoTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def test_demo_matches_the_pitch_scenario(self):
        call_command("seed_demo", stdout=StringIO())
        reports = list(Report.objects.all())
        self.assertEqual(len(reports), 25)
        self.assertEqual(sum(r.is_overdue for r in reports), 2)

        resolved = [r for r in reports if r.status == Report.Status.RESOLVED]
        self.assertEqual(len(resolved), 8)
        self.assertTrue(all(r.has_proof() and r.resolved_at for r in resolved))  # avant / après

        zones = find_zones([r for r in reports if r.status != Report.Status.RESOLVED])
        self.assertEqual(len(zones[0]), 6)

        # Les compteurs correspondent à de vraies confirmations
        for report in reports:
            self.assertEqual(report.confirmations_count, Confirmation.objects.filter(report=report).count())

    def test_if_empty_and_reset_keep_manual_reports(self):
        call_command("seed_demo", stdout=StringIO())
        manual = Report.objects.create(
            reporter=User.objects.get(phone="770000011"), category=Category.objects.get(key="voie"),
            description="Mon vrai signalement", latitude=14.68, longitude=-17.45, photo=jpeg(),
        )
        call_command("seed_demo", "--if-empty", stdout=StringIO())
        self.assertEqual(Report.objects.count(), 26)
        call_command("seed_demo", "--reset", stdout=StringIO())
        self.assertEqual(Report.objects.count(), 26)
        self.assertTrue(Report.objects.filter(pk=manual.pk).exists())

    def test_tilene_report_uses_the_real_photo(self):
        call_command("seed_demo", stdout=StringIO())
        report = Report.objects.get(description__in=REPORT_PHOTOS)
        self.assertEqual(report.photo.read(), (PHOTOS_DIR / "signalements" / "tilene.jpg").read_bytes())

    def test_reset_reuses_uploaded_photos(self):
        call_command("seed_demo", stdout=StringIO())
        generated = Report.objects.exclude(description__in=REPORT_PHOTOS)  # les vraies photos sont renvoyées
        before = sorted(generated.values_list("photo", flat=True))
        call_command("seed_demo", "--reset", stdout=StringIO())
        self.assertEqual(sorted(generated.values_list("photo", flat=True)), before)
        resolved = Report.objects.filter(status=Report.Status.RESOLVED)
        self.assertTrue(all(r.has_proof() for r in resolved))

    def test_reset_restores_states_after_a_rehearsal(self):
        call_command("seed_demo", stdout=StringIO())
        report = Report.objects.filter(status=Report.Status.NEW).first()
        report.status = Report.Status.IN_PROGRESS  # modifié pendant une répétition
        report.save()
        call_command("seed_demo", "--reset", stdout=StringIO())
        self.assertEqual(Report.objects.get(description=report.description).status, Report.Status.NEW)
