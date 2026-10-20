"""Signalements, confirmations citoyennes et historique des dossiers."""

import uuid
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .services.priority import PRIORITY_LABELS, compute_priority


def _random_name(folder, filename):
    """Nom aléatoire : les adresses des photos ne se devinent pas."""
    extension = Path(filename).suffix.lower() or ".jpg"
    return f"{folder}/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{extension}"


def report_photo_path(instance, filename):
    return _random_name("reports", filename)


def proof_photo_path(instance, filename):
    return _random_name("proofs", filename)


class Report(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Nouveau"
        ASSIGNED = "assigned", "Affecté"
        IN_PROGRESS = "in_progress", "En cours"
        RESOLVED = "resolved", "Réglé"

    class Priority(models.TextChoices):
        LOW = "low", PRIORITY_LABELS["low"]
        MEDIUM = "medium", PRIORITY_LABELS["medium"]
        HIGH = "high", PRIORITY_LABELS["high"]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reports", verbose_name="auteur"
    )
    category = models.ForeignKey(
        "communes.Category", on_delete=models.PROTECT, related_name="reports", verbose_name="catégorie"
    )
    suggested_category = models.ForeignKey(
        "communes.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name="catégorie suggérée",
    )
    title = models.CharField("titre", max_length=120, blank=True)
    description = models.TextField("description")
    latitude = models.FloatField()
    longitude = models.FloatField()
    landmark = models.CharField("repère", max_length=200, blank=True)
    neighborhood = models.ForeignKey(
        "communes.Neighborhood",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="quartier",
    )
    photo = models.ImageField("photo", upload_to=report_photo_path)

    status = models.CharField("statut", max_length=12, choices=Status.choices, default=Status.NEW)
    priority_score = models.PositiveSmallIntegerField("score de priorité", default=0)
    priority = models.CharField("priorité", max_length=6, choices=Priority.choices, default=Priority.LOW)
    assigned_service = models.ForeignKey(
        "communes.Service",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="service affecté",
    )
    assigned_agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_reports",
        verbose_name="agent affecté",
    )
    confirmations_count = models.PositiveIntegerField("confirmations", default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    due_at = models.DateTimeField("échéance", null=True, blank=True)
    resolved_at = models.DateTimeField("réglé le", null=True, blank=True)

    class Meta:
        verbose_name = "signalement"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "category"])]

    def __str__(self):
        return f"#{self.pk} {self.title or self.category}"

    # --- Règles métier -------------------------------------------------------

    @property
    def is_overdue(self):
        """En retard : non réglé après l'échéance (visible agent/tableau de bord uniquement)."""
        if self.status == self.Status.RESOLVED or not self.due_at:
            return False
        return timezone.now() > self.due_at

    def compute_priority(self, now=None):
        return compute_priority(
            base_priority=self.category.base_priority,
            urgent_keywords=self.category.urgent_keyword_list,
            description=self.description,
            confirmations=self.confirmations_count,
            created_at=self.created_at,
            now=now or timezone.now(),
            is_resolved=self.status == self.Status.RESOLVED,
        )

    def refresh_priority(self, now=None):
        result = self.compute_priority(now)
        self.priority_score = result.score
        self.priority = result.level
        return result

    def has_proof(self):
        return self.events.exclude(photo="").exclude(photo__isnull=True).exists()

    def change_status(self, new_status, actor, comment=""):
        """
        Change le statut et trace l'événement dans l'historique.
        Refuse « Réglé » sans photo de preuve d'un agent.
        """
        if new_status == self.status:
            return None
        if new_status == self.Status.RESOLVED and not self.has_proof():
            raise ValidationError("Impossible de passer à « Réglé » sans photo de preuve.")

        old_status = self.status
        self.status = new_status
        self.resolved_at = timezone.now() if new_status == self.Status.RESOLVED else None
        self.refresh_priority()
        self.save()
        return self.events.create(
            actor=actor,
            type=ReportEvent.Type.STATUS_CHANGED,
            from_status=old_status,
            to_status=new_status,
            comment=comment,
        )

    def reopen(self, actor):
        """Contestation citoyenne « Toujours là » : retour à « En cours »."""
        old_status = self.status
        self.status = self.Status.IN_PROGRESS
        self.resolved_at = None
        self.refresh_priority()
        self.save()
        return self.events.create(
            actor=actor,
            type=ReportEvent.Type.REOPENED,
            from_status=old_status,
            to_status=self.status,
        )

    def save(self, *args, **kwargs):
        if self.due_at is None and self.category_id:
            self.due_at = self.created_at + timedelta(hours=self.category.sla_hours)
        if self.assigned_service_id is None and self.category_id:
            self.assigned_service = self.category.default_service
        super().save(*args, **kwargs)


def refresh_priorities(reports, now=None):
    """
    Recalcule la priorité de dossiers déjà chargés (elle monte avec l'âge du dossier)
    et n'enregistre que ceux qui ont changé.
    """
    changed = []
    for report in reports:
        before = (report.priority_score, report.priority)
        report.refresh_priority(now)
        if (report.priority_score, report.priority) != before:
            changed.append(report)
    if changed:
        Report.objects.bulk_update(changed, ["priority_score", "priority"])
    return reports


class Confirmation(models.Model):
    """« Je confirme » : un citoyen soutient un signalement existant (une fois par signalement)."""

    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="confirmations")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="confirmations")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "confirmation"
        constraints = [
            models.UniqueConstraint(fields=["report", "user"], name="one_confirmation_per_user"),
        ]


class ReportEvent(models.Model):
    """Historique d'un dossier : chaque action y laisse une trace."""

    class Type(models.TextChoices):
        CREATED = "created", "Signalé"
        ASSIGNED = "assigned", "Affecté"
        STATUS_CHANGED = "status_changed", "Changement de statut"
        CATEGORY_CHANGED = "category_changed", "Catégorie corrigée"
        COMMENT = "comment", "Commentaire"
        PROOF_ADDED = "proof_added", "Photo de preuve"
        REOPENED = "reopened", "Rouvert par le citoyen"
        CITIZEN_CONFIRMED_RESOLVED = "citizen_confirmed_resolved", "Résolution confirmée par le citoyen"

    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="report_events"
    )
    type = models.CharField(max_length=30, choices=Type.choices)
    from_status = models.CharField(max_length=12, choices=Report.Status.choices, blank=True)
    to_status = models.CharField(max_length=12, choices=Report.Status.choices, blank=True)
    comment = models.TextField(blank=True)
    photo = models.ImageField("photo de preuve", upload_to=proof_photo_path, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "événement"
        ordering = ["created_at"]
