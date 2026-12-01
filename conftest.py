"""Configuration Pytest du projet : rattachement de chaque test à un cas du catalogue et export des résultats.

Chaque test porte le marqueur @pytest.mark.cas("CT-…"). Avec l'option --resultats fichier.csv, le résultat
de chaque test est écrit (cas ; test ; résultat ; durée), pour alimenter 05_Execution_Preuves.
"""

import csv
from pathlib import Path

import pytest

LIBELLES = {"passed": "Réussi", "failed": "Échoué", "skipped": "Bloqué"}


def pytest_addoption(parser):
    parser.addoption("--resultats", action="store", default=None, help="fichier CSV des résultats par cas de test")


def pytest_configure(config):
    config._resultats_cas = []


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    rapport = yield
    identifiants = [cas for marqueur in item.iter_markers("cas") for cas in marqueur.args]
    phase_finale = rapport.when == "call" or rapport.outcome != "passed"
    if identifiants and phase_finale:
        resultat = LIBELLES[rapport.outcome]
        if rapport.when == "setup" and rapport.outcome == "failed":
            resultat = "Bloqué"  # l'environnement du test n'a pas pu être préparé
        for cas in dict.fromkeys(identifiants):
            item.config._resultats_cas.append((cas, item.nodeid, resultat, f"{rapport.duration:.2f}"))
    return rapport


def pytest_sessionfinish(session):
    chemin = session.config.getoption("--resultats")
    if not chemin:
        return
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f, delimiter=";", lineterminator="\n")
        ecrivain.writerow(["ID", "Test", "Résultat", "Durée (s)"])
        ecrivain.writerows(session.config._resultats_cas)
