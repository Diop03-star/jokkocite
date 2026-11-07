"""Sérialiseurs de l'espace mairie (agents et administrateur)."""

from datetime import timedelta

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from accounts.models import User
from communes.models import Category, Service

from .models import Report, ReportEvent
from .serializers import MAX_PHOTO_BYTES, CategorySerializer
from .services.ai import KEYWORDS_SOURCE


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["id", "name"]


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "full_name", "service"]


class AgentEventSerializer(serializers.ModelSerializer):
    """Historique complet, avec le nom de l'agent (visible uniquement par la mairie)."""

    type_label = serializers.CharField(source="get_type_display", read_only=True)
    actor_name = serializers.CharField(source="actor.full_name", default=None, read_only=True)
    actor_role = serializers.CharField(source="actor.role", default=None, read_only=True)

    class Meta:
        model = ReportEvent
        fields = [
            "id",
            "type",
            "type_label",
            "from_status",
            "to_status",
            "comment",
            "photo",
            "actor_name",
            "actor_role",
            "created_at",
        ]


class AgentReportListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    neighborhood = serializers.CharField(source="neighborhood.name", default=None, read_only=True)
    service = ServiceSerializer(source="assigned_service", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    citizen_claim = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = [
            "id",
            "title",
            "category",
            "neighborhood",
            "service",
            "status",
            "status_label",
            "priority",
            "priority_score",
            "confirmations_count",
            "is_overdue",
            "citizen_claim",
            "resolved_by_citizen",
            "latitude",
            "longitude",
            "created_at",
            "due_at",
        ]

    def get_citizen_claim(self, report):
        """Un habitant s'en occupe (la mairie peut quand même intervenir)."""
        if not report.active_claimer_id():
            return None
        return {"until": report.claimed_until, "by": report.claimed_by.full_name}


class AgentReportDetailSerializer(AgentReportListSerializer):
    reporter = serializers.SerializerMethodField()
    assigned_agent = AgentSerializer(read_only=True)
    suggested_category = CategorySerializer(read_only=True)
    priority_reasons = serializers.SerializerMethodField()
    events = AgentEventSerializer(many=True, read_only=True)
    has_proof = serializers.SerializerMethodField()

    class Meta(AgentReportListSerializer.Meta):
        fields = AgentReportListSerializer.Meta.fields + [
            "description",
            "landmark",
            "latitude",
            "longitude",
            "photo",
            "reporter",
            "assigned_agent",
            "suggested_category",
            "priority_reasons",
            "events",
            "has_proof",
            "resolved_at",
            "ai_summary",
            "ai_risk",
            "ai_risk_reason",
            "ai_relevant",
            "ai_source",
            "ai_by_model",
        ]

    def get_reporter(self, report):
        # Le téléphone n'est visible que de l'équipe municipale (jamais sur la carte publique).
        if report.reporter is None:
            return {"full_name": "Habitant sans compte", "phone": ""}
        return {"full_name": report.reporter.full_name or "Habitant", "phone": report.reporter.phone}

    def get_priority_reasons(self, report):
        return report.compute_priority().reasons

    ai_by_model = serializers.SerializerMethodField()

    def get_ai_by_model(self, report):
        """Vrai si l'analyse vient d'un modèle d'IA (et non du repli par mots-clés)."""
        return bool(report.ai_source) and report.ai_source != KEYWORDS_SOURCE

    def get_has_proof(self, report):
        return any(event.photo for event in report.events.all())


def validate_photo_size(photo):
    if photo and photo.size > MAX_PHOTO_BYTES:
        raise serializers.ValidationError("Photo trop lourde (5 Mo maximum).")
    return photo


class AgentEventCreateSerializer(serializers.Serializer):
    """Commentaire et/ou photo de preuve."""

    comment = serializers.CharField(max_length=2000, required=False, allow_blank=True)
    proof_photo = serializers.ImageField(
        required=False, allow_null=True, error_messages={"invalid_image": "Le fichier n'est pas une image."}
    )

    def validate_proof_photo(self, photo):
        return validate_photo_size(photo)


def add_comment_or_proof(report, actor, comment="", proof_photo=None):
    """Crée l'événement correspondant ; renvoie None s'il n'y a rien à enregistrer."""
    comment = (comment or "").strip()
    if proof_photo:
        return report.events.create(
            actor=actor, type=ReportEvent.Type.PROOF_ADDED, comment=comment, photo=proof_photo
        )
    if comment:
        return report.events.create(actor=actor, type=ReportEvent.Type.COMMENT, comment=comment)
    return None


class AgentReportUpdateSerializer(AgentEventCreateSerializer):
    """
    Le bouton « Enregistrer » de l'agent : tout est appliqué d'un coup (ou rien).
    Ordre : preuve/commentaire → catégorie → affectation → statut.
    """

    category = serializers.SlugRelatedField(slug_field="key", queryset=Category.objects.all(), required=False)
    assigned_service = serializers.PrimaryKeyRelatedField(queryset=Service.objects.all(), required=False)
    assigned_agent = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role__in=[User.Role.AGENT, User.Role.ADMIN]), required=False, allow_null=True
    )
    status = serializers.ChoiceField(choices=Report.Status.choices, required=False)

    @transaction.atomic
    def update(self, report, data):
        actor = self.context["request"].user

        add_comment_or_proof(report, actor, data.get("comment"), data.get("proof_photo"))

        # Catégorie corrigée : le service et l'échéance suivent, sauf affectation explicite.
        category = data.get("category")
        if category and category != report.category:
            old_label = report.category.short_label
            report.category = category
            report.due_at = report.created_at + timedelta(hours=category.sla_hours)
            if "assigned_service" not in data:
                data["assigned_service"] = category.default_service
            report.events.create(
                actor=actor,
                type=ReportEvent.Type.CATEGORY_CHANGED,
                comment=f"{old_label} → {category.short_label}",
            )

        # Affectation : un dossier « Nouveau » passe automatiquement à « Affecté ».
        # Une affectation explicite d'un dossier « Nouveau » compte même si le service
        # est déjà celui proposé par défaut (cas fréquent : la catégorie l'a pré-rempli).
        service = data.get("assigned_service", report.assigned_service)
        agent = data.get("assigned_agent", report.assigned_agent)
        changed = service != report.assigned_service or agent != report.assigned_agent
        confirms_new = report.status == Report.Status.NEW and "assigned_service" in data
        if changed or confirms_new:
            report.assigned_service = service
            report.assigned_agent = agent
            old_status = report.status
            if report.status == Report.Status.NEW and "status" not in data:
                report.status = Report.Status.ASSIGNED
            label = service.name if service else "aucun service"
            if agent:
                label += f" ({agent.full_name})"
            report.events.create(
                actor=actor,
                type=ReportEvent.Type.ASSIGNED,
                from_status=old_status,
                to_status=report.status,
                comment=f"Affecté à {label}",
            )

        report.refresh_priority()
        report.save()

        new_status = data.get("status")
        if new_status == Report.Status.NEW and report.status != Report.Status.NEW:
            raise serializers.ValidationError({"status": "Un dossier ne peut pas revenir à « Nouveau »."})
        if new_status:
            try:
                report.change_status(new_status, actor)
            except DjangoValidationError as error:
                raise serializers.ValidationError({"status": error.messages[0]})

        return report
