"""« Je m'en occupe » : un habitant règle lui-même un petit problème de propreté."""

import shutil
import tempfile
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from communes.models import Category
from reports.models import Report, ReportEvent

from .test_api import jpeg

MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class CitizenActionTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.author = User.objects.get(phone="770000011")
        cls.neighbor = User.objects.get(phone="770000012")
        cls.other = User.objects.get(phone="770000013")
        cls.agent = User.objects.get(phone="770000002")
        cls.cleanliness = Category.objects.get(key="proprete")
        cls.lighting = Category.objects.get(key="eclairage")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def make_report(self, **kwargs):
        data = {
            "reporter": self.author,
            "category": self.cleanliness,
            "title": "Sacs d'ordures",
            "description": "Sacs éventrés sur le trottoir",
            "latitude": 14.68,
            "longitude": -17.45,
            "photo": jpeg(),
        }
        data.update(kwargs)
        report = Report(**data)
        report.refresh_priority()
        report.save()
        return report

    def claim(self, report, user):
        self.client.force_authenticate(user)
        return self.client.post(f"/api/reports/{report.pk}/claim")

    def send_proof(self, report, user, photo=True):
        self.client.force_authenticate(user)
        data = {"comment": "Nettoyé avec les voisins"}
        if photo:
            data["proof_photo"] = jpeg("apres.jpg")
        return self.client.post(f"/api/reports/{report.pk}/resolve", data, format="multipart")

    # --- Prise en charge ------------------------------------------------------

    def test_claim_does_not_block_the_municipality(self):
        report = self.make_report()
        response = self.claim(report, self.neighbor)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["claim"]["by_me"])
        report.refresh_from_db()
        # Le statut ne change pas : le dossier reste dans la file de la mairie.
        self.assertEqual(report.status, Report.Status.NEW)
        self.assertEqual(report.claimed_by, self.neighbor)
        self.assertTrue(report.events.filter(type=ReportEvent.Type.CITIZEN_CLAIMED).exists())

    def test_public_map_shows_claim_without_name(self):
        claimed = self.make_report()
        free = self.make_report(title="Autre dépôt")
        lighting = self.make_report(category=self.lighting, title="Lampadaire")
        self.claim(claimed, self.neighbor)

        self.client.force_authenticate(None)
        rows = {r["id"]: r for r in self.client.get("/api/public/reports").data}
        self.assertTrue(rows[claimed.pk]["claimed"])
        self.assertIsNotNone(rows[claimed.pk]["claim"]["until"])
        self.assertFalse(rows[claimed.pk]["claim"]["by_me"])
        self.assertNotIn(self.neighbor.full_name, str(rows[claimed.pk]))
        # Bouton « Je m'en occupe » sur la carte : seulement pour la propreté.
        self.assertIsNone(rows[free.pk]["claim"])
        self.assertTrue(rows[free.pk]["citizen_action_allowed"])
        self.assertFalse(rows[lighting.pk]["citizen_action_allowed"])

        self.client.force_authenticate(self.neighbor)
        rows = {r["id"]: r for r in self.client.get("/api/public/reports").data}
        self.assertTrue(rows[claimed.pk]["claim"]["by_me"])

    def test_claim_refused_for_lighting(self):
        report = self.make_report(category=self.lighting)
        response = self.claim(report, self.neighbor)
        self.assertEqual(response.status_code, 400)
        self.assertIn("structure responsable", response.data["detail"])

    def test_claim_refused_for_agents(self):
        report = self.make_report()
        self.assertEqual(self.claim(report, self.agent).status_code, 400)

    def test_only_one_claimer_at_a_time(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        response = self.claim(report, self.other)
        self.assertEqual(response.status_code, 400)
        self.assertIn("déjà", response.data["detail"])

    def test_only_one_active_claim_per_citizen(self):
        self.claim(self.make_report(), self.neighbor)
        response = self.claim(self.make_report(), self.neighbor)
        self.assertEqual(response.status_code, 400)
        self.assertIn("autre problème", response.data["detail"])

    def test_claim_expires_after_48_hours(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        later = timezone.now() + timedelta(hours=49)
        with patch("django.utils.timezone.now", return_value=later):
            # Un autre habitant peut reprendre le dossier, et la preuve tardive est refusée.
            self.assertEqual(self.send_proof(report, self.neighbor).status_code, 400)
            self.assertEqual(self.claim(report, self.other).status_code, 200)

    def test_release_claim(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        self.client.force_authenticate(self.neighbor)
        response = self.client.delete(f"/api/reports/{report.pk}/claim")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["claim"])
        self.assertEqual(self.claim(report, self.other).status_code, 200)

    def test_public_data_never_shows_the_claimer(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        self.client.force_authenticate(None)
        detail = self.client.get(f"/api/public/reports/{report.pk}").data
        self.assertFalse(detail["claim"]["by_me"])
        self.assertNotIn(self.neighbor.full_name, str(detail))
        self.assertTrue(self.client.get("/api/public/reports").data[0]["claimed"])

    # --- Photo de preuve de l'habitant ------------------------------------------

    def test_citizen_resolves_with_proof(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        response = self.send_proof(report, self.neighbor)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "resolved")
        self.assertTrue(response.data["resolved_by_citizen"])
        self.assertEqual(response.data["citizen_note"], "Nettoyé avec les voisins")
        self.assertIsNotNone(response.data["proof_photo"])
        self.assertIsNone(response.data["claim"])

    def test_proof_photo_is_required(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        self.assertEqual(self.send_proof(report, self.neighbor, photo=False).status_code, 400)
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.NEW)

    def test_proof_refused_without_claim(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        self.assertEqual(self.send_proof(report, self.other).status_code, 400)

    def test_author_can_reopen_a_citizen_resolution(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        self.send_proof(report, self.neighbor)
        self.client.force_authenticate(self.author)
        response = self.client.post(f"/api/reports/{report.pk}/feedback", {"resolved": False}, format="json")
        self.assertEqual(response.data["status"], "in_progress")
        self.assertFalse(response.data["resolved_by_citizen"])

    def test_agent_resolution_clears_the_claim(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        report.events.create(actor=self.agent, type=ReportEvent.Type.PROOF_ADDED, photo=jpeg())
        report.change_status(Report.Status.RESOLVED, actor=self.agent)
        report.refresh_from_db()
        self.assertIsNone(report.claimed_by)
        self.assertFalse(report.resolved_by_citizen)

    def test_agent_sees_who_is_on_it(self):
        report = self.make_report()
        self.claim(report, self.neighbor)
        self.client.force_authenticate(self.agent)
        data = self.client.get(f"/api/agent/reports/{report.pk}").data
        self.assertEqual(data["citizen_claim"]["by"], self.neighbor.full_name)
