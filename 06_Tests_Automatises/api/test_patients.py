"""Module 1 — Gestion des patients (CT-PAT-01 à CT-PAT-13)."""

from datetime import timedelta

import pytest

from outils import J, nouveau_patient

cas = pytest.mark.cas


@cas("CT-PAT-01")
def test_creation_nominale(client, connecter):
    r = client.post("/api/patients", json=nouveau_patient(), headers=connecter("accueil"))
    assert r.status_code == 201
    patient = r.json()
    assert isinstance(patient["id"], int)
    assert patient["date_enregistrement"].startswith(J.isoformat())
    assert patient["telephone"] == "772345678"


@cas("CT-PAT-02")
@pytest.mark.parametrize(
    "champ, valeur",
    [("nom", ""), ("contact_urgence", ""), ("sexe", ...), ("sexe", "X")],
    ids=["nom-vide", "contact-vide", "sexe-absent", "sexe-hors-domaine"],
)
def test_champ_obligatoire_ou_hors_domaine(client, connecter, sql, champ, valeur):
    avant = sql("SELECT COUNT(*) AS n FROM patients")[0]["n"]
    r = client.post("/api/patients", json=nouveau_patient(**{champ: valeur}), headers=connecter("accueil"))
    assert r.status_code == 422
    assert champ in [d["champ"] for d in r.json()["details"]]
    assert sql("SELECT COUNT(*) AS n FROM patients")[0]["n"] == avant


@cas("CT-PAT-03")
@pytest.mark.parametrize(
    "telephone, attendu",
    [
        ("771234567", 201),
        ("+221771234567", 201),
        ("33 812 34 56", 201),
        ("12345", 422),
        ("871234567", 422),
        ("7712345678", 422),
        ("abc", 422),
    ],
)
def test_format_telephone(client, connecter, telephone, attendu):
    corps = nouveau_patient(nom=f"Tel{telephone}", telephone=telephone)
    r = client.post("/api/patients", json=corps, headers=connecter("accueil"))
    assert r.status_code == attendu
    if attendu == 422:
        assert r.json()["details"][0]["champ"] == "telephone"


@cas("CT-PAT-04")
@pytest.mark.parametrize(
    "naissance, attendu",
    [
        (J, 201),
        (J + timedelta(days=1), 422),
        (J.replace(year=J.year - 120), 201),
        (J.replace(year=J.year - 120) - timedelta(days=1), 422),
    ],
    ids=["J", "J+1", "J-120ans", "J-120ans-1j"],
)
def test_limites_date_naissance(client, connecter, naissance, attendu):
    corps = nouveau_patient(nom=f"Naiss{naissance}", date_naissance=naissance.isoformat())
    r = client.post("/api/patients", json=corps, headers=connecter("accueil"))
    assert r.status_code == attendu
    if attendu == 422:
        assert r.json()["details"][0]["champ"] == "date_naissance"


@cas("CT-PAT-05")
@pytest.mark.parametrize("email, attendu", [(..., 201), ("fatou@", 422), ("fatou@exemple.test", 201)])
def test_email_facultatif_controle(client, connecter, email, attendu):
    r = client.post("/api/patients", json=nouveau_patient(email=email), headers=connecter("accueil"))
    assert r.status_code == attendu
    if attendu == 422:
        assert r.json()["details"][0]["champ"] == "email"


@cas("CT-PAT-06")
def test_doublon_exact(client, connecter, sql):
    corps = nouveau_patient(nom="Diop", prenom="Astou", date_naissance="2002-11-11")
    r = client.post("/api/patients", json=corps, headers=connecter("accueil"))
    assert r.status_code == 409
    assert "doublon" in r.json()["message"]
    assert sql("SELECT COUNT(*) AS n FROM patients WHERE nom = 'Diop' AND prenom = 'Astou'")[0]["n"] == 2


