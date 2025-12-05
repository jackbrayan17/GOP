from django import forms

from .models import Booking, MaintenanceTicket, Payment, Property


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = ["title", "kind", "city", "address", "description", "rooms", "monthly_rent", "nightly_rate", "short_stay_enabled"]


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["property", "traveler", "check_in", "check_out", "amount", "currency", "channel"]
        widgets = {
            "check_in": forms.DateInput(attrs={"type": "date"}),
            "check_out": forms.DateInput(attrs={"type": "date"}),
        }


class TicketForm(forms.ModelForm):
    class Meta:
        model = MaintenanceTicket
        fields = ["property", "title", "description", "category", "priority", "scheduled_date"]
        widgets = {"scheduled_date": forms.DateInput(attrs={"type": "date"})}


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["property", "booking", "lease", "payer", "amount", "currency", "method", "category", "narration"]
