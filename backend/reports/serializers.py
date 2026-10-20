from django.conf import settings
from django.db import transaction
from rest_framework import serializers

from communes.models import Category, Neighborhood

from .models import Report, ReportEvent
from .services.geo import is_in_bbox, nearest_neighborhood
from .services.suggest import generate_title, suggest_category_key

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
    landmark = serializers.CharField(max_length=200, required=False, allow_blank=True)
    photo = serializers.ImageField(
        error_messages={"required": "La photo est obligatoire.", "invalid_image": "Le fichier n'est pas une image."}
    )

    class Meta:
        model = Report
        fields = ["id", "category", "description", "latitude", "longitude", "landmark", "neighborhood", "photo"]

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
        reporter = self.context["request"].user
        category = validated_data["category"]

        if not validated_data.get("neighborhood"):
            validated_data["neighborhood"] = nearest_neighborhood(
                validated_data["latitude"], validated_data["longitude"], Neighborhood.objects.all()
            )

        suggested_key = suggest_category_key(validated_data["description"])
        report = Report(
            reporter=reporter,
            title=generate_title(category.key, validated_data["description"], validated_data.get("landmark", "")),
            suggested_category=Category.objects.filter(key=suggested_key).first() if suggested_key else None,
            **validated_data,
        )
        report.refresh_priority()
        report.save()
        report.events.create(actor=reporter, type=ReportEvent.Type.CREATED, to_status=report.status)
        return report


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


class ReportDetailSerializer(ReportListSerializer):
    events = ReportEventSerializer(many=True, read_only=True)
    proof_photo = serializers.SerializerMethodField()

    class Meta(ReportListSerializer.Meta):
        fields = ReportListSerializer.Meta.fields + [
            "description",
            "latitude",
            "longitude",
            "events",
            "proof_photo",
        ]

    def get_proof_photo(self, report):
        """Photo « après » : la dernière preuve ajoutée par la mairie."""
        proof = next((e for e in reversed(report.events.all()) if e.photo), None)
        if proof is None:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(proof.photo.url) if request else proof.photo.url
