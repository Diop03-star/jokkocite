from types import SimpleNamespace

from django.conf import settings
from django.test import SimpleTestCase

from reports.services.geo import haversine_m, is_in_bbox, nearest_neighborhood


class GeoTests(SimpleTestCase):
    def test_haversine_zero(self):
        self.assertEqual(haversine_m(14.69, -17.44, 14.69, -17.44), 0)

    def test_haversine_about_100m(self):
        # 0,0009° de latitude ≈ 100 m
        distance = haversine_m(14.6900, -17.44, 14.6909, -17.44)
        self.assertAlmostEqual(distance, 100, delta=1)

    def test_bbox(self):
        self.assertTrue(is_in_bbox(14.69, -17.44, settings.COMMUNE_BBOX))  # Dakar
        self.assertFalse(is_in_bbox(48.85, 2.35, settings.COMMUNE_BBOX))  # Paris

    def test_nearest_neighborhood(self):
        plateau = SimpleNamespace(name="Plateau", center_lat=14.6692, center_lng=-17.4380)
        yoff = SimpleNamespace(name="Yoff", center_lat=14.7560, center_lng=-17.4720)
        self.assertEqual(nearest_neighborhood(14.670, -17.439, [plateau, yoff]), plateau)
        self.assertIsNone(nearest_neighborhood(14.670, -17.439, []))
