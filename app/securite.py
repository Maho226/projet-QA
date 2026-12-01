"""Authentification, sessions, autorisations et journal d'audit."""

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta

from fastapi import Depends, Request

from app import config, regles
from app.db import obtenir_connexion, transaction
from app.erreurs import AccesRefuse, NonAuthentifie


@dataclass
class Utilisateur:
    id: int
    identifiant: str
    role: str
    medecin_id: int | None
    jeton: str


def _lire_jeton(request: Request) -> str | None:
    entete = request.headers.get("Authorization", "")
    if entete.startswith("Bearer "):
        return entete.removeprefix("Bearer ").strip()
    return request.cookies.get(config.NOM_COOKIE)


def utilisateur_courant(request: Request, db: sqlite3.Connection = Depends(obtenir_connexion)) -> Utilisateur:
    """Session valide, non expirée (RG-AUT-02) ; prolonge la session à chaque requête."""
    jeton = _lire_jeton(request)
    if not jeton:
        raise NonAuthentifie()
    ligne = db.execute(
        "SELECT s.jeton, s.derniere_activite, s.valide, u.id, u.identifiant, u.role, u.medecin_id "
        "FROM sessions s JOIN utilisateurs u ON u.id = s.utilisateur_id WHERE s.jeton = ?",
        (jeton,),
    ).fetchone()
    instant = config.maintenant()
    if ligne is None or not ligne["valide"]:
        raise NonAuthentifie()
    if regles.session_expiree(datetime.fromisoformat(ligne["derniere_activite"]), instant):
        db.execute("UPDATE sessions SET valide = 0 WHERE jeton = ?", (jeton,))
        raise NonAuthentifie("Session expirée : veuillez vous reconnecter.")
    db.execute("UPDATE sessions SET derniere_activite = ? WHERE jeton = ?", (instant.isoformat(), jeton))
    return Utilisateur(ligne["id"], ligne["identifiant"], ligne["role"], ligne["medecin_id"], jeton)


def exiger_roles(*roles: str):
    """Dépendance : refuse l'accès (403) aux profils non autorisés (RG-AUT-06, matrice § 1.8)."""

    def verifier(utilisateur: Utilisateur = Depends(utilisateur_courant)) -> Utilisateur:
        if utilisateur.role not in roles:
            raise AccesRefuse()
        return utilisateur

    return verifier


def authentifier(db: sqlite3.Connection, identifiant: str, mot_de_passe: str) -> str | None:
    """Renvoie un jeton de session, ou None. Verrouillage après 5 échecs (RG-AUT-01)."""
    instant = config.maintenant()
    with transaction(db):
        compte = db.execute("SELECT * FROM utilisateurs WHERE identifiant = ?", (identifiant,)).fetchone()
        if compte is None:
            regles.verifier_mot_de_passe(mot_de_passe, regles.hacher_mot_de_passe("x"))  # temps constant
            return None
        if compte["verrouille_jusqua"] and datetime.fromisoformat(compte["verrouille_jusqua"]) > instant:
            return None
        if not regles.verifier_mot_de_passe(mot_de_passe, compte["hash_mot_de_passe"]):
            echecs = compte["echecs"] + 1
            verrou = None
            if echecs >= config.ECHECS_AVANT_VERROUILLAGE:
                verrou = (instant + timedelta(minutes=config.DUREE_VERROUILLAGE_MIN)).isoformat()
                echecs = 0
            db.execute(
                "UPDATE utilisateurs SET echecs = ?, verrouille_jusqua = ? WHERE id = ?",
                (echecs, verrou, compte["id"]),
            )
            return None
        db.execute("UPDATE utilisateurs SET echecs = 0, verrouille_jusqua = NULL WHERE id = ?", (compte["id"],))
        jeton = regles.nouveau_jeton()
        db.execute(
            "INSERT INTO sessions (jeton, utilisateur_id, derniere_activite) VALUES (?, ?, ?)",
            (jeton, compte["id"], instant.isoformat()),
        )
        return jeton


def deconnecter(db: sqlite3.Connection, jeton: str) -> None:
    """EF-AUT-02 : la déconnexion invalide la session ; le jeton n'est plus accepté ensuite."""
    with transaction(db):
        db.execute("UPDATE sessions SET valide = 0 WHERE jeton = ?", (jeton,))


def journaliser(
    db: sqlite3.Connection,
    utilisateur: Utilisateur | None,
    action: str,
    ressource: str,
    ressource_id: int | None,
    resultat: str = "autorise",
) -> None:
    """Journal d'audit (EF-DOS-07, ENF-03) : qui, quoi, quand — jamais de contenu médical."""
    db.execute(
        "INSERT INTO journal_audit (horodatage, utilisateur_id, role, action, ressource, ressource_id, resultat) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            config.maintenant().isoformat(),
            utilisateur.id if utilisateur else None,
            utilisateur.role if utilisateur else None,
            action,
            ressource,
            ressource_id,
            resultat,
        ),
    )


def patient_en_charge(db: sqlite3.Connection, medecin_id: int | None, patient_id: int) -> bool:
    """« Ses patients » : rendez-vous ou hospitalisation avec ce médecin (matrice § 1.8)."""
    if medecin_id is None:
        return False
    return (
        db.execute(
            "SELECT 1 FROM rendez_vous WHERE medecin_id = ? AND patient_id = ? "
            "UNION SELECT 1 FROM hospitalisations WHERE medecin_id = ? AND patient_id = ?",
            (medecin_id, patient_id, medecin_id, patient_id),
        ).fetchone()
        is not None
    )
