"""Module 5 — Gestion des dossiers médicaux (CT-DOS-01 à CT-DOS-10)."""

import sqlite3

import pytest

from outils import MIDI, RACINE

cas = pytest.mark.cas


def audit(client, connecter, ressource_id):
    return client.get("/api/audit", params={"ressource_id": ressource_id}, headers=connecter("admin")).json()


@cas("CT-DOS-01")
def test_creation(client, connecter):
    r = client.post(
        "/api/dossiers",
        json={"patient_id": 13, "antecedents": "[FICTIF] Aucun antécédent"},
        headers=connecter("dr.diallo"),
    )
    assert r.status_code == 201 and r.json()["version"] == 1
    entree = audit(client, connecter, 13)[-1]
    assert (entree["action"], entree["ressource"], entree["role"], entree["resultat"]) == (
        "creation",
        "dossier",
        "medecin",
        "autorise",
    )


@cas("CT-DOS-02")
def test_dossier_unique(client, connecter):
    r = client.post("/api/dossiers", json={"patient_id": 1}, headers=connecter("dr.diallo"))
    assert r.status_code == 409 and "déjà un dossier" in r.json()["message"]


@cas("CT-DOS-03")
def test_consultation_autorisee_et_tracee(client, connecter):
    r = client.get("/api/dossiers/1", headers=connecter("dr.diallo"))
    assert r.status_code == 200
    dossier = r.json()
    assert dossier["antecedents"].startswith("[FICTIF]")
    assert dossier["observations"] and all(o["date"] and o["auteur_id"] for o in dossier["observations"])
    entree = audit(client, connecter, 1)[-1]
    assert (entree["action"], entree["resultat"], entree["horodatage"]) == (
        "consultation",
        "autorise",
        MIDI.isoformat(),
    )
    assert "[FICTIF]" not in str(entree)


@cas("CT-DOS-04")
def test_medecin_sans_prise_en_charge(client, connecter):
    assert client.get("/api/dossiers/1", headers=connecter("dr.sarr")).status_code == 403
    entree = audit(client, connecter, 1)[-1]
    assert (entree["action"], entree["resultat"], entree["role"]) == ("consultation", "refuse", "medecin")


@cas("CT-DOS-05")
@pytest.mark.parametrize("profil", ["accueil", "responsable", "admin"])
def test_profils_non_medicaux(client, connecter, profil):
    r = client.get("/api/dossiers/1", headers=connecter(profil))
    assert r.status_code == 403, f"dossier médical lu par le profil {profil} : {r.status_code}"
    assert "[FICTIF]" not in r.text


@cas("CT-DOS-06")
def test_modification_versionnee(client, connecter):
    entetes = connecter("dr.diallo")
    avant = client.get("/api/dossiers/2", headers=entetes).json()
    r = client.patch("/api/dossiers/2", json={"antecedents": "[FICTIF] Asthme, traitement de fond"}, headers=entetes)
    assert r.json()["version"] == 2
    versions = client.get("/api/dossiers/2/versions", headers=entetes).json()
    assert [(v["version"], v["antecedents"], v["remplacee_le"]) for v in versions] == [
        (1, avant["antecedents"], MIDI.isoformat())
    ]
    assert versions[0]["remplacee_par"]
    entree = [e for e in audit(client, connecter, 2) if e["action"] == "modification"][-1]
    assert "Asthme" not in str(entree)


@cas("CT-DOS-07")
def test_observation(client, connecter, sql):
    entetes = connecter("dr.diallo")
    texte = "[FICTIF] Tension 13/8, poursuite du traitement"
    r = client.post("/api/dossiers/9/observations", json={"texte": texte}, headers=entetes)
    assert r.status_code == 201
    assert (r.json()["date"], r.json()["texte"]) == (MIDI.isoformat(), texte)
    auteur = sql("SELECT id FROM utilisateurs WHERE identifiant = 'dr.diallo'")[0]["id"]
    assert r.json()["auteur_id"] == auteur
    # R04 : l'observation est rattachée au dossier du patient n° 9 et à aucun autre
    assert sql(
        "SELECT d.patient_id FROM observations o JOIN dossiers d ON d.id = o.dossier_id WHERE o.texte = ?", texte
    ) == [{"patient_id": 9}]


@cas("CT-DOS-08")
def test_historique_consultations(client, connecter):
    r = client.get("/api/dossiers/1/historique", headers=connecter("dr.diallo"))
    assert [c["id"] for c in r.json()] == [18, 1]


@cas("CT-DOS-09")
def test_aucune_donnee_medicale_dans_erreurs_et_journaux(client, connecter):
    medecin, accueil = connecter("dr.diallo"), connecter("accueil")
    reponses = [
        client.get("/api/dossiers/13", headers=medecin),  # patient pris en charge, sans dossier
        client.patch("/api/dossiers/1", content=b'{"antecedents": "[FICTIF] secret', headers=medecin),
        client.get("/api/dossiers/3", headers=medecin),
        client.get("/api/dossiers/1", headers=medecin),
    ]
    assert [r.status_code for r in reponses[:3]] == [404, 422, 403]
    for r in reponses[:3]:
        assert "[FICTIF]" not in r.text and "Traceback" not in r.text and "SELECT" not in r.text
    antecedents = reponses[3].json()["antecedents"]
    client.get("/api/patients", params={"q": "Diop"}, headers=accueil)
    journal = (RACINE / "logs" / "sigh.log").read_text(encoding="utf-8")
    assert "[FICTIF]" not in journal and antecedents not in journal
    assert "q=Diop" not in journal  # les paramètres de requête ne sont pas journalisés


@cas("CT-DOS-10")
def test_journal_audit_inalterable(client, connecter, base):
    client.get("/api/dossiers/1", headers=connecter("dr.diallo"))
    connexion = sqlite3.connect(base)
    try:
        nombre = connexion.execute("SELECT COUNT(*) FROM journal_audit").fetchone()[0]
        assert nombre > 0
        with pytest.raises(sqlite3.DatabaseError, match="non modifiable"):
            connexion.execute("UPDATE journal_audit SET resultat = 'autorise'")
        with pytest.raises(sqlite3.DatabaseError, match="non supprimable"):
            connexion.execute("DELETE FROM journal_audit")
        assert connexion.execute("SELECT COUNT(*) FROM journal_audit").fetchone()[0] == nombre
    finally:
        connexion.close()
