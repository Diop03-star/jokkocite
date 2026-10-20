from rest_framework import mixins, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from .models import Report
from .permissions import IsPhoneVerified, IsReporterOrMunicipal
from .serializers import ReportCreateSerializer, ReportDetailSerializer, ReportListSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    """Vérifie que l'API répond (utilisé par le front et par Render)."""
    return Response({"status": "ok", "service": "jokkocite-api"})


class ReportCreateThrottle(UserRateThrottle):
    """5 signalements par heure et par utilisateur."""

    scope = "reports_create"


class ReportViewSet(mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    POST /reports           créer un signalement (photo obligatoire)
    GET  /reports/mine      mes signalements (?status=…)
    GET  /reports/{id}      détail + historique (auteur ou mairie)
    """

    lookup_value_regex = r"\d+"
    queryset = Report.objects.select_related("category", "neighborhood").prefetch_related("events__actor")

    def get_permissions(self):
        if self.action == "create":
            return [IsPhoneVerified()]
        return [IsAuthenticated(), IsReporterOrMunicipal()]

    def get_throttles(self):
        return [ReportCreateThrottle()] if self.action == "create" else []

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
        return response

    @action(detail=False)
    def mine(self, request):
        reports = self.get_queryset().filter(reporter=request.user)
        status = request.query_params.get("status")
        if status:
            reports = reports.filter(status__in=status.split(","))
        return Response(self.get_serializer(reports, many=True).data)
