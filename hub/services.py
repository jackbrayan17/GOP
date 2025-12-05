from __future__ import annotations

from datetime import date
from uuid import uuid4

from django.db.models import Count, Sum
from django.utils import timezone

from .models import Booking, LeaseContract, MaintenanceTicket, Payment, Property


def simulate_mobile_money(payment: Payment) -> Payment:
    """Simulates a Mobile Money payment confirmation."""
    now = timezone.now()
    payment.status = "paid"
    payment.processed_at = now
    payment.reference = payment.reference or f"MM-{uuid4().hex[:10].upper()}"
    payment.metadata = {**(payment.metadata or {}), "simulated": True, "processed_at": now.isoformat()}
    payment.save(update_fields=["status", "processed_at", "reference", "metadata"])
    return payment


def dashboard_metrics():
    total_properties = Property.objects.count()
    occupied = Property.objects.filter(status="occupied").count()
    monthly_recurring = LeaseContract.objects.aggregate(total=Sum("rent_amount")).get("total") or 0
    short_term = Booking.objects.aggregate(total=Sum("amount")).get("total") or 0
    open_tickets = MaintenanceTicket.objects.exclude(status="resolved").count()
    paid = Payment.objects.filter(status="paid").aggregate(total=Sum("amount")).get("total") or 0

    return {
        "total_properties": total_properties,
        "occupied": occupied,
        "occupancy": int((occupied / total_properties) * 100) if total_properties else 0,
        "monthly_recurring": float(monthly_recurring),
        "short_term_revenue": float(short_term),
        "open_tickets": open_tickets,
        "paid_volume": float(paid),
    }


def monthly_revenue_series(year: int | None = None):
    """Simple revenue timeseries for charts."""
    target_year = year or date.today().year
    series = []
    for month in range(1, 13):
        month_payments = Payment.objects.filter(
            created_at__year=target_year, created_at__month=month, status="paid"
        ).aggregate(total=Sum("amount"))
        series.append(float(month_payments.get("total") or 0))
    return series
