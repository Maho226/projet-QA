"""Module 2 — Gestion des médecins (CT-MED-01 à CT-MED-08)."""

import pytest

from outils import instant, jour

cas = pytest.mark.cas


def medecin(**valeurs) -> dict:
    corps = {
        "nom": "Ba",
        "prenom": "Seynabou",
        "numero_professionnel": "ORD-SN-2001",
        "specialite_id": 3,
        "telephone": "77 400 00 01",
        "email": "s.ba@sigh-demo.test",
    }
    corps.update(valeurs)
    return {k: v for k, v in corps.items() if v is not ...}


@cas("CT-MED-01")
def test_creation_nominale(client, connecter):
    r = client.post("/api/medecins", json=medecin(), headers=connecter("admin"))
    assert r.status_code == 201
    m = r.json()
    assert isinstance(m["id"], int)
    assert (m["statut"], m["specialite"]) == ("actif", "Gynécologie-obstétrique")


@cas("CT-MED-02")
@pytest.mark.parametrize(
    "champ, valeur", [("numero_professionnel", "ORD-SN-1001"), ("email", "a.diallo@sigh-demo.test")]
)
def test_unicite(client, connecter, champ, valeur):
    r = client.post("/api/medecins", json=medecin(**{champ: valeur}), headers=connecter("admin"))
    assert r.status_code == 409
    assert r.json()["champ"] == champ


@cas("CT-MED-03")
def test_specialite_inexistante_ou_champ_manquant(client, connecter):
    r = client.post("/api/medecins", json=medecin(specialite_id=99), headers=connecter("admin"))
    assert r.status_code == 422 and "spécialité n'existe pas" in r.json()["message"]
    r = client.post("/api/medecins", json=medecin(email=...), headers=connecter("admin"))
    assert r.status_code == 422 and r.json()["details"][0]["champ"] == "email"


@cas("CT-MED-04")
def test_modification_et_reaffectation(client, connecter):
    entetes = connecter("admin")
    avant = client.get("/api/medecins/7", headers=entetes).json()
    r = client.patch("/api/medecins/7", json={"specialite_id": 5, "telephone": "77 400 00 07"}, headers=entetes)
    assert r.status_code == 200
    apres = client.get("/api/medecins/7", headers=entetes).json()
    assert (apres["specialite"], apres["telephone"]) == ("Pédiatrie", "774000007")
    assert apres["numero_professionnel"] == avant["numero_professionnel"]


@cas("CT-MED-05")
def test_liste_par_specialite(client, connecter):
    r = client.get("/api/medecins", params={"specialite_id": 1}, headers=connecter("accueil"))
    assert {m["id"] for m in r.json()} == {2, 7}


@cas("CT-MED-06")
def test_suspension_et_reactivation(client, connecter):
    admin, accueil = connecter("admin"), connecter("accueil")
    rdv = {"patient_id": 4, "medecin_id": 3, "debut": instant(2, 15), "duree_minutes": 30}
    assert client.post("/api/medecins/3/suspendre", headers=admin).json()["statut"] == "suspendu"
    r = client.post("/api/rendez-vous", json=rdv, headers=accueil)
    assert r.status_code == 422 and "suspendu" in r.json()["message"]
    assert client.post("/api/medecins/3/activer", headers=admin).json()["statut"] == "actif"
    assert client.post("/api/rendez-vous", json=rdv, headers=accueil).status_code == 201


@cas("CT-MED-07")
def test_disponibilites(client, connecter):
    r = client.get("/api/medecins/1/disponibilites", params={"jour": jour(1).isoformat()}, headers=connecter("accueil"))
    assert r.json() == [
        {"debut": instant(1, 8), "fin": instant(1, 10)},
        {"debut": instant(1, 11), "fin": instant(1, 18)},
    ]


@cas("CT-MED-08")
def test_droits(client, connecter, sql):
    assert client.post("/api/medecins", json=medecin(), headers=connecter("accueil")).status_code == 403
    assert client.get("/api/medecins", headers=connecter("responsable")).status_code == 403
    assert client.post("/api/medecins/1/suspendre", headers=connecter("accueil")).status_code == 403
    assert sql("SELECT COUNT(*) AS n FROM medecins")[0]["n"] == 10
    assert sql("SELECT statut FROM medecins WHERE id = 1")[0]["statut"] == "actif"
