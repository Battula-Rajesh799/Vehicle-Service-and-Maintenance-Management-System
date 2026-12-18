from django.contrib import admin
from .models import Appointment, Customer, Invoice, Mechanic, ServiceType, Vehicle

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "email", "created_at")
    search_fields = ("full_name", "phone", "email")

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("registration_number", "make", "model", "customer", "year", "fuel_type")
    search_fields = ("registration_number", "make", "model", "customer__full_name")
    list_filter = ("fuel_type", "year")

@admin.register(Mechanic)
class MechanicAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "specialization", "is_active")
    list_filter = ("is_active",)
    search_fields = ("full_name", "specialization")

@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "base_price", "estimated_hours", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("vehicle", "service_type", "scheduled_at", "assigned_mechanic", "status")
    list_filter = ("status", "scheduled_at", "service_type")
    search_fields = ("vehicle__registration_number", "vehicle__customer__full_name")

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "appointment", "payment_status", "issued_at")
    list_filter = ("payment_status", "issued_at")
    search_fields = ("invoice_number", "appointment__vehicle__registration_number")
