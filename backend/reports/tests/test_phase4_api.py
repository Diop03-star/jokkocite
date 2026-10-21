import shutil
import tempfile
from io import StringIO

from django.core.management import call_command
from django.test import override_settings
from rest_framework.test import APITestCase

from accounts.models import User
from communes.models import Category, Service
from reports.models import Report, ReportEvent

from .test_api import jpeg

MEDIA_ROOT = tempfile.mkdtemp()
STEP_50M = 0.00045


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class Phase4Tests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.author = User.objects.get(phone="770000011")
        cls.neighbor = User.objects.get(phone="770000012")
        cls.agent = User.objects.get(phone="770000002")
        cls.cleanliness = Category.objects.get(key="proprete")
        cls.lighting = Category.objects.get(key="eclairage")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def make_report(self, lat=14.68, lng=-17.45, **kwargs):
        data = {
            "reporter": self.author,
            "category": self.cleanliness,
            "title": "Dépôt sauvage",
            "description": "Ordures",
            "latitude": lat,
            "longitude": lng,
            "photo": jpeg(),
        }
        data.update(kwargs)
        report = Report(**data)
        report.refresh_priority()
        report.save()
        return report

    def resolve(self, report):
        report.events.create(actor=self.agent, type=ReportEvent.Type.PROOF_ADDED, photo=jpeg(), comment="Nettoyé")
        report.change_status(Report.Status.RESOLVED, actor=self.agent)

    # --- Carte publique -------------------------------------------------------

    def test_public_map_has_no_personal_data(self):
        self.make_report()
        response = self.client.get("/api/public/reports")
        self.assertEqual(response.status_code, 200)
        body = str(response.data)
        self.assertNotIn(self.author.phone, body)
        self.assertNotIn(self.author.full_name, body)
        self.assertNotIn("reporter", response.data[0])

    def test_public_map_filters(self):
        self.make_report()
        self.make_report(category=self.lighting)
        self.make_report(status=Report.Status.ASSIGNED)
        self.assertEqual(len(self.client.get("/api/public/reports?category=eclairage").data), 1)
        # « En attente » regroupe Nouveau et Affecté
        self.assertEqual(len(self.client.get("/api/public/reports?status=pending").data), 3)
        self.assertEqual(len(self.client.get("/api/public/reports?status=resolved").data), 0)

    def test_public_detail_without_account(self):
        report = self.make_report()
        response = self.client.get(f"/api/public/reports/{report.pk}")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["is_mine"])
        self.assertNotIn(self.author.phone, str(response.data))

    # --- « Je confirme » ------------------------------------------------------

    def test_confirm_raises_count_and_priority(self):
        report = self.make_report()
        for phone in ["770000012", "770000013", "770000003"]:
            self.client.force_authenticate(User.objects.get(phone=phone))
            response = self.client.post(f"/api/reports/{report.pk}/confirm")
            self.assertEqual(response.status_code, 200)
        report.refresh_from_db()
        self.assertEqual(report.confirmations_count, 3)
        self.assertEqual(report.priority_score, 2)  # base 1 + palier 3 confirmations

    def test_confirm_twice_counts_once_and_can_be_removed(self):
        report = self.make_report()
        self.client.force_authenticate(self.neighbor)
        self.client.post(f"/api/reports/{report.pk}/confirm")
        self.client.post(f"/api/reports/{report.pk}/confirm")
        report.refresh_from_db()
        self.assertEqual(report.confirmations_count, 1)
        self.assertTrue(self.client.get("/api/public/reports").data[0]["confirmed_by_me"])

        response = self.client.delete(f"/api/reports/{report.pk}/confirm")
        self.assertEqual(response.data["confirmations_count"], 0)

    def test_author_cannot_confirm_own_report(self):
        report = self.make_report()
        self.client.force_authenticate(self.author)
        self.assertEqual(self.client.post(f"/api/reports/{report.pk}/confirm").status_code, 400)

    def test_cannot_confirm_resolved_report(self):
        report = self.make_report()
        self.resolve(report)
        self.client.force_authenticate(self.neighbor)
        self.assertEqual(self.client.post(f"/api/reports/{report.pk}/confirm").status_code, 400)

    def test_anonymous_cannot_confirm(self):
        report = self.make_report()
        self.assertEqual(self.client.post(f"/api/reports/{report.pk}/confirm").status_code, 401)

    # --- Anti-doublon -------------------------------------------------------

    def test_nearby_finds_close_unresolved_same_category(self):
        close = self.make_report()
        self.make_report(lat=14.70)  # ≈ 2 km
        self.make_report(category=self.lighting)  # autre catégorie
        resolved = self.make_report()
        self.resolve(resolved)

        self.client.force_authenticate(self.neighbor)
        response = self.client.get(f"/api/reports/nearby?lat={14.68 + STEP_50M}&lng=-17.45&category=proprete")
        self.assertEqual([r["id"] for r in response.data], [close.pk])

    def test_nearby_requires_coordinates(self):
        self.assertEqual(self.client.get("/api/reports/nearby").status_code, 400)

    # --- Avis du citoyen sur la résolution ----------------------------------------

    def test_author_confirms_resolution(self):
        report = self.make_report()
        self.resolve(report)
        self.client.force_authenticate(self.author)
        response = self.client.post(f"/api/reports/{report.pk}/feedback", {"resolved": True}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["citizen_confirmed_resolution"])
        self.assertEqual(response.data["agent_note"], "Nettoyé")

    def test_still_there_reopens(self):
        report = self.make_report()
        self.resolve(report)
        self.client.force_authenticate(self.author)
        response = self.client.post(f"/api/reports/{report.pk}/feedback", {"resolved": False}, format="json")
        self.assertEqual(response.data["status"], "in_progress")
        self.assertTrue(report.events.filter(type=ReportEvent.Type.REOPENED).exists())

    def test_only_author_gives_feedback_on_resolved(self):
        report = self.make_report()
        self.client.force_authenticate(self.author)
        not_resolved = self.client.post(f"/api/reports/{report.pk}/feedback", {"resolved": True}, format="json")
        self.assertEqual(not_resolved.status_code, 400)
        self.resolve(report)
        self.client.force_authenticate(self.neighbor)
        other = self.client.post(f"/api/reports/{report.pk}/feedback", {"resolved": False}, format="json")
        self.assertEqual(other.status_code, 400)

    # --- Zones de la carte agent -----------------------------------------------

    def test_agent_zones(self):
        a = self.make_report()
        b = self.make_report(lat=14.68 + STEP_50M)
        self.make_report(lat=14.70)  # isolé
        self.client.force_authenticate(self.agent)
        zones = self.client.get("/api/agent/zones").data
        self.assertEqual(len(zones), 1)
        self.assertEqual(zones[0]["count"], 2)
        self.assertEqual({r["id"] for r in zones[0]["reports"]}, {a.pk, b.pk})
        self.assertEqual(zones[0]["suggested_service"]["name"], "Service propreté")

    def test_zone_assign_assigns_all(self):
        a = self.make_report()
        b = self.make_report(lat=14.68 + STEP_50M)
        service = Service.objects.get(name="Service voirie")
        self.client.force_authenticate(self.agent)
        response = self.client.post(
            "/api/agent/zones/assign", {"report_ids": [a.pk, b.pk], "assigned_service": service.pk}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.data)
        for report in (a, b):
            report.refresh_from_db()
            self.assertEqual(report.assigned_service, service)
            self.assertEqual(report.status, Report.Status.ASSIGNED)

    def test_zone_assign_to_default_service_still_moves_new_to_assigned(self):
        # Le service propreté est déjà pré-rempli par la catégorie : l'affectation explicite compte quand même.
        a = self.make_report()
        service = Service.objects.get(name="Service propreté")
        self.assertEqual(a.assigned_service, service)
        self.client.force_authenticate(self.agent)
        self.client.post("/api/agent/zones/assign", {"report_ids": [a.pk], "assigned_service": service.pk}, format="json")
        a.refresh_from_db()
        self.assertEqual(a.status, Report.Status.ASSIGNED)
        self.assertTrue(a.events.filter(type=ReportEvent.Type.ASSIGNED).exists())

    def test_zones_reserved_to_municipal(self):
        self.client.force_authenticate(self.author)
        self.assertEqual(self.client.get("/api/agent/zones").status_code, 403)
        self.assertEqual(self.client.post("/api/agent/zones/assign", {}, format="json").status_code, 403)
