-- =============================================================
-- Schéma SQL complet — Application de Gestion de Tickets
-- Compatibilité : SQLite (dev) / PostgreSQL (prod)
-- Auteur : Anouar Abderrahmane — Stage INTER KAM 2026
-- =============================================================


-- -------------------------------------------------------------
-- TABLE : users
-- Stocke les comptes employés avec leur rôle et statut.
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id               INTEGER      PRIMARY KEY AUTOINCREMENT,
    email            VARCHAR(255) NOT NULL UNIQUE,
    full_name        VARCHAR(255) NOT NULL,
    hashed_password  VARCHAR(255) NOT NULL,
    role             VARCHAR(10)  NOT NULL DEFAULT 'user'
                         CHECK (role IN ('admin', 'user')),
    is_active        BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);


-- -------------------------------------------------------------
-- TABLE : tickets
-- Représente chaque demande interne soumise par un employé.
-- Statuts : open → in_progress → resolved → closed
-- Priorités : low | medium | high | critical
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tickets (
    id              INTEGER      PRIMARY KEY AUTOINCREMENT,
    title           VARCHAR(255) NOT NULL,
    description     TEXT         NOT NULL,
    status          VARCHAR(20)  NOT NULL DEFAULT 'open'
                        CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
    priority        VARCHAR(10)  NOT NULL DEFAULT 'medium'
                        CHECK (priority IN ('low', 'medium', 'high', 'critical')),
    category        VARCHAR(100),
    created_by_id   INTEGER      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    assigned_to_id  INTEGER               REFERENCES users(id) ON DELETE SET NULL,
    created_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tickets_created_by ON tickets(created_by_id);
CREATE INDEX IF NOT EXISTS idx_tickets_assigned_to ON tickets(assigned_to_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status      ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_tickets_priority    ON tickets(priority);


-- -------------------------------------------------------------
-- TABLE : audit_logs
-- Trace toutes les actions utilisateurs (qui, quoi, quand).
-- entity_type : 'ticket' | 'user' | 'auth'
-- details     : JSON stringify de l'état avant/après
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_logs (
    id           INTEGER     PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER              REFERENCES users(id) ON DELETE SET NULL,
    action       VARCHAR(100) NOT NULL,
    entity_type  VARCHAR(100),
    entity_id    INTEGER,
    details      TEXT,
    ip_address   VARCHAR(45),
    timestamp    TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_user      ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_entity    ON audit_logs(entity_type, entity_id);
