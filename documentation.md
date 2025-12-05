# GOATE PEN's IMMO – Documentation

## Aperçu
Plateforme Django (templates + API légère) pour la gestion immobilière collaborative en Afrique, intégrant :
- Long séjour : biens, contrats, loyers, incidents.
- Courte durée : annonces, réservations, check-in/out, ménage.
- Paiements simulés (Mobile Money), messagerie temps réel (Channels/WebSocket).
- Rôles multi-acteurs (owner, tenant, agency, provider, traveler, admin).
- Thèmes clair/sombre, SEO, responsive.

## Stack
- Python 3.13, Django 5.0+, Channels 4 (ASGI + WebSockets), SQLite (dev).
- Front : templates Django + CSS personnalisé (orange/white, dark blue).
- WS server: runserver (dev) ou daphne.

## Installation
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt  # si présent, sinon pip install django==5.0.6 channels[daphne]
python manage.py migrate
python manage.py seed_data   # crée les rôles/demo/data Yaoundé, XAF
python manage.py runserver
```
Comptes démo : `owner`, `tenant`, `agency`, `provider`, `traveler`, `admin` (mdp `demo1234`).

## URLs clés
- `/` tableau de bord (KPI, paiements, tickets, bookings).
- Auth : `/login/`, `/logout/` (POST), `/register/` (création compte -> role tenant).
- Biens : `/properties/` (création, recherche, pagination, SEO JSON-LD).
- Réservations : `/bookings/` (form multi-étapes simplifiée, pagination).
- Marketplace : `/marketplace/` (cartes, modales images/vidéo, min nuits, discounts, blackout).
- Tickets : `/tickets/` (incidents, assignation provider).
- Paiements : `/payments/` (simulation Mobile Money).
- Messagerie : `/messaging/` (temps réel WebSocket + typing + context property).
- Notifications : `/notifications/` (badge nav).
- Exports : `/reports/payments.csv`, `/reports/bookings.csv`, `/reports/tickets.csv`.
- API : `/api/metrics/`, `/api/payments/<id>/simulate/`.

## Rôles & accès
- Admin : accès total.
- Owner/Agency : biens, bookings, marketplace, tickets, messagerie, paiements, notifications.
- Tenant : tickets, marketplace, messagerie, paiements, notifications.
- Traveler : bookings, marketplace, messagerie, notifications, paiements.
- Provider : tickets, messagerie, notifications.
Contrôles via `require_role` dans `hub/views.py` et nav filtrée via context processor.

## Modèles principaux (hub/models.py)
- UserProfile(role, phone, org)
- Property(title, city, country, min_nights, seasonal_discount, blackout_dates, nightly_rate, monthly_rent, images[], video_url)
- LeaseContract, Booking(total_after_discount), Payment, MaintenanceTicket, Message(is_read), Notification(kind), AuditLog(request_id)

## Temps réel (messagerie)
- Channels + in-memory layer (dev). Consumer `hub/consumers.py` gère messages, typing, notifications.
- Client JS ouvre `ws(s)://host/ws/messaging/`.

## Thème/SEO
- Light/dark toggle (localStorage).
- Meta OG/Twitter, canonical; JSON-LD pour biens.
- Responsive CSS (`static/hub/style.css`) avec ajustements mobiles.

## Seed data
- Commande : `python manage.py seed_data`.
- Crée rôles + propriétés (Yaoundé, Cameroon), contrats, bookings, tickets, paiements simulés (XAF).

## Tests / prod (pistes)
- Ajouter suite tests unit/intégration/WS/E2E (Playwright) et CI.
- Passer Channels sur Redis, base Postgres, storage S3, reverse proxy HTTPS.
- Réel Mobile Money : abstraire les providers + webhooks/idempotence.

## UX rapide
1) Connexion (`/login/`) ou inscription (`/register/`).
2) Onboarding overlay (masquable) explique les étapes.
3) Dashboard selon rôle, nav filtrée + badge notifications.
4) Créer biens, gérer dispo/prix; réserver via Marketplace; suivre tickets/paiements; chatter en temps réel.

## Commandes utiles
```bash
python manage.py runserver          # dev (ASGI ready)
python -m daphne immo.asgi:application  # ASGI prod-like
python manage.py makemigrations hub
python manage.py migrate
python manage.py seed_data
```
