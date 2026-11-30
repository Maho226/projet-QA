"""Campagne de performance : CT-NF-01 (temps de réponse), CT-NF-02 (charge), CT-NF-03 (ressources).

    python 06_Tests_Automatises/performance/mesurer.py            # campagne complète (environ 4 minutes)
    python 06_Tests_Automatises/performance/mesurer.py --rapide   # vérification du script (charge de 30 s)

Le script démarre lui-même SIGH-Démo (Uvicorn, un processus) sur une base neuve, mesure, puis l'arrête.
Résultats : 05_Execution_Preuves/performance/ (CSV bruts et rapport_performance.md).
"""

import argparse
import csv
import math
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta
from datetime import time as heure
from pathlib import Path

import httpx
import psutil

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
from outils import MOTS_DE_PASSE, PREUVES, RACINE, J, generer_base  # noqa: E402

SORTIE = PREUVES / "performance"
PORT = 8765
ADRESSE = f"http://127.0.0.1:{PORT}"
SEUIL_S = 1.0
SEUIL_TDB_S = 2.0


def demarrer_serveur(base: Path) -> subprocess.Popen:
    env = {**os.environ, "SIGH_DB": str(base)}
    serveur = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PORT), "--log-level", "warning"],
        cwd=RACINE,
        env=env,
    )
    for _ in range(100):
        try:
            httpx.get(f"{ADRESSE}/api/sante", timeout=1)
            return serveur
        except httpx.HTTPError:
            time.sleep(0.2)
    serveur.kill()
    raise RuntimeError("le serveur n'a pas démarré")


def centile(valeurs: list[float], p: float) -> float:
    ordonnees = sorted(valeurs)
    return ordonnees[max(0, math.ceil(p / 100 * len(ordonnees)) - 1)]  # méthode du rang le plus proche


# ------------------------------------------------------------------ CT-NF-01
def temps_de_reponse(appels: int) -> list[dict]:
    client = httpx.Client(base_url=ADRESSE, timeout=10)

    def jeton(identifiant):
        r = client.post(
            "/api/auth/connexion", json={"identifiant": identifiant, "mot_de_passe": MOTS_DE_PASSE[identifiant]}
        )
        client.cookies.clear()
        return {"Authorization": f"Bearer {r.json()['jeton']}"}

    accueil, responsable = jeton("accueil"), jeton("responsable")

    def creneau(i: int) -> str:
        """Créneaux tous distincts : un rendez-vous à 09 h 00 par médecin actif (1 à 9) et par jour, dès J+10."""
        return datetime.combine(J + timedelta(days=10 + i // 9), heure(9, 0)).isoformat()

    operations = {
        "Connexion": lambda i: client.post(
            "/api/auth/connexion", json={"identifiant": "accueil", "mot_de_passe": MOTS_DE_PASSE["accueil"]}
        ),
        "Liste des patients": lambda i: client.get("/api/patients", headers=accueil),
        "Recherche de patient": lambda i: client.get("/api/patients", params={"q": "diop"}, headers=accueil),
        "Création de rendez-vous": lambda i: client.post(
            "/api/rendez-vous",
            json={"patient_id": 2, "medecin_id": 1 + i % 9, "debut": creneau(i), "duree_minutes": 30},
            headers=accueil,
        ),
        "Tableau de bord": lambda i: client.get("/api/tableau-de-bord", headers=responsable),
    }
    resultats = []
    for nom, operation in operations.items():
        durees, erreurs = [], 0
        for i in range(appels):
            debut = time.perf_counter()
            r = operation(i)
            durees.append(time.perf_counter() - debut)
            erreurs += r.status_code >= 400
            client.cookies.clear()
        seuil = SEUIL_TDB_S if nom == "Tableau de bord" else SEUIL_S
        resultats.append(
            {
                "operation": nom,
                "appels": appels,
                "erreurs": erreurs,
                "moyenne_ms": round(statistics.mean(durees) * 1000, 1),
                "p50_ms": round(centile(durees, 50) * 1000, 1),
                "p95_ms": round(centile(durees, 95) * 1000, 1),
                "max_ms": round(max(durees) * 1000, 1),
                "seuil_ms": int(seuil * 1000),
                "conforme": "oui" if centile(durees, 95) < seuil and erreurs == 0 else "non",
            }
        )
    client.close()
    return resultats


# ------------------------------------------------------------------ CT-NF-03
class Echantillonneur(threading.Thread):
    """Processeur et mémoire du serveur, une mesure par seconde.

    Sous Windows, le python.exe d'un environnement virtuel est un lanceur qui démarre le vrai interpréteur
    comme processus enfant : on mesure donc l'arbre de processus (le lanceur et ses descendants), additionné.
    """

    def __init__(self, pid: int):
        super().__init__(daemon=True)
        self.racine = psutil.Process(pid)
        self.suivis: dict[int, psutil.Process] = {}
        self.mesures: list[tuple[float, float, float]] = []
        self.arret = threading.Event()

    def _arbre(self) -> list[psutil.Process]:
        for p in [self.racine, *self.racine.children(recursive=True)]:
            if p.pid not in self.suivis:
                p.cpu_percent(None)  # première lecture : point de départ du calcul
                self.suivis[p.pid] = p
        return [p for p in self.suivis.values() if p.is_running()]

    def run(self):
        self._arbre()
        depart = time.perf_counter()
        while not self.arret.wait(1):
            cpu, memoire = 0.0, 0
            for p in self._arbre():
                try:
                    cpu += p.cpu_percent(None)
                    memoire += p.memory_info().rss
                except psutil.Error:
                    continue
            self.mesures.append((round(time.perf_counter() - depart, 1), round(cpu, 1), round(memoire / 2**20, 1)))


# ------------------------------------------------------------------ CT-NF-02
def charge(duree_s: int, montee_s: int, utilisateurs: int) -> list[dict]:
    prefixe = SORTIE / "locust"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "locust",
            "-f",
            str(ICI / "locustfile.py"),
            "--headless",
            "--host",
            ADRESSE,
            "-u",
            str(utilisateurs),
            "-r",
            f"{utilisateurs / montee_s:.3f}",
            "-t",
            f"{duree_s}s",
            "--csv",
            str(prefixe),
            "--only-summary",
            "--loglevel",
            "WARNING",
        ],
        cwd=RACINE,
        check=False,
    )
    with open(f"{prefixe}_stats.csv", encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    resultats = []
    for ligne in lignes:
        nom = ligne["Name"]
        seuil = SEUIL_TDB_S if "tableau-de-bord" in nom else SEUIL_S
        requetes, echecs = int(ligne["Request Count"]), int(ligne["Failure Count"])
        p95 = float(ligne["95%"]) if ligne["95%"] not in ("", "N/A") else 0.0
        resultats.append(
            {
                "requete": nom,
                "requetes": requetes,
                "echecs": echecs,
                "taux_erreur_pct": round(100 * echecs / requetes, 2) if requetes else 0.0,
                "moyenne_ms": round(float(ligne["Average Response Time"]), 1),
                "p95_ms": p95,
                "debit_req_s": round(float(ligne["Requests/s"]), 2),
                "seuil_ms": int(seuil * 1000),
                "conforme": "oui" if p95 < seuil * 1000 and echecs == 0 else "non",
            }
        )
    return resultats


def ecrire_csv(nom: str, lignes: list[dict]) -> None:
    with open(SORTIE / nom, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)


def tableau_md(lignes: list[dict]) -> list[str]:
    entetes = list(lignes[0])
    return ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)] + [
        "| " + " | ".join(str(v) for v in ligne.values()) + " |" for ligne in lignes
    ]


