"""Module 6 — Gestion des hospitalisations (CT-HOS-01 à CT-HOS-10)."""

from datetime import timedelta

import pytest

from outils import MIDI, instant

cas = pytest.mark.cas
MAINTENANT = MIDI.isoformat()


def admission(patient_id=11, service_id=5, medecin_id=3, quand=MAINTENANT) -> dict:
    return {"patient_id": patient_id, "service_id": service_id, "medecin_id": medecin_id, "admission": quand}


@cas("CT-HOS-01")
def test_admission_nominale(client, connecter):
    entetes = connecter("accueil")
    r = client.post("/api/hospitalisations", json=admission(), headers=entetes)
    assert r.status_code == 201
    sejour = r.json()
    assert (sejour["statut"], sejour["sortie"], sejour["admission"]) == ("en_cours", None, MAINTENANT)
    en_cours = client.get("/api/hospitalisations", params={"en_cours": True}, headers=entetes).json()
    assert sejour["id"] in {h["id"] for h in en_cours}
    historique = client.get("/api/patients/11/historique", headers=entetes).json()["hospitalisations"]
    assert [h["id"] for h in historique] == [sejour["id"]]


@cas("CT-HOS-02")
@pytest.mark.parametrize("patient_id, message", [(999, "n'existe pas"), (30, "archivé")])
def test_patient_inexistant_ou_archive(client, connecter, patient_id, message):
    r = client.post("/api/hospitalisations", json=admission(patient_id), headers=connecter("accueil"))
    assert r.status_code == 422 and message in r.json()["message"]


@cas("CT-HOS-03")
def test_seconde_hospitalisation_en_cours(client, connecter):
    r = client.post("/api/hospitalisations", json=admission(26, 2, 5), headers=connecter("accueil"))
    assert r.status_code == 409 and "déjà une hospitalisation en cours" in r.json()["message"]


@cas("CT-HOS-04")
@pytest.mark.parametrize("service_id, medecin_id, message", [(4, 10, "suspendu"), (99, 1, "service n'existe pas")])
def test_medecin_suspendu_ou_service_inexistant(client, connecter, service_id, medecin_id, message):
    r = client.post("/api/hospitalisations", json=admission(12, service_id, medecin_id), headers=connecter("accueil"))
    assert r.status_code == 422 and message in r.json()["message"]


@cas("CT-HOS-05")
def test_admission_future(client, connecter):
    futur = (MIDI + timedelta(hours=1)).isoformat()
    r = client.post("/api/hospitalisations", json=admission(12, 4, 1, futur), headers=connecter("accueil"))
    assert r.status_code == 422 and "futur" in r.json()["message"]


# Séjour n° 8 : admis à J−2, 10 h 00
@cas("CT-HOS-06")
@pytest.mark.parametrize(
    "sortie, attendu",
    [(instant(-3, 12), 422), (instant(-2, 9), 422), (instant(-2, 10), 200)],
    ids=["veille", "meme-jour-heure-avant", "egale-admission"],
)
def test_sortie_anterieure_a_admission(client, connecter, sortie, attendu):
    r = client.post("/api/hospitalisations/8/sortie", json={"sortie": sortie}, headers=connecter("accueil"))
    assert r.status_code == attendu, f"sortie du {sortie} : {r.status_code}"
    if attendu == 422:
        assert "antérieure à l'admission" in r.json()["message"]
    else:
        assert r.json()["statut"] == "terminee"


@cas("CT-HOS-07")
def test_sortie_nominale(client, connecter):
    accueil = connecter("accueil")
    avant = client.get("/api/tableau-de-bord", headers=connecter("responsable")).json()["indicateurs"]
    r = client.post("/api/hospitalisations/7/sortie", json={"sortie": MAINTENANT}, headers=accueil)
    assert (r.json()["statut"], r.json()["sortie"]) == ("terminee", MAINTENANT)
    en_cours = client.get("/api/hospitalisations", params={"en_cours": True}, headers=accueil).json()
    assert 7 not in {h["id"] for h in en_cours}
    apres = client.get("/api/tableau-de-bord", headers=connecter("responsable")).json()["indicateurs"]
    assert apres["hospitalisations_en_cours"] == avant["hospitalisations_en_cours"] - 1


@cas("CT-HOS-08")
def test_sejour_termine(client, connecter, sql):
    entetes = connecter("accueil")
    avant = sql("SELECT * FROM hospitalisations WHERE id = 1")
    assert (
        client.post("/api/hospitalisations/1/sortie", json={"sortie": MAINTENANT}, headers=entetes).status_code == 422
    )
    assert client.patch("/api/hospitalisations/1", json={"service_id": 3}, headers=entetes).status_code == 422
    assert sql("SELECT * FROM hospitalisations WHERE id = 1") == avant


@cas("CT-HOS-09")
def test_reaffectation_et_consultation(client, connecter):
    entetes = connecter("accueil")
    r = client.patch("/api/hospitalisations/9", json={"service_id": 4, "medecin_id": 8}, headers=entetes)
    assert (r.json()["service_id"], r.json()["medecin_id"]) == (4, 8)
    en_cours = client.get("/api/hospitalisations", params={"en_cours": True}, headers=entetes).json()
    assert {h["id"] for h in en_cours} == {7, 8, 9, 10}
    du_patient = client.get("/api/hospitalisations", params={"patient_id": 3}, headers=entetes).json()
    assert [h["id"] for h in du_patient] == [10]


@cas("CT-HOS-10")
def test_droits(client, connecter):
    assert client.get("/api/hospitalisations", headers=connecter("responsable")).status_code == 403
    sejours = client.get("/api/hospitalisations", headers=connecter("dr.sarr")).json()
    assert {h["id"] for h in sejours} == {2, 8, 10}
    assert client.get("/api/hospitalisations/7", headers=connecter("dr.sarr")).status_code == 403
