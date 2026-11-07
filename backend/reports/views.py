import os

from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from .models import Report
from .permissions import CanReport, IsPhoneVerified, IsReporterOrMunicipal
from .serializers import (
    CitizenResolveSerializer,
    PhotoSuggestSerializer,
    PublicReportSerializer,
    ReportCreateSerializer,
    ReportDetailSerializer,
    ReportListSerializer,
    confirmed_ids_for,
)
from .services.ai import ai_enabled, suggest_from_photo
from .services.geo import haversine_m
from .services.zones import ZONE_RADIUS_M

# Statut public (carte) → statuts internes
PUBLIC_STATUSES = {
    "pending": [Report.Status.NEW, Report.Status.ASSIGNED],
    "progress": [Report.Status.IN_PROGRESS],
    "resolved": [Report.Status.RESOLVED],
}
MAX_MAP_REPORTS = 500


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    """Vérifie que l'API répond (utilisé par le front et par Render)."""
    return Response(
        {
            "status": "ok",
            "service": "jokkocite-api",
            # Fourni par Render : permet de savoir quelle version du code est en ligne.
            "version": os.getenv("RENDER_GIT_COMMIT", "local")[:7],
            "photos": "cloudinary" if settings.USE_CLOUDINARY else "disque",
            "ia": "clé configurée" if ai_enabled() else "aucune clé",
        }
    )


class ReportCreateThrottle(UserRateThrottle):
    """5 signalements par heure et par utilisateur."""

    scope = "reports_create"


class ReportSuggestThrottle(UserRateThrottle):
    """Suggestions de l'IA à partir d'une photo : par utilisateur, ou par adresse IP sans compte."""

    scope = "reports_suggest"


FOLLOW_SALT = "reports.follow"


def follow_token_for(report):
    """Jeton remis à l'auteur d'un signalement sans compte, pour le rattacher ensuite à son numéro."""
    return signing.dumps({"report": report.pk}, salt=FOLLOW_SALT)