def main() -> None:
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--rapide", action="store_true", help="charge courte (30 s) pour vérifier le script")
    options = parseur.parse_args()
    appels, duree, montee = (20, 30, 10) if options.rapide else (100, 180, 60)
    SORTIE.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as dossier:
        base = Path(dossier) / "perf.db"
        generer_base(base)
        serveur = demarrer_serveur(base)
        try:
            print(f"CT-NF-01 : {appels} appels par opération…")
            nf01 = temps_de_reponse(appels)
            echantillons = Echantillonneur(serveur.pid)
            echantillons.start()
            print(f"CT-NF-02 et CT-NF-03 : 20 utilisateurs, montée {montee} s, durée totale {duree} s…")
            nf02 = charge(duree, montee, 20)
            echantillons.arret.set()
            echantillons.join()
        finally:
            serveur.terminate()
            serveur.wait(timeout=10)

    mesures = echantillons.mesures
    nf03 = [{"t_s": t, "cpu_pct": c, "memoire_mo": m} for t, c, m in mesures]
    ecrire_csv("nf01_temps_reponse.csv", nf01)
    ecrire_csv("nf02_charge_20_utilisateurs.csv", nf02)
    ecrire_csv("nf03_ressources.csv", nf03)
    memoire = [m for _, _, m in mesures]
    cpu = [c for _, c, _ in mesures]
    dixieme = max(1, len(memoire) // 10)
    rapport = [
        "# Résultats de performance (CT-NF-01 à CT-NF-03)",
        "",
        f"Exécution du {datetime.now():%Y-%m-%d %H:%M} — poste : {platform.system()} {platform.release()}, "
        f"{platform.processor() or platform.machine()}, {psutil.cpu_count()} cœurs logiques, "
        f"{round(psutil.virtual_memory().total / 2**30, 1)} Go de mémoire — Python {platform.python_version()} — "
        f"serveur Uvicorn (1 processus) et client sur le même poste{' — mode rapide' if options.rapide else ''}.",
        "",
        f"## CT-NF-01 — Temps de réponse ({appels} appels séquentiels par opération)",
        "",
        *tableau_md(nf01),
        "",
        f"## CT-NF-02 — Charge de 20 utilisateurs simultanés (montée {montee} s, durée totale {duree} s)",
        "",
        *tableau_md(nf02),
        "",
        "## CT-NF-03 — Ressources du processus serveur pendant la charge",
        "",
        f"- Mesures : {len(mesures)} (une par seconde, processus serveur et ses processus enfants) — détail dans "
        "`nf03_ressources.csv`.",
        f"- Processeur : moyenne {statistics.mean(cpu):.1f} %, maximum {max(cpu):.1f} % (100 % = un cœur).",
        f"- Mémoire : {memoire[0]} Mo au début, {memoire[-1]} Mo à la fin, maximum {max(memoire)} Mo ; "
        f"moyenne du premier dixième {statistics.mean(memoire[:dixieme]):.1f} Mo, "
        f"du dernier dixième {statistics.mean(memoire[-dixieme:]):.1f} Mo.",
        "",
        "Seuils (ENF-05) : P95 < 1 000 ms, tableau de bord < 2 000 ms, 0 % d'erreur.",
    ]
    (SORTIE / "rapport_performance.md").write_text("\n".join(rapport) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(rapport))


if __name__ == "__main__":
    main()
