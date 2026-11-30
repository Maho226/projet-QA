"""Tests d'interface (Playwright) : connexion, patients, rendez-vous, tableau de bord, compatibilité, fiabilité.

Chaque test enregistre ses captures d'écran dans 05_Execution_Preuves/captures/<navigateur>/.
"""

import re

import pytest
from playwright.sync_api import Error as ErreurPlaywright
from playwright.sync_api import expect

from outils import MOTS_DE_PASSE, jour

pytestmark = pytest.mark.ui
cas = pytest.mark.cas


def remplir_patient(page, **valeurs):
    donnees = {
        "nom": "Ndour",
        "prenom": "Fatou",
        "date-naissance": "1985-03-14",
        "adresse": "12 rue 5, Médina, Dakar",
        "telephone": "77 234 56 78",
        "email": "fatou.ndour@exemple.test",
        "contact-urgence": "Awa Ndour (sœur) 771112233",
    }
    donnees.update(valeurs)
    for champ, valeur in donnees.items():
        page.get_by_test_id(champ).fill(valeur)
    page.get_by_test_id("sexe").select_option(valeurs.get("sexe", "F"))


def planifier(page, adresse, patient, medecin, date, heure, duree="30", motif=""):
    page.goto(f"{adresse}/rendez-vous/nouveau")
    page.get_by_test_id("patient").select_option(str(patient))
    page.get_by_test_id("medecin").select_option(str(medecin))
    page.get_by_test_id("date").fill(date)
    page.get_by_test_id("heure").fill(heure)
    page.get_by_test_id("duree").fill(duree)
    page.get_by_test_id("motif").fill(motif)
    page.get_by_test_id("planifier").click()


# ------------------------------------------------------------------ authentification
@cas("CT-AUT-01")
@pytest.mark.parametrize(
    "identifiant, libelle, menu_patients",
    [
        ("admin", "Administrateur", True),
        ("dr.diallo", "Médecin", True),
        ("accueil", "Agent d'accueil", True),
        ("responsable", "Responsable hospitalier", False),
    ],
    ids=["admin", "dr.diallo", "accueil", "responsable"],
)
def test_connexion_quatre_profils(page, se_connecter, capture, identifiant, libelle, menu_patients):
    se_connecter(identifiant)
    expect(page).to_have_url(re.compile(r"/tableau-de-bord$"))
    expect(page.get_by_test_id("utilisateur")).to_have_text(f"{identifiant} · {libelle}")
    expect(page.get_by_role("link", name="Patients")).to_have_count(1 if menu_patients else 0)
    capture(f"CT-AUT-01_tableau_de_bord_{identifiant}")


@cas("CT-AUT-02")
@pytest.mark.parametrize(
    "identifiant, mot_de_passe",
    [("accueil", "Mauvais2026demo"), ("inconnu", "Accueil2026demo")],
    ids=["identifiant-existant", "identifiant-inconnu"],
)
def test_message_echec_identique(page, se_connecter, capture, identifiant, mot_de_passe):
    se_connecter(identifiant, mot_de_passe)
    expect(page.get_by_test_id("erreur-connexion")).to_have_text(
        "Identifiant ou mot de passe incorrect, ou compte temporairement verrouillé."
    )
    capture(f"CT-AUT-02_echec_{identifiant}")


