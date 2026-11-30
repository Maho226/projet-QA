"""Module 3 — Gestion des rendez-vous (CT-RDV-01 à CT-RDV-13)."""

import pytest

from outils import instant, jour

cas = pytest.mark.cas


def rdv(patient_id=2, medecin_id=2, debut=None, duree=30, **autres) -> dict:
    return {
        "patient_id": patient_id,
        "medecin_id": medecin_id,
        "debut": debut or instant(2, 10),
        "duree_minutes": duree,
        **autres,
    }


@cas("CT-RDV-01")
def test_planification_nominale(client, connecter):
    entetes = connecter("accueil")
    r = client.post("/api/rendez-vous", json=rdv(motif="Contrôle"), headers=entetes)
    assert r.status_code == 201
    cree = r.json()
    assert (cree["debut"], cree["fin"], cree["statut"]) == (instant(2, 10), instant(2, 10, 30), "planifie")
    du_jour = client.get("/api/rendez-vous", params={"jour": jour(2).isoformat()}, headers=entetes).json()
    assert cree["id"] in {x["id"] for x in du_jour}


@cas("CT-RDV-02")
@pytest.mark.parametrize("patient_id, message", [(999, "n'existe pas"), (29, "archivé")])
def test_patient_inexistant_ou_archive(client, connecter, patient_id, message):
    r = client.post("/api/rendez-vous", json=rdv(patient_id, debut=instant(2, 11)), headers=connecter("accueil"))
    assert r.status_code == 422 and message in r.json()["message"]


@cas("CT-RDV-03")
def test_medecin_suspendu(client, connecter):
    r = client.post("/api/rendez-vous", json=rdv(2, 10, instant(2, 11)), headers=connecter("accueil"))
    assert r.status_code == 422 and "suspendu" in r.json()["message"]


@cas("CT-RDV-04")
@pytest.mark.parametrize(
    "debut, champ_ou_message",
    [(instant(-1, 10), "futur"), ("2026-02-30T10:00", "debut"), (instant(0, 7), "futur")],
    ids=["veille", "date-invalide", "aujourdhui-7h"],
)
def test_date_passee_ou_invalide(client, connecter, debut, champ_ou_message):
    r = client.post("/api/rendez-vous", json=rdv(debut=debut), headers=connecter("accueil"))
    assert r.status_code == 422
    corps = r.json()
    if "details" in corps:
        assert corps["details"][0]["champ"] == champ_ou_message
    else:
        assert champ_ou_message in corps["message"]


@cas("CT-RDV-05")
@pytest.mark.parametrize("heure, minute, attendu", [(8, 0, 201), (7, 45, 422), (17, 30, 201), (17, 45, 422)], ids=str)
def test_limites_horaires(client, connecter, heure, minute, attendu):
    r = client.post("/api/rendez-vous", json=rdv(4, 4, instant(3, heure, minute)), headers=connecter("accueil"))
    assert r.status_code == attendu
    if attendu == 422:
        assert "08 h 00 et 18 h 00" in r.json()["message"]


@cas("CT-RDV-06")
@pytest.mark.parametrize("duree, heure, attendu", [(14, 9, 422), (15, 9, 201), (120, 13, 201), (121, 9, 422)], ids=str)
def test_limites_duree(client, connecter, duree, heure, attendu):
    r = client.post("/api/rendez-vous", json=rdv(4, 4, instant(4, heure), duree), headers=connecter("accueil"))
    assert r.status_code == attendu
    if attendu == 422:
        assert r.json()["details"][0]["champ"] == "duree_minutes"


# Table de décision § 3.1 : rendez-vous n° 13, médecin n° 1, J+1 de 10 h 00 à 10 h 30
@cas("CT-RDV-07")
@pytest.mark.parametrize("heure, minute", [(10, 0), (10, 15)], ids=["meme-debut", "commence-pendant"])
def test_chevauchement_commence_pendant(client, connecter, heure, minute):
    r = client.post("/api/rendez-vous", json=rdv(2, 1, instant(1, heure, minute)), headers=connecter("accueil"))
    assert r.status_code == 409
    assert r.json()["message"] == "Le médecin a déjà un rendez-vous sur ce créneau."


