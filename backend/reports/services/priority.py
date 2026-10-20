"""
Calcul de la priorité d'un signalement, par règles lisibles (pas de modèle opaque).

    score = base_catégorie (1 à 3, +1 si mot-clé d'urgence, plafonné à 3)
          + palier_confirmations (0 si <3 ; 1 si 3-9 ; 2 si ≥10)
          + 1 si le dossier a plus de 3 jours sans résolution

    priorité : score ≤2 → faible ; 3-4 → moyenne ; ≥5 → élevée
"""

import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta

LOW = "low"
MEDIUM = "medium"
HIGH = "high"

PRIORITY_LABELS = {LOW: "Faible", MEDIUM: "Moyenne", HIGH: "Élevée"}

MAX_BASE = 3
AGE_THRESHOLD = timedelta(days=3)


@dataclass
class PriorityResult:
    score: int
    level: str
    reasons: list[str] = field(default_factory=list)

    @property
    def label(self):
        return PRIORITY_LABELS[self.level]


def normalize(text):
    """Minuscules sans accents : « Tombé » et « tombe » sont considérés égaux."""
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def find_urgent_keyword(description, keywords):
    """Renvoie le premier mot-clé d'urgence trouvé dans la description, sinon None."""
    normalized = normalize(description)
    for keyword in keywords:
        if normalize(keyword) in normalized:
            return keyword
    return None


def confirmation_tier(confirmations):
    if confirmations >= 10:
        return 2
    if confirmations >= 3:
        return 1
    return 0


def level_for_score(score):
    if score >= 5:
        return HIGH
    if score >= 3:
        return MEDIUM
    return LOW


def compute_priority(
    *,
    base_priority: int,
    urgent_keywords: list[str],
    description: str,
    confirmations: int,
    created_at: datetime,
    now: datetime,
    is_resolved: bool,
) -> PriorityResult:
    reasons = []

    base = base_priority
    keyword = find_urgent_keyword(description, urgent_keywords)
    if keyword:
        base += 1
    base = min(base, MAX_BASE)
    if keyword:
        reasons.append(f"Catégorie : +{base} (mot-clé d'urgence « {keyword} »)")
    else:
        reasons.append(f"Catégorie : +{base}")

    tier = confirmation_tier(confirmations)
    if tier:
        reasons.append(f"{confirmations} confirmations : +{tier}")

    age_bonus = 0
    if not is_resolved and now - created_at > AGE_THRESHOLD:
        age_bonus = 1
        reasons.append("Plus de 3 jours sans résolution : +1")

    score = base + tier + age_bonus
    return PriorityResult(score=score, level=level_for_score(score), reasons=reasons)
