# Documentation du Projet : Gestion Immobilière Unifiée pour l'Afrique

## 1. Vue d'ensemble
Ce projet vise à créer une solution numérique complète (accessible sur ordinateur et téléphone) pour moderniser et simplifier la gestion immobilière en Afrique. L'objectif est de remplacer les processus manuels et opaques par une plateforme transparente, sécurisée et collaborative.

L'application est conçue pour répondre aux besoins spécifiques du marché africain, notamment en intégrant les paiements par Mobile Money et en facilitant la communication entre tous les acteurs (propriétaires, locataires, artisans, etc.).

## 2. Les Deux Grands Piliers (Modules)

### A. Gestion Immobilière Collaborative (Longue Durée)
Ce module est dédié à la location classique (maisons, appartements à l'année). Il permet de gérer la vie quotidienne du bail : contrats, loyers, et entretien. Il connecte le propriétaire, le locataire et les prestataires de services (plombiers, électriciens) pour une gestion fluide.

### B. Gestion Location Courte Durée (Type "Airbnb")
Ce module est dédié aux séjours temporaires et touristiques. Il automatise tout le processus de réservation, de l'arrivée (check-in) au départ (check-out) des voyageurs, en passant par le ménage et la collecte des revenus.

## 3. Acteurs, Rôles et Ce qu'ils peuvent faire

### 👤 Propriétaire (Bailleur)
*C'est celui qui possède le bien immobilier.*
*   **Ce qu'il peut faire :**
    *   Voir la liste de ses biens et leur état.
    *   Consulter ses revenus en temps réel.
    *   Recevoir ses loyers directement (via Mobile Money).
    *   Valider des devis pour des réparations.
    *   Voir l'historique des interventions techniques.

### 👤 Locataire
*C'est celui qui loue le bien pour y vivre (longue durée).*
*   **Ce qu'il peut faire :**
    *   Payer son loyer facilement depuis son téléphone.
    *   Télécharger ses reçus de paiement (quittances).
    *   Signaler un problème (ex: fuite d'eau) directement dans l'app.
    *   Discuter avec le propriétaire ou l'agence.

### 🏢 Agence Immobilière
*C'est l'intermédiaire qui gère les biens pour le compte des propriétaires.*
*   **Ce qu'elle peut faire :**
    *   Avoir une vue d'ensemble sur tous les biens gérés.
    *   Gérer les contrats de location et les dossiers des locataires.
    *   Assigner des missions aux prestataires (réparations, ménage).
    *   Suivre les paiements et les impayés.

### 🛠️ Prestataire de Service
*C'est le professionnel de terrain (Plombier, Électricien, Agent de ménage, Sécurité).*
*   **Ce qu'il peut faire :**
    *   Recevoir des demandes d'intervention sur son téléphone.
    *   Accepter ou refuser une mission.
    *   Indiquer quand le travail est terminé.
    *   Être payé pour ses prestations.

### ✈️ Voyageur
*C'est le client qui loue un logement pour une courte durée (vacances, affaires).*
*   **Ce qu'il peut faire :**
    *   Rechercher et réserver un logement meublé.
    *   Payer son séjour à l'avance.
    *   Recevoir les instructions pour entrer dans le logement.
    *   Communiquer avec l'hôte.

### 🔐 Administrateur
*C'est le "super-gérant" de la plateforme.*
*   **Ce qu'il peut faire :**
    *   Tout voir et tout contrôler sur le système.
    *   Gérer les comptes des utilisateurs.
    *   Surveiller le bon fonctionnement global.

## 4. Fonctionnalités Clés (Expliquées simplement)

*   **Paiement Mobile Money** : Possibilité de payer ou recevoir de l'argent via les services mobiles locaux (Orange Money, MTN, Wave, etc.) sans avoir besoin d'un compte bancaire classique.
*   **Carnet de Santé du Logement** : Un historique numérique qui garde la trace de toutes les réparations et travaux effectués dans un logement.
*   **Gestion des Incidents** : Un système de "ticket" simple : le locataire prend une photo du problème, l'envoie, et le propriétaire/agence est alerté pour agir.
*   **Check-in / Check-out Automatisé** : Procédure numérique pour l'entrée et la sortie des lieux, évitant parfois la nécessité d'une rencontre physique.
*   **Tableau de Bord Financier** : Un écran simple qui montre combien d'argent a été gagné, ce qui a été dépensé, et ce qui reste à percevoir.

## 5. Glossaire du Projet

| Terme | Définition Simple |
| :--- | :--- |
| **Application Web** | Le site internet du projet, accessible via un navigateur (Chrome, Firefox, etc.) sur ordinateur. |
| **Application Mobile** | L'application à installer sur son téléphone (Android ou iPhone). |
| **API** | Une "prise" informatique qui permet à notre application de discuter avec d'autres systèmes (comme les systèmes de paiement Mobile Money). |
| **Audit / Traçabilité** | Le fait de garder une trace écrite automatique de "qui a fait quoi et quand" pour éviter les litiges. |
| **Backlog** | La liste de toutes les choses qu'il reste à faire ou à développer. |
| **Check-in** | L'arrivée du locataire ou voyageur dans le logement (remise des clés). |
| **Check-out** | Le départ du locataire ou voyageur (restitution des clés). |
| **Commission** | La petite part d'argent que la plateforme garde sur chaque transaction pour se rémunérer. |
| **Contrat de location** | Le document officiel signé entre le propriétaire et le locataire. |
| **Cloud** | Le fait que les données ne sont pas stockées sur votre ordinateur, mais sur des serveurs sécurisés sur internet, accessibles partout. |
| **Dashboard (Tableau de bord)** | L'écran d'accueil qui résume les chiffres importants (argent, alertes, statistiques). |
| **Écosystème** | L'ensemble de tous les gens qui utilisent l'application et interagissent entre eux. |
| **Marketplace** | Un espace dans l'application où l'on peut trouver et commander des services (comme un marché en ligne pour trouver un plombier). |
| **Mobile Money** | Le portefeuille électronique sur téléphone (très utilisé en Afrique) pour payer sans banque. |
| **Module** | Une grande partie de l'application dédiée à un sujet précis (ex: Module "Location Courte Durée"). |
| **Paiement anticipé** | Payer avant de consommer le service (obligatoire pour la courte durée). |
| **Quittance** | Le reçu officiel qui prouve que le loyer a bien été payé. |
| **Récurrent** | Quelque chose qui revient régulièrement (comme un loyer tous les mois). |
| **Scalabilité** | La capacité de l'application à fonctionner aussi bien avec 10 utilisateurs qu'avec 1 million d'utilisateurs. |
| **Support client** | L'équipe qui aide les utilisateurs quand ils ont un problème avec l'application. |
