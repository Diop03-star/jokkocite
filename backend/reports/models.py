"""Signalements, confirmations citoyennes et historique des dossiers."""

import uuid
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone

from communes.models import Category

from .services.priority import PRIORITY_LABELS, compute_priority


def _random_name(folder, filename):
    """Nom aléatoire : les adresses des photos ne se devinent pas."""
    extension = Path(filename).suffix.lower() or ".jpg"
    return f"{folder}/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{extension}"


def report_photo_path(instance, filename):
    return _random_name("reports", filename)


def proof_photo_path(instance, filename):
    return _random_name("proofs", filename)


# « Je m'en occupe » : seuls les petits problèmes sans danger peuvent être réglés par les habitants
# (jamais l'éclairage ni les équipements électriques).
CITIZEN_ACTION_CATEGORIES = ("proprete",)
CLAIM_DURATION = timedelta(hours=48)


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

    # Vide pour un signalement envoyé sans compte : l'habitant peut le rattacher ensuite (« Suivre mon dossier »).
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="auteur",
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
    # Suggestions de l'IA (jamais décisionnelles : l'agent garde la main)
    ai_summary = models.TextField("résumé IA", blank=True)
    ai_risk = models.CharField("risque selon l'IA", max_length=10, blank=True)
    ai_risk_reason = models.CharField("raison du risque", max_length=160, blank=True)
    ai_relevant = models.BooleanField("problème de l'espace public (IA)", null=True, blank=True)
    ai_source = models.CharField("source de l'analyse", max_length=60, blank=True)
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

    # « Je m'en occupe » : ne bloque jamais la mairie et expire seule (claimed_until).
    claimed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="claimed_reports",
        verbose_name="pris en charge par",
    )
    claimed_until = models.DateTimeField("prise en charge jusqu'au", null=True, blank=True)
    resolved_by_citizen = models.BooleanField("réglé par un habitant", default=False)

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

    def apply_analysis(self, analysis):
        """Enregistre une analyse (IA ou mots-clés) : suggestions seulement, la catégorie choisie ne change pas."""
        self.suggested_category = (
            Category.objects.filter(key=analysis.category_key).first() if analysis.category_key else None
        )
        if analysis.title:
            self.title = analysis.title
        self.ai_summary = analysis.summary
        self.ai_risk = analysis.risk
        self.ai_risk_reason = analysis.risk_reason
        self.ai_relevant = analysis.relevant
        self.ai_source = analysis.source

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
        if new_status == self.Status.RESOLVED:
            self._clear_claim()
        else:
            self.resolved_by_citizen = False
        self.refresh_priority()
        self.save()
        return self.events.create(
            actor=actor,
            type=ReportEvent.Type.STATUS_CHANGED,
            from_status=old_status,
            to_status=new_status,
            comment=comment,
        )

    # --- « Je m'en occupe » : un habitant règle lui-même un petit problème ------

    @property
    def citizen_action_allowed(self):
        return self.category.key in CITIZEN_ACTION_CATEGORIES and self.status != self.Status.RESOLVED

    def active_claimer_id(self, now=None):
        """L'habitant qui s'en occupe, tant que sa prise en charge n'a pas expiré."""
        if self.claimed_by_id and self.claimed_until and self.claimed_until > (now or timezone.now()):
            return self.claimed_by_id
        return None

    def _clear_claim(self):
        self.claimed_by = None
        self.claimed_until = None

    def claim(self, user):
        """
        « Je m'en occupe » : 48 h pour envoyer la photo de preuve.
        Le dossier reste dans la liste de la mairie : rien n'est bloqué si l'habitant n'agit pas.
        """
        if user.is_municipal:
            raise ValidationError("Les agents traitent ce dossier depuis l'espace mairie.")
        if not self.citizen_action_allowed:
            raise ValidationError("Ce problème doit être traité par les services de la mairie.")
        claimer = self.active_claimer_id()
        if claimer == user.pk:
            return None
        if claimer:
            raise ValidationError("Un habitant s'en occupe déjà.")
        now = timezone.now()
        if Report.objects.filter(claimed_by=user, claimed_until__gt=now).exclude(pk=self.pk).exists():
            raise ValidationError("Vous vous occupez déjà d'un autre problème : terminez-le d'abord.")
        self.claimed_by = user
        self.claimed_until = now + CLAIM_DURATION
        self.save(update_fields=["claimed_by", "claimed_until", "updated_at"])
        return self.events.create(actor=user, type=ReportEvent.Type.CITIZEN_CLAIMED)

    def release_claim(self, user):
        if self.active_claimer_id() != user.pk:
            return None
        self._clear_claim()
        self.save(update_fields=["claimed_by", "claimed_until", "updated_at"])
        return self.events.create(actor=user, type=ReportEvent.Type.CITIZEN_RELEASED)

    @transaction.atomic
    def citizen_resolve(self, user, photo, comment=""):
        """L'habitant qui s'en occupe envoie sa photo de preuve : le dossier passe à « Réglé »."""
        if self.status == self.Status.RESOLVED:
            raise ValidationError("Ce problème est déjà réglé.")
        if self.active_claimer_id() != user.pk:
            raise ValidationError("Cliquez d'abord sur « Je m'en occupe » (valable 48 h).")
        if not photo:
            raise ValidationError("La photo de preuve est obligatoire.")
        self.events.create(
            actor=user, type=ReportEvent.Type.CITIZEN_PROOF_ADDED, comment=(comment or "").strip(), photo=photo
        )
        self.change_status(self.Status.RESOLVED, user)
        self.resolved_by_citizen = True
        self.save(update_fields=["resolved_by_citizen", "updated_at"])

    def _add_to_confirmations(self, delta):
        """+1 / −1 calculé par la base : correct même si deux personnes confirment en même temps."""
        Report.objects.filter(pk=self.pk).update(confirmations_count=models.F("confirmations_count") + delta)
        self.refresh_from_db(fields=["confirmations_count"])
        self.refresh_priority()
        self.save(update_fields=["priority_score", "priority", "updated_at"])

    def confirm(self, user):
        """
        « Je confirme » : un citoyen soutient ce signalement au lieu d'en créer un doublon.
        Refusé pour l'auteur et pour un dossier déjà réglé. Renvoie False si déjà confirmé.
        """
        if user.pk == self.reporter_id:
            raise ValidationError("Vous êtes l'auteur de ce signalement.")
        if self.status == self.Status.RESOLVED:
            raise ValidationError("Ce problème est déjà réglé.")
        _, created = Confirmation.objects.get_or_create(report=self, user=user)
        if created:
            self._add_to_confirmations(+1)
        return created

    def unconfirm(self, user):
        deleted, _ = Confirmation.objects.filter(report=self, user=user).delete()
        if deleted:
            self._add_to_confirmations(-1)
        return bool(deleted)

    def citizen_feedback(self, user, resolved):
        """
        Réponse de l'auteur sur un dossier réglé :
        « Confirmer : c'est réglé » (trace) ou « Toujours là » (réouverture).
        """
        if user.pk != self.reporter_id:
            raise ValidationError("Seul l'auteur du signalement peut donner cet avis.")
        if self.status != self.Status.RESOLVED:
            raise ValidationError("Ce dossier n'est pas encore réglé.")
        if not resolved:
            return self.reopen(actor=user)
        return self.events.create(actor=user, type=ReportEvent.Type.CITIZEN_CONFIRMED_RESOLVED)

    def reopen(self, actor):
        """Contestation citoyenne « Toujours là » : retour à « En cours »."""
        old_status = self.status
        self.status = self.Status.IN_PROGRESS
        self.resolved_at = None
        self.resolved_by_citizen = False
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
        CITIZEN_CLAIMED = "citizen_claimed", "Pris en charge par un habitant"
        CITIZEN_RELEASED = "citizen_released", "Prise en charge abandonnée"
        CITIZEN_PROOF_ADDED = "citizen_proof_added", "Réglé par un habitant (photo de preuve)"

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
