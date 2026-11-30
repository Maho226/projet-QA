"""Génère la base de test de SIGH-Démo avec des données ENTIÈREMENT FICTIVES (hypothèse H10).

Usage : python 04_Jeux_Donnees/generer_donnees.py [--base sigh.db] [--exporter]

- graine fixe (2026) : mêmes données à chaque génération ;
- dates calculées à partir du jour de génération (J), pour disposer de rendez-vous « du jour »,
  passés (consultations) et futurs ;
- --exporter écrit aussi les tables en CSV dans 04_Jeux_Donnees/csv/ (pièce du dossier).
Les noms sont des combinaisons aléatoires de prénoms et de noms courants : toute ressemblance
avec une personne réelle est fortuite.
"""

import argparse
import csv
import random
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from app import regles  # noqa: E402
from app.db import connecter, creer_schema  # noqa: E402

GRAINE = 2026

SPECIALITES = ["Cardiologie", "Chirurgie générale", "Gynécologie-obstétrique", "Médecine générale", "Pédiatrie"]
SERVICES = ["Cardiologie", "Chirurgie", "Maternité", "Médecine interne", "Pédiatrie", "Urgences"]
NOMS = [
    "Diop",
    "Ndiaye",
    "Fall",
    "Sow",
    "Ba",
    "Sarr",
    "Faye",
    "Gueye",
    "Diallo",
    "Mbaye",
    "Cissé",
    "Seck",
    "Kane",
    "Thiam",
    "Niang",
    "Dieng",
    "Camara",
    "Sy",
    "Touré",
    "Mendy",
]
PRENOMS_F = ["Awa", "Fatou", "Aminata", "Mariama", "Khady", "Ndèye", "Coumba", "Astou", "Bineta", "Rokhaya"]
PRENOMS_M = ["Moussa", "Ibrahima", "Cheikh", "Ousmane", "Abdoulaye", "Mamadou", "Modou", "Pape", "Alioune", "Babacar"]
QUARTIERS = [
    "Médina",
    "Grand Yoff",
    "Parcelles Assainies",
    "Pikine",
    "Guédiawaye",
    "Ouakam",
    "Yoff",
    "HLM",
    "Liberté 6",
    "Sicap Baobab",
]

# Comptes de démonstration (mots de passe conformes à RG-AUT-04, sans usage hors de l'environnement de test)
COMPTES = [
    ("admin", "Admin2026demo", "administrateur", None),
    ("dr.diallo", "Medecin2026demo", "medecin", 1),
    ("dr.sarr", "Medecin2026demo", "medecin", 2),
    ("accueil", "Accueil2026demo", "accueil", None),
    ("responsable", "Respons2026demo", "responsable", None),
    ("accueil.verrou", "Verrou2026demo", "accueil", None),
]


def _telephone(rng: random.Random) -> str:
    return f"7{rng.choice('05678')}{rng.randint(0, 9_999_999):07d}"


