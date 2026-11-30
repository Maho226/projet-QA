"""Fixtures des tests d'API : base neuve par test, horloge simulée, client HTTP, jetons par profil."""

import shutil
import sqlite3
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app
from outils import MIDI, MOTS_DE_PASSE, generer_base


class Horloge:
    """Remplace app.config.maintenant : le temps n'avance que lorsque le test le décide."""

    def __init__(self, depart):
        self.instant = depart

    def avancer(self, minutes: int) -> None:
        self.instant += timedelta(minutes=minutes)


@pytest.fixture(scope="session")
def base_modele(tmp_path_factory):
    chemin = tmp_path_factory.mktemp("modele") / "modele.db"
    generer_base(chemin)
    return chemin


@pytest.fixture
def base(base_modele, tmp_path, monkeypatch):
    """Copie neuve du jeu de données pour chaque test (indépendance des tests)."""
    chemin = tmp_path / "sigh.db"
    shutil.copy(base_modele, chemin)
    monkeypatch.setattr(config, "CHEMIN_BASE", str(chemin))
    return chemin


@pytest.fixture
def horloge(monkeypatch):
    h = Horloge(MIDI)
    monkeypatch.setattr(config, "maintenant", lambda: h.instant)
    return h


@pytest.fixture
def client(base, horloge):
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture
def connecter(client):
    """connecter("accueil") -> en-tête Authorization ; le cookie posé par la connexion est retiré du client."""
    jetons = {}

    def _connecter(identifiant: str, nouveau: bool = False) -> dict:
        if nouveau or identifiant not in jetons:
            r = client.post(
                "/api/auth/connexion", json={"identifiant": identifiant, "mot_de_passe": MOTS_DE_PASSE[identifiant]}
            )
            assert r.status_code == 200, r.text
            client.cookies.clear()
            jetons[identifiant] = {"Authorization": f"Bearer {r.json()['jeton']}"}
        return jetons[identifiant]

    return _connecter


@pytest.fixture
def sql(base):
    """Requêtes de contrôle directes sur la base (oracle indépendant de l'application)."""

    def _sql(requete: str, *parametres):
        connexion = sqlite3.connect(base)
        connexion.row_factory = sqlite3.Row
        try:
            return [dict(ligne) for ligne in connexion.execute(requete, parametres)]
        finally:
            connexion.close()

    return _sql
