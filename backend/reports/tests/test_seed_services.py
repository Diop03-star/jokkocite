"""Le seed oriente vers les vraies structures et fait migrer les anciens services génériques."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from communes.models import Category, Commune, Service


class SeedServicesTests(TestCase):
    def test_categories_go_to_real_structures(self):
        call_command("seed", stdout=StringIO())
        routing = dict(Category.objects.values_list("key", "default_service__name"))
        self.assertEqual(routing["proprete"], "SONAGED")
        self.assertEqual(routing["inondation"], "ONAS")
        self.assertEqual(routing["eclairage"], "Ville de Dakar · Éclairage public")
        self.assertTrue(routing["voie"].startswith("Commune"))

    def test_old_generic_service_is_renamed(self):
        commune = Commune.objects.create(name="Dakar (prototype)")
        old = Service.objects.create(commune=commune, name="Service propreté")
        call_command("seed", stdout=StringIO())
        old.refresh_from_db()
        self.assertEqual(old.name, "SONAGED")
        self.assertFalse(Service.objects.filter(name__startswith="Service ").exists())

    def test_old_service_merged_when_new_one_exists(self):
        call_command("seed", stdout=StringIO())
        commune = Commune.objects.get(name="Dakar (prototype)")
        Service.objects.create(commune=commune, name="Service éclairage")
        call_command("seed", stdout=StringIO())
        self.assertFalse(Service.objects.filter(name="Service éclairage").exists())
        self.assertEqual(Service.objects.count(), 6)
