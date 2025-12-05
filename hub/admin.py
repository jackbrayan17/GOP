from django.contrib import admin

from .models import (
    AuditLog,
    Booking,
    LeaseContract,
    MaintenanceTicket,
    Message,
    Notification,
    Payment,
    Property,
    UserProfile,
)


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "owner", "status", "short_stay_enabled", "monthly_rent", "nightly_rate")
    search_fields = ("title", "city", "owner__username")
    list_filter = ("status", "short_stay_enabled", "city")


@admin.register(LeaseContract)
class LeaseAdmin(admin.ModelAdmin):
    list_display = ("property", "tenant", "start_date", "status", "rent_amount")
    list_filter = ("status", "start_date")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("property", "traveler", "check_in", "check_out", "status", "amount")
    list_filter = ("status", "check_in")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("category", "amount", "currency", "status", "method", "created_at")
    list_filter = ("status", "category", "method")


@admin.register(MaintenanceTicket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("title", "property", "status", "priority", "assignee")
    list_filter = ("status", "priority", "category")


admin.site.register(UserProfile)
admin.site.register(Message)
admin.site.register(Notification)


@admin.register(AuditLog)
class AuditAdmin(admin.ModelAdmin):
    list_display = ("action", "target", "actor", "request_id", "created_at")
    search_fields = ("action", "target", "request_id")
