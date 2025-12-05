from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.core.paginator import Paginator

from .forms import BookingForm, PaymentForm, PropertyForm, TicketForm
from .models import Booking, LeaseContract, MaintenanceTicket, Message, Notification, Payment, Property, UserProfile
from .services import dashboard_metrics, monthly_revenue_series, simulate_mobile_money
from .utils import log_audit


def _pick_user(role: str | None = None) -> User | None:
    profile = UserProfile.objects.filter(role=role).first() if role else UserProfile.objects.first()
    if profile:
        return profile.user
    return User.objects.first()


def require_role(request, allowed_roles):
    if not request.user.is_authenticated:
        return redirect("login")
    profile = getattr(request.user, "profile", None)
    if profile and (profile.role == "admin" or profile.role in allowed_roles):
        return None
    messages.error(request, "Vous n'avez pas accès à cette zone.")
    return redirect("dashboard")


@login_required
def dashboard(request):
    metrics = dashboard_metrics()
    max_revenue = max(monthly_revenue_series() or [0]) or 1
    role = getattr(getattr(request.user, "profile", None), "role", "guest")
    properties = Property.objects.select_related("owner").order_by("-created_at")[:5]
    if role == "owner":
        properties = properties.filter(owner=request.user)
    bookings = Booking.objects.select_related("property", "traveler").order_by("-check_in")[:5]
    if role == "traveler":
        bookings = bookings.filter(traveler=request.user)
    tickets = MaintenanceTicket.objects.select_related("property").order_by("-created_at")[:5]
    payments = Payment.objects.order_by("-created_at")[:5]
    revenue_series = monthly_revenue_series()
    return render(
        request,
        "dashboard.html",
        {
            "metrics": metrics,
            "properties": properties,
            "bookings": bookings,
            "tickets": tickets,
            "payments": payments,
            "revenue_series": revenue_series,
            "revenue_max": max_revenue,
            "role": role,
        },
    )


@login_required
def properties_view(request):
    guard = require_role(request, ["owner", "agency", "admin"])
    if guard:
        return guard
    q = request.GET.get("q", "")
    city = request.GET.get("city", "")
    if request.method == "POST":
        form = PropertyForm(request.POST)
        if form.is_valid():
            prop = form.save(commit=False)
            prop.owner = _pick_user("owner") or _pick_user()
            prop.manager = _pick_user("agency")
            prop.save()
            messages.success(request, "Bien créé et partagé avec l'équipe.")
            log_audit(request.user, "create_property", prop.title, {"city": prop.city}, getattr(request, "request_id", None))
            return redirect("properties")
    else:
        form = PropertyForm()
    props = Property.objects.all()
    if q:
        props = props.filter(title__icontains=q)
    if city:
        props = props.filter(city__icontains=city)
    props = props.order_by("-created_at")
    paginator = Paginator(props, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "properties.html", {"form": form, "properties": page_obj, "q": q, "city": city})


@login_required
def bookings_view(request):
    guard = require_role(request, ["agency", "owner", "admin", "traveler"])
    if guard:
        return guard
    q = request.GET.get("q", "")
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.status = "reserved"
            booking.cleaning_assignee = _pick_user("provider")
            booking.total_after_discount = booking.amount
            booking.save()
            messages.success(request, "Réservation ajoutée avec check-in/check-out automatisé.")
            Notification.objects.create(
                user=booking.traveler,
                kind="booking",
                title="Réservation créée",
                body=booking.property.title,
            )
            Payment.objects.create(
                booking=booking,
                property=booking.property,
                payer=booking.traveler,
                amount=booking.amount,
                currency=booking.currency,
                category="booking",
                method="mobile_money",
                status="processing",
                narration=f"Paiement réservation {booking.property.title}",
            )
            return redirect("bookings")
    else:
        form = BookingForm(initial={"amount": 20000, "currency": "XAF"})
    bookings = Booking.objects.select_related("property", "traveler", "cleaning_assignee").all()
    if q:
        bookings = bookings.filter(property__title__icontains=q)
    paginator = Paginator(bookings.order_by("-check_in"), 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "bookings.html", {"form": form, "bookings": page_obj, "q": q})


@login_required
def tickets_view(request):
    guard = require_role(request, ["tenant", "agency", "owner", "admin"])
    if guard:
        return guard
    q = request.GET.get("q", "")
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.reporter = _pick_user("tenant") or _pick_user()
            ticket.assignee = _pick_user("provider")
            ticket.status = "assigned"
            ticket.save()
            messages.success(request, "Ticket créé et assigné.")
            log_audit(request.user, "create_ticket", ticket.title, {"property": ticket.property_id}, getattr(request, "request_id", None))
            if ticket.assignee:
                Notification.objects.create(
                    user=ticket.assignee,
                    kind="ticket",
                    title="Nouveau ticket assigné",
                    body=ticket.title,
                )
            return redirect("tickets")
    else:
        form = TicketForm()
    tickets = MaintenanceTicket.objects.select_related("property", "assignee").order_by("-created_at")
    if q:
        tickets = tickets.filter(title__icontains=q)
    page_obj = Paginator(tickets, 10).get_page(request.GET.get("page"))
    return render(request, "tickets.html", {"form": form, "tickets": page_obj, "q": q})


