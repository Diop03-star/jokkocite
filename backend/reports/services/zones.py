"""
Regroupement par zone : signalements de même catégorie, non réglés, à ≤ 100 m les uns des autres.

Le regroupement se fait « de proche en proche » : si A est à 80 m de B et B à 80 m de C,
A, B et C forment une seule zone (même si A et C sont à 160 m).
"""

from collections import defaultdict

from .geo import haversine_m

ZONE_RADIUS_M = 100
MIN_ZONE_SIZE = 2


def cluster(points, radius_m=ZONE_RADIUS_M):
    """
    points : liste d'objets avec .latitude, .longitude et .category_id.
    Renvoie une liste de groupes (listes de points), chaque groupe d'une seule catégorie.
    """
    parent = list(range(len(points)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(points):
        for j in range(i + 1, len(points)):
            b = points[j]
            if a.category_id == b.category_id and haversine_m(a.latitude, a.longitude, b.latitude, b.longitude) <= radius_m:
                parent[find(i)] = find(j)

    groups = defaultdict(list)
    for i, point in enumerate(points):
        groups[find(i)].append(point)
    return list(groups.values())


def zone_summary(points):
    """Centre (moyenne) et rayon (distance max au centre + marge) pour dessiner la zone."""
    lat = sum(p.latitude for p in points) / len(points)
    lng = sum(p.longitude for p in points) / len(points)
    radius = max(haversine_m(lat, lng, p.latitude, p.longitude) for p in points)
    return {"center_lat": lat, "center_lng": lng, "radius_m": round(radius) + 40}


def find_zones(points, radius_m=ZONE_RADIUS_M, min_size=MIN_ZONE_SIZE):
    """Seulement les groupes d'au moins `min_size` signalements, les plus gros d'abord."""
    zones = [group for group in cluster(points, radius_m) if len(group) >= min_size]
    return sorted(zones, key=len, reverse=True)
