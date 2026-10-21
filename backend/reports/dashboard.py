"""Tableau de bord du responsable : indicateurs, catégories, délais par quartier, urgences."""

from collections import defaultdict
from datetime import timedelta

from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from communes.models import Category

from .agent_views import priority_order
from .models import Report, refresh_priorities
from .permissions import IsMunicipal

MAX_URGENT = 6


def _days(delta):
    return round(delta.total_seconds() / 86400, 1)


@api_view(["GET"])
@permission_classes([IsMunicipal])
def dashboard_stats(request):
    """
    GET /dashboard/stats?period=30   (jours ; vide = depuis le début)
    Les dossiers « en retard » et les urgences sont l'état actuel, quelle que soit la période.
    """
    now = timezone.now()
    period = request.query_params.get("period", "30")
    reports = Report.objects.select_related("category", "neighborhood")
    in_period = reports
    if period.isdigit():
        in_period = reports.filter(created_at__gte=now - timedelta(days=int(period)))
    in_period = list(in_period)

    resolved = [r for r in in_period if r.status == Report.Status.RESOLVED and r.resolved_at]
    delays = [r.resolved_at - r.created_at for r in resolved]

    # Par catégorie : reçus et réglés sur la période
    by_category = []
    for category in Category.objects.all():
        items = [r for r in in_period if r.category_id == category.pk]
        by_category.append(
            {
                "key": category.key,
                "label": category.short_label,
                "received": len(items),
                "resolved": sum(1 for r in items if r.status == Report.Status.RESOLVED),
                "sla_days": round(category.sla_hours / 24, 1),
            }
        )

    # Délai moyen de résolution par quartier (dossiers réglés sur la période)
    per_neighborhood = defaultdict(list)
    for report in resolved:
        name = report.neighborhood.name if report.neighborhood else "Quartier non précisé"
        per_neighborhood[name].append(report)
    delay_by_neighborhood = []
    for name, items in per_neighborhood.items():
        avg_delay = sum((r.resolved_at - r.created_at for r in items), timedelta()) / len(items)
        avg_sla = sum((timedelta(hours=r.category.sla_hours) for r in items), timedelta()) / len(items)
        delay_by_neighborhood.append(
            {
                "name": name,
                "resolved": len(items),
                "avg_days": _days(avg_delay),
                "over_sla": avg_delay > avg_sla,  # plus lent que le délai prévu pour ces catégories
            }
        )
    delay_by_neighborhood.sort(key=lambda row: row["avg_days"], reverse=True)

    # Urgences actuelles : priorité élevée ou en retard, non réglées
    open_reports = refresh_priorities(list(reports.exclude(status=Report.Status.RESOLVED)), now)
    overdue = [r for r in open_reports if r.is_overdue]
    urgent = sorted(
        (r for r in open_reports if r.priority == Report.Priority.HIGH or r.is_overdue), key=priority_order
    )[:MAX_URGENT]

    return Response(
        {
            "period_days": int(period) if period.isdigit() else None,
            "received": len(in_period),
            "resolved": len(resolved),
            "resolution_rate": round(100 * len(resolved) / len(in_period)) if in_period else None,
            "avg_resolution_days": _days(sum(delays, timedelta()) / len(delays)) if delays else None,
            "overdue": len(overdue),
            "open": len(open_reports),
            "by_category": by_category,
            "delay_by_neighborhood": delay_by_neighborhood,
            "urgent": [
                {
                    "id": r.pk,
                    "title": r.title,
                    "category": r.category.short_label,
                    "priority": r.priority,
                    "confirmations_count": r.confirmations_count,
                    "is_overdue": r.is_overdue,
                    "days_open": _days(now - r.created_at),
                }
                for r in urgent
            ],
        }
    )
