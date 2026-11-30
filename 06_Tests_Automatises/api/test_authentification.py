"""Module 4 — Authentification et gestion des accès (CT-AUT-01 à CT-AUT-13, partie API et serveur)."""

import os
import re
import subprocess
import sys

import pytest

from outils import MOTS_DE_PASSE, RACINE, instant, nouveau_patient

cas = pytest.mark.cas
MESSAGE_ECHEC = "Identifiant ou mot de passe incorrect, ou compte temporairement verrouillé."


def connexion(client, identifiant, mot_de_passe):
    r = client.post("/api/auth/connexion", json={"identifiant": identifiant, "mot_de_passe": mot_de_passe})
    client.cookies.clear()
    return r


@cas("CT-AUT-01")
@pytest.mark.parametrize(
    "identifiant, role",
    [("admin", "administrateur"), ("dr.diallo", "medecin"), ("accueil", "accueil"), ("responsable", "responsable")],
)
def test_connexion_quatre_profils(client, identifiant, role):
    r = connexion(client, identifiant, MOTS_DE_PASSE[identifiant])
    assert r.status_code == 200
    moi = client.get("/api/auth/moi", headers={"Authorization": f"Bearer {r.json()['jeton']}"})
    assert moi.json()["role"] == role


@cas("CT-AUT-02")
def test_message_echec_identique(client):
    a = connexion(client, "accueil", "MauvaisMotDePasse1")
    b = connexion(client, "inconnu", MOTS_DE_PASSE["accueil"])
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()
    assert a.json()["message"] == MESSAGE_ECHEC
    assert "set-cookie" not in a.headers and "set-cookie" not in b.headers


@cas("CT-AUT-03")
def test_verrouillage(client, horloge):
    for _ in range(4):
        assert connexion(client, "accueil.verrou", "Mauvais2026demo").status_code == 401
    assert connexion(client, "accueil.verrou", MOTS_DE_PASSE["accueil.verrou"]).status_code == 200  # 4 échecs
    for _ in range(5):
        connexion(client, "accueil.verrou", "Mauvais2026demo")
    r = connexion(client, "accueil.verrou", MOTS_DE_PASSE["accueil.verrou"])
    assert r.status_code == 401 and r.json()["message"] == MESSAGE_ECHEC  # verrouillé
    horloge.avancer(14)
    assert connexion(client, "accueil.verrou", MOTS_DE_PASSE["accueil.verrou"]).status_code == 401
    horloge.avancer(2)  # 16 minutes après le verrouillage
    assert connexion(client, "accueil.verrou", MOTS_DE_PASSE["accueil.verrou"]).status_code == 200


@cas("CT-AUT-04")
def test_deconnexion_invalide_le_jeton(client, connecter):
    entetes = connecter("accueil")
    assert client.get("/api/patients", headers=entetes).status_code == 200
    assert client.post("/api/auth/deconnexion", headers=entetes).status_code == 204
    r = client.get("/api/patients", headers=entetes)
    assert r.status_code == 401, f"jeton encore accepté après déconnexion : {r.status_code}"


@cas("CT-AUT-05")
def test_expiration_session(client, connecter, horloge):
    entetes = connecter("accueil")
    horloge.avancer(29)
    assert client.get("/api/patients", headers=entetes).status_code == 200
    horloge.avancer(31)
    r = client.get("/api/patients", headers=entetes)
    assert r.status_code == 401 and "expirée" in r.json()["message"]


@cas("CT-AUT-06")
def test_cookie_et_jeton(client):
    r1 = client.post("/api/auth/connexion", json={"identifiant": "accueil", "mot_de_passe": MOTS_DE_PASSE["accueil"]})
    cookie = r1.headers["set-cookie"]
    client.cookies.clear()
    r2 = connexion(client, "accueil", MOTS_DE_PASSE["accueil"])
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie and "Max-Age=1800" in cookie
    j1, j2 = r1.json()["jeton"], r2.json()["jeton"]
    assert j1 != j2 and len(j1) >= 43 and re.fullmatch(r"[A-Za-z0-9_-]+", j1)


