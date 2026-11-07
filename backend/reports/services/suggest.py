"""
Suggestion de catégorie et titre automatique d'un signalement.

Pour l'instant : règles par mots-clés (toujours disponibles, sans clé d'API).
Plus tard : un appel LLM sera essayé d'abord, avec ces règles en repli si l'API échoue.
"""

from .priority import normalize

# Mots-clés → (clé de catégorie, titre court). L'ordre compte : le premier trouvé l'emporte.
KEYWORDS = [
    # Eau et électricité du réseau : la mairie oriente vers le bon organisme.
    ("fuite", "hors_mairie", "Fuite d'eau"),
    ("conduite", "hors_mairie", "Conduite d'eau endommagée"),
    ("coupure", "hors_mairie", "Coupure du réseau"),
    ("compteur", "hors_mairie", "Compteur endommagé"),
    ("senelec", "hors_mairie", "Problème électrique (Senelec)"),
    ("sen'eau", "hors_mairie", "Problème d'eau (SEN'EAU)"),
    ("seneau", "hors_mairie", "Problème d'eau (SEN'EAU)"),
    ("inond", "inondation", "Zone inondée"),
    ("submerg", "inondation", "Zone inondée"),
    ("depot sauvage", "proprete", "Dépôt sauvage"),
    ("ordure", "proprete", "Dépôt d'ordures"),
    ("dechet", "proprete", "Dépôt de déchets"),
    ("poubelle", "proprete", "Poubelle débordante"),
    ("caniveau", "inondation", "Caniveau obstrué"),
    ("egout", "inondation", "Égout bouché"),
    ("eaux usees", "inondation", "Eaux usées"),
    ("odeur", "proprete", "Mauvaises odeurs"),
    ("eau stagn", "inondation", "Eau stagnante"),
    ("stagne", "inondation", "Eau stagnante"),
    ("flaque", "inondation", "Eau stagnante"),
    ("nid de poule", "chaussee", "Nid-de-poule"),
    ("nid-de-poule", "chaussee", "Nid-de-poule"),
    ("nids de poule", "chaussee", "Nids-de-poule"),
    ("nids-de-poule", "chaussee", "Nids-de-poule"),
    ("regard ouvert", "chaussee", "Regard ouvert"),
    ("regard sans", "chaussee", "Regard sans couvercle"),
    ("couvercle", "chaussee", "Regard sans couvercle"),
    ("chaussee", "chaussee", "Chaussée abîmée"),
    ("goudron", "chaussee", "Chaussée abîmée"),
    ("bitume", "chaussee", "Chaussée abîmée"),
    ("affaiss", "chaussee", "Chaussée affaissée"),
    ("trottoir casse", "chaussee", "Trottoir cassé"),
    ("trottoir abime", "chaussee", "Trottoir abîmé"),
    ("lampadaire", "eclairage", "Lampadaire en panne"),
    ("eclairage", "eclairage", "Éclairage défaillant"),
    ("lumiere", "eclairage", "Éclairage défaillant"),
    ("ampoule", "eclairage", "Éclairage défaillant"),
    ("poteau", "eclairage", "Poteau endommagé"),
    ("fils", "eclairage", "Fils électriques dangereux"),
    # Les mots les plus précis d'abord : « épave … sur le trottoir » doit donner « Épave », pas « Trottoir ».
    ("epave", "voie", "Épave sur la voie"),
    ("trottoir", "voie", "Trottoir bloqué"),
    ("stationn", "voie", "Stationnement gênant"),
    ("gare", "voie", "Stationnement gênant"),
    ("voiture", "voie", "Véhicule gênant"),
    ("camion", "voie", "Véhicule gênant"),
    ("etal", "voie", "Occupation de la voie publique"),
    ("chantier", "voie", "Chantier sur la voie"),
    ("pieton", "voie", "Passage piéton bloqué"),
    ("banc", "equipements", "Banc public détérioré"),
    ("aire de jeu", "equipements", "Aire de jeux détériorée"),
    ("toilettes publiques", "equipements", "Toilettes publiques hors service"),
    ("terrain de", "equipements", "Terrain public détérioré"),
    ("stade", "equipements", "Stade détérioré"),
    ("cimetiere", "equipements", "Cimetière mal entretenu"),
    ("fontaine", "equipements", "Fontaine publique hors service"),
    ("salle de classe", "equipements", "École détériorée"),
]

# Titre par défaut si aucun mot-clé ne correspond
DEFAULT_TITLES = {
    "proprete": "Problème de propreté",
    "eclairage": "Problème d'éclairage",
    "voie": "Voie publique encombrée",
    "inondation": "Eau stagnante",
    "chaussee": "Chaussée abîmée",
    "equipements": "Équipement public détérioré",
    "hors_mairie": "Problème de réseau (eau, électricité)",
}

MAX_TITLE_LENGTH = 80


def _match(description):
    text = normalize(description)
    for keyword, category_key, title in KEYWORDS:
        if keyword in text:
            return category_key, title
    return None


def suggest_category_key(description):
    """Clé de catégorie suggérée d'après la description, ou None si aucune piste."""
    match = _match(description)
    return match[0] if match else None


def generate_title(category_key, description, landmark=""):
    """Ex. « Dépôt sauvage · en face du marché »."""
    match = _match(description)
    if match and match[0] == category_key:
        title = match[1]
    else:
        title = DEFAULT_TITLES.get(category_key, "Signalement")
    landmark = " ".join((landmark or "").split())
    if landmark:
        title = f"{title} · {landmark}"
    if len(title) > MAX_TITLE_LENGTH:
        title = title[: MAX_TITLE_LENGTH - 1].rstrip() + "…"
    return title
