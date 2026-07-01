"""
Script de peuplement de la base de données pour la démonstration.

Usage (depuis la racine du projet) :
    python -m backend.seed

Crée :
  - 1 administrateur
  - 3 utilisateurs
  - 6 tickets (statuts et priorités variés)
  - Entrées d'audit correspondantes

Sécurité : toutes les données sont fictives.
Ne pas utiliser en production.
"""

import sys
import os

# Garantit que les imports backend.* fonctionnent depuis la racine du projet
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import SessionLocal, create_tables
from backend.models.user import User, UserRole
from backend.models.ticket import Ticket, TicketStatus, TicketPriority
from backend.auth.password import hash_password
from backend.services.audit_service import log_action


def seed() -> None:
    create_tables()
    db = SessionLocal()

    try:
        if db.query(User).first():
            print("⚠  La base est déjà peuplée.")
            print("   Supprimez ticketing.db et relancez le script pour repartir de zéro.")
            return

        # ── Comptes ──────────────────────────────────────────────────────────
        admin = User(
            email="admin@demo.com",
            full_name="Administrateur Système",
            hashed_password=hash_password("Admin1234!"),
            role=UserRole.admin,
            is_active=True,
        )
        alice = User(
            email="alice@demo.com",
            full_name="Alice Martin",
            hashed_password=hash_password("Alice1234"),
            role=UserRole.user,
            is_active=True,
        )
        bob = User(
            email="bob@demo.com",
            full_name="Bob Dupont",
            hashed_password=hash_password("Bob12345"),
            role=UserRole.user,
            is_active=True,
        )
        charlie = User(
            email="charlie@demo.com",
            full_name="Charlie Legrand",
            hashed_password=hash_password("Charlie1"),
            role=UserRole.user,
            is_active=True,
        )
        db.add_all([admin, alice, bob, charlie])
        db.flush()  # obtenir les IDs sans commit définitif

        # ── Tickets ───────────────────────────────────────────────────────────
        tickets = [
            Ticket(
                title="Impossible de me connecter au VPN",
                description=(
                    "Depuis ce matin je reçois l'erreur 'Authentication failed' "
                    "en essayant de lancer le client VPN. J'ai redémarré le poste, "
                    "le problème persiste."
                ),
                status=TicketStatus.open,
                priority=TicketPriority.high,
                category="Réseau",
                created_by_id=alice.id,
            ),
            Ticket(
                title="Remplacement de l'écran du bureau 204",
                description=(
                    "L'écran clignote depuis 3 jours et devient illisible l'après-midi. "
                    "Besoin d'un remplacement urgent pour ne pas bloquer le travail."
                ),
                status=TicketStatus.in_progress,
                priority=TicketPriority.medium,
                category="Matériel",
                created_by_id=bob.id,
                assigned_to_id=admin.id,
            ),
            Ticket(
                title="Accès refusé au dossier partagé RH",
                description=(
                    "Suite à la mise à jour réseau du 20/06, je n'ai plus accès "
                    "au dossier partagé \\\\SERVEUR\\RH. Les autres membres de l'équipe "
                    "ont le même problème."
                ),
                status=TicketStatus.open,
                priority=TicketPriority.high,
                category="Réseau",
                created_by_id=charlie.id,
            ),
            Ticket(
                title="Installation de SAP sur le poste RH-05",
                description=(
                    "Besoin d'installer SAP Business One sur le poste RH-05 "
                    "pour le démarrage du projet client prévu le 25/06."
                ),
                status=TicketStatus.resolved,
                priority=TicketPriority.medium,
                category="Logiciels",
                created_by_id=alice.id,
                assigned_to_id=admin.id,
            ),
            Ticket(
                title="Mise à jour des droits d'accès — promotion",
                description=(
                    "Suite à ma promotion, je dois avoir accès aux rapports "
                    "de direction dans l'espace partagé /direction/rapports."
                ),
                status=TicketStatus.closed,
                priority=TicketPriority.low,
                category="RH",
                created_by_id=bob.id,
            ),
            Ticket(
                title="Imprimante 2ème étage hors service",
                description=(
                    "L'imprimante Canon du 2ème étage n'accepte plus aucun travail "
                    "d'impression. Toute l'équipe commerciale est bloquée pour imprimer "
                    "les bons de commande."
                ),
                status=TicketStatus.in_progress,
                priority=TicketPriority.critical,
                category="Matériel",
                created_by_id=charlie.id,
                assigned_to_id=admin.id,
            ),
        ]
        db.add_all(tickets)
        db.flush()

        # ── Audit logs ────────────────────────────────────────────────────────
        for user in [admin, alice, bob, charlie]:
            log_action(db, "user_registered", user_id=user.id,
                       entity_type="user", entity_id=user.id,
                       details={"email": user.email})

        log_action(db, "user_login", user_id=admin.id,
                   entity_type="user", entity_id=admin.id)

        for ticket in tickets:
            log_action(db, "ticket_created", user_id=ticket.created_by_id,
                       entity_type="ticket", entity_id=ticket.id,
                       details={"title": ticket.title, "priority": str(ticket.priority)})

        # Simule quelques changements de statut pour enrichir le journal
        log_action(db, "ticket_status_changed", user_id=admin.id,
                   entity_type="ticket", entity_id=tickets[1].id,
                   details={"old": "open", "new": "in_progress"})
        log_action(db, "ticket_status_changed", user_id=admin.id,
                   entity_type="ticket", entity_id=tickets[3].id,
                   details={"old": "in_progress", "new": "resolved"})
        log_action(db, "ticket_status_changed", user_id=admin.id,
                   entity_type="ticket", entity_id=tickets[4].id,
                   details={"old": "resolved", "new": "closed"})

        db.commit()

        # ── Résumé affiché dans la console ───────────────────────────────────
        print()
        print("=" * 54)
        print("  BASE DE DONNÉES PEUPLÉE AVEC SUCCÈS")
        print("=" * 54)
        print()
        print("  COMPTE ADMINISTRATEUR")
        print(f"  Email        : admin@demo.com")
        print(f"  Mot de passe : Admin1234!")
        print()
        print("  COMPTES UTILISATEURS")
        print(f"  alice@demo.com    /  Alice1234")
        print(f"  bob@demo.com      /  Bob12345")
        print(f"  charlie@demo.com  /  Charlie1")
        print()
        print(f"  {len(tickets)} tickets créés (statuts et priorités variés)")
        print()
        print("  DÉMARRAGE")
        print("  Backend  : uvicorn backend.main:app --reload")
        print("  Frontend : python -m http.server 5500 --directory frontend")
        print("  Puis ouvrir : http://localhost:5500/pages/login.html")
        print()

    finally:
        db.close()


if __name__ == "__main__":
    seed()
