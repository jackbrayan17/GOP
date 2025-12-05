from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("owner", "Propriétaire"),
        ("tenant", "Locataire"),
        ("agency", "Agence"),
        ("provider", "Prestataire"),
        ("traveler", "Voyageur"),
        ("admin", "Administrateur"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="owner")
    phone = models.CharField(max_length=30, blank=True)
    organization = models.CharField(max_length=120, blank=True)

    def __str__(self) -> str:
        return f"{self.user.username} ({self.get_role_display()})"


class Property(models.Model):
    PROPERTY_TYPES = [
        ("house", "Maison"),
        ("apartment", "Appartement"),
        ("studio", "Studio"),
        ("villa", "Villa"),
    ]
    STATUS_CHOICES = [
        ("available", "Disponible"),
        ("occupied", "Occupé"),
        ("maintenance", "Maintenance"),
    ]

    title = models.CharField(max_length=120)
    kind = models.CharField(max_length=20, choices=PROPERTY_TYPES, default="apartment")
    city = models.CharField(max_length=120, default="Yaoundé")
    country = models.CharField(max_length=120, default="Cameroon")
    address = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owned_properties")
    manager = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="managed_properties"
    )
    rooms = models.PositiveIntegerField(default=2)
    min_nights = models.PositiveIntegerField(default=2)
    seasonal_discount_percent = models.PositiveIntegerField(default=0)
    seasonal_month_start = models.PositiveIntegerField(default=1)
    seasonal_month_end = models.PositiveIntegerField(default=12)
    blackout_dates = models.JSONField(default=list, blank=True)
    short_stay_enabled = models.BooleanField(default=True)
    nightly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    images = models.JSONField(default=list, blank=True)
    video_url = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.title} - {self.city}"


class LeaseContract(models.Model):
    STATUS_CHOICES = [
        ("draft", "Brouillon"),
        ("active", "Actif"),
        ("terminated", "Résilié"),
    ]
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="leases")
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="leases")
    agency = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="agency_leases"
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    rent_amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="XAF")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Contrat {self.property.title} / {self.tenant.username}"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("reserved", "Réservé"),
        ("checked_in", "Check-in"),
        ("checked_out", "Check-out"),
        ("cancelled", "Annulé"),
    ]
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="bookings")
    traveler = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    check_in = models.DateField()
    check_out = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="XAF")
    total_after_discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="reserved")
    cleaning_assignee = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="cleaning_assignments"
    )
    channel = models.CharField(max_length=50, default="Plateforme")

    def __str__(self) -> str:
        return f"Booking {self.property.title} ({self.check_in} -> {self.check_out})"


class Payment(models.Model):
    METHOD_CHOICES = [
        ("mobile_money", "Mobile Money"),
        ("card", "Carte"),
        ("cash", "Espèces"),
        ("bank_transfer", "Virement"),
    ]
    CATEGORY_CHOICES = [
        ("rent", "Loyer"),
        ("booking", "Réservation"),
        ("service", "Service"),
    ]
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("processing", "En cours"),
        ("paid", "Payé"),
        ("failed", "Échec"),
        ("refunded", "Remboursé"),
    ]
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="payments", null=True, blank=True)
    lease = models.ForeignKey(LeaseContract, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments")
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments")
    payer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="XAF")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="rent")
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default="mobile_money")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reference = models.CharField(max_length=50, blank=True)
    narration = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.category} {self.amount} {self.currency}"


class MaintenanceTicket(models.Model):
    STATUS_CHOICES = [
        ("open", "Ouvert"),
        ("assigned", "Assigné"),
        ("in_progress", "En cours"),
        ("resolved", "Résolu"),
        ("cancelled", "Annulé"),
    ]
    PRIORITY_CHOICES = [
        ("low", "Faible"),
        ("medium", "Moyen"),
        ("high", "Élevé"),
    ]
    CATEGORY_CHOICES = [
        ("plumbing", "Plomberie"),
        ("electricity", "Électricité"),
        ("cleaning", "Ménage"),
        ("security", "Sécurité"),
        ("other", "Autre"),
    ]

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="tickets")
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reported_tickets")
    assignee = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_tickets"
    )
    title = models.CharField(max_length=120)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="medium")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    scheduled_date = models.DateField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.title} ({self.get_status_display()})"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_messages")
    subject = models.CharField(max_length=150)
    body = models.TextField()
    related_property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True)
    related_booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def mark_read(self):
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=["is_read"])

    def __str__(self) -> str:
        return f"{self.subject} ({self.sender} -> {self.receiver})"


class AuditLog(models.Model):
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=120)
    target = models.CharField(max_length=120)
    details = models.JSONField(default=dict, blank=True)
    request_id = models.CharField(max_length=60, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.action} on {self.target}"


class Notification(models.Model):
    KIND_CHOICES = [
        ("message", "Message"),
        ("ticket", "Ticket"),
        ("payment", "Paiement"),
        ("booking", "Réservation"),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default="message")
    title = models.CharField(max_length=150)
    body = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