def generer(chemin_base: str, jour: date | None = None) -> dict:
    """Crée (ou recrée) la base de test ; renvoie un résumé des volumes."""
    rng = random.Random(GRAINE)
    j = jour or date.today()
    Path(chemin_base).unlink(missing_ok=True)
    db = connecter(chemin_base)
    creer_schema(db)
    db.execute("BEGIN")

    db.executemany("INSERT INTO specialites (id, libelle) VALUES (?, ?)", list(enumerate(SPECIALITES, 1)))
    db.executemany("INSERT INTO services (id, libelle) VALUES (?, ?)", list(enumerate(SERVICES, 1)))

    # ---------------------------------------------------------- 10 médecins (le n° 10 est suspendu)
    medecins = [
        (1, "Diallo", "Aïssatou", 4),
        (2, "Sarr", "Mamadou", 1),
        (3, "Ndiaye", "Khadija", 5),
        (4, "Fall", "Ibrahima", 3),
        (5, "Sow", "Mariama", 2),
        (6, "Gueye", "Ousmane", 4),
        (7, "Kane", "Bineta", 1),
        (8, "Thiam", "Cheikh", 5),
        (9, "Mbaye", "Coumba", 3),
        (10, "Cissé", "Pape", 2),
    ]
    for mid, nom, prenom, spec in medecins:
        db.execute(
            "INSERT INTO medecins (id, nom, prenom, numero_professionnel, specialite_id, telephone, email, statut) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                mid,
                nom,
                prenom,
                f"ORD-SN-{1000 + mid}",
                spec,
                _telephone(rng),
                f"{prenom[0].lower()}.{regles.sans_accents(nom)}@sigh-demo.test",
                "suspendu" if mid == 10 else "actif",
            ),
        )

    # ---------------------------------------------------------- 30 patients (les n° 29 et 30 sont archivés)
    vus = set()
    pid = 0
    while pid < 30:
        sexe = rng.choice("FM")
        prenom = rng.choice(PRENOMS_F if sexe == "F" else PRENOMS_M)
        nom = rng.choice(NOMS)
        naissance = date(rng.randint(1940, 2022), rng.randint(1, 12), rng.randint(1, 28))
        if (nom, prenom, naissance) in vus:
            continue
        vus.add((nom, prenom, naissance))
        pid += 1
        lien = rng.choice(["conjoint", "parent", "enfant", "frère", "sœur"])
        contact = f"{rng.choice(PRENOMS_F + PRENOMS_M)} {nom} ({lien}) {_telephone(rng)}"
        db.execute(
            "INSERT INTO patients (id, nom, prenom, date_naissance, sexe, adresse, telephone, email, contact_urgence, "
            "date_enregistrement, archive) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                pid,
                nom,
                prenom,
                naissance.isoformat(),
                sexe,
                f"{rng.randint(1, 250)} rue {rng.randint(1, 40)}, {rng.choice(QUARTIERS)}, Dakar",
                _telephone(rng),
                f"{regles.sans_accents(prenom)}.{regles.sans_accents(nom)}{pid}@exemple.test" if pid % 3 else None,
                contact,
                datetime.combine(j - timedelta(days=rng.randint(40, 900)), time(9)).isoformat(),
                1 if pid >= 29 else 0,
            ),
        )

    # ---------------------------------------------------------- 20 rendez-vous
    def rdv(rid, patient, medecin, jour_rdv, heure, minute, duree, statut, motif):
        debut = datetime.combine(jour_rdv, time(heure, minute))
        db.execute(
            "INSERT INTO rendez_vous (id, patient_id, medecin_id, debut, fin, motif, statut, motif_annulation) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                rid,
                patient,
                medecin,
                debut.isoformat(),
                (debut + timedelta(minutes=duree)).isoformat(),
                motif,
                statut,
                "Indisponibilité du patient" if statut == "annule" else None,
            ),
        )

    passes = [  # consultations effectuées (statistiques du tableau de bord)
        (1, 1, 1, 20, 9, 0),
        (2, 2, 1, 15, 10, 0),
        (3, 3, 2, 12, 9, 30),
        (4, 4, 3, 10, 11, 0),
        (5, 5, 4, 8, 14, 0),
        (6, 6, 5, 6, 15, 0),
        (7, 7, 2, 5, 8, 30),
        (8, 8, 6, 3, 16, 0),
    ]
    for rid, patient, medecin, il_y_a, h, mn in passes:
        rdv(rid, patient, medecin, j - timedelta(days=il_y_a), h, mn, 30, "effectue", "Consultation")
    # rendez-vous du jour : 3 planifiés + 1 annulé (n° 12)
    rdv(9, 9, 1, j, 8, 0, 30, "planifie", "Consultation de suivi")
    rdv(10, 10, 2, j, 9, 0, 30, "planifie", "Bilan cardiaque")
    rdv(11, 11, 3, j, 10, 0, 30, "planifie", "Vaccination")
    rdv(12, 12, 1, j, 11, 0, 30, "annule", "Consultation")
    # rendez-vous futurs, dont deux créneaux de référence pour les tests de chevauchement (n° 13 et 14)
    demain = j + timedelta(days=1)
    rdv(13, 13, 1, demain, 10, 0, 30, "planifie", "Créneau de référence (chevauchement)")
    rdv(14, 14, 1, demain, 10, 30, 30, "planifie", "Créneau consécutif")
    rdv(15, 15, 2, demain, 14, 0, 45, "planifie", "Consultation")
    rdv(16, 16, 4, j + timedelta(days=2), 9, 0, 30, "planifie", "Suivi de grossesse")
    rdv(17, 17, 5, j + timedelta(days=3), 11, 0, 60, "planifie", "Avis chirurgical")
    rdv(18, 1, 1, j + timedelta(days=7), 15, 0, 30, "planifie", "Contrôle")
    rdv(19, 18, 6, j + timedelta(days=5), 16, 0, 30, "annule", "Consultation")
    rdv(20, 19, 7, j + timedelta(days=4), 8, 30, 30, "planifie", "Consultation")

    # ---------------------------------------------------------- 10 dossiers médicaux (patients des médecins 1 à 6)
    antecedents = [
        "Hypertension artérielle traitée.",
        "Asthme depuis l'enfance.",
        "Diabète de type 2.",
        "Aucun antécédent notable.",
        "Allergie à la pénicilline.",
        "Appendicectomie en 2015.",
        "Drépanocytose.",
        "Paludisme récidivant.",
        "Insuffisance cardiaque.",
        "Grossesse en cours, deuxième trimestre.",
    ]
    for numero, (patient, medecin) in enumerate(
        [(1, 1), (2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 2), (8, 6), (9, 1), (10, 2)], start=1
    ):
        utilisateur = 2 if medecin == 1 else 3 if medecin == 2 else 2
        db.execute(
            "INSERT INTO dossiers (id, patient_id, antecedents, cree_le, cree_par) VALUES (?, ?, ?, ?, ?)",
            (
                numero,
                patient,
                f"[FICTIF] {antecedents[numero - 1]}",
                datetime.combine(j - timedelta(days=60), time(9)).isoformat(),
                utilisateur,
            ),
        )
        if numero <= 8:
            db.execute(
                "INSERT INTO observations (dossier_id, rendez_vous_id, date, auteur_id, texte) VALUES (?, ?, ?, ?, ?)",
                (
                    numero,
                    numero,
                    datetime.combine(j - timedelta(days=passes[numero - 1][3]), time(9, 30)).isoformat(),
                    utilisateur,
                    "[FICTIF] Examen clinique sans particularité. Traitement poursuivi.",
                ),
            )

    # ---------------------------------------------------------- 10 hospitalisations (4 en cours, 6 terminées)
    sejours = [
        (1, 20, 5, 1, 30, 25),
        (2, 21, 1, 2, 28, 20),
        (3, 22, 3, 4, 25, 22),
        (4, 23, 2, 5, 20, 15),
        (5, 24, 4, 1, 18, 16),
        (6, 25, 6, 6, 12, 10),
        (7, 26, 4, 1, 3, None),
        (8, 27, 2, 2, 2, None),
        (9, 28, 5, 3, 1, None),
        (10, 3, 1, 2, 4, None),
    ]
    for hid, patient, service, medecin, admis_il_y_a, sorti_il_y_a in sejours:
        admission = datetime.combine(j - timedelta(days=admis_il_y_a), time(10))
        sortie = datetime.combine(j - timedelta(days=sorti_il_y_a), time(12)) if sorti_il_y_a else None
        db.execute(
            "INSERT INTO hospitalisations (id, patient_id, service_id, medecin_id, admission, sortie, statut) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                hid,
                patient,
                service,
                medecin,
                admission.isoformat(),
                sortie.isoformat() if sortie else None,
                "terminee" if sortie else "en_cours",
            ),
        )

    # ---------------------------------------------------------- comptes utilisateurs (4 profils + 2 comptes de test)
    for uid, (identifiant, mot_de_passe, role, medecin_id) in enumerate(COMPTES, start=1):
        db.execute(
            "INSERT INTO utilisateurs (id, identifiant, hash_mot_de_passe, role, medecin_id) VALUES (?, ?, ?, ?, ?)",
            (uid, identifiant, regles.hacher_mot_de_passe(mot_de_passe, iterations=50_000), role, medecin_id),
        )
    db.execute("COMMIT")

    volumes = {
        t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for t in (
            "specialites",
            "services",
            "medecins",
            "patients",
            "rendez_vous",
            "dossiers",
            "observations",
            "hospitalisations",
            "utilisateurs",
        )
    }
    db.close()
    return volumes


