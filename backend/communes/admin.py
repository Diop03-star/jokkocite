from django.contrib import admin

from .models import Category, Commune, Neighborhood, Service


@admin.register(Commune)
class CommuneAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Neighborhood)
class NeighborhoodAdmin(admin.ModelAdmin):
    list_display = ["name", "commune", "center_lat", "center_lng"]
    list_filter = ["commune"]


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["name", "commune"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["label", "key", "default_service", "base_priority", "sla_hours"]
