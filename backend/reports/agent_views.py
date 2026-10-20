"""Espace mairie : liste, détail, affectation, statut, commentaire et preuve."""

from datetime import timedelta

from django.db.models import Q
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from accounts.models import User
from communes.models import Category, Service

from .agent_serializers import (
    AgentEventCreateSerializer,
    AgentReportDetailSerializer,
    AgentReportListSerializer,
    AgentReportUpdateSerializer,
    AgentSerializer,
    ServiceSerializer,
    add_comment_or_proof,
)
from .models import Report, refresh_priorities
from .permissions import IsMunicipal
from .serializers import CategorySerializer


def filter_reports(queryset, params):
    """
    Filtres de la liste et de la carte agent :
    ?status=new,assigned  ?category=proprete  ?service=2  ?period=7 (jours)  ?overdue=true  ?q=marché
    """
    if params.get("status"):
        queryset = queryset.filter(status__in=params["status"].split(","))
    if params.get("category"):
        queryset = queryset.filter(category__key=params["category"])
    if params.get("service"):
        queryset = queryset.filter(assigned_service_id=params["service"])
    if params.get("period", "").isdigit():
        queryset = queryset.filter(created_at__gte=timezone.now() - timedelta(days=int(params["period"])))
    if params.get("overdue") in ("1", "true"):
        queryset = queryset.filter(due_at__lt=timezone.now()).exclude(status=Report.Status.RESOLVED)
    if params.get("q"):
        q = params["q"]
        queryset = queryset.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(landmark__icontains=q))
    return queryset


def priority_order(report):
    """Les plus urgents d'abord ; les dossiers réglés à la fin ; à égalité, les plus anciens."""
    return (report.status == Report.Status.RESOLVED, -report.priority_score, not report.is_overdue, report.created_at)


class AgentReportViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet
):
    """
    GET   /agent/reports              liste filtrée, triée par priorité
    GET   /agent/reports/{id}         détail complet (dont téléphone du citoyen)
    PATCH /agent/reports/{id}         catégorie, affectation, statut, commentaire, preuve
    POST  /agent/reports/{id}/events  commentaire et/ou photo de preuve
    """

    permission_classes = [IsMunicipal]
    lookup_value_regex = r"\d+"
    http_method_names = ["get", "patch", "post"]

    def get_queryset(self):
        queryset = Report.objects.select_related(
            "category", "neighborhood", "assigned_service", "assigned_agent", "reporter", "suggested_category"
        )
        if self.action == "retrieve":
            queryset = queryset.prefetch_related("events__actor")
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return AgentReportListSerializer
        return AgentReportDetailSerializer

    def list(self, request):
        reports = refresh_priorities(list(filter_reports(self.get_queryset(), request.query_params)))
        reports.sort(key=priority_order)
        return Response(self.get_serializer(reports, many=True).data)

    def retrieve(self, request, pk=None):
        report = self.get_object()
        refresh_priorities([report])
        return Response(self.get_serializer(report).data)

    def partial_update(self, request, pk=None):
        report = self.get_object()
        serializer = AgentReportUpdateSerializer(report, data=request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self._detail(report.pk)

    def update(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(detail=True, methods=["post"])
    def events(self, request, pk=None):
        report = self.get_object()
        serializer = AgentEventCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = add_comment_or_proof(report, request.user, **serializer.validated_data)
        if event is None:
            return Response({"comment": ["Ajoutez un commentaire ou une photo."]}, status=status.HTTP_400_BAD_REQUEST)
        return self._detail(report.pk, status.HTTP_201_CREATED)

    def _detail(self, pk, code=status.HTTP_200_OK):
        report = self.get_queryset().prefetch_related("events__actor").get(pk=pk)
        return Response(AgentReportDetailSerializer(report, context=self.get_serializer_context()).data, status=code)


@api_view(["GET"])
@permission_classes([IsMunicipal])
def agent_options(request):
    """Listes pour les menus déroulants de l'espace mairie."""
    return Response(
        {
            "categories": CategorySerializer(Category.objects.all(), many=True).data,
            "services": ServiceSerializer(Service.objects.all(), many=True).data,
            "agents": AgentSerializer(
                User.objects.filter(role__in=[User.Role.AGENT, User.Role.ADMIN]).order_by("full_name"), many=True
            ).data,
            "statuses": [{"value": value, "label": label} for value, label in Report.Status.choices],
        }
    )
