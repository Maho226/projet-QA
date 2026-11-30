"""Tests non fonctionnels exécutables sans navigateur : fiabilité, sécurité des erreurs, conformité.

CT-NF-08 (transaction interrompue), CT-NF-11 (erreur interne masquée), CT-NF-13 (données fictives).
"""

import sqlite3

import pytest

from app import services
from outils import generer_base

cas = pytest.mark.cas


class PanneSimulee(RuntimeError):
    pass


@cas("CT-NF-08")
def test_transaction_interrompue_sans_incoherence(client, connecter, sql, monkeypatch):
    entetes = connecter("dr.diallo")
    avant = sql("SELECT antecedents, version FROM dossiers WHERE patient_id = 1")
    audit_avant = sql("SELECT COUNT(*) AS n FROM journal_audit")[0]["n"]

    def panne(*args, **kwargs):
        raise PanneSimulee("écriture du journal d'audit impossible")

    monkeypatch.setattr(services, "journaliser", panne)  # panne après la mise à jour, avant la validation
    r = client.patch("/api/dossiers/1", json={"antecedents": "[FICTIF] Nouvelle version"}, headers=entetes)
    assert r.status_code == 500
    assert r.json() == {"erreur": "erreur_interne", "message": "Une erreur interne est survenue. Réessayez plus tard."}
    assert sql("SELECT antecedents, version FROM dossiers WHERE patient_id = 1") == avant
    assert sql("SELECT COUNT(*) AS n FROM dossier_versions")[0]["n"] == 0
    assert sql("SELECT COUNT(*) AS n FROM journal_audit")[0]["n"] == audit_avant


@cas("CT-NF-11")
def test_erreur_interne_masquee(client, connecter, monkeypatch):
    def panne(*args, **kwargs):
        raise PanneSimulee("SELECT * FROM rendez_vous -- détail interne")

    monkeypatch.setattr(services, "tableau_de_bord", panne)
    r = client.get("/api/tableau-de-bord", headers=connecter("responsable"))
    assert r.status_code == 500
    assert r.json()["message"] == "Une erreur interne est survenue. Réessayez plus tard."
    client.cookies.set("sigh_session", connecter("responsable")["Authorization"].removeprefix("Bearer "))
    page = client.get("/tableau-de-bord")
    assert page.status_code == 500 and "Une erreur interne est survenue." in page.text
    for contenu in (r.text, page.text):
        assert "Traceback" not in contenu and "SELECT" not in contenu and "PanneSimulee" not in contenu


@cas("CT-NF-13")
def test_donnees_fictives_et_reproductibles(tmp_path, sql):
    adresses = [ligne["email"] for ligne in sql("SELECT email FROM patients WHERE email IS NOT NULL")]
    adresses += [ligne["email"] for ligne in sql("SELECT email FROM medecins")]
    assert adresses and all(a.endswith(".test") for a in adresses)
    textes = [ligne["antecedents"] for ligne in sql("SELECT antecedents FROM dossiers")]
    textes += [ligne["texte"] for ligne in sql("SELECT texte FROM observations")]
    assert textes and all(t.startswith("[FICTIF]") for t in textes)

    def contenu(chemin):
        connexion = sqlite3.connect(chemin)
        try:
            tables = [
                "specialites",
                "services",
                "patients",
                "medecins",
                "rendez_vous",
                "dossiers",
                "observations",
                "hospitalisations",
            ]
            return {t: connexion.execute(f"SELECT * FROM {t} ORDER BY id").fetchall() for t in tables}
        finally:
            connexion.close()

    generer_base(tmp_path / "a.db")
    generer_base(tmp_path / "b.db")
    assert contenu(tmp_path / "a.db") == contenu(tmp_path / "b.db")
