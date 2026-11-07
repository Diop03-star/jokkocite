from django.conf import settings
from django.db import transaction
from rest_framework import serializers

from communes.models import Category, Neighborhood

from .models import Confirmation, Report, ReportEvent
from .services.geo import is_in_bbox, nearest_neighborhood
from .services.ai import analyze_report

MAX_PHOTO_BYTES = 5 * 1024 * 1024  # après compression côté client, une photo fait ~300 Ko


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["key", "label", "short_label"]


class ReportCreateSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field="key", queryset=Category.objects.all())
    neighborhood = serializers.PrimaryKeyRelatedField(
        queryset=Neighborhood.objects.all(), required=False, allow_null=True
    )
    description = serializers.CharField(min_length=5, max_length=1000)
    # Titre proposé par l'IA puis relu par l'habitant ; vide = titre généré à l'envoi.
    title = serializers.CharField(max_length=120, required=False, allow_blank=True)
    landmark = serializers.CharField(max_length=200, required=False, allow_blank=True)
    photo = serializers.ImageField(
        error_messages={"required": "La photo est obligatoire.", "invalid_image": "Le fichier n'est pas une image."}
    )

    class Meta:
        model = Report
        fields = [
            "id", "category", "title", "description", "latitude", "longitude", "landmark", "neighborhood", "photo"
        ]

    def validate_photo(self, photo):
        if photo.size > MAX_PHOTO_BYTES:
            raise serializers.ValidationError("Photo trop lourde (5 Mo maximum).")
        return photo

    def validate(self, attrs):
        if not is_in_bbox(attrs["latitude"], attrs["longitude"], settings.COMMUNE_BBOX):
            raise serializers.ValidationError(
                {"latitude": "Cette position est hors de la zone couverte par la commune."}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        user = self.context["request"].user
        reporter = user if user.is_authenticated else None  # sans compte : rattaché plus tard s'il veut suivre
        category = validated_data["category"]
        chosen_title = " ".join(validated_data.pop("title", "").split())

        if not validated_data.get("neighborhood"):
            validated_data["neighborhood"] = nearest_neighborhood(
                validated_data["latitude"], validated_data["longitude"], Neighborhood.objects.all()
            )

        # Analyse IA (photo + description), avec repli automatique sur les mots-clés.
        photo = validated_data["photo"]
        photo.seek(0)
        analysis = analyze_report(
            category.key, validated_data["description"], validated_data.get("landmark", ""), photo.read()
        )
        photo.seek(0)

        report = Report(reporter=reporter, **validated_data)
        report.apply_analysis(analysis)
        if chosen_title:
            report.title = chosen_title
        report.refresh_priority()
        report.save()
        report.events.create(actor=reporter, type=ReportEvent.Type.CREATED, to_status=report.status)
        return report


class PhotoSuggestSerializer(serializers.Serializer):
    photo = serializers.ImageField(
        error_messages={"required": "La photo est obligatoire.", "invalid_image": "Le fichier n'est pas une image."}
    )

    def validate_photo(self, photo):
        if photo.size > MAX_PHOTO_BYTES:
            raise serializers.ValidationError("Photo trop lourde (5 Mo maximum).")
        return photo


class CitizenResolveSerializer(serializers.Serializer):
    """Photo de preuve envoyée par l'habitant qui s'est occupé du problème."""

    proof_photo = serializers.ImageField(
        error_messages={
            "required": "La photo de preuve est obligatoire.",
            "invalid_image": "Le fichier n'est pas une image.",
        }
    )
    comment = serializers.CharField(max_length=500, required=False, allow_blank=True)

    def validate_proof_photo(self, photo):
        if photo.size > MAX_PHOTO_BYTES:
            raise serializers.ValidationError("Photo trop lourde (5 Mo maximum).")
        return photo


class ReportEventSerializer(serializers.ModelSerializer):
    type_label = serializers.CharField(source="get_type_display", read_only=True)
    # Côté citoyen on n'expose pas l'identité de l'agent, seulement « Mairie » ou « Vous ».
    actor_role = serializers.SerializerMethodField()

    class Meta:
        model = ReportEvent
        fields = ["id", "type", "type_label", "from_status", "to_status", "comment", "photo", "actor_role", "created_at"]

    def get_actor_role(self, event):
        if event.actor is None:
            return None
        return "municipal" if event.actor.is_municipal else "citizen"


class ReportListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    neighborhood = serializers.CharField(source="neighborhood.name", default=None, read_only=True)
    service = serializers.CharField(source="assigned_service.name", default=None, read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Report
        fields = [
            "id",
            "title",
            "category",
            "neighborhood",
            "landmark",
            "service",
            "status",
            "status_label",
            "confirmations_count",
            "photo",
            "created_at",
            "updated_at",
            "resolved_at",
        ]


def confirmed_ids_for(request, reports):
    """Identifiants des signalements que le visiteur connecté a déjà confirmés."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return set()
    return set(Confirmation.objects.filter(user=user, report__in=reports).values_list("report_id", flat=True))


class PublicReportSerializer(serializers.ModelSerializer):
    """Carte publique : aucune donnée personnelle (ni nom, ni téléphone)."""

    category = CategorySerializer(read_only=True)
    neighborhood = serializers.CharField(source="neighborhood.name", default=None, read_only=True)
    confirmed_by_me = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = [
            "id",
            "title",
            "category",
            "neighborhood",
            "status",
            "latitude",
            "longitude",
            "confirmations_count",
            "confirmed_by_me",
            "is_mine",
            "claimed",
            "claim",
            "citizen_action_allowed",
            "resolved_by_citizen",
            "created_at",
        ]

    claimed = serializers.SerializerMethodField()
    claim = serializers.SerializerMethodField()
    citizen_action_allowed = serializers.BooleanField(read_only=True)

    def get_claimed(self, report):
        return report.active_claimer_id() is not None

    def get_claim(self, report):
        """« Je m'en occupe » en cours, affiché sur la carte : l'échéance, jamais le nom de l'habitant."""
        claimer = report.active_claimer_id()
        if not claimer:
            return None
        user = getattr(self.context.get("request"), "user", None)
        by_me = bool(user and user.is_authenticated and user.pk == claimer)
        return {"until": report.claimed_until, "by_me": by_me}

    def get_confirmed_by_me(self, report):
        return report.pk in self.context.get("confirmed_ids", set())

    def get_is_mine(self, report):
        user = getattr(self.context.get("request"), "user", None)
        return bool(user and user.is_authenticated and report.reporter_id == user.id)


class ReportDetailSerializer(ReportListSerializer):
    """Dossier (page Avant / Après), visible par tous : aucune donnée personnelle."""

    events = ReportEventSerializer(many=True, read_only=True)
    proof_photo = serializers.SerializerMethodField()
    agent_note = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()
    confirmed_by_me = serializers.SerializerMethodField()
    citizen_confirmed_resolution = serializers.SerializerMethodField()
    citizen_action_allowed = serializers.BooleanField(read_only=True)
    claim = serializers.SerializerMethodField()
    citizen_note = serializers.SerializerMethodField()

    class Meta(ReportListSerializer.Meta):
        fields = ReportListSerializer.Meta.fields + [
            "description",
            "latitude",
            "longitude",
            "events",
            "proof_photo",
            "agent_note",
            "is_mine",
            "confirmed_by_me",
            "citizen_confirmed_resolution",
            "citizen_action_allowed",
            "claim",
            "resolved_by_citizen",
            "citizen_note",
        ]

    def _user(self):
        user = getattr(self.context.get("request"), "user", None)
        return user if user and user.is_authenticated else None

    def get_claim(self, report):
        """« Je m'en occupe » en cours : jamais le nom de l'habitant, seulement l'échéance."""
        claimer = report.active_claimer_id()
        if not claimer:
            return None
        user = self._user()
        return {"until": report.claimed_until, "by_me": bool(user and user.pk == claimer)}

    def get_citizen_note(self, report):
        """Mot laissé par l'habitant qui a réglé le problème lui-même."""
        if not report.resolved_by_citizen:
            return None
        event = next((e for e in reversed(report.events.all()) if e.type == ReportEvent.Type.CITIZEN_PROOF_ADDED), None)
        return event.comment or None if event else None

    def get_agent_note(self, report):
        """Dernier commentaire de la mairie (« Note de l'agent »)."""
        note = next(
            (e for e in reversed(report.events.all()) if e.comment and e.actor and e.actor.is_municipal
             and e.type in (ReportEvent.Type.COMMENT, ReportEvent.Type.PROOF_ADDED, ReportEvent.Type.STATUS_CHANGED)),
            None,
        )
        return note.comment if note else None

    def get_is_mine(self, report):
        user = self._user()
        return bool(user and report.reporter_id == user.id)

    def get_confirmed_by_me(self, report):
        user = self._user()
        return bool(user and report.confirmations.filter(user=user).exists())

    def get_citizen_confirmed_resolution(self, report):
        """Vrai si l'auteur a confirmé la résolution depuis le dernier passage à « Réglé »."""
        for event in reversed(report.events.all()):
            if event.type == ReportEvent.Type.CITIZEN_CONFIRMED_RESOLVED:
                return True
            if event.type in (ReportEvent.Type.REOPENED, ReportEvent.Type.STATUS_CHANGED):
                return False
        return False

    def get_proof_photo(self, report):
        """Photo « après » : la dernière preuve ajoutée par la mairie."""
        proof = next((e for e in reversed(report.events.all()) if e.photo), None)
        if proof is None:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(proof.photo.url) if request else proof.photo.url