@cas("CT-AUT-07")
def test_changement_mot_de_passe(client, connecter):
    entetes = connecter("dr.sarr")
    url = "/api/auth/mot-de-passe"
    ancien = MOTS_DE_PASSE["dr.sarr"]
    r = client.post(
        url, json={"ancien_mot_de_passe": "Faux2026demo", "nouveau_mot_de_passe": "Nouveau2026demo"}, headers=entetes
    )
    assert r.status_code == 422 and r.json()["champ"] == "ancien_mot_de_passe"
    for faible in ("Court1a", "sansmajuscule1"):
        r = client.post(url, json={"ancien_mot_de_passe": ancien, "nouveau_mot_de_passe": faible}, headers=entetes)
        assert r.status_code == 422 and r.json()["champ"] == "nouveau_mot_de_passe"
    r = client.post(
        url, json={"ancien_mot_de_passe": ancien, "nouveau_mot_de_passe": "Nouveau2026demo"}, headers=entetes
    )
    assert r.status_code == 204
    assert connexion(client, "dr.sarr", ancien).status_code == 401
    assert connexion(client, "dr.sarr", "Nouveau2026demo").status_code == 200


def lire_jeton_reinitialisation(base, identifiant: str) -> str:
    """Dernier jeton de la boîte d'envoi simulée, lu avec l'outil prévu : python -m app.boite_envoi <identifiant>."""
    sortie = subprocess.run(
        [sys.executable, "-m", "app.boite_envoi", identifiant],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=RACINE,
        check=True,
        env={**os.environ, "SIGH_DB": str(base), "PYTHONIOENCODING": "utf-8"},
    ).stdout
    return re.findall(r"Jeton de réinitialisation : (\S+)", sortie)[-1]


@cas("CT-AUT-08")
def test_reinitialisation(client, horloge, base):
    a = client.post("/api/auth/reinitialisation", json={"identifiant": "accueil"})
    b = client.post("/api/auth/reinitialisation", json={"identifiant": "inconnu"})
    assert a.status_code == b.status_code == 202 and a.json() == b.json()
    jeton = lire_jeton_reinitialisation(base, "accueil")
    confirmer = {"jeton": jeton, "nouveau_mot_de_passe": "Reinit2026demo"}
    assert client.post("/api/auth/reinitialisation/confirmer", json=confirmer).status_code == 204
    assert connexion(client, "accueil", "Reinit2026demo").status_code == 200
    r = client.post("/api/auth/reinitialisation/confirmer", json=confirmer)
    assert r.status_code == 422 and "invalide ou expiré" in r.json()["message"]
    client.post("/api/auth/reinitialisation", json={"identifiant": "accueil"})
    jeton = lire_jeton_reinitialisation(base, "accueil")
    horloge.avancer(16)
    r = client.post(
        "/api/auth/reinitialisation/confirmer", json={"jeton": jeton, "nouveau_mot_de_passe": "Autre2026demo"}
    )
    assert r.status_code == 422


@cas("CT-AUT-09")
def test_mots_de_passe_haches(sql):
    lignes = sql("SELECT identifiant, hash_mot_de_passe FROM utilisateurs")
    assert len(lignes) == 6
    empreintes = [ligne["hash_mot_de_passe"] for ligne in lignes]
    assert all(re.fullmatch(r"pbkdf2_sha256\$\d+\$[0-9a-f]+\$[0-9a-f]+", e) for e in empreintes)
    assert len(set(empreintes)) == 6  # sel différent, même pour des mots de passe identiques
    contenu = sql("SELECT group_concat(hash_mot_de_passe) AS tout FROM utilisateurs")[0]["tout"]
    assert not any(mdp in contenu for mdp in MOTS_DE_PASSE.values())


@cas("CT-AUT-10")
@pytest.mark.parametrize("url", ["/api/patients", "/api/dossiers/1", "/api/tableau-de-bord"])
def test_api_sans_authentification(client, url):
    assert client.get(url).status_code == 401


