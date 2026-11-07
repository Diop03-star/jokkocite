from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from rest_framework.test import APITestCase

from accounts.models import User
from accounts.phone import normalize_phone


class NormalizePhoneTests(SimpleTestCase):
    def test_accepted_formats(self):
        for raw in ["770000001", "77 000 00 01", "+221 77 000 00 01", "00221770000001", "77-000-00-01"]:
            self.assertEqual(normalize_phone(raw), "770000001", raw)

    def test_rejected(self):
        for raw in ["", None, "123", "330000001", "7700000011", "abc"]:
            self.assertIsNone(normalize_phone(raw), raw)


@override_settings(DEMO_MODE=True)
class AuthFlowTests(APITestCase):
    def setUp(self):
        cache.clear()

    def register(self, phone="77 123 45 67", password="Dakar2026!"):
        return self.client.post(
            "/api/auth/register", {"full_name": "Awa  Diop", "phone": phone, "password": password}, format="json"
        )

    def test_register_creates_unverified_citizen(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["demo_mode"])
        user = User.objects.get(phone="771234567")
        self.assertEqual(user.full_name, "Awa Diop")
        self.assertEqual(user.role, User.Role.CITIZEN)
        self.assertFalse(user.phone_verified)

    def test_register_rejects_invalid_phone_and_weak_password(self):
        self.assertEqual(self.register(phone="12345").status_code, 400)
        self.assertEqual(self.register(password="123").status_code, 400)

    def test_verify_with_wrong_code_fails(self):
        self.register()
        response = self.client.post("/api/auth/verify-phone", {"phone": "771234567", "code": "000000"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.get(phone="771234567").phone_verified)

    def test_verify_with_demo_code_returns_tokens(self):
        self.register()
        response = self.client.post("/api/auth/verify-phone", {"phone": "771234567", "code": "123456"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertTrue(response.data["user"]["phone_verified"])
        # Le code ne sert qu'une fois
        again = self.client.post("/api/auth/verify-phone", {"phone": "771234567", "code": "123456"}, format="json")
        self.assertEqual(again.status_code, 400)

    def test_code_blocked_after_too_many_attempts(self):
        self.register()
        for _ in range(5):
            self.client.post("/api/auth/verify-phone", {"phone": "771234567", "code": "000000"}, format="json")
        response = self.client.post("/api/auth/verify-phone", {"phone": "771234567", "code": "123456"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_cannot_register_twice_once_verified(self):
        self.register()
        self.client.post("/api/auth/verify-phone", {"phone": "771234567", "code": "123456"}, format="json")
        self.assertEqual(self.register().status_code, 400)

    def test_login_accepts_any_phone_format_and_returns_user(self):
        self.register()
        response = self.client.post(
            "/api/auth/login", {"phone": "+221 77 123 45 67", "password": "Dakar2026!"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["first_name"], "Awa")

        me = self.client.get("/api/me", HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        self.assertEqual(me.data["phone"], "771234567")

    def test_login_wrong_password(self):
        self.register()
        response = self.client.post("/api/auth/login", {"phone": "771234567", "password": "nope"}, format="json")
        self.assertEqual(response.status_code, 401)


@override_settings(DEMO_MODE=True)
class PhoneOnlyLoginTests(APITestCase):
    """« Suivre mon dossier » : un numéro et un code, sans nom ni mot de passe."""

    def setUp(self):
        cache.clear()

    def start(self, phone, full_name="Moussa  Ndiaye"):
        return self.client.post("/api/auth/phone", {"phone": phone, "full_name": full_name}, format="json")

    def verify(self, phone, code="123456", **extra):
        return self.client.post("/api/auth/verify-phone", {"phone": phone, "code": code, **extra}, format="json")

    def test_new_number_gets_an_account(self):
        self.assertEqual(self.start("77 222 33 44").status_code, 200)
        response = self.verify("772223344")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        user = User.objects.get(phone="772223344")
        self.assertTrue(user.phone_verified)
        self.assertEqual(user.full_name, "Moussa Ndiaye")
        self.assertFalse(user.has_usable_password())

    def test_name_is_required(self):
        self.assertEqual(self.start("772223344", full_name="").status_code, 400)

    def test_existing_citizen_logs_in_with_code(self):
        User.objects.create_user("772223345", "Dakar2026!", full_name="Awa Diop", phone_verified=True)
        self.start("772223345", full_name="Quelqu'un d'autre")
        # Avant le code, le nom du compte existant ne change pas.
        self.assertEqual(User.objects.get(phone="772223345").full_name, "Awa Diop")
        self.assertEqual(self.verify("772223345", full_name="Awa Diop Sarr").status_code, 200)
        self.assertEqual(User.objects.get(phone="772223345").full_name, "Awa Diop Sarr")

    def test_municipal_account_cannot_use_code(self):
        User.objects.create_user("772223346", "Dakar2026!", full_name="Agent", role=User.Role.AGENT, phone_verified=True)
        self.assertEqual(self.start("772223346").status_code, 200)  # même réponse, mais pas de code
        self.assertEqual(self.verify("772223346").status_code, 400)
