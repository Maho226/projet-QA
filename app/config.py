"""Paramètres de SIGH-Démo (règles de l'analyse des exigences, hypothèses H04 et H07)."""

import os
from datetime import datetime

VERSION = "1.1"

CHEMIN_BASE = os.environ.get("SIGH_DB", "sigh.db")
MODE_DEMO = os.environ.get("SIGH_MODE_DEMO", "1") == "1"  # boîte d'envoi simulée pour la réinitialisation

# Authentification (RG-AUT-01 à RG-AUT-04)
ECHECS_AVANT_VERROUILLAGE = 5
DUREE_VERROUILLAGE_MIN = 15
DUREE_SESSION_MIN = 30
DUREE_JETON_REINIT_MIN = 15
LONGUEUR_MIN_MOT_DE_PASSE = 10
NOM_COOKIE = "sigh_session"

# Rendez-vous (RG-RDV-03, RG-RDV-04)
HEURE_OUVERTURE = 8
HEURE_FERMETURE = 18
DUREE_RDV_MIN = 15
DUREE_RDV_MAX = 120

ROLES = ("administrateur", "medecin", "accueil", "responsable")


def maintenant() -> datetime:
    """Horloge de l'application (remplaçable dans les tests pour simuler le temps qui passe)."""
    return datetime.now().replace(microsecond=0)
