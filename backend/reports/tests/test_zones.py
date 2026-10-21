from types import SimpleNamespace

from django.test import SimpleTestCase

from reports.services.zones import cluster, find_zones, zone_summary

# 0,0009° de latitude ≈ 100 m
STEP_80M = 0.00072


def point(lat, lng=-17.45, category_id=1, pk=None):
    return SimpleNamespace(latitude=lat, longitude=lng, category_id=category_id, pk=pk)


class ZoneTests(SimpleTestCase):
    def test_close_points_of_same_category_are_grouped(self):
        groups = cluster([point(14.68), point(14.68 + STEP_80M)])
        self.assertEqual(len(groups), 1)

    def test_far_points_are_separate(self):
        groups = cluster([point(14.68), point(14.69)])  # ≈ 1,1 km
        self.assertEqual(len(groups), 2)

    def test_different_categories_are_separate(self):
        groups = cluster([point(14.68, category_id=1), point(14.68, category_id=2)])
        self.assertEqual(len(groups), 2)

    def test_chain_grouping(self):
        # A–B 80 m, B–C 80 m, A–C 160 m : une seule zone
        groups = cluster([point(14.68), point(14.68 + STEP_80M), point(14.68 + 2 * STEP_80M)])
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]), 3)

    def test_find_zones_keeps_groups_of_two_or_more_biggest_first(self):
        points = [point(14.68), point(14.68 + STEP_80M), point(14.70), point(14.72), point(14.72 + STEP_80M), point(14.72)]
        zones = find_zones(points)
        self.assertEqual([len(z) for z in zones], [3, 2])

    def test_summary(self):
        summary = zone_summary([point(14.68), point(14.68 + STEP_80M)])
        self.assertAlmostEqual(summary["center_lat"], 14.68 + STEP_80M / 2)
        self.assertGreater(summary["radius_m"], 40)