@cas("CT-RDV-08")
@pytest.mark.parametrize(
    "heure, minute, duree", [(9, 45, 30), (9, 30, 120)], ids=["commence-avant-finit-pendant", "englobe"]
)
def test_chevauchement_commence_avant(client, connecter, sql, heure, minute, duree):
    avant = sql("SELECT COUNT(*) AS n FROM rendez_vous")[0]["n"]
    r = client.post("/api/rendez-vous", json=rdv(2, 1, instant(1, heure, minute), duree), headers=connecter("accueil"))
    assert r.status_code == 409, f"chevauchement accepté : {r.status_code}"
    assert sql("SELECT COUNT(*) AS n FROM rendez_vous")[0]["n"] == avant


@cas("CT-RDV-09")
@pytest.mark.parametrize("medecin_id, heure, minute", [(1, 9, 30), (2, 10, 0)], ids=["consecutif", "autre-medecin"])
def test_consecutif_ou_autre_medecin(client, connecter, medecin_id, heure, minute):
    r = client.post(
        "/api/rendez-vous", json=rdv(2, medecin_id, instant(1, heure, minute)), headers=connecter("accueil")
    )
    assert r.status_code == 201


@cas("CT-RDV-10")
def test_modification_et_report(client, connecter):
    entetes = connecter("accueil")
    r = client.patch("/api/rendez-vous/15", json={"motif": "Contrôle tension"}, headers=entetes)
    assert r.json()["motif"] == "Contrôle tension"
    r = client.post("/api/rendez-vous/15/reporter", json={"debut": instant(2, 16)}, headers=entetes)
    assert r.status_code == 200
    assert (r.json()["debut"], r.json()["fin"]) == (instant(2, 16), instant(2, 16, 45))
    r = client.post("/api/rendez-vous/15/reporter", json={"debut": instant(-1, 10)}, headers=entetes)
    assert r.status_code == 422 and "futur" in r.json()["message"]


@cas("CT-RDV-11")
def test_annulation_libere_le_creneau(client, connecter):
    entetes = connecter("accueil")
    r = client.post("/api/rendez-vous/16/annuler", json={"motif_annulation": "Demande du patient"}, headers=entetes)
    assert r.json()["statut"] == "annule"
    du_jour = client.get("/api/rendez-vous", params={"jour": jour(2).isoformat()}, headers=entetes).json()
    assert 16 not in {x["id"] for x in du_jour}
    assert client.post("/api/rendez-vous", json=rdv(3, 4, instant(2, 9)), headers=entetes).status_code == 201
    r = client.post("/api/rendez-vous/16/reporter", json={"debut": instant(3, 9)}, headers=entetes)
    assert r.status_code == 422 and "ne peut plus être modifié" in r.json()["message"]


@cas("CT-RDV-12")
def test_consultation_par_patient_et_medecin(client, connecter):
    par_patient = client.get("/api/rendez-vous", params={"patient_id": 1}, headers=connecter("accueil")).json()
    assert {x["id"] for x in par_patient} == {1, 18}
    du_medecin = client.get("/api/rendez-vous", headers=connecter("dr.diallo")).json()
    assert du_medecin and {x["medecin_id"] for x in du_medecin} == {1}
    assert 12 not in {x["id"] for x in du_medecin}


@cas("CT-RDV-13")
def test_droits(client, connecter):
    assert client.post("/api/rendez-vous", json=rdv(), headers=connecter("dr.diallo")).status_code == 403
    assert client.get("/api/rendez-vous", headers=connecter("responsable")).status_code == 403
    assert client.get("/api/rendez-vous/10", headers=connecter("dr.diallo")).status_code == 403
