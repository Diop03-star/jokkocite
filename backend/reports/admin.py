from django.contrib import admin

from .models import Confirmation, Report, ReportEvent


class ReportEventInline(admin.TabularInline):
    model = ReportEvent
    extra = 0
    readonly_fields = ["created_at"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "category", "neighborhood", "status", "priority", "confirmations_count", "created_at"]
    list_filter = ["status", "priority", "category", "neighborhood"]
    search_fields = ["title", "description", "landmark"]
    inlines = [ReportEventInline]


@admin.register(Confirmation)
class ConfirmationAdmin(admin.ModelAdmin):
    list_display = ["report", "user", "created_at"]
