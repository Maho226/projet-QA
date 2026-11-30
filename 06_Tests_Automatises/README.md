# 06 — Tests automatisés

Chaque test porte le marqueur `@pytest.mark.cas("CT-…")` qui le rattache à un cas du catalogue (`03_Cas_Test`). Un cas peut être vérifié par plusieurs tests (variantes paramétrées, plusieurs navigateurs) ; il est réussi seulement si tous ses tests réussissent.

| Dossier | Outil | Contenu | Cas couverts |
|---|---|---|---|
| `api/` | Pytest + client HTTP de FastAPI | Règles métier, droits d'accès, sécurité, fiabilité, conformité des données — appels directs à l'API, oracle SQL indépendant | 78 cas (modules 1 à 7, CT-NF-08, CT-NF-11, CT-NF-13) |
| `ui/` | Pytest + Playwright | Interface web : connexion, patients, rendez-vous, tableau de bord ; compatibilité navigateurs et écrans ; coupure réseau | 27 cas, dont CT-NF-04, 05, 06, 09 |
| `performance/` | httpx, Locust, psutil | Temps de réponse, charge de 20 utilisateurs, ressources du serveur | CT-NF-01, 02, 03 |
| `outils.py` | — | Dates relatives au jour J, comptes, patient de référence, génération de la base | — |

**Indépendance et reproductibilité.** Chaque test d'API travaille sur une copie neuve du jeu de données fictif et sur une **horloge simulée** fixée à J 12 h 00 (`app.config.maintenant` est remplacée) : les délais de 15 et 30 minutes se testent sans attendre, et les résultats ne dépendent pas de l'heure d'exécution. Les tests d'interface démarrent un vrai serveur Uvicorn et remettent la base dans son état initial avant chaque test.

**Résultats.** L'option `--resultats fichier.csv` (définie dans `conftest.py` à la racine) écrit le résultat de chaque test avec l'identifiant de son cas ; les captures d'écran sont enregistrées dans `05_Execution_Preuves/captures/<navigateur>/`.

## Commandes (depuis la racine du dépôt, environnement virtuel activé)

```bash
pytest 06_Tests_Automatises/api                                   # tests d'API
pytest 06_Tests_Automatises/ui --browser chromium                 # tests d'interface, un moteur
pytest 06_Tests_Automatises/ui --browser chromium --browser firefox --browser webkit
pytest 06_Tests_Automatises/ui -k parcours --browser-channel chrome    # Chrome installé (ou msedge)
python 06_Tests_Automatises/performance/mesurer.py                # performance (environ 4 minutes)
```

La procédure complète de la campagne, avec l'enregistrement des preuves, est décrite dans `05_Execution_Preuves/README.md`. L'intégration continue (`.github/workflows/ci.yml`) rejoue l'analyse Ruff, les tests d'API avec couverture de code et les tests d'interface sur les trois moteurs à chaque `git push`.
