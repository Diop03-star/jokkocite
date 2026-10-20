"""Configuration d'une commune : quartiers, services et catégories de signalement."""

from django.db import models


class Commune(models.Model):
    name = models.CharField("nom", max_length=120, unique=True)

    class Meta:
        verbose_name = "commune"

    def __str__(self):
        return self.name


class Neighborhood(models.Model):
    """Quartier, avec un point central pour le pré-remplissage depuis le GPS."""

    commune = models.ForeignKey(Commune, on_delete=models.CASCADE, related_name="neighborhoods")
    name = models.CharField("nom", max_length=120)
    center_lat = models.FloatField("latitude du centre")
    center_lng = models.FloatField("longitude du centre")

    class Meta:
        verbose_name = "quartier"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["commune", "name"], name="unique_neighborhood_per_commune"),
        ]

    def __str__(self):
        return self.name


class Service(models.Model):
    """Service municipal responsable (propreté, éclairage, voirie…)."""

    commune = models.ForeignKey(Commune, on_delete=models.CASCADE, related_name="services")
    name = models.CharField("nom", max_length=120)

    class Meta:
        verbose_name = "service"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Category(models.Model):
    """
    Catégorie de signalement. Le service responsable vient de cette table
    de correspondance configurée, jamais de l'IA.
    """

    key = models.SlugField("clé", max_length=40, unique=True)
    label = models.CharField("libellé", max_length=120)
    short_label = models.CharField("libellé court", max_length=40, help_text="Ex. « Propreté », affiché dans les filtres.")
    default_service = models.ForeignKey(
        Service, on_delete=models.PROTECT, related_name="categories", verbose_name="service par défaut"
    )
    base_priority = models.PositiveSmallIntegerField("priorité de base (1 à 3)", default=1)
    urgent_keywords = models.CharField(
        "mots-clés d'urgence",
        max_length=255,
        blank=True,
        help_text="Séparés par des virgules. S'ils apparaissent dans la description, la priorité de base monte d'un cran (max 3).",
    )
    sla_hours = models.PositiveIntegerField("délai de traitement (heures)", default=72)

    class Meta:
        verbose_name = "catégorie"
        ordering = ["id"]

    def __str__(self):
        return self.label

    @property
    def urgent_keyword_list(self):
        return [word.strip() for word in self.urgent_keywords.split(",") if word.strip()]
