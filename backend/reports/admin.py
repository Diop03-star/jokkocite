from io import StringIO

from django.contrib import admin, messages
from django.core.management import call_command

from .models import Confirmation, Report, ReportEvent


class ReportEventInline(admin.TabularInline):
    model = ReportEvent
    extra = 0
    readonly_fields = ["created_at"]


@admin.action(description="Réinitialiser toute la démo (cochez n'importe quel signalement : la sélection est ignorée)")
def reset_demo(modeladmin, request, queryset):
    """Remet les 25 signalements de démo dans leur état initial, sans toucher aux autres signalements."""
    output = StringIO()
    call_command("seed_demo", "--reset", stdout=output)
    modeladmin.message_user(request, output.getvalue().strip().splitlines()[-1], messages.SUCCESS)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    actions = [reset_demo]
    list_display = ["id", "title", "category", "neighborhood", "status", "priority", "confirmations_count", "created_at"]
    list_filter = ["status", "priority", "category", "neighborhood"]
    search_fields = ["title", "description", "landmark"]
    inlines = [ReportEventInline]


@admin.register(Confirmation)
class ConfirmationAdmin(admin.ModelAdmin):
    list_display = ["report", "user", "created_at"]
