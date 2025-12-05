from datetime import date, timedelta
from random import choice

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from hub.models import (
    AuditLog,
    Booking,
    LeaseContract,
    MaintenanceTicket,
    Message,
    Payment,
    Property,
    UserProfile,
)
from hub.services import simulate_mobile_money


class Command(BaseCommand):
    help = "Charge des données de démonstration pour la plateforme immobilière."

    def handle(self, *args, **options):
        roles = {
            "owner": "Propriétaire",
            "tenant": "Locataire",
            "agency": "Agence",
            "provider": "Prestataire",
            "traveler": "Voyageur",
            "admin": "Admin",
        }

        users = {}
        for role, label in roles.items():
            user, _ = User.objects.get_or_create(
                username=role,
                defaults={
                    "email": f"{role}@demo.immo",
                    "first_name": label,
                    "last_name": "Demo",
                },
            )
            if not user.password:
                user.set_password("demo1234")
                user.save()
            UserProfile.objects.get_or_create(user=user, defaults={"role": role, "phone": "0700000000"})
            users[role] = user

        owner = users["owner"]
        agency = users["agency"]
        tenant = users["tenant"]
        provider = users["provider"]
        traveler = users["traveler"]

        properties = [
            {"title": "Bastos Duplex", "city": "Yaoundé", "kind": "villa", "rooms": 4, "monthly_rent": 450000, "nightly_rate": 65000},
            {"title": "Golf Business Loft", "city": "Yaoundé", "kind": "apartment", "rooms": 2, "monthly_rent": 300000, "nightly_rate": 45000},
            {"title": "Mvan Studio Meublé", "city": "Yaoundé", "kind": "studio", "rooms": 1, "monthly_rent": 180000, "nightly_rate": 30000},
        ]

        created_props = []
        for data in properties:
            prop, _ = Property.objects.get_or_create(
                title=data["title"],
                defaults={
                    **data,
                    "owner": owner,
                    "manager": agency,
                    "description": "Bien piloté via la plateforme.",
                    "status": choice(["available", "occupied"]),
                },
            )
            created_props.append(prop)

        lease, _ = LeaseContract.objects.get_or_create(
            property=created_props[0],
            tenant=tenant,
            defaults={
                "agency": agency,
                "start_date": date.today() - timedelta(days=30),
                "end_date": None,
                "rent_amount": created_props[0].monthly_rent,
                "currency": "XAF",
                "status": "active",
                "notes": "Contrat long séjour signé digitalement.",
            },
        )

        booking1, _ = Booking.objects.get_or_create(
            property=created_props[1],
            traveler=traveler,
            check_in=date.today() + timedelta(days=3),
            check_out=date.today() + timedelta(days=7),
            defaults={
                "amount": created_props[1].nightly_rate * 4,
                "currency": "XAF",
                "status": "reserved",
                "cleaning_assignee": provider,
                "channel": "Plateforme",
            },
        )
        booking2, _ = Booking.objects.get_or_create(
            property=created_props[2],
            traveler=traveler,
            check_in=date.today() + timedelta(days=10),
            check_out=date.today() + timedelta(days=13),
            defaults={
                "amount": created_props[2].nightly_rate * 3,
                "currency": "XAF",
                "status": "reserved",
                "cleaning_assignee": provider,
                "channel": "Airbnb",
            },
        )

        tickets = [
            {"property": created_props[0], "title": "Fuite salle de bain", "description": "Plomberie à réparer", "category": "plumbing", "priority": "high", "assignee": provider},
            {"property": created_props[1], "title": "Nettoyage check-out", "description": "Préparer pour le prochain voyageur", "category": "cleaning", "priority": "medium", "assignee": provider},
        ]
        for t in tickets:
            MaintenanceTicket.objects.get_or_create(
                property=t["property"],
                title=t["title"],
                defaults={
                    **t,
                    "reporter": tenant,
                    "status": "assigned",
                    "scheduled_date": date.today() + timedelta(days=1),
                },
            )

        rent_payment, _ = Payment.objects.get_or_create(
            lease=lease,
            property=lease.property,
            payer=tenant,
            category="rent",
            amount=lease.rent_amount,
            defaults={
                "currency": "XAF",
                "method": "mobile_money",
                "status": "processing",
                "narration": "Paiement loyer digital",
            },
        )
        simulate_mobile_money(rent_payment)

        for booking in [booking1, booking2]:
            pay, _ = Payment.objects.get_or_create(
                booking=booking,
                property=booking.property,
                payer=traveler,
                category="booking",
                amount=booking.amount,
                defaults={
                    "currency": "XAF",
                    "method": "mobile_money",
                    "status": "processing",
                    "narration": "Paiement réservation courte durée",
                },
            )
            simulate_mobile_money(pay)

        Message.objects.get_or_create(
            sender=tenant,
            receiver=owner,
            subject="Signalement",
            body="Incident résolu, merci pour la réactivité !",
            related_property=created_props[0],
        )

        AuditLog.objects.get_or_create(
            actor=owner,
            action="Seed",
            target="Initial data",
            defaults={"details": {"note": "Données de démonstration chargées"}},
        )

        self.stdout.write(self.style.SUCCESS("Données de démonstration prêtes. Utilisez le mot de passe demo1234."))