@cas("CT-AUT-10")
@pytest.mark.parametrize("url", ["/tableau-de-bord", "/patients", "/rendez-vous"])
def test_pages_sans_authentification(client, url):
    r = client.get(url, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/connexion"


# Table de décision § 3.2 (techniques_conception.md) : (méthode, adresse, corps) -> code attendu par profil
PATIENT_TABLE = nouveau_patient(nom="Matrice")
MEDECIN_TABLE = {
    "nom": "Ba",
    "prenom": "Awa",
    "numero_professionnel": "ORD-SN-3001",
    "specialite_id": 2,
    "telephone": "774000099",
    "email": "awa.ba@sigh-demo.test",
}
RDV_TABLE = {"patient_id": 6, "medecin_id": 3, "debut": instant(5, 14), "duree_minutes": 30}
ADMISSION_TABLE = {"patient_id": 9, "service_id": 4, "medecin_id": 1, "admission": instant(0, 11)}
MATRICE = [
    # requête                                       admin dr.diallo accueil responsable
    (("GET", "/api/patients", None), (200, 200, 200, 403)),
    (("POST", "/api/patients", PATIENT_TABLE), (201, 403, 201, 403)),
    (("GET", "/api/medecins", None), (200, 200, 200, 403)),
    (("POST", "/api/medecins", MEDECIN_TABLE), (201, 403, 403, 403)),
    (("GET", "/api/rendez-vous", None), (200, 200, 200, 403)),
    (("POST", "/api/rendez-vous", RDV_TABLE), (403, 403, 201, 403)),
    (("GET", "/api/dossiers/1", None), (403, 200, 403, 403)),
    (("GET", "/api/dossiers/3", None), (403, 403, 403, 403)),
    (("GET", "/api/audit", None), (200, 403, 403, 403)),
    (("GET", "/api/hospitalisations", None), (200, 200, 200, 403)),
    (("POST", "/api/hospitalisations", ADMISSION_TABLE), (403, 201, 201, 403)),
    (("GET", "/api/tableau-de-bord", None), (200, 200, 200, 200)),
]
PROFILS = ("admin", "dr.diallo", "accueil", "responsable")


@cas("CT-AUT-11")
@pytest.mark.parametrize(
    "requete, profil, attendu",
    [(req, p, codes[i]) for req, codes in MATRICE for i, p in enumerate(PROFILS)],
    ids=[f"{req[0]} {req[1]} {p}" for req, _ in MATRICE for p in PROFILS],
)
def test_matrice_des_droits(client, connecter, requete, profil, attendu):
    methode, url, corps = requete
    r = client.request(methode, url, json=corps, headers=connecter(profil))
    assert r.status_code == attendu


@cas("CT-AUT-12")
def test_injection_sql(client, connecter, sql):
    assert connexion(client, "admin' OR '1'='1", "x").status_code == 401
    entetes = connecter("accueil")
    r = client.get("/api/patients", params={"q": "' OR 1=1 --"}, headers=entetes)
    assert r.status_code == 200 and r.json() == []
    nom = "Robert'); DROP TABLE patients;--"
    r = client.post("/api/patients", json=nouveau_patient(nom=nom), headers=entetes)
    assert r.status_code == 201 and r.json()["nom"] == nom
    assert sql("SELECT COUNT(*) AS n FROM patients")[0]["n"] == 31


@cas("CT-AUT-13")
def test_xss_echappe(client, connecter):
    script = "<script>alert('xss')</script>"
    r = client.post("/api/patients", json=nouveau_patient(nom=script, prenom="Test"), headers=connecter("accueil"))
    pid = r.json()["id"]
    client.post("/connexion", data={"identifiant": "accueil", "mot_de_passe": MOTS_DE_PASSE["accueil"]})
    for page in ("/patients", f"/patients/{pid}"):
        html = client.get(page).text
        assert script not in html
        assert "&lt;script&gt;" in html
