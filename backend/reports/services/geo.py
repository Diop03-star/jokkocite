"""Outils géographiques : distance, zone de la commune, quartier le plus proche."""

import math

EARTH_RADIUS_M = 6_371_000


def haversine_m(lat1, lng1, lat2, lng2):
    """Distance en mètres entre deux points GPS."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def is_in_bbox(lat, lng, bbox):
    """Vrai si le point est dans le rectangle de la commune."""
    return bbox["min_lat"] <= lat <= bbox["max_lat"] and bbox["min_lng"] <= lng <= bbox["max_lng"]


def nearest_neighborhood(lat, lng, neighborhoods):
    """Quartier dont le centre est le plus proche du point (None si la liste est vide)."""
    return min(
        neighborhoods,
        key=lambda n: haversine_m(lat, lng, n.center_lat, n.center_lng),
        default=None,
    )
