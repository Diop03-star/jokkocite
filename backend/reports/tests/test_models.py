from io import StringIO
import shutil
import tempfile
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.utils import timezone

from reports.management.commands.seed import CATEGORIES, SERVICES
from accounts.models import User
from communes.models import Category
from reports.models import Confirmation, Report, ReportEvent

# Plus petit GIF valide, pour simuler une photo
TINY_GIF = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04"
    b"\x00\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)
MEDIA_ROOT = tempfile.mkdtemp()


def photo(name="photo.gif"):
    return SimpleUploadedFile(name, TINY_GIF, content_type="image/gif")


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class ReportModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.citizen = User.objects.get(phone="770000011")
        cls.other_citizen = User.objects.get(phone="770000012")
        cls.agent = User.objects.get(phone="770000002")
        cls.cleanliness = Category.objects.get(key="proprete")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def make_report(self, **kwargs):
        defaults = {
            "reporter": self.citizen,
            "category": self.cleanliness,
            "description": "Dépôt sauvage près du marché",
            "latitude": 14.681,
            "longitude": -17.450,
            "photo": photo(),
        }
        defaults.update(kwargs)
        return Report.objects.create(**defaults)

    def test_due_at_and_service_come_from_category(self):
        report = self.make_report()
        self.assertEqual(report.due_at, report.created_at + timedelta(hours=72))
        self.assertEqual(report.assigned_service, self.cleanliness.default_service)

    def test_overdue(self):
        report = self.make_report(created_at=timezone.now() - timedelta(days=4))
        self.assertTrue(report.is_overdue)

    def test_one_confirmation_per_user(self):
        report = self.make_report()
        Confirmation.objects.create(report=report, user=self.other_citizen)
        with self.assertRaises(IntegrityError):
            Confirmation.objects.create(report=report, user=self.other_citizen)

    def test_resolved_refused_without_proof(self):
        report = self.make_report()
        with self.assertRaises(ValidationError):
            report.change_status(Report.Status.RESOLVED, actor=self.agent)
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.NEW)

    def test_resolved_accepted_with_proof(self):
        report = self.make_report()
        ReportEvent.objects.create(
            report=report, actor=self.agent, type=ReportEvent.Type.PROOF_ADDED, photo=photo("preuve.gif")
        )
        event = report.change_status(Report.Status.RESOLVED, actor=self.agent)
        self.assertEqual(report.status, Report.Status.RESOLVED)
        self.assertIsNotNone(report.resolved_at)
        self.assertEqual(event.from_status, Report.Status.NEW)
        self.assertEqual(event.to_status, Report.Status.RESOLVED)

    def test_reopen_goes_back_to_in_progress(self):
        report = self.make_report()
        ReportEvent.objects.create(
            report=report, actor=self.agent, type=ReportEvent.Type.PROOF_ADDED, photo=photo("preuve.gif")
        )
        report.change_status(Report.Status.RESOLVED, actor=self.agent)
        event = report.reopen(actor=self.citizen)
        self.assertEqual(report.status, Report.Status.IN_PROGRESS)
        self.assertIsNone(report.resolved_at)
        self.assertEqual(event.type, ReportEvent.Type.REOPENED)

    def test_refresh_priority_uses_confirmations(self):
        report = self.make_report(confirmations_count=14)
        result = report.refresh_priority()
        self.assertEqual(result.score, 3)
        self.assertEqual(report.priority, Report.Priority.MEDIUM)


class SeedTests(TestCase):
    def test_seed_is_idempotent(self):
        call_command("seed", stdout=StringIO())
        call_command("seed", stdout=StringIO())
        self.assertEqual(Category.objects.count(), len(CATEGORIES))

    def test_seed_repairs_empty_demo_password(self):
        call_command("seed", stdout=StringIO())
        agent = User.objects.get(phone="770000002")
        agent.set_password("")
        agent.save()
        call_command("seed", stdout=StringIO())
        agent.refresh_from_db()
        self.assertFalse(agent.check_password(""))
        self.assertTrue(agent.check_password("jokko2026"))

    def test_seed_keeps_a_changed_password(self):
        call_command("seed", stdout=StringIO())
        agent = User.objects.get(phone="770000002")
        agent.set_password("nouveau-mot-de-passe")
        agent.save()
        call_command("seed", stdout=StringIO())
        agent.refresh_from_db()
        self.assertTrue(agent.check_password("nouveau-mot-de-passe"))
        self.assertEqual(User.objects.filter(role=User.Role.AGENT).count(), 2)
