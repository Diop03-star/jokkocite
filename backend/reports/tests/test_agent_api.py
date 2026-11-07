import shutil
import tempfile
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from reports.management.commands.seed import CATEGORIES, SERVICES
from accounts.models import User
from communes.models import Category, Service
from reports.models import Report, ReportEvent

from .test_api import jpeg

MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class AgentApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.citizen = User.objects.get(phone="770000011")
        cls.agent = User.objects.get(phone="770000002")
        cls.admin = User.objects.get(phone="770000001")
        cls.cleanliness = Category.objects.get(key="proprete")
        cls.lighting = Category.objects.get(key="eclairage")
        cls.lighting_service = Service.objects.get(name="Ville de Dakar · Éclairage public")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.client.force_authenticate(self.agent)

    def make_report(self, **kwargs):
        data = {
            "reporter": self.citizen,
            "category": self.cleanliness,
            "title": "Dépôt sauvage",
            "description": "Ordures",
            "latitude": 14.68,
            "longitude": -17.45,
            "photo": jpeg(),
        }
        data.update(kwargs)
        report = Report(**data)
        report.refresh_priority()
        report.save()
        return report

    def url(self, report, suffix=""):
        return f"/api/agent/reports/{report.pk}{suffix}"

    # --- Permissions --------------------------------------------------------

    def test_citizen_cannot_access_agent_space(self):
        report = self.make_report()
        self.client.force_authenticate(self.citizen)
        self.assertEqual(self.client.get("/api/agent/reports").status_code, 403)
        self.assertEqual(self.client.get(self.url(report)).status_code, 403)
        self.assertEqual(self.client.patch(self.url(report), {"status": "in_progress"}).status_code, 403)
        self.assertEqual(self.client.get("/api/agent/options").status_code, 403)

    def test_anonymous_cannot_access_agent_space(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/agent/reports").status_code, 401)

    def test_admin_can_access_agent_space(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get("/api/agent/reports").status_code, 200)

    # --- Liste ----------------------------------------------------------------

    def test_list_sorted_by_priority_with_resolved_last(self):
        low = self.make_report(title="faible")
        high = self.make_report(title="élevée", confirmations_count=12, category=self.lighting)
        done = self.make_report(title="réglé", confirmations_count=20, status=Report.Status.RESOLVED)
        ids = [r["id"] for r in self.client.get("/api/agent/reports").data]
        self.assertEqual(ids, [high.pk, low.pk, done.pk])

    def test_list_refreshes_priority_with_age(self):
        report = self.make_report(created_at=timezone.now() - timedelta(days=4))
        report.priority_score = 0
        report.save(update_fields=["priority_score"])
        self.client.get("/api/agent/reports")
        report.refresh_from_db()
        self.assertEqual(report.priority_score, 2)  # base 1 + 1 (plus de 3 jours)

    def test_filters(self):
        self.make_report()
        self.make_report(category=self.lighting)
        late = self.make_report(created_at=timezone.now() - timedelta(days=5))
        self.assertEqual(len(self.client.get("/api/agent/reports?category=eclairage").data), 1)
        self.assertEqual(len(self.client.get("/api/agent/reports?status=new").data), 3)
        overdue = self.client.get("/api/agent/reports?overdue=true").data
        self.assertEqual([r["id"] for r in overdue], [late.pk])
        self.assertTrue(overdue[0]["is_overdue"])
        self.assertEqual(len(self.client.get("/api/agent/reports?period=2").data), 2)
        service_id = self.lighting_service.pk
        self.assertEqual(len(self.client.get(f"/api/agent/reports?service={service_id}").data), 1)

    def test_detail_exposes_reporter_phone_and_reasons(self):
        report = self.make_report(confirmations_count=4)
        data = self.client.get(self.url(report)).data
        self.assertEqual(data["reporter"]["phone"], "770000011")
        self.assertEqual(len(data["priority_reasons"]), 2)
        self.assertFalse(data["has_proof"])

    # --- Affectation, statut, preuve -----------------------------------------

    def test_assign_moves_new_to_assigned(self):
        report = self.make_report()
        response = self.client.patch(
            self.url(report), {"assigned_service": self.lighting_service.pk, "assigned_agent": self.agent.pk}
        )
        self.assertEqual(response.status_code, 200, response.data)
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.ASSIGNED)
        self.assertEqual(report.assigned_agent, self.agent)
        event = report.events.get(type=ReportEvent.Type.ASSIGNED)
        self.assertIn("Ville de Dakar · Éclairage public", event.comment)

    def test_status_and_comment(self):
        report = self.make_report()
        response = self.client.patch(self.url(report), {"status": "in_progress", "comment": "Équipe en route"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "in_progress")
        types = [e["type"] for e in response.data["events"]]
        self.assertIn("comment", types)
        self.assertIn("status_changed", types)

    def test_resolved_without_proof_is_refused_and_nothing_saved(self):
        report = self.make_report()
        response = self.client.patch(self.url(report), {"status": "resolved", "comment": "Fait"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("status", response.data)
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.NEW)
        self.assertFalse(report.events.filter(type=ReportEvent.Type.COMMENT).exists())  # tout ou rien

    def test_resolved_with_proof_in_same_request(self):
        report = self.make_report()
        response = self.client.patch(
            self.url(report),
            {"status": "resolved", "comment": "Dépôt enlevé", "proof_photo": jpeg("apres.jpg")},
            format="multipart",
        )
        self.assertEqual(response.status_code, 200, response.data)
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.RESOLVED)
        self.assertIsNotNone(report.resolved_at)
        self.assertTrue(response.data["has_proof"])

        # Le citoyen voit la photo « après » dans son dossier
        self.client.force_authenticate(self.citizen)
        self.assertIsNotNone(self.client.get(f"/api/reports/{report.pk}").data["proof_photo"])

    def test_cannot_go_back_to_new(self):
        report = self.make_report(status=Report.Status.IN_PROGRESS)
        self.assertEqual(self.client.patch(self.url(report), {"status": "new"}).status_code, 400)

    def test_category_correction_follows_service_and_priority(self):
        report = self.make_report(description="Poteau instable")
        response = self.client.patch(self.url(report), {"category": "eclairage"})
        self.assertEqual(response.status_code, 200)
        report.refresh_from_db()
        self.assertEqual(report.category, self.lighting)
        self.assertEqual(report.assigned_service, self.lighting_service)
        self.assertEqual(report.priority_score, 3)  # éclairage 2 + mot-clé « instable »
        self.assertTrue(report.events.filter(type=ReportEvent.Type.CATEGORY_CHANGED).exists())

    def test_events_endpoint(self):
        report = self.make_report()
        self.assertEqual(self.client.post(self.url(report, "/events"), {}).status_code, 400)
        response = self.client.post(self.url(report, "/events"), {"proof_photo": jpeg()}, format="multipart")
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["has_proof"])

    def test_options(self):
        data = self.client.get("/api/agent/options").data
        self.assertEqual(len(data["services"]), len(SERVICES))
        self.assertEqual(len(data["agents"]), 3)  # 2 agents + 1 admin
        self.assertEqual(len(data["statuses"]), 4)


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class AiIntegrationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.citizen = User.objects.get(phone="770000011")
        cls.agent = User.objects.get(phone="770000002")

    def analysis(self, **overrides):
        from reports.services.ai import Analysis

        data = {
            "category_key": "eclairage",
            "title": "Poteau penché",
            "summary": "Poteau instable, prévoir une sécurisation.",
            "risk": "élevé",
            "risk_reason": "Fils à nu",
            "relevant": True,
            "source": "gemini-test",
        }
        data.update(overrides)
        return Analysis(**data)

    def test_creation_stores_ai_suggestions_without_changing_choice(self):
        from unittest import mock

        from django.core.cache import cache

        cache.clear()
        self.client.force_authenticate(self.citizen)
        with mock.patch("reports.serializers.analyze_report", return_value=self.analysis()) as analyze:
            response = self.client.post(
                "/api/reports",
                {"category": "proprete", "description": "Il y a un poteau", "latitude": 14.68, "longitude": -17.45, "photo": jpeg()},
                format="multipart",
            )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(analyze.call_args.args[3])  # la photo est transmise à l'IA
        report = Report.objects.get(pk=response.data["id"])
        self.assertEqual(report.category.key, "proprete")  # choix du citoyen conservé
        self.assertEqual(report.suggested_category.key, "eclairage")  # simple suggestion
        self.assertEqual(report.title, "Poteau penché")
        self.assertEqual(report.ai_source, "gemini-test")

        self.client.force_authenticate(self.agent)
        detail = self.client.get(f"/api/agent/reports/{report.pk}").data
        self.assertEqual(detail["ai_summary"], "Poteau instable, prévoir une sécurisation.")
        self.assertTrue(detail["ai_by_model"])
        # La priorité reste celle des règles (l'avis « risque élevé » de l'IA ne la change pas)
        self.assertEqual(detail["priority"], "low")

    def test_agent_can_rerun_analysis(self):
        from unittest import mock

        report = Report(
            reporter=self.citizen, category=Category.objects.get(key="proprete"), title="Ancien titre",
            description="Poteau", latitude=14.68, longitude=-17.45, photo=jpeg(), ai_source="mots-clés",
        )
        report.refresh_priority()
        report.save()
        self.client.force_authenticate(self.agent)
        with mock.patch("reports.agent_views.analyze_report", return_value=self.analysis()):
            response = self.client.post(f"/api/agent/reports/{report.pk}/analyze")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["ai_source"], "gemini-test")
        self.assertEqual(response.data["status"], "new")

        self.client.force_authenticate(self.citizen)
        self.assertEqual(self.client.post(f"/api/agent/reports/{report.pk}/analyze").status_code, 403)
