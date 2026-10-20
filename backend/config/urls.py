from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from reports.views import health

admin.site.site_header = "JokkoCité — administration"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health", health, name="health"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