@cas("CT-PAT-07")
@pytest.mark.parametrize(
    "nom, prenom, naissance",
    [("DIOP", "astou", "2002-11-11"), ("Toure", "Abdoulaye", "1948-05-11")],
    ids=["casse", "accents"],
)
def test_doublon_casse_accents(client, connecter, nom, prenom, naissance):
    corps = nouveau_patient(nom=nom, prenom=prenom, date_naissance=naissance)
    r = client.post("/api/patients", json=corps, headers=connecter("accueil"))
    assert r.status_code == 409, f"doublon accepté : {r.status_code}"


@cas("CT-PAT-08")
def test_modification_sans_alterer_identifiant(client, connecter):
    entetes = connecter("accueil")
    avant = client.get("/api/patients/4", headers=entetes).json()
    r = client.patch("/api/patients/4", json={"telephone": "76 555 44 33"}, headers=entetes)
    assert r.status_code == 200
    apres = r.json()
    assert apres["telephone"] == "765554433"
    assert (apres["id"], apres["date_enregistrement"]) == (4, avant["date_enregistrement"])
    # l'identifiant et la date d'enregistrement ne font pas partie des champs modifiables
    assert client.patch("/api/patients/4", json={"id": 99}, headers=entetes).status_code == 422
    assert (
        client.patch("/api/patients/4", json={"date_enregistrement": "2020-01-01"}, headers=entetes).status_code == 422
    )


@cas("CT-PAT-09")
@pytest.mark.parametrize(
    "terme, attendu, exact",
    [
        ("diop", {1, 14, 20, 25}, True),
        ("DIOP", {1, 14, 20, 25}, True),
        ("14", {14}, False),
        ("7671", {14}, True),
        ("toure", {19}, True),
    ],
)
def test_recherche(client, connecter, terme, attendu, exact):
    r = client.get("/api/patients", params={"q": terme}, headers=connecter("accueil"))
    trouves = {p["id"] for p in r.json()}
    assert trouves == attendu if exact else attendu <= trouves


@cas("CT-PAT-10")
def test_archivage(client, connecter):
    entetes = connecter("accueil")
    assert client.post("/api/patients/5/archiver", headers=entetes).json()["archive"] == 1
    assert 5 not in {p["id"] for p in client.get("/api/patients", headers=entetes).json()}
    assert 5 in {p["id"] for p in client.get("/api/patients", params={"archives": True}, headers=entetes).json()}
    assert len(client.get("/api/patients/5/historique", headers=entetes).json()["consultations"]) == 1
    rdv = {"patient_id": 5, "medecin_id": 2, "debut": f"{J + timedelta(days=2)}T11:00", "duree_minutes": 30}
    r = client.post("/api/rendez-vous", json=rdv, headers=entetes)
    assert r.status_code == 422 and "archivé" in r.json()["message"]


@cas("CT-PAT-11")
def test_suppression(client, connecter):
    assert client.delete("/api/patients/1", headers=connecter("admin")).status_code == 409
    nouveau = client.post("/api/patients", json=nouveau_patient(), headers=connecter("accueil")).json()
    assert client.delete(f"/api/patients/{nouveau['id']}", headers=connecter("accueil")).status_code == 403
    assert client.delete(f"/api/patients/{nouveau['id']}", headers=connecter("admin")).status_code == 204
    assert client.get(f"/api/patients/{nouveau['id']}", headers=connecter("admin")).status_code == 404


@cas("CT-PAT-12")
def test_fiche_et_historique(client, connecter):
    entetes = connecter("accueil")
    fiche = client.get("/api/patients/3", headers=entetes).json()
    assert (fiche["nom"], fiche["prenom"]) == ("Sy", "Babacar")
    historique = client.get("/api/patients/3/historique", headers=entetes).json()
    assert [(c["medecin"], c["statut"], c["debut"][:10]) for c in historique["consultations"]] == [
        ("Sarr Mamadou", "effectue", (J - timedelta(days=12)).isoformat())
    ]
    assert [(h["statut"], h["admission"][:10]) for h in historique["hospitalisations"]] == [
        ("en_cours", (J - timedelta(days=4)).isoformat())
    ]


@cas("CT-PAT-13")
def test_acces_non_autorise(client, connecter):
    assert client.get("/api/patients", headers=connecter("responsable")).status_code == 403
    assert client.get("/api/patients/1", headers=connecter("dr.sarr")).status_code == 403
