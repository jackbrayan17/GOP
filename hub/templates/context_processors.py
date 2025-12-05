from django.conf import settings


def seo(request):
    role = getattr(getattr(request.user, "profile", None), "role", None)
    links = [
        {"key": "dashboard", "label": "Tableau de bord", "url": "/"},
        {"key": "properties", "label": "Biens", "url": "/properties/"},
        {"key": "bookings", "label": "Réservations", "url": "/bookings/"},
        {"key": "marketplace", "label": "Marketplace", "url": "/marketplace/"},
        {"key": "tickets", "label": "Interventions", "url": "/tickets/"},
        {"key": "messaging", "label": "Messagerie", "url": "/messaging/"},
        {"key": "payments", "label": "Paiements", "url": "/payments/"},
        {"key": "notifications", "label": "Notifications", "url": "/notifications/"},
    ]

    def allowed(link):
        if role == "admin":
            return True
        allowed_map = {
            "owner": {"dashboard","properties","bookings","marketplace","tickets","messaging","payments","notifications"},
            "agency": {"dashboard","properties","bookings","marketplace","tickets","messaging","payments","notifications"},
            "tenant": {"dashboard","tickets","messaging","payments","notifications","marketplace"},
            "traveler": {"dashboard","bookings","marketplace","messaging","notifications","payments"},
            "provider": {"dashboard","tickets","messaging","notifications"},
        }
        return link["key"] in allowed_map.get(role, {"dashboard"})

    nav_links = []
    for l in links:
        if allowed(l):
            l["active"] = request.path.startswith(l["url"])
            nav_links.append(l)
    return {
        "canonical_url": request.build_absolute_uri(),
        "site_name": "Immo Afrique",
        "role": role,
        "nav_links": nav_links,
        "unread_notifications": request.user.notifications.filter(is_read=False).count()
        if request.user.is_authenticated
        else 0,
    }