@cas("CT-AUT-04")
def test_deconnexion_et_retour_arriere(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients")
    page.get_by_test_id("deconnexion").click()
    expect(page).to_have_url(re.compile(r"/connexion$"))
    page.go_back()
    page.reload()
    expect(page).to_have_url(re.compile(r"/connexion$"))
    capture("CT-AUT-04_retour_arriere_apres_deconnexion")


@cas("CT-AUT-06")
def test_cookie_protege(page, adresse, context):
    """Attributs du cookie tels qu'envoyés par le serveur, puis effet HttpOnly vérifié dans la page.

    WebKit (Playwright) ne fournit ni l'en-tête Set-Cookie dans ses réponses, ni SameSite dans son magasin de
    cookies sous Windows : la réponse de connexion est donc relayée par Playwright (route.fetch), qui lit
    l'en-tête avant de le transmettre tel quel au navigateur.
    """
    entetes = []

    def relayer(route):
        reponse = route.fetch(max_redirects=0)
        entetes.extend(h["value"] for h in reponse.headers_array if h["name"].lower() == "set-cookie")
        route.fulfill(response=reponse)

    page.route(
        lambda url: url.endswith("/connexion"),
        lambda route: relayer(route) if route.request.method == "POST" else route.continue_(),
    )
    page.goto(f"{adresse}/connexion")
    page.get_by_test_id("identifiant").fill("accueil")
    page.get_by_test_id("mot-de-passe").fill(MOTS_DE_PASSE["accueil"])
    page.get_by_test_id("se-connecter").click()
    page.wait_for_url(re.compile(r"/tableau-de-bord$"))
    assert len(entetes) == 1 and entetes[0].startswith("sigh_session=")
    attributs = {a.strip().split("=")[0].lower(): a.strip() for a in entetes[0].split(";")[1:]}
    assert "httponly" in attributs and attributs["samesite"].lower() == "samesite=lax"
    assert attributs["max-age"] == "Max-Age=1800"
    assert any(c["name"] == "sigh_session" and c["httpOnly"] for c in context.cookies())
    assert "sigh_session" not in page.evaluate("document.cookie")


@cas("CT-AUT-10")
@pytest.mark.parametrize("chemin", ["/tableau-de-bord", "/patients", "/rendez-vous"])
def test_acces_sans_authentification(page, adresse, chemin):
    page.goto(f"{adresse}{chemin}")
    expect(page).to_have_url(re.compile(r"/connexion$"))


@cas("CT-AUT-13")
def test_xss_neutralise(page, se_connecter, adresse, capture):
    alertes = []
    page.on("dialog", lambda d: (alertes.append(d.message), d.dismiss()))
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/nouveau")
    remplir_patient(page, nom="<script>alert('xss')</script>", prenom="Test")
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("nom-patient")).to_contain_text("<script>alert('xss')</script>")
    page.goto(f"{adresse}/patients")
    assert alertes == []
    capture("CT-AUT-13_xss_affiche_litteralement")


# ------------------------------------------------------------------ patients
@cas("CT-PAT-01")
def test_creation_patient(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients")
    page.get_by_test_id("nouveau-patient").click()
    remplir_patient(page)
    capture("CT-PAT-01_formulaire_rempli")
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("message")).to_have_text("Patient enregistré.")
    expect(page.get_by_test_id("id-patient")).to_have_text(re.compile(r"\d+"))
    capture("CT-PAT-01_fiche_creee")


@cas("CT-PAT-02")
def test_champ_obligatoire_vide(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/nouveau")
    remplir_patient(page, nom="")
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("erreurs")).to_contain_text("nom : ne doit pas être vide")
    capture("CT-PAT-02_nom_vide")


@cas("CT-PAT-06")
def test_doublon_exact(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/nouveau")
    remplir_patient(page, nom="Diop", prenom="Astou", **{"date-naissance": "2002-11-11"})
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("erreurs")).to_contain_text("existe déjà (doublon)")
    capture("CT-PAT-06_doublon_refuse")


@cas("CT-PAT-08")
def test_modification_patient(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/4")
    page.get_by_test_id("modifier").click()
    page.get_by_test_id("telephone").fill("76 555 44 33")
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("message")).to_have_text("Modifications enregistrées.")
    expect(page.get_by_test_id("fiche-patient")).to_contain_text("765554433")
    expect(page.get_by_test_id("id-patient")).to_have_text("4")
    capture("CT-PAT-08_modification")


