"""Charge de CT-NF-02 : agents d'accueil (lecture et création) et responsables (tableau de bord).

Lancé par mesurer.py ; manuellement : locust -f 06_Tests_Automatises/performance/locustfile.py --host http://127.0.0.1:8000
"""

import itertools
import random

from locust import HttpUser, between, task

COMPTEUR = itertools.count(1)
TERMES = ["diop", "sow", "fall", "77", "ndiaye", "14"]


class AgentAccueil(HttpUser):
    weight = 3
    wait_time = between(1, 3)

    def on_start(self):
        r = self.client.post(
            "/api/auth/connexion",
            json={"identifiant": "accueil", "mot_de_passe": "Accueil2026demo"},
            name="POST /api/auth/connexion",
        )
        self.client.headers["Authorization"] = f"Bearer {r.json()['jeton']}"
        self.client.cookies.clear()

    @task(4)
    def liste_patients(self):
        self.client.get("/api/patients", name="GET /api/patients")

    @task(4)
    def recherche_patient(self):
        self.client.get("/api/patients", params={"q": random.choice(TERMES)}, name="GET /api/patients?q=")

    @task(3)
    def fiche_patient(self):
        self.client.get(f"/api/patients/{random.randint(1, 28)}", name="GET /api/patients/{id}")

    @task(3)
    def rendez_vous(self):
        self.client.get("/api/rendez-vous", name="GET /api/rendez-vous")

    @task(2)
    def tableau_de_bord(self):
        self.client.get("/api/tableau-de-bord", name="GET /api/tableau-de-bord")

    @task(1)
    def creation_patient(self):
        n = next(COMPTEUR)
        self.client.post(
            "/api/patients",
            name="POST /api/patients",
            json={
                "nom": f"Charge{n}",
                "prenom": "Test",
                "date_naissance": "1990-01-01",
                "sexe": "M",
                "adresse": "Dakar",
                "telephone": "771234567",
                "contact_urgence": "Contact 771234568",
            },
        )


class Responsable(HttpUser):
    weight = 1
    wait_time = between(2, 5)

    def on_start(self):
        r = self.client.post(
            "/api/auth/connexion",
            json={"identifiant": "responsable", "mot_de_passe": "Respons2026demo"},
            name="POST /api/auth/connexion",
        )
        self.client.headers["Authorization"] = f"Bearer {r.json()['jeton']}"
        self.client.cookies.clear()

    @task
    def tableau_de_bord(self):
        self.client.get("/api/tableau-de-bord", name="GET /api/tableau-de-bord")
