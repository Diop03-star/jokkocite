import io
import os
import shutil
from unittest import mock
import tempfile
from io import StringIO

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from reports.management.commands.seed import CATEGORIES, SERVICES
from accounts.models import User
from reports.models import Report, ReportEvent

MEDIA_ROOT = tempfile.mkdtemp()

# Près du marché Sandaga (Plateau)
PLATEAU = {"latitude": 14.6695, "longitude": -17.4378}


def jpeg(name="photo.jpg"):
    buffer = io.BytesIO()
    Image.new("RGB", (40, 30), "green").save(buffer, "JPEG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class ReportApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.citizen = User.objects.get(phone="770000011")
        cls.other = User.objects.get(phone="770000012")
        cls.agent = User.objects.get(phone="770000002")
        cls.unverified = User.objects.create_user("771111111", "Dakar2026!", full_name="Non Vérifié")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        cache.clear()

    def post_report(self, user=None, **overrides):
        self.client.force_authenticate(user or self.citizen)
        data = {
            "category": "proprete",
            "description": "Dépôt sauvage d'ordures près du marché",
            "landmark": "en face de la pharmacie",
            "photo": jpeg(),
            **PLATEAU,
        }
        data.update(overrides)
        data = {k: v for k, v in data.items() if v is not None}
        return self.client.post("/api/reports", data, format="multipart")

    # --- Création ---------------------------------------------------------

    def test_create_report(self):
        response = self.post_report()
        self.assertEqual(response.status_code, 201, response.data)
        report = Report.objects.get(pk=response.data["id"])
        self.assertEqual(report.reporter, self.citizen)
        self.assertEqual(report.status, Report.Status.NEW)
        self.assertEqual(report.title, "Dépôt sauvage · en face de la pharmacie")
        self.assertEqual(report.neighborhood.name, "Plateau")  # déduit du GPS
        self.assertEqual(report.assigned_service.name, "Service propreté")  # table de correspondance
        self.assertEqual(report.suggested_category.key, "proprete")
        self.assertEqual(report.priority, Report.Priority.LOW)
        self.assertEqual(report.events.get().type, ReportEvent.Type.CREATED)
        self.assertIn("events", response.data)

    def test_lighting_danger_gets_medium_priority(self):
        response = self.post_report(category="eclairage", description="Poteau instable, des fils pendent")
        report = Report.objects.get(pk=response.data["id"])
        self.assertEqual(report.priority_score, 3)
        self.assertEqual(report.priority, Report.Priority.MEDIUM)

    def test_photo_is_required(self):
        response = self.post_report(photo=None)
        self.assertEqual(response.status_code, 400)
        self.assertIn("photo", response.data)

    def test_photo_must_be_an_image(self):
        fake = SimpleUploadedFile("photo.jpg", b"pas une image", content_type="image/jpeg")
        self.assertEqual(self.post_report(photo=fake).status_code, 400)

    def test_position_outside_commune_is_refused(self):
        response = self.post_report(latitude=48.85, longitude=2.35)
        self.assertEqual(response.status_code, 400)

    def test_unknown_category_is_refused(self):
        self.assertEqual(self.post_report(category="eau").status_code, 400)

    def test_anonymous_can_report_and_gets_follow_token(self):
        self.client.force_authenticate(None)
        data = {"category": "proprete", "description": "Dépôt sauvage d'ordures", "photo": jpeg(), **PLATEAU}
        response = self.client.post("/api/reports", data, format="multipart")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIsNone(Report.objects.get(pk=response.data["id"]).reporter)
        self.assertTrue(response.data["follow_token"])

    def test_chosen_title_is_kept(self):
        response = self.post_report(title="Ordures devant l'école")
        self.assertEqual(Report.objects.get(pk=response.data["id"]).title, "Ordures devant l'école")

    def test_follow_attaches_anonymous_report(self):
        self.client.force_authenticate(None)
        data = {"category": "proprete", "description": "Dépôt sauvage d'ordures", "photo": jpeg(), **PLATEAU}
        created = self.client.post("/api/reports", data, format="multipart").data
        url = f"/api/reports/{created['id']}/follow"

        self.client.force_authenticate(self.citizen)
        self.assertEqual(self.client.post(url, {"token": "faux"}, format="json").status_code, 400)
        self.assertEqual(self.client.post(url, {"token": created["follow_token"]}, format="json").status_code, 200)
        self.assertEqual(Report.objects.get(pk=created["id"]).reporter, self.citizen)

        # Le même jeton ne permet pas à un autre compte de s'en emparer.
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(url, {"token": created["follow_token"]}, format="json").status_code, 400)

    @mock.patch.dict(os.environ, {"LLM_API_KEY": "", "GEMINI_API_KEY": ""})
    def test_suggest_without_ai_returns_empty_suggestion(self):
        self.client.force_authenticate(None)
        response = self.client.post("/api/reports/suggest", {"photo": jpeg()}, format="multipart")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertFalse(response.data["by_ai"])

    def test_unverified_phone_cannot_report(self):
        self.assertEqual(self.post_report(user=self.unverified).status_code, 403)

    def test_rate_limit_five_per_hour(self):
        for _ in range(5):
            self.assertEqual(self.post_report().status_code, 201)
        self.assertEqual(self.post_report().status_code, 429)

    # --- Consultation -----------------------------------------------------

    def test_mine_lists_only_my_reports(self):
        self.post_report()
        self.post_report(user=self.other)
        self.client.force_authenticate(self.citizen)
        response = self.client.get("/api/reports/mine")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["category"]["short_label"], "Propreté")

    def test_mine_status_filter(self):
        self.post_report()
        self.client.force_authenticate(self.citizen)
        self.assertEqual(len(self.client.get("/api/reports/mine?status=resolved").data), 0)
        self.assertEqual(len(self.client.get("/api/reports/mine?status=new,assigned").data), 1)

    def test_detail_visible_to_reporter_and_agent_only(self):
        report_id = self.post_report().data["id"]
        url = f"/api/reports/{report_id}"

        self.client.force_authenticate(self.citizen)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_authenticate(self.agent)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_detail_does_not_expose_phone(self):
        report_id = self.post_report().data["id"]
        self.client.force_authenticate(self.citizen)
        body = str(self.client.get(f"/api/reports/{report_id}").data)
        self.assertNotIn(self.citizen.phone, body)

    def test_photo_storage_failure_gives_clear_503_and_saves_nothing(self):
        from unittest import mock

        from config.cloudinary_storage import PhotoStorageError

        with mock.patch(
            "django.core.files.storage.FileSystemStorage._save", side_effect=PhotoStorageError("Invalid api_key")
        ):
            response = self.post_report()
        self.assertEqual(response.status_code, 503)
        self.assertIn("stockage des photos", response.data["detail"])
        self.assertEqual(Report.objects.count(), 0)

    def test_config_is_public(self):
        self.client.force_authenticate(None)
        response = self.client.get("/api/config")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["categories"]), len(CATEGORIES))
        self.assertEqual(len(response.data["neighborhoods"]), 12)
