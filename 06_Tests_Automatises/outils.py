"""Outils communs aux tests automatisés : jeu de données, dates relatives au jour J, comptes."""

import importlib.util
import os
from datetime import date, datetime, time, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
# Dossier des preuves : 05_Execution_Preuves (campagne initiale) ou 08_Regression (variable SIGH_PREUVES)
PREUVES = RACINE / os.environ.get("SIGH_PREUVES", "05_Execution_Preuves")

_spec = importlib.util.spec_from_file_location("generer_donnees", RACINE / "04_Jeux_Donnees" / "generer_donnees.py")
generer_donnees = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(generer_donnees)

MOTS_DE_PASSE = {identifiant: mdp for identifiant, mdp, _, _ in generer_donnees.COMPTES}

# Jour J des données et instant « maintenant » simulé (midi) pour les tests d'API
J = date.today()
MIDI = datetime.combine(J, time(12, 0))


def jour(decalage: int) -> date:
    """J + décalage (en jours)."""
    return J + timedelta(days=decalage)


def instant(decalage: int, heure: int, minute: int = 0) -> str:
    """Date et heure ISO à J + décalage, à hh:mm."""
    return datetime.combine(jour(decalage), time(heure, minute)).isoformat()


def nouveau_patient(**valeurs) -> dict:
    """Patient valide de référence (CT-PAT-01), modifiable champ par champ."""
    patient = {
        "nom": "Ndour",
        "prenom": "Fatou",
        "date_naissance": "1985-03-14",
        "sexe": "F",
        "adresse": "12 rue 5, Médina, Dakar",
        "telephone": "77 234 56 78",
        "email": "fatou.ndour@exemple.test",
        "contact_urgence": "Awa Ndour (sœur) 771112233",
    }
    patient.update(valeurs)
    return {k: v for k, v in patient.items() if v is not ...}


def generer_base(chemin: Path, j: date = J) -> None:
    generer_donnees.generer(str(chemin), jour=j)
