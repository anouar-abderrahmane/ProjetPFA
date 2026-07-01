# Système de Gestion de Tickets Internes — INTER KAM

Application web fullstack sécurisée permettant aux employés de soumettre, suivre et résoudre des tickets internes, avec un système de rôles, une authentification JWT et une traçabilité complète.

**Stagiaire** : Anouar Abderrahmane — Licence MIASHS UT2J  
**Organisme** : INTER KAM, Rabat — 2026

---

## Stack technique

| Couche      | Technologie                         |
|-------------|-------------------------------------|
| Backend     | Python 3.11+ / FastAPI              |
| Base de données | SQLite (dev) / PostgreSQL (prod) |
| Auth        | JWT (PyJWT) + bcrypt                 |
| Frontend    | HTML5 / CSS3 / JavaScript vanilla   |
| Tests       | pytest + FastAPI TestClient         |

---

## Installation

### 1. Prérequis

- Python 3.11 ou supérieur
- pip

### 2. Cloner / se placer dans le dossier

```bash
cd ProjetPFA
```

### 3. Créer un environnement virtuel

```bash
python -m venv venv
# Windows :
venv\Scripts\activate
# Linux/macOS :
source venv/bin/activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Configurer les variables d'environnement

```bash
copy .env.example .env   # Windows
# ou
cp .env.example .env     # Linux/macOS
```

Ouvrir `.env` et modifier `SECRET_KEY` avec une clé aléatoire :

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## Lancement

### Backend

```bash
uvicorn backend.main:app --reload
```

L'API sera disponible sur : **http://localhost:8000**  
Documentation interactive Swagger : **http://localhost:8000/docs**

### Frontend

Ouvrir le fichier `frontend/index.html` directement dans un navigateur, ou utiliser un serveur local :

```bash
# Python (depuis la racine du projet)
python -m http.server 5500 --directory frontend
```

Puis aller sur : **http://localhost:5500**

---

## Variables d'environnement

| Variable                     | Description                                 | Défaut                     |
|------------------------------|---------------------------------------------|----------------------------|
| `SECRET_KEY`                 | Clé secrète pour signer les JWT             | `change-me-in-production`  |
| `ALGORITHM`                  | Algorithme JWT                              | `HS256`                    |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| Durée de vie du token (minutes)             | `60`                       |
| `DATABASE_URL`               | URL de connexion SQLAlchemy                 | `sqlite:///./ticketing.db` |

---

## Structure du projet

```
ProjetPFA/
├── backend/
│   ├── main.py           # Point d'entrée FastAPI
│   ├── config.py         # Chargement des variables d'environnement
│   ├── database.py       # Connexion SQLAlchemy
│   ├── auth/             # JWT, bcrypt, middleware Depends
│   ├── models/           # Modèles SQLAlchemy (User, Ticket, AuditLog)
│   ├── schemas/          # Schémas Pydantic (validation entrées/sorties)
│   ├── routes/           # Routes FastAPI (auth, tickets, users, admin)
│   ├── services/         # Logique métier (user, ticket, audit)
│   └── tests/            # Tests pytest
├── frontend/
│   ├── index.html        # Redirection intelligente
│   ├── css/              # Styles globaux et composants
│   ├── js/               # Client API, gestion auth, utilitaires
│   └── pages/            # login, dashboard, ticket-form, ticket-detail, admin
└── docs/
    ├── schema.sql         # Schéma SQL complet
    └── modele_de_donnees.md
```

---

## Utilisation

### Peupler la base pour la démonstration

Un script de seed crée automatiquement un administrateur, 3 utilisateurs et 6 tickets :

```bash
python -m backend.seed
```

Les identifiants affichés dans la console :

| Rôle | Email | Mot de passe |
|---|---|---|
| Admin | admin@demo.com | Admin1234! |
| User | alice@demo.com | Alice1234 |
| User | bob@demo.com | Bob12345 |
| User | charlie@demo.com | Charlie1 |

> Pour repartir de zéro : supprimer `ticketing.db` et relancer `python -m backend.seed`.

### Rôles et permissions

| Action                           | User | Admin |
|----------------------------------|:----:|:-----:|
| Créer un ticket                  | ✓    | ✓     |
| Voir ses propres tickets         | ✓    | ✓     |
| Voir tous les tickets            |      | ✓     |
| Modifier statut / assigner       |      | ✓     |
| Supprimer n'importe quel ticket  |      | ✓     |
| Gérer les utilisateurs           |      | ✓     |
| Accéder au journal d'audit       |      | ✓     |
| Voir le dashboard statistiques   |      | ✓     |

---

## Tests

```bash
# Lancer tous les tests
pytest backend/tests/ -v

# Lancer une suite spécifique
pytest backend/tests/test_auth.py -v

# Avec rapport de couverture (nécessite pytest-cov)
pip install pytest-cov
pytest backend/tests/ --cov=backend --cov-report=term-missing
```

Les tests utilisent une base SQLite en mémoire, isolée de la base de développement.

---

## Sécurité

- **Mots de passe** : hashés avec bcrypt (jamais stockés en clair)
- **JWT** : signés HS256, expiration configurable, vérifiés à chaque requête
- **Anti-énumération** : le message d'erreur de login est volontairement générique
- **Protection XSS** : échappement HTML systématique (`escapeHtml()`) dans le frontend
- **Injection SQL** : impossible via SQLAlchemy ORM (requêtes paramétrées)
- **Contrôle des rôles** : vérifié côté serveur sur chaque route sensible
- **is_active** : un compte désactivé ne peut plus se connecter ni agir
- **Audit** : toutes les mutations sont tracées (qui, quoi, quand, IP)

---

## API — Endpoints principaux

| Méthode | Route                 | Auth      | Description                      |
|---------|-----------------------|-----------|----------------------------------|
| POST    | `/auth/register`      | Non       | Créer un compte                  |
| POST    | `/auth/login`         | Non       | Connexion → token JWT            |
| GET     | `/auth/me`            | User      | Profil courant                   |
| GET     | `/tickets/`           | User      | Lister les tickets               |
| POST    | `/tickets/`           | User      | Créer un ticket                  |
| GET     | `/tickets/{id}`       | User      | Détail d'un ticket               |
| PATCH   | `/tickets/{id}`       | User      | Modifier un ticket               |
| DELETE  | `/tickets/{id}`       | User      | Supprimer un ticket              |
| GET     | `/users/`             | Admin     | Lister tous les utilisateurs     |
| PATCH   | `/users/{id}`         | Admin     | Modifier un utilisateur          |
| DELETE  | `/users/{id}`         | Admin     | Désactiver un compte             |
| GET     | `/admin/dashboard`    | Admin     | Statistiques globales            |
| GET     | `/admin/audit-logs`   | Admin     | Journal d'audit paginé          |
| GET     | `/health`             | Non       | Santé de l'API                   |
