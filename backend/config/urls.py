from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from accounts import views as accounts
from communes.views import app_config
from reports.agent_views import AgentReportViewSet, agent_options, agent_zones, agent_zones_assign
from reports.dashboard import dashboard_stats
from reports.views import PublicReportViewSet, ReportViewSet, health

admin.site.site_header = "JokkoCité — administration"

router = SimpleRouter(trailing_slash=False)
router.register("reports", ReportViewSet, basename="report")
router.register("agent/reports", AgentReportViewSet, basename="agent-report")
router.register("public/reports", PublicReportViewSet, basename="public-report")

api = [
    path("health", health, name="health"),
    path("config", app_config, name="config"),
    # Authentification
    path("auth/register", accounts.register, name="register"),
    path("auth/verify-phone", accounts.verify_phone, name="verify-phone"),
    path("auth/resend-code", accounts.resend_code, name="resend-code"),
    path("auth/phone", accounts.phone_start, name="phone-start"),
    path("auth/login", accounts.LoginView.as_view(), name="login"),
    path("auth/refresh", TokenRefreshView.as_view(), name="refresh"),
    path("me", accounts.me, name="me"),
    # Espace mairie
    path("agent/options", agent_options, name="agent-options"),
    path("agent/zones", agent_zones, name="agent-zones"),
    path("agent/zones/assign", agent_zones_assign, name="agent-zones-assign"),
    path("dashboard/stats", dashboard_stats, name="dashboard-stats"),
    path("", include(router.urls)),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(api)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif not settings.USE_CLOUDINARY:
    # Solution temporaire en ligne tant que Cloudinary n'est pas configuré :
    # les photos sont servies depuis le disque de Render, qui est effacé à chaque déploiement.
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
