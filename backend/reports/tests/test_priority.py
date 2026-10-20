from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from reports.services.priority import HIGH, LOW, MEDIUM, compute_priority, confirmation_tier, level_for_score

NOW = datetime(2026, 11, 6, 12, 0, tzinfo=timezone.utc)
LIGHTING_KEYWORDS = ["instable", "tombé", "fils", "danger"]


def priority(**overrides):
    params = {
        "base_priority": 1,
        "urgent_keywords": [],
        "description": "Dépôt d'ordures",
        "confirmations": 0,
        "created_at": NOW,
        "now": NOW,
        "is_resolved": False,
    }
    params.update(overrides)
    return compute_priority(**params)


class ConfirmationTierTests(SimpleTestCase):
    def test_tiers(self):
        self.assertEqual(confirmation_tier(0), 0)
        self.assertEqual(confirmation_tier(2), 0)
        self.assertEqual(confirmation_tier(3), 1)
        self.assertEqual(confirmation_tier(9), 1)
        self.assertEqual(confirmation_tier(10), 2)
        self.assertEqual(confirmation_tier(40), 2)


class LevelTests(SimpleTestCase):
    def test_levels(self):
        self.assertEqual(level_for_score(1), LOW)
        self.assertEqual(level_for_score(2), LOW)
        self.assertEqual(level_for_score(3), MEDIUM)
        self.assertEqual(level_for_score(4), MEDIUM)
        self.assertEqual(level_for_score(5), HIGH)
        self.assertEqual(level_for_score(6), HIGH)


class ComputePriorityTests(SimpleTestCase):
    def test_new_cleanliness_report_is_low(self):
        result = priority()
        self.assertEqual(result.score, 1)
        self.assertEqual(result.level, LOW)

    def test_lighting_without_keyword_is_base_2(self):
        result = priority(base_priority=2, urgent_keywords=LIGHTING_KEYWORDS, description="Lampadaire éteint")
        self.assertEqual(result.score, 2)

    def test_urgent_keyword_raises_base_ignoring_accents_and_case(self):
        result = priority(base_priority=2, urgent_keywords=LIGHTING_KEYWORDS, description="Poteau TOMBE sur le trottoir")
        self.assertEqual(result.score, 3)
        self.assertIn("tombé", result.reasons[0])

    def test_base_is_capped_at_3(self):
        result = priority(base_priority=3, urgent_keywords=["danger"], description="danger")
        self.assertEqual(result.score, 3)

    def test_confirmations_add_tier(self):
        self.assertEqual(priority(confirmations=5).score, 2)
        self.assertEqual(priority(confirmations=14).score, 3)

    def test_age_bonus_after_three_days(self):
        self.assertEqual(priority(created_at=NOW - timedelta(days=3)).score, 1)
        self.assertEqual(priority(created_at=NOW - timedelta(days=3, minutes=1)).score, 2)

    def test_no_age_bonus_when_resolved(self):
        result = priority(created_at=NOW - timedelta(days=10), is_resolved=True)
        self.assertEqual(result.score, 1)

    def test_maximum_case_is_high(self):
        result = priority(
            base_priority=2,
            urgent_keywords=LIGHTING_KEYWORDS,
            description="Fils électriques à nu, danger",
            confirmations=12,
            created_at=NOW - timedelta(days=5),
        )
        self.assertEqual(result.score, 6)
        self.assertEqual(result.level, HIGH)
        self.assertEqual(len(result.reasons), 3)