@login_required
def payments_view(request):
    guard = require_role(request, ["agency", "owner", "admin", "tenant", "traveler"])
    if guard:
        return guard
    q = request.GET.get("q", "")
    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.status = "processing"
            payment.reference = payment.reference or f"SIM-{timezone.now().timestamp()}"
            payment.save()
            simulate_mobile_money(payment)
            messages.success(request, "Paiement Mobile Money simulé et validé.")
            if payment.payer:
                Notification.objects.create(
                    user=payment.payer,
                    kind="payment",
                    title="Paiement traité",
                    body=payment.narration or payment.reference,
                )
            return redirect("payments")
    else:
        form = PaymentForm(initial={"currency": "XAF", "method": "mobile_money"})
    payments = Payment.objects.select_related("property", "booking", "lease").order_by("-created_at")
    if q:
        payments = payments.filter(reference__icontains=q)
    page_obj = Paginator(payments, 12).get_page(request.GET.get("page"))
    return render(request, "payments.html", {"form": form, "payments": page_obj, "q": q})


def api_metrics(request):
    data = dashboard_metrics()
    data["revenue_series"] = monthly_revenue_series()
    return JsonResponse(data)


def api_simulate_payment(request, payment_id):
    try:
        payment = Payment.objects.get(id=payment_id)
    except Payment.DoesNotExist:
        return JsonResponse({"error": "Paiement introuvable"}, status=404)
    simulate_mobile_money(payment)
    return JsonResponse({"status": payment.status, "reference": payment.reference})


@login_required
def messaging_view(request):
    users = User.objects.exclude(id=request.user.id)
    properties = Property.objects.filter(owner__isnull=False)
    messages_list = Message.objects.select_related("sender", "receiver").order_by("-created_at")[:30]
    # mark unread as read
    Message.objects.filter(receiver=request.user, is_read=False).update(is_read=True)
    Notification.objects.filter(user=request.user, kind="message", is_read=False).update(is_read=True)
    return render(request, "messaging.html", {"users": users, "messages": messages_list, "properties": properties})


@login_required
def marketplace(request):
    props = Property.objects.filter(short_stay_enabled=True, status__in=["available", "occupied"]).order_by("-created_at")
    if request.method == "POST":
        property_id = request.POST.get("property_id")
        prop = Property.objects.filter(id=property_id).first()
        if prop:
            traveler = request.user
            start = date.today() + timedelta(days=2)
            end = start + timedelta(days=3)
            nights = max(prop.min_nights, (end - start).days)
            amount = prop.nightly_rate * nights
            if prop.seasonal_discount_percent:
                amount = amount * (100 - prop.seasonal_discount_percent) / 100
            booking = Booking.objects.create(
                property=prop,
                traveler=traveler,
                check_in=start,
                check_out=end,
                amount=prop.nightly_rate * nights,
                total_after_discount=amount,
                currency="XAF",
                status="reserved",
                cleaning_assignee=_pick_user("provider"),
                channel="Marketplace",
            )
            Payment.objects.create(
                booking=booking,
                property=prop,
                payer=traveler,
                amount=amount,
                currency="XAF",
                category="booking",
                method="mobile_money",
                status="processing",
                narration=f"Réservation rapide pour {prop.title}",
            )
            messages.success(request, "Réservation instantanée créée avec paiement Mobile Money simulé.")
            return redirect("marketplace")
    return render(request, "marketplace.html", {"properties": props})


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user, role="tenant")
            messages.success(request, "Compte créé. Connectez-vous.")
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "register.html", {"form": form, "title": "Créer un compte"})


@login_required
def notifications_view(request):
    notes = Notification.objects.filter(user=request.user).order_by("-created_at")[:50]
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return render(request, "notifications.html", {"notifications": notes})


@login_required
def export_payments_csv(request):
    payments = Payment.objects.all().order_by("-created_at")
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=payments.csv"
    response.write("category,amount,currency,status,method,reference,created_at\n")
    for p in payments:
        response.write(
            f"{p.category},{p.amount},{p.currency},{p.status},{p.method},{p.reference},{p.created_at.isoformat()}\n"
        )
    return response


@login_required
def export_bookings_csv(request):
    bookings = Booking.objects.select_related("property", "traveler").all()
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=bookings.csv"
    response.write("property,traveler,check_in,check_out,amount,currency,status\n")
    for b in bookings:
        response.write(
            f"{b.property.title},{b.traveler.username},{b.check_in},{b.check_out},{b.amount},{b.currency},{b.status}\n"
        )
    return response


@login_required
def export_tickets_csv(request):
    tickets = MaintenanceTicket.objects.select_related("property", "assignee").all()
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=tickets.csv"
    response.write("title,property,status,priority,assignee,created_at\n")
    for t in tickets:
        response.write(
            f"{t.title},{t.property.title},{t.status},{t.priority},{getattr(t.assignee,'username','')},{t.created_at.isoformat()}\n"
        )
    return response
