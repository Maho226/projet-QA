"""Base de données SQLite : schéma et connexions.

Chaque requête HTTP utilise sa propre connexion ; les écritures liées (donnée + journal d'audit)
sont faites dans une même transaction, annulée en cas d'erreur (ENF-06).
"""

import sqlite3
from contextlib import contextmanager

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS specialites (
    id INTEGER PRIMARY KEY,
    libelle TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY,
    libelle TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    date_naissance TEXT NOT NULL,
    sexe TEXT NOT NULL CHECK (sexe IN ('M', 'F')),
    adresse TEXT NOT NULL,
    telephone TEXT NOT NULL,
    email TEXT,
    contact_urgence TEXT NOT NULL,
    date_enregistrement TEXT NOT NULL,
    archive INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_patients_nom ON patients (nom, prenom);
CREATE TABLE IF NOT EXISTS medecins (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    numero_professionnel TEXT NOT NULL UNIQUE,
    specialite_id INTEGER NOT NULL REFERENCES specialites (id),
    telephone TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    statut TEXT NOT NULL DEFAULT 'actif' CHECK (statut IN ('actif', 'suspendu'))
);
CREATE TABLE IF NOT EXISTS rendez_vous (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients (id),
    medecin_id INTEGER NOT NULL REFERENCES medecins (id),
    debut TEXT NOT NULL,
    fin TEXT NOT NULL,
    motif TEXT NOT NULL DEFAULT '',
    statut TEXT NOT NULL DEFAULT 'planifie' CHECK (statut IN ('planifie', 'effectue', 'annule')),
    motif_annulation TEXT
);
CREATE INDEX IF NOT EXISTS idx_rdv_medecin ON rendez_vous (medecin_id, debut);
CREATE TABLE IF NOT EXISTS dossiers (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL UNIQUE REFERENCES patients (id),
    antecedents TEXT NOT NULL DEFAULT '',
    cree_le TEXT NOT NULL,
    cree_par INTEGER NOT NULL,
    version INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS dossier_versions (
    id INTEGER PRIMARY KEY,
    dossier_id INTEGER NOT NULL REFERENCES dossiers (id),
    version INTEGER NOT NULL,
    antecedents TEXT NOT NULL,
    remplacee_le TEXT NOT NULL,
    remplacee_par INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY,
    dossier_id INTEGER NOT NULL REFERENCES dossiers (id),
    rendez_vous_id INTEGER REFERENCES rendez_vous (id),
    date TEXT NOT NULL,
    auteur_id INTEGER NOT NULL,
    texte TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS hospitalisations (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients (id),
    service_id INTEGER NOT NULL REFERENCES services (id),
    medecin_id INTEGER NOT NULL REFERENCES medecins (id),
    admission TEXT NOT NULL,
    sortie TEXT,
    statut TEXT NOT NULL DEFAULT 'en_cours' CHECK (statut IN ('en_cours', 'terminee'))
);
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INTEGER PRIMARY KEY,
    identifiant TEXT NOT NULL UNIQUE,
    hash_mot_de_passe TEXT NOT NULL,
    role TEXT NOT NULL,
    medecin_id INTEGER REFERENCES medecins (id),
    echecs INTEGER NOT NULL DEFAULT 0,
    verrouille_jusqua TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    jeton TEXT PRIMARY KEY,
    utilisateur_id INTEGER NOT NULL REFERENCES utilisateurs (id),
    derniere_activite TEXT NOT NULL,
    valide INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS jetons_reinitialisation (
    jeton TEXT PRIMARY KEY,
    utilisateur_id INTEGER NOT NULL REFERENCES utilisateurs (id),
    expire_le TEXT NOT NULL,
    utilise INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS boite_envoi (
    id INTEGER PRIMARY KEY,
    destinataire TEXT NOT NULL,
    contenu TEXT NOT NULL,
    envoye_le TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS journal_audit (
    id INTEGER PRIMARY KEY,
    horodatage TEXT NOT NULL,
    utilisateur_id INTEGER,
    role TEXT,
    action TEXT NOT NULL,
    ressource TEXT NOT NULL,
    ressource_id INTEGER,
    resultat TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS audit_non_modifiable BEFORE UPDATE ON journal_audit
BEGIN SELECT RAISE(ABORT, 'journal d''audit non modifiable'); END;
CREATE TRIGGER IF NOT EXISTS audit_non_supprimable BEFORE DELETE ON journal_audit
BEGIN SELECT RAISE(ABORT, 'journal d''audit non supprimable'); END;
"""


def connecter(chemin: str | None = None) -> sqlite3.Connection:
    connexion = sqlite3.connect(chemin or config.CHEMIN_BASE, isolation_level=None, check_same_thread=False)
    connexion.row_factory = sqlite3.Row
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion


def creer_schema(connexion: sqlite3.Connection) -> None:
    connexion.executescript(SCHEMA)


@contextmanager
def transaction(connexion: sqlite3.Connection):
    """Toutes les écritures du bloc sont validées ensemble, ou annulées ensemble."""
    connexion.execute("BEGIN IMMEDIATE")
    try:
        yield connexion
    except BaseException:
        connexion.execute("ROLLBACK")
        raise
    else:
        connexion.execute("COMMIT")


def obtenir_connexion():
    """Dépendance FastAPI : une connexion par requête."""
    connexion = connecter()
    try:
        yield connexion
    finally:
        connexion.close()
