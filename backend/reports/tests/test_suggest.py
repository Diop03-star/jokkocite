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
        title = generate_title("inondation", "Caniveau bouché, ça déborde", "  près de   l'école ")
        self.assertEqual(title, "Caniveau obstrué · près de l'école")

    def test_default_title_when_keyword_belongs_to_other_category(self):
        # « trottoir » suggère la voie publique, mais le citoyen a choisi propreté
        self.assertEqual(generate_title("proprete", "Sacs posés sur le trottoir"), "Problème de propreté")

    def test_long_title_is_truncated(self):
        title = generate_title("voie", "trottoir", "x" * 200)
        self.assertLessEqual(len(title), 80)
        self.assertTrue(title.endswith("…"))


class NewCategoriesKeywordTests(SimpleTestCase):
    def test_new_categories(self):
        self.assertEqual(suggest_category_key("La rue est inondée depuis la pluie"), "inondation")
        self.assertEqual(suggest_category_key("Une flaque énorme devant l'école"), "inondation")
        self.assertEqual(suggest_category_key("Gros nid-de-poule sur la route"), "chaussee")
        self.assertEqual(suggest_category_key("Regard sans couvercle, un enfant peut tomber"), "chaussee")
        self.assertEqual(suggest_category_key("Le banc de la place est cassé"), "equipements")
        self.assertEqual(suggest_category_key("Fuite d’eau devant la boutique"), "hors_mairie")
        self.assertEqual(suggest_category_key("Coupure Senelec depuis hier"), "hors_mairie")

    def test_caniveau_goes_to_sanitation(self):
        # L'assainissement (caniveaux, égouts) relève de l'ONAS, pas de la SONAGED.
        self.assertEqual(suggest_category_key("Caniveau bouché, l'eau stagne"), "inondation")
        self.assertEqual(suggest_category_key("Égout qui déborde"), "inondation")

    def test_verb_regarder_is_not_a_manhole(self):
        self.assertEqual(suggest_category_key("Regardez ce lampadaire éteint"), "eclairage")

    def test_every_category_has_a_default_title(self):
        from reports.management.commands.seed import CATEGORIES
        from reports.services.ai import CATEGORY_KEYS
        from reports.services.suggest import DEFAULT_TITLES

        seed_keys = {c["key"] for c in CATEGORIES}
        self.assertEqual(seed_keys, set(DEFAULT_TITLES))
        self.assertEqual(seed_keys, set(CATEGORY_KEYS))
