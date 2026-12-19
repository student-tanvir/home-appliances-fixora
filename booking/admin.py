from django.contrib import admin
from .models import Booking, EngineerProfile, Service
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display=("name","price","duration_minutes","is_active")
    list_filter=("is_active",)
    search_fields=("name","description")
@admin.register(EngineerProfile)
class EngineerAdmin(admin.ModelAdmin):
    list_display=("user","phone","skills","is_available")
    list_filter=("is_available",)
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display=("id","customer_name","service","scheduled_for","engineer","status")
    list_filter=("status","service")
    search_fields=("customer_name","phone")
    list_editable=("engineer","status")
