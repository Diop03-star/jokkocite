from django.test import SimpleTestCase

from reports.services.suggest import generate_title, suggest_category_key


class SuggestCategoryTests(SimpleTestCase):
    def test_keywords(self):
        self.assertEqual(suggest_category_key("Une poubelle déborde depuis lundi"), "proprete")
        self.assertEqual(suggest_category_key("Le LAMPADAIRE est éteint"), "eclairage")
        self.assertEqual(suggest_category_key("Voiture garée sur le trottoir"), "voie")

    def test_no_match(self):
        self.assertIsNone(suggest_category_key("Il y a un problème ici"))


class GenerateTitleTests(SimpleTestCase):
    def test_keyword_title_with_landmark(self):
        title = generate_title("proprete", "Caniveau bouché, ça déborde", "  près de   l'école ")
        self.assertEqual(title, "Caniveau obstrué · près de l'école")

    def test_default_title_when_keyword_belongs_to_other_category(self):
        # « trottoir » suggère la voie publique, mais le citoyen a choisi propreté
        self.assertEqual(generate_title("proprete", "Sacs posés sur le trottoir"), "Problème de propreté")

    def test_long_title_is_truncated(self):
        title = generate_title("voie", "trottoir", "x" * 200)
        self.assertLessEqual(len(title), 80)
        self.assertTrue(title.endswith("…"))
