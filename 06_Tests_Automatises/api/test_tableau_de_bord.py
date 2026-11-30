"""Module 7 — Tableau de bord (CT-TDB-01 à CT-TDB-08).

Oracle : chaque indicateur est comparé à une requête SQL de contrôle écrite indépendamment de l'application.
"""

import re
from datetime import timedelta

import pytest

from outils import MIDI, MOTS_DE_PASSE, J

cas = pytest.mark.cas


def indicateurs(client, connecter, profil="responsable", **periode):
    r = client.get("/api/tableau-de-bord", params=periode, headers=connecter(profil))
    assert r.status_code == 200, r.text
    return r.json()["indicateurs"]


def page_tableau_de_bord(client, profil="responsable", **periode):
    client.post("/connexion", data={"identifiant": profil, "mot_de_passe": MOTS_DE_PASSE[profil]})
    html = client.get("/tableau-de-bord", params=periode).text
    client.cookies.clear()
    return html


def valeur(html, testid):
    return int(re.search(rf'data-testid="{testid}">(\d+)<', html).group(1))


@cas("CT-TDB-01")
def test_total_patients(client, connecter, sql):
    attendu = sql("SELECT COUNT(*) AS n FROM patients WHERE archive = 0")[0]["n"]
    assert attendu == 28
    assert indicateurs(client, connecter)["total_patients"] == attendu
    assert valeur(page_tableau_de_bord(client), "total-patients") == attendu


@cas("CT-TDB-02")
def test_medecins_actifs(client, connecter, sql):
    attendu = sql("SELECT COUNT(*) AS n FROM medecins WHERE statut = 'actif'")[0]["n"]
    assert attendu == 9
    assert indicateurs(client, connecter)["medecins_actifs"] == attendu
    assert valeur(page_tableau_de_bord(client), "medecins-actifs") == attendu


@cas("CT-TDB-03")
def test_rendez_vous_du_jour_sans_annules(client, connecter, sql):
    attendu = sql("SELECT COUNT(*) AS n FROM rendez_vous WHERE date(debut) = ? AND statut != 'annule'", J.isoformat())[
        0
    ]["n"]
    assert attendu == 3
    obtenu = indicateurs(client, connecter)["rendez_vous_du_jour"]
    assert obtenu == attendu, f"indicateur {obtenu}, base {attendu}"
    assert valeur(page_tableau_de_bord(client), "rdv-du-jour") == attendu


@cas("CT-TDB-04")
def test_hospitalisations_en_cours_apres_sortie(client, connecter, sql):
    requete = "SELECT COUNT(*) AS n FROM hospitalisations WHERE statut = 'en_cours'"
    assert indicateurs(client, connecter)["hospitalisations_en_cours"] == sql(requete)[0]["n"] == 4
    client.post("/api/hospitalisations/9/sortie", json={"sortie": MIDI.isoformat()}, headers=connecter("accueil"))
    assert indicateurs(client, connecter)["hospitalisations_en_cours"] == sql(requete)[0]["n"] == 3


@cas("CT-TDB-05")
def test_consultations_par_specialite(client, connecter, sql):
    lignes = sql(
        "SELECT s.libelle, COUNT(r.id) AS n FROM specialites s LEFT JOIN medecins m ON m.specialite_id = s.id "
        "LEFT JOIN rendez_vous r ON r.medecin_id = m.id AND r.statut = 'effectue' "
        "AND date(r.debut) BETWEEN ? AND ? GROUP BY s.id",
        (J - timedelta(days=30)).isoformat(),
        J.isoformat(),
    )
    attendu = {ligne["libelle"]: ligne["n"] for ligne in lignes}
    assert attendu == {
        "Cardiologie": 2,
        "Chirurgie générale": 1,
        "Gynécologie-obstétrique": 1,
        "Médecine générale": 3,
        "Pédiatrie": 1,
    }
    assert indicateurs(client, connecter)["consultations_par_specialite"] == attendu


@cas("CT-TDB-06")
def test_filtre_periode(client, connecter):
    j12 = (J - timedelta(days=12)).isoformat()
    un_jour = indicateurs(client, connecter, debut=j12, fin=j12)["consultations_par_specialite"]
    assert un_jour == {
        "Cardiologie": 1,
        "Chirurgie générale": 0,
        "Gynécologie-obstétrique": 0,
        "Médecine générale": 0,
        "Pédiatrie": 0,
    }
    r = client.get(
        "/api/tableau-de-bord",
        params={"debut": J.isoformat(), "fin": (J - timedelta(days=1)).isoformat()},
        headers=connecter("responsable"),
    )
    assert r.status_code == 422 and r.json()["message"] == "La date de début doit précéder la date de fin."
    html = page_tableau_de_bord(client, debut=J.isoformat(), fin=(J - timedelta(days=1)).isoformat())
    assert "La date de début doit précéder la date de fin." in html
    futur = indicateurs(
        client, connecter, debut=(J + timedelta(days=1)).isoformat(), fin=(J + timedelta(days=30)).isoformat()
    )["consultations_par_specialite"]
    assert set(futur.values()) == {0}


@cas("CT-TDB-07")
@pytest.mark.parametrize(
    "profil, cles",
    [
        (
            "admin",
            {
                "total_patients",
                "medecins_actifs",
                "rendez_vous_du_jour",
                "hospitalisations_en_cours",
                "consultations_par_specialite",
            },
        ),
        (
            "responsable",
            {
                "total_patients",
                "medecins_actifs",
                "rendez_vous_du_jour",
                "hospitalisations_en_cours",
                "consultations_par_specialite",
            },
        ),
        ("accueil", {"total_patients", "rendez_vous_du_jour", "hospitalisations_en_cours"}),
        ("dr.diallo", {"rendez_vous_du_jour", "hospitalisations_en_cours", "consultations_par_specialite"}),
    ],
)
def test_indicateurs_par_profil(client, connecter, sql, profil, cles):
    obtenus = indicateurs(client, connecter, profil)
    assert set(obtenus) == cles
    if profil == "dr.diallo":
        assert (
            obtenus["hospitalisations_en_cours"]
            == sql("SELECT COUNT(*) AS n FROM hospitalisations WHERE statut = 'en_cours' AND medecin_id = 1")[0]["n"]
        )


@cas("CT-TDB-08")
def test_responsable_donnees_agregees(client, connecter, sql):
    reponse = client.get("/api/tableau-de-bord", headers=connecter("responsable")).text
    html = page_tableau_de_bord(client)
    noms = {p["nom"] for p in sql("SELECT nom FROM patients")}
    telephones = {p["telephone"] for p in sql("SELECT telephone FROM patients")}
    for contenu in (reponse, html):
        assert not any(t in contenu for t in telephones)
        assert not any(re.search(rf"\b{re.escape(n)}\b", contenu) for n in noms)
        assert "[FICTIF]" not in contenu
