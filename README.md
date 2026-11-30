# Projet QA — Campagne de validation d'une plateforme de gestion hospitalière

**Ingénieur QA :** Mohamed KABORE — **Module :** Test logiciel (ESMT) — **Enseignant :** M. Moustapha DER

Mission de test complète (ISTQB, ISO/IEC/IEEE 29119, ISO/IEC 25010, loi sénégalaise n° 2008-12) d'une plateforme de gestion hospitalière : patients, médecins, rendez-vous, authentification, dossiers médicaux, hospitalisations, tableau de bord. Aucune application n'étant fournie, la campagne porte sur **SIGH-Démo**, une application de démonstration construite pour le projet (`app/`). **Toutes les données sont fictives.**

| Dossier | Livrable |
|---|---|
| `01_Analyse_Exigences` | Exigences, fonctionnalités critiques, risques, priorités, hypothèses, critères d'acceptation |
| `02_Plan_Test` | Plan de test |
| `03_Cas_Test` | Catalogue des cas de test (Markdown et Excel), techniques de conception, matrice de traçabilité |
| `04_Jeux_Donnees` | Jeux de données fictifs |
| `05_Execution_Preuves` | Dossier d'exécution et preuves |
| `06_Tests_Automatises` | Scripts automatisés |
| `07_Anomalies` | Rapports d'anomalies |
| `08_Regression` | Rapport de régression |
| `09_Rapport_Recette` | Rapport de recette |
| `10_Synthese` | Dossier de synthèse |
| `app` | Application de démonstration SIGH-Démo |

## Lancer l'application de démonstration

Sous Windows (Git Bash), dans le dossier du dépôt :

```bash
py -3.14 -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
playwright install chromium firefox webkit

python 04_Jeux_Donnees/generer_donnees.py --exporter   # base sigh.db, données fictives
uvicorn app.main:app --reload                          # http://127.0.0.1:8000
```

Documentation interactive de l'API : http://127.0.0.1:8000/docs. Comptes de démonstration : `04_Jeux_Donnees/README.md`.

## Tests

Les tests automatisés (`06_Tests_Automatises`) se lancent avec `pytest` ; la procédure complète de la campagne et l'enregistrement des preuves sont décrits dans `05_Execution_Preuves/README.md`. L'intégration continue (`.github/workflows/ci.yml`) rejoue l'analyse Ruff, les tests d'API avec couverture de code et les tests d'interface (Chromium, Firefox, WebKit) à chaque `git push`.
