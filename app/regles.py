"""Règles de gestion indépendantes de l'API (testables unitairement)."""

import hashlib
import hmac
import re
import secrets
import unicodedata
from datetime import date, datetime, timedelta

from app import config

MOTIF_TELEPHONE = re.compile(r"^(\+221)?[73]\d{8}$")
MOTIF_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


# ------------------------------------------------------------------ patients
def normaliser_telephone(valeur: str) -> str:
    return re.sub(r"[\s.-]", "", valeur)


def telephone_valide(valeur: str) -> bool:
    """RG-PAT-04 : 9 chiffres commençant par 7 ou 3, avec ou sans +221."""
    return bool(MOTIF_TELEPHONE.match(normaliser_telephone(valeur)))


def email_valide(valeur: str) -> bool:
    return bool(MOTIF_EMAIL.match(valeur))


def date_naissance_valide(valeur: date, aujourd_hui: date) -> bool:
    """RG-PAT-02 : ni future, ni antérieure de plus de 120 ans."""
    return aujourd_hui.replace(year=aujourd_hui.year - 120) <= valeur <= aujourd_hui


def cle_doublon(nom: str, prenom: str, date_naissance: str) -> tuple:
    """RG-PAT-05 : clé de comparaison des doublons (nom, prénom, date de naissance)."""
    return (sans_accents(" ".join(nom.split())), sans_accents(" ".join(prenom.split())), date_naissance)


def sans_accents(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte)
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn").casefold()


# ------------------------------------------------------------------ rendez-vous
def dans_horaires(debut: datetime, fin: datetime) -> bool:
    """RG-RDV-03 : entre 08 h 00 et 18 h 00, le même jour."""
    ouverture = debut.replace(hour=config.HEURE_OUVERTURE, minute=0, second=0)
    fermeture = debut.replace(hour=config.HEURE_FERMETURE, minute=0, second=0)
    return debut.date() == fin.date() and ouverture <= debut and fin <= fermeture


def chevauche(debut: datetime, fin: datetime, autre_debut: datetime, autre_fin: datetime) -> bool:
    """RG-RDV-05 : deux créneaux sont incompatibles s'ils se chevauchent."""
    return debut < autre_fin and autre_debut < fin  # [d1, f1[ ∩ [d2, f2[ non vide ; consécutifs autorisés


def creneaux_libres(jour: date, occupes: list[tuple[datetime, datetime]]) -> list[tuple[datetime, datetime]]:
    """RG-MED-04 : intervalles libres de la journée de consultation."""
    curseur = datetime.combine(jour, datetime.min.time()).replace(hour=config.HEURE_OUVERTURE)
    fermeture = curseur.replace(hour=config.HEURE_FERMETURE)
    libres = []
    for debut, fin in sorted(occupes):
        if debut > curseur:
            libres.append((curseur, min(debut, fermeture)))
        curseur = max(curseur, fin)
    if curseur < fermeture:
        libres.append((curseur, fermeture))
    return [(d, f) for d, f in libres if f > d]


# ------------------------------------------------------------------ mots de passe et jetons
def mot_de_passe_conforme(mot_de_passe: str) -> bool:
    """RG-AUT-04 : au moins 10 caractères, une majuscule, une minuscule, un chiffre."""
    return (
        len(mot_de_passe) >= config.LONGUEUR_MIN_MOT_DE_PASSE
        and any(c.isupper() for c in mot_de_passe)
        and any(c.islower() for c in mot_de_passe)
        and any(c.isdigit() for c in mot_de_passe)
    )


def hacher_mot_de_passe(mot_de_passe: str, sel: bytes | None = None, iterations: int = 200_000) -> str:
    """PBKDF2-HMAC-SHA256 avec sel aléatoire ; le mot de passe n'est jamais stocké en clair."""
    sel = sel or secrets.token_bytes(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, iterations)
    return f"pbkdf2_sha256${iterations}${sel.hex()}${empreinte.hex()}"


def verifier_mot_de_passe(mot_de_passe: str, stocke: str) -> bool:
    try:
        _, iterations, sel, empreinte = stocke.split("$")
    except ValueError:
        return False
    calcule = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), bytes.fromhex(sel), int(iterations))
    return hmac.compare_digest(calcule.hex(), empreinte)


def nouveau_jeton() -> str:
    return secrets.token_urlsafe(32)


def session_expiree(derniere_activite: datetime, instant: datetime) -> bool:
    return instant - derniere_activite > timedelta(minutes=config.DUREE_SESSION_MIN)
