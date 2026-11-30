"""Fixtures des tests d'interface (Playwright) : serveur réel, base neuve par test, connexion, captures.

Lancement : pytest 06_Tests_Automatises/ui --browser chromium --browser firefox --browser webkit
            pytest 06_Tests_Automatises/ui -k parcours --browser-channel chrome   (ou msedge)
"""

import os
import shutil
import socket
import threading
import time
import urllib.request
from pathlib import Path

import pytest
import uvicorn

from app import config
from app.main import app
from outils import MOTS_DE_PASSE, PREUVES, generer_base

CAPTURES = PREUVES / "captures"


def _port_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_modele_ui(tmp_path_factory):
    chemin = tmp_path_factory.mktemp("modele_ui") / "modele.db"
    generer_base(chemin)
    return chemin


@pytest.fixture(scope="session")
def serveur(tmp_path_factory, base_modele_ui):
    """SIGH-Démo démarrée par Uvicorn dans un fil d'exécution, sur un port libre."""
    base = tmp_path_factory.mktemp("serveur") / "sigh.db"
    shutil.copy(base_modele_ui, base)
    ancien = config.CHEMIN_BASE
    config.CHEMIN_BASE = str(base)
    port = _port_libre()
    serveur_http = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    fil = threading.Thread(target=serveur_http.run, daemon=True)
    fil.start()
    adresse = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            urllib.request.urlopen(f"{adresse}/api/sante", timeout=1)
            break
        except OSError:
            time.sleep(0.1)
    yield {"adresse": adresse, "base": base}
    serveur_http.should_exit = True
    fil.join(timeout=5)
    config.CHEMIN_BASE = ancien


@pytest.fixture
def adresse(serveur, base_modele_ui):
    """Remet la base dans son état initial avant chaque test, puis renvoie l'adresse du serveur."""
    shutil.copy(base_modele_ui, serveur["base"])
    return serveur["adresse"]


@pytest.fixture
def se_connecter(page, adresse):
    def _se_connecter(identifiant: str, mot_de_passe: str | None = None):
        page.goto(f"{adresse}/connexion")
        page.get_by_test_id("identifiant").fill(identifiant)
        page.get_by_test_id("mot-de-passe").fill(mot_de_passe or MOTS_DE_PASSE[identifiant])
        page.get_by_test_id("se-connecter").click()
        page.wait_for_load_state()

    return _se_connecter


@pytest.fixture
def capture(page, request):
    """capture("CT-PAT-01_fiche") -> 05_Execution_Preuves/captures/<navigateur>/CT-PAT-01_fiche.png"""
    navigateur = request.getfixturevalue("browser_name")
    canal = request.config.getoption("--browser-channel")
    dossier = CAPTURES / (canal or navigateur)

    def _capture(nom: str, pleine_page: bool = True) -> Path:
        dossier.mkdir(parents=True, exist_ok=True)
        chemin = dossier / f"{nom}.png"
        page.screenshot(path=chemin, full_page=pleine_page)
        return chemin

    return _capture


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Chemin d'un Chromium déjà installé (variable SIGH_CHROMIUM), utile hors du poste du testeur."""
    chemin = os.environ.get("SIGH_CHROMIUM")
    return {**browser_type_launch_args, "executable_path": chemin} if chemin else browser_type_launch_args
