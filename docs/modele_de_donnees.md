# Modèle de Données — Application de Gestion de Tickets

**Auteur** : Anouar Abderrahmane  
**Stage** : INTER KAM, Rabat — 2026

---

## Vue d'ensemble

La base de données comporte **3 tables principales** :

```
users ─────────────────────────┐
  │ (1)                        │
  │ crée                       │ assigné à
  ▼ (N)                        ▼ (N)
tickets ◄────────────────────────
  │
  ▼ (N)
audit_logs ◄── users (qui a fait l'action)
```

---

## Table `users`

| Colonne           | Type         | Contraintes               | Description                     |
|-------------------|--------------|---------------------------|---------------------------------|
| `id`              | INTEGER      | PK, AUTOINCREMENT         | Identifiant unique              |
| `email`           | VARCHAR(255) | NOT NULL, UNIQUE          | Adresse email (login)           |
| `full_name`       | VARCHAR(255) | NOT NULL                  | Nom complet                     |
| `hashed_password` | VARCHAR(255) | NOT NULL                  | Mot de passe hashé (bcrypt)     |
| `role`            | VARCHAR(10)  | NOT NULL, DEFAULT 'user'  | `admin` ou `user`               |
| `is_active`       | BOOLEAN      | NOT NULL, DEFAULT TRUE    | Compte actif / désactivé        |
| `created_at`      | TIMESTAMP    | NOT NULL, DEFAULT NOW()   | Date de création                |

**Règles métier :**
- Un utilisateur ne peut se connecter que si `is_active = TRUE`
- Seul un `admin` peut modifier le rôle d'un autre utilisateur
- La suppression d'un user désactive son compte (soft delete)

---

## Table `tickets`

| Colonne           | Type         | Contraintes                        | Description                        |
|-------------------|--------------|------------------------------------|------------------------------------|
| `id`              | INTEGER      | PK, AUTOINCREMENT                  | Identifiant unique                 |
| `title`           | VARCHAR(255) | NOT NULL                           | Titre court du ticket              |
| `description`     | TEXT         | NOT NULL                           | Description détaillée              |
| `status`          | VARCHAR(20)  | NOT NULL, DEFAULT 'open'           | État du ticket (voir ci-dessous)   |
| `priority`        | VARCHAR(10)  | NOT NULL, DEFAULT 'medium'         | Priorité (voir ci-dessous)         |
| `category`        | VARCHAR(100) | NULLABLE                           | Catégorie libre (IT, RH, etc.)     |
| `created_by_id`   | INTEGER      | FK → users.id, NOT NULL            | Auteur du ticket                   |
| `assigned_to_id`  | INTEGER      | FK → users.id, NULLABLE            | Admin assigné (si pris en charge)  |
| `created_at`      | TIMESTAMP    | NOT NULL, DEFAULT NOW()            | Date de création                   |
| `updated_at`      | TIMESTAMP    | NOT NULL, mis à jour auto          | Date dernière modification         |

**Cycle de vie d'un ticket :**
```
open ──► in_progress ──► resolved ──► closed
  │                                     ▲
  └─────────────────────────────────────┘  (admin peut fermer directement)
```

**Valeurs de `status` :**
- `open` : ticket soumis, en attente de traitement
- `in_progress` : pris en charge par un admin
- `resolved` : résolution proposée, en attente de confirmation
- `closed` : ticket terminé et archivé

**Valeurs de `priority` :**
- `low` : peut attendre (confort)
- `medium` : traitement dans la semaine (défaut)
- `high` : traitement rapide requis
- `critical` : bloquant, traitement immédiat

---

## Table `audit_logs`

| Colonne       | Type         | Contraintes             | Description                              |
|---------------|--------------|-------------------------|------------------------------------------|
| `id`          | INTEGER      | PK, AUTOINCREMENT       | Identifiant unique                       |
| `user_id`     | INTEGER      | FK → users.id, NULLABLE | Auteur de l'action (NULL si système)     |
| `action`      | VARCHAR(100) | NOT NULL                | Code action (`ticket_created`, etc.)     |
| `entity_type` | VARCHAR(100) | NULLABLE                | Type de ressource concernée              |
| `entity_id`   | INTEGER      | NULLABLE                | ID de la ressource concernée             |
| `details`     | TEXT         | NULLABLE                | JSON : contexte (avant/après)            |
| `ip_address`  | VARCHAR(45)  | NULLABLE                | IP de l'appelant                         |
| `timestamp`   | TIMESTAMP    | NOT NULL, DEFAULT NOW() | Date/heure exacte de l'action            |

**Actions enregistrées :**

| `action`             | Déclencheur                                      |
|----------------------|--------------------------------------------------|
| `user_registered`    | Inscription d'un nouveau compte                  |
| `user_login`         | Connexion réussie                                |
| `user_login_failed`  | Tentative de connexion échouée                   |
| `user_updated`       | Modification du profil ou du rôle                |
| `user_deactivated`   | Désactivation d'un compte                        |
| `ticket_created`     | Création d'un nouveau ticket                     |
| `ticket_updated`     | Modification d'un ticket (titre, description...) |
| `ticket_status_changed` | Changement de statut                          |
| `ticket_assigned`    | Attribution d'un ticket à un admin               |
| `ticket_deleted`     | Suppression d'un ticket                          |

---

## Index

| Table        | Index                        | But                                         |
|--------------|------------------------------|---------------------------------------------|
| `users`      | `idx_users_email`            | Recherche rapide à la connexion             |
| `tickets`    | `idx_tickets_created_by`     | Filtrage "mes tickets"                      |
| `tickets`    | `idx_tickets_assigned_to`    | Filtrage "tickets qui me sont assignés"     |
| `tickets`    | `idx_tickets_status`         | Filtrage par statut (dashboard)             |
| `audit_logs` | `idx_audit_user`             | Historique d'un utilisateur                 |
| `audit_logs` | `idx_audit_timestamp`        | Tri chronologique                           |
