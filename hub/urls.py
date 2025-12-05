from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("properties/", views.properties_view, name="properties"),
    path("bookings/", views.bookings_view, name="bookings"),
    path("tickets/", views.tickets_view, name="tickets"),
    path("payments/", views.payments_view, name="payments"),
    path("messaging/", views.messaging_view, name="messaging"),
    path("marketplace/", views.marketplace, name="marketplace"),
    path("notifications/", views.notifications_view, name="notifications"),
    path("reports/payments.csv", views.export_payments_csv, name="export_payments_csv"),
    path("reports/bookings.csv", views.export_bookings_csv, name="export_bookings_csv"),
    path("reports/tickets.csv", views.export_tickets_csv, name="export_tickets_csv"),
    path("api/metrics/", views.api_metrics, name="api_metrics"),
    path("api/payments/<int:payment_id>/simulate/", views.api_simulate_payment, name="api_simulate_payment"),
]