@cas("CT-PAT-09")
def test_recherche(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients")
    page.get_by_test_id("recherche").fill("diop")
    page.get_by_test_id("rechercher").click()
    expect(page.get_by_test_id("nombre-resultats")).to_have_text("4 patient(s)")
    capture("CT-PAT-09_recherche_diop")


@cas("CT-PAT-10")
def test_archivage(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/5")
    page.get_by_test_id("archiver").click()
    expect(page.get_by_test_id("archive")).to_be_visible()
    capture("CT-PAT-10_patient_archive")
    page.goto(f"{adresse}/patients")
    expect(page.locator('[data-testid="liste-patients"] a[href="/patients/5"]')).to_have_count(0)


@cas("CT-PAT-12")
def test_fiche_et_historique(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/3")
    expect(page.get_by_test_id("historique-consultations")).to_contain_text("Sarr Mamadou")
    expect(page.get_by_test_id("historique-hospitalisations")).to_contain_text("en_cours")
    capture("CT-PAT-12_fiche_patient_3")


@cas("CT-PAT-13")
def test_responsable_sans_acces_patients(page, se_connecter, adresse, capture):
    se_connecter("responsable")
    page.goto(f"{adresse}/patients")
    expect(page.get_by_test_id("code-erreur")).to_have_text("Erreur 403")
    capture("CT-PAT-13_responsable_403")


# ------------------------------------------------------------------ rendez-vous
@cas("CT-RDV-01")
def test_planification(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    planifier(page, adresse, 2, 2, jour(2).isoformat(), "10:00", motif="Contrôle")
    expect(page.get_by_test_id("message")).to_have_text("Rendez-vous planifié.")
    expect(page.get_by_test_id("liste-rdv")).to_contain_text("10:00")
    capture("CT-RDV-01_rendez_vous_planifie")


@cas("CT-RDV-08")
def test_chevauchement_commence_avant(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    planifier(page, adresse, 2, 1, jour(1).isoformat(), "09:45")
    capture("CT-RDV-08_resultat_09h45")
    expect(page.get_by_test_id("erreurs")).to_contain_text("Le médecin a déjà un rendez-vous sur ce créneau.")


@cas("CT-RDV-10")
def test_report(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/rendez-vous?jour={jour(1).isoformat()}")
    page.get_by_test_id("reporter-15").click()
    page.get_by_test_id("date").fill(jour(-1).isoformat())
    page.get_by_test_id("heure").fill("10:00")
    page.get_by_test_id("confirmer-report").click()
    expect(page.get_by_test_id("erreurs")).to_contain_text("futur")
    capture("CT-RDV-10_report_dans_le_passe_refuse")
    page.get_by_test_id("date").fill(jour(2).isoformat())
    page.get_by_test_id("heure").fill("16:00")
    page.get_by_test_id("confirmer-report").click()
    expect(page.get_by_test_id("message")).to_have_text("Rendez-vous reporté.")
    expect(page.get_by_test_id("rdv-15")).to_contain_text("16:45")
    capture("CT-RDV-10_rendez_vous_reporte")


@cas("CT-RDV-11")
def test_annulation(page, se_connecter, adresse, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/rendez-vous?jour={jour(2).isoformat()}")
    page.get_by_test_id("annuler-16").click()
    expect(page.get_by_test_id("message")).to_have_text("Rendez-vous annulé.")
    page.goto(f"{adresse}/rendez-vous?jour={jour(2).isoformat()}")
    expect(page.get_by_test_id("rdv-16")).to_have_count(0)
    planifier(page, adresse, 3, 4, jour(2).isoformat(), "09:00")
    expect(page.get_by_test_id("message")).to_have_text("Rendez-vous planifié.")
    capture("CT-RDV-11_creneau_libere")


# ------------------------------------------------------------------ tableau de bord
@pytest.mark.parametrize(
    "testid, attendu",
    [
        pytest.param("total-patients", "28", marks=cas("CT-TDB-01"), id="total-patients"),
        pytest.param("medecins-actifs", "9", marks=cas("CT-TDB-02"), id="medecins-actifs"),
        pytest.param("rdv-du-jour", "3", marks=cas("CT-TDB-03"), id="rdv-du-jour"),
        pytest.param("statistiques", "Médecine générale3", marks=cas("CT-TDB-05"), id="statistiques"),
    ],
)
def test_tableau_de_bord_responsable(page, se_connecter, capture, testid, attendu):
    se_connecter("responsable")
    capture(f"CT-TDB_tableau_de_bord_responsable_{testid}")
    expect(page.get_by_test_id(testid)).to_contain_text(attendu)


@cas("CT-TDB-06")
def test_filtre_periode_invalide(page, se_connecter, capture):
    se_connecter("responsable")
    page.get_by_test_id("debut").fill(jour(0).isoformat())
    page.get_by_test_id("fin").fill(jour(-1).isoformat())
    page.get_by_test_id("filtrer").click()
    expect(page.get_by_test_id("erreur-periode")).to_have_text("La date de début doit précéder la date de fin.")
    capture("CT-TDB-06_periode_invalide")


# ------------------------------------------------------------------ compatibilité
def test_parcours_principal(page, se_connecter, adresse, capture, request):
    """CT-NF-04 (moteurs Chromium, Firefox, WebKit) ou CT-NF-05 (navigateurs installés Chrome, Edge)."""
    canal = request.config.getoption("--browser-channel")
    request.node.add_marker(pytest.mark.cas("CT-NF-05" if canal else "CT-NF-04"))
    identifiant = "CT-NF-05" if canal else "CT-NF-04"
    se_connecter("accueil")
    expect(page.get_by_test_id("total-patients")).to_have_text("28")
    page.goto(f"{adresse}/patients/nouveau")
    remplir_patient(page, nom="Parcours")
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("message")).to_have_text("Patient enregistré.")
    planifier(page, adresse, 2, 3, jour(3).isoformat(), "15:00")
    expect(page.get_by_test_id("message")).to_have_text("Rendez-vous planifié.")
    capture(f"{identifiant}_parcours_rendez_vous")
    page.get_by_test_id("deconnexion").click()
    expect(page).to_have_url(re.compile(r"/connexion$"))


@cas("CT-NF-06")
@pytest.mark.parametrize("largeur, hauteur", [(1920, 1080), (1366, 768), (768, 1024), (390, 844)], ids=str)
def test_tailles_ecran(page, se_connecter, adresse, capture, largeur, hauteur):
    page.set_viewport_size({"width": largeur, "height": hauteur})
    se_connecter("accueil")
    debordements = {}
    for nom, chemin in [
        ("tableau_de_bord", "/tableau-de-bord"),
        ("patients", "/patients"),
        ("fiche_patient", "/patients/3"),
        ("rendez_vous", "/rendez-vous"),
        ("formulaire_rdv", "/rendez-vous/nouveau"),
    ]:
        page.goto(f"{adresse}{chemin}")
        capture(f"CT-NF-06_{largeur}px_{nom}", pleine_page=False)
        largeur_document = page.evaluate("document.documentElement.scrollWidth")
        if largeur_document > largeur:
            debordements[nom] = largeur_document
    assert debordements == {}, f"pages plus larges que l'écran de {largeur} px : {debordements}"


# ------------------------------------------------------------------ fiabilité
@cas("CT-NF-09")
def test_coupure_reseau_pendant_saisie(page, se_connecter, adresse, context, capture):
    se_connecter("accueil")
    page.goto(f"{adresse}/patients/nouveau")
    remplir_patient(page, nom="Hors-ligne")
    context.set_offline(True)
    with pytest.raises(ErreurPlaywright):
        page.get_by_test_id("enregistrer").click()
        page.wait_for_url(re.compile(r"/patients/\d+"), timeout=3000)
    context.set_offline(False)
    page.goto(f"{adresse}/patients?q=Hors-ligne")
    expect(page.get_by_test_id("nombre-resultats")).to_have_text("0 patient(s)")
    page.goto(f"{adresse}/patients/nouveau")
    remplir_patient(page, nom="Hors-ligne")
    page.get_by_test_id("enregistrer").click()
    expect(page.get_by_test_id("message")).to_have_text("Patient enregistré.")
    page.goto(f"{adresse}/patients?q=Hors-ligne")
    expect(page.get_by_test_id("nombre-resultats")).to_have_text("1 patient(s)")
    capture("CT-NF-09_patient_cree_une_seule_fois")
