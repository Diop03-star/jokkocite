import shutil
import tempfile
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from communes.models import Category, Neighborhood
from reports.models import Report

from .test_api import jpeg

MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class DashboardTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.citizen = User.objects.get(phone="770000011")
        cls.agent = User.objects.get(phone="770000002")
        cls.cleanliness = Category.objects.get(key="proprete")
        cls.lighting = Category.objects.get(key="eclairage")
        cls.medina = Neighborhood.objects.get(name="Médina")
        cls.plateau = Neighborhood.objects.get(name="Plateau")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def make(self, days_ago=1, resolved_after_days=None, **kwargs):
        now = timezone.now()
        data = {
            "reporter": self.citizen,
            "category": self.cleanliness,
            "neighborhood": self.medina,
            "title": "Dépôt",
            "description": "Ordures",
            "latitude": 14.68,
            "longitude": -17.45,
            "photo": jpeg(),
            "created_at": now - timedelta(days=days_ago),
        }
        data.update(kwargs)
        if resolved_after_days is not None:
            data["status"] = Report.Status.RESOLVED
            data["resolved_at"] = data["created_at"] + timedelta(days=resolved_after_days)
        report = Report(**data)
        report.refresh_priority()
        report.save()
        return report

    def test_stats(self):
        self.make(days_ago=10, resolved_after_days=2)  # Médina, 2 j
        self.make(days_ago=10, resolved_after_days=4, neighborhood=self.plateau)  # Plateau, 4 j (> 3 j prévus)
        self.make(days_ago=5)  # en retard (> 72 h)
        self.make(days_ago=1, category=self.lighting, confirmations_count=12)  # 2 + 2 = 4 → moyenne
        self.make(days_ago=60)  # hors période de 30 jours, mais en retard aujourd'hui

        self.client.force_authenticate(self.agent)
        data = self.client.get("/api/dashboard/stats?period=30").data
        self.assertEqual(data["received"], 4)
        self.assertEqual(data["resolved"], 2)
        self.assertEqual(data["resolution_rate"], 50)
        self.assertEqual(data["avg_resolution_days"], 3.0)
        self.assertEqual(data["overdue"], 2)
        categories = {c["key"]: c for c in data["by_category"]}
        self.assertEqual(categories["proprete"]["received"], 3)
        self.assertEqual(categories["proprete"]["resolved"], 2)
        self.assertEqual(categories["eclairage"]["received"], 1)
        delays = data["delay_by_neighborhood"]
        self.assertEqual([(d["name"], d["avg_days"], d["over_sla"]) for d in delays], [("Plateau", 4.0, True), ("Médina", 2.0, False)])
        self.assertEqual(len(data["urgent"]), 2)  # les deux dossiers en retard
        self.assertTrue(all(u["is_overdue"] for u in data["urgent"]))

    def test_all_time_and_empty(self):
        self.client.force_authenticate(self.agent)
        empty = self.client.get("/api/dashboard/stats").data
        self.assertEqual(empty["received"], 0)
        self.assertIsNone(empty["resolution_rate"])
        self.assertIsNone(empty["avg_resolution_days"])
        self.make(days_ago=90)
        self.assertEqual(self.client.get("/api/dashboard/stats?period=").data["received"], 1)

    def test_reserved_to_municipal(self):
        self.client.force_authenticate(self.citizen)
        self.assertEqual(self.client.get("/api/dashboard/stats").status_code, 403)
