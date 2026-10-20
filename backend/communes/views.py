from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Category, Neighborhood


@api_view(["GET"])
@permission_classes([AllowAny])
def app_config(request):
    """Configuration publique utile au front : catégories, quartiers, zone de la commune."""
    return Response(
        {
            "categories": list(Category.objects.values("key", "label", "short_label")),
            "neighborhoods": list(Neighborhood.objects.values("id", "name", "center_lat", "center_lng")),
            "bbox": settings.COMMUNE_BBOX,
            "demo_mode": settings.DEMO_MODE,
        }
    )