class ReportViewSet(mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    POST /reports           créer un signalement (photo obligatoire), avec ou sans compte
    POST /reports/suggest   l'IA propose catégorie, titre et description à partir de la photo
    POST /reports/{id}/follow  {"token"} : rattacher un signalement envoyé sans compte
    GET  /reports/mine      mes signalements (?status=…)
    GET  /reports/{id}      détail + historique (auteur ou mairie)
    GET  /reports/nearby    signalements proches non réglés (anti-doublon) ?lat&lng&category
    POST/DELETE /reports/{id}/confirm   « Je confirme » / retirer ma confirmation
    POST /reports/{id}/feedback         {"resolved": true|false} : « c'est réglé » / « Toujours là »
    POST/DELETE /reports/{id}/claim     « Je m'en occupe » (48 h) / abandonner
    POST /reports/{id}/resolve          photo de preuve de l'habitant (multipart : proof_photo, comment)
    """

    lookup_value_regex = r"\d+"
    queryset = Report.objects.select_related("category", "neighborhood").prefetch_related("events__actor")

    def get_permissions(self):
        if self.action in ("confirm", "feedback", "claim", "citizen_resolve", "follow"):
            return [IsPhoneVerified()]
        if self.action == "create":
            return [CanReport()]
        if self.action in ("suggest", "nearby"):
            return [AllowAny()]
        return [IsAuthenticated(), IsReporterOrMunicipal()]

    def get_throttles(self):
        if self.action == "create":
            return [ReportCreateThrottle()]
        if self.action == "suggest":
            return [ReportSuggestThrottle()]
        return []

    def get_serializer_class(self):
        if self.action == "create":
            return ReportCreateSerializer
        if self.action == "mine":
            return ReportListSerializer
        return ReportDetailSerializer

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        report = Report.objects.get(pk=response.data["id"])
        response.data = ReportDetailSerializer(report, context=self.get_serializer_context()).data
        if report.reporter_id is None:
            response.data["follow_token"] = follow_token_for(report)
        return response

    @action(detail=False, methods=["post"])
    def suggest(self, request):
        serializer = PhotoSuggestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        suggestion = suggest_from_photo(serializer.validated_data["photo"].read())
        return Response(
            {
                "category": suggestion.category_key,
                "title": suggestion.title,
                "description": suggestion.description,
                "by_ai": bool(suggestion.source),
            }
        )

    @action(detail=True, methods=["post"])
    def follow(self, request, pk=None):
        try:
            data = signing.loads(str(request.data.get("token", "")), salt=FOLLOW_SALT, max_age=7 * 24 * 3600)
        except signing.BadSignature:
            raise ValidationError({"detail": "Lien de suivi invalide ou expiré."})
        report = get_object_or_404(Report, pk=pk)
        if data.get("report") != report.pk:
            raise ValidationError({"detail": "Lien de suivi invalide ou expiré."})
        if report.reporter_id is None:
            report.reporter = request.user
            report.save(update_fields=["reporter"])
        elif report.reporter_id != request.user.pk:
            raise ValidationError({"detail": "Ce signalement est déjà suivi par un autre compte."})
        return self._detail(report)

    @action(detail=False)
    def mine(self, request):
        reports = self.get_queryset().filter(reporter=request.user)
        status = request.query_params.get("status")
        if status:
            reports = reports.filter(status__in=status.split(","))
        return Response(self.get_serializer(reports, many=True).data)

    @action(detail=False)
    def nearby(self, request):
        """Avant de créer un doublon : y a-t-il déjà un signalement proche de même catégorie ?"""
        try:
            lat = float(request.query_params["lat"])
            lng = float(request.query_params["lng"])
        except (KeyError, ValueError):
            raise ValidationError({"lat": "Paramètres lat et lng requis."})
        delta = 0.002  # ≈ 220 m : préfiltre rapide en base, puis distance exacte
        candidates = Report.objects.select_related("category", "neighborhood").filter(
            latitude__range=(lat - delta, lat + delta), longitude__range=(lng - delta, lng + delta)
        ).exclude(status=Report.Status.RESOLVED)
        if request.query_params.get("category"):
            candidates = candidates.filter(category__key=request.query_params["category"])
        if request.user.is_authenticated:
            candidates = candidates.exclude(reporter=request.user)
        close = sorted(
            (r for r in candidates if haversine_m(lat, lng, r.latitude, r.longitude) <= ZONE_RADIUS_M),
            key=lambda r: haversine_m(lat, lng, r.latitude, r.longitude),
        )[:5]
        context = {**self.get_serializer_context(), "confirmed_ids": confirmed_ids_for(request, close)}
        return Response(PublicReportSerializer(close, many=True, context=context).data)

    @action(detail=True, methods=["post", "delete"])
    def confirm(self, request, pk=None):
        report = get_object_or_404(Report, pk=pk)
        try:
            if request.method == "POST":
                report.confirm(request.user)
            else:
                report.unconfirm(request.user)
        except DjangoValidationError as error:
            raise ValidationError({"detail": error.messages[0]})
        return Response(
            {
                "id": report.pk,
                "confirmations_count": report.confirmations_count,
                "confirmed_by_me": request.method == "POST",
            }
        )

    @action(detail=True, methods=["post"])
    def feedback(self, request, pk=None):
        report = get_object_or_404(Report, pk=pk)
        resolved = request.data.get("resolved")
        if not isinstance(resolved, bool):
            raise ValidationError({"resolved": "Valeur attendue : true ou false."})
        try:
            report.citizen_feedback(request.user, resolved)
        except DjangoValidationError as error:
            raise ValidationError({"detail": error.messages[0]})
        return self._detail(report)

    @action(detail=True, methods=["post", "delete"])
    def claim(self, request, pk=None):
        report = get_object_or_404(Report.objects.select_related("category"), pk=pk)
        try:
            if request.method == "POST":
                report.claim(request.user)
            else:
                report.release_claim(request.user)
        except DjangoValidationError as error:
            raise ValidationError({"detail": error.messages[0]})
        return self._detail(report)

    @action(detail=True, methods=["post"], url_path="resolve")
    def citizen_resolve(self, request, pk=None):
        report = get_object_or_404(Report.objects.select_related("category"), pk=pk)
        serializer = CitizenResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            report.citizen_resolve(
                request.user, serializer.validated_data["proof_photo"], serializer.validated_data.get("comment", "")
            )
        except DjangoValidationError as error:
            raise ValidationError({"detail": error.messages[0]})
        return self._detail(report)

    def _detail(self, report):
        report = self.get_queryset().get(pk=report.pk)
        return Response(ReportDetailSerializer(report, context=self.get_serializer_context()).data)


class PublicReportViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    GET /public/reports       carte publique (?category=proprete&status=pending|progress|resolved)
    GET /public/reports/{id}  dossier public (page Avant / Après)
    Aucune donnée personnelle n'est exposée.
    """

    permission_classes = [AllowAny]
    lookup_value_regex = r"\d+"

    def get_queryset(self):
        queryset = Report.objects.select_related("category", "neighborhood", "assigned_service")
        if self.action == "retrieve":
            return queryset.prefetch_related("events__actor")
        params = self.request.query_params
        if params.get("category"):
            queryset = queryset.filter(category__key=params["category"])
        if params.get("status") in PUBLIC_STATUSES:
            queryset = queryset.filter(status__in=PUBLIC_STATUSES[params["status"]])
        return queryset.order_by("-created_at")[:MAX_MAP_REPORTS]

    def get_serializer_class(self):
        return ReportDetailSerializer if self.action == "retrieve" else PublicReportSerializer

    def list(self, request):
        reports = list(self.get_queryset())
        context = {**self.get_serializer_context(), "confirmed_ids": confirmed_ids_for(request, reports)}
        return Response(PublicReportSerializer(reports, many=True, context=context).data)