def exporter(chemin_base: str, dossier: Path) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    db = connecter(chemin_base)
    for table in (
        "specialites",
        "services",
        "medecins",
        "patients",
        "rendez_vous",
        "dossiers",
        "observations",
        "hospitalisations",
    ):
        lignes = db.execute(f"SELECT * FROM {table}").fetchall()
        with open(dossier / f"{table}.csv", "w", newline="", encoding="utf-8-sig") as f:
            ecrivain = csv.writer(f, delimiter=";")
            ecrivain.writerow(lignes[0].keys())
            ecrivain.writerows(tuple(ligne) for ligne in lignes)
    with open(dossier / "utilisateurs.csv", "w", newline="", encoding="utf-8-sig") as f:
        ecrivain = csv.writer(f, delimiter=";")
        ecrivain.writerow(["identifiant", "mot_de_passe_de_demonstration", "profil", "medecin_id"])
        ecrivain.writerows(COMPTES)
    db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Génère la base de test fictive de SIGH-Démo")
    parser.add_argument("--base", default="sigh.db")
    parser.add_argument("--exporter", action="store_true", help="exporter aussi les tables en CSV")
    args = parser.parse_args()
    resume = generer(args.base)
    print(f"Base {args.base} générée (jour de référence {date.today().isoformat()}) :")
    for table, nombre in resume.items():
        print(f"  {table:<17} {nombre}")
    if args.exporter:
        exporter(args.base, Path(__file__).parent / "csv")
        print("Export CSV : 04_Jeux_Donnees/csv/")
