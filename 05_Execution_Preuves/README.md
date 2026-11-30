# 05 — Exécution et preuves

Ce dossier reçoit les résultats bruts de la campagne sur SIGH-Démo 1.0 et les preuves, chacune nommée d'après le cas de test qu'elle justifie (`CT-…_description`). Le script `consolider.py` en tire le statut de chaque cas, les indicateurs (Te, Tr, Tf, Tc) et l'index numéroté des preuves (PR-001, PR-002…).

| Élément | Origine |
|---|---|
| `resultats/*.csv` | Résultats des tests automatisés, un fichier par exécution |
| `rapports/` | Rapports JUnit (XML) et rapport de couverture de code (HTML) |
| `captures/<navigateur>/` | Captures d'écran des tests d'interface |
| `performance/` | Mesures de CT-NF-01 à CT-NF-03 et `rapport_performance.md` |
| `preuves_manuelles/` | Captures des cas exécutés à la main |
| `resultats_manuels.csv` | Résultat des cas exécutés à la main (Réussi, Échoué ou Bloqué) |
| `statuts_cas.csv`, `bilan_execution.md`, `index_preuves.md` | Produits par `consolider.py` |

## Procédure d'exécution (Git Bash, à la racine du dépôt, environnement virtuel activé)

Les tests automatisés créent eux-mêmes leur base de données : aucune préparation n'est nécessaire.

```bash
mkdir -p 05_Execution_Preuves/resultats 05_Execution_Preuves/rapports 05_Execution_Preuves/preuves_manuelles

# 1. Tests d'API (78 cas) avec couverture de code
pytest 06_Tests_Automatises/api --cov=app --cov-report=term --cov-report=html:05_Execution_Preuves/rapports/couverture \
  --junitxml=05_Execution_Preuves/rapports/rapport_api.xml --resultats=05_Execution_Preuves/resultats/api.csv

# 2. Tests d'interface sur les trois moteurs (Chromium, Firefox, WebKit)
pytest 06_Tests_Automatises/ui --browser chromium --browser firefox --browser webkit \
  --junitxml=05_Execution_Preuves/rapports/rapport_ui.xml --resultats=05_Execution_Preuves/resultats/ui_moteurs.csv

# 3. Parcours principal dans Chrome et Edge installés sur le poste (CT-NF-05)
pytest 06_Tests_Automatises/ui -k parcours --browser-channel chrome --resultats=05_Execution_Preuves/resultats/ui_chrome.csv
pytest 06_Tests_Automatises/ui -k parcours --browser-channel msedge --resultats=05_Execution_Preuves/resultats/ui_edge.csv

# 4. Performance (environ 4 minutes ; fermer les applications lourdes pendant la mesure)
python 06_Tests_Automatises/performance/mesurer.py
```

Les tests qui échouent ne bloquent pas la suite : Pytest exécute tous les tests et les compte à la fin.

### 5. Cas manuels

Enregistrer chaque capture dans `preuves_manuelles/` sous le nom indiqué, puis reporter le résultat dans `resultats_manuels.csv` (remplacer « Non exécuté » par Réussi, Échoué ou Bloqué, et noter un commentaire court).

**CT-NF-07 — Reprise après arrêt du serveur**
1. `python 04_Jeux_Donnees/generer_donnees.py` puis `uvicorn app.main:app`.
2. Dans Chrome, se connecter en « accueil » et créer le patient « Reprise Test ».
3. Arrêter le serveur (Ctrl+C dans le terminal), puis cliquer sur « Patients » : capture `CT-NF-07_1_serveur_arrete.png`.
4. Relancer `uvicorn app.main:app`, rafraîchir la page, rechercher « Reprise » : capture `CT-NF-07_2_service_retabli.png`.
5. Réussi si le service revient, que le patient est présent et que la session est toujours ouverte.

**CT-NF-10 — Échanges chiffrés (HTTPS de préproduction)**
```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 7 -keyout cle_test.pem -out certificat_test.pem \
  -subj "//CN=127.0.0.1" -addext "subjectAltName=IP:127.0.0.1"
uvicorn app.main:app --port 8443 --ssl-keyfile cle_test.pem --ssl-certfile certificat_test.pem
```
1. Ouvrir https://127.0.0.1:8443 dans Chrome ; le certificat de test n'étant signé par aucune autorité, choisir « Paramètres avancés » puis « Continuer ».
2. Se connecter en « accueil ». Outils de développement (F12) > Application > Cookies : capture `CT-NF-10_1_cookie_secure.png` (colonnes HttpOnly, Secure, SameSite).
3. Onglet Sécurité (ou Confidentialité et sécurité) : capture `CT-NF-10_2_connexion_chiffree.png`.
4. Réussi si la connexion est chiffrée et que le cookie `sigh_session` porte l'attribut Secure. Les fichiers `.pem` ne sont pas versionnés.

**CT-NF-12 — Intégration continue**
1. Après le `git push`, ouvrir l'onglet Actions du dépôt GitHub, puis l'exécution du commit.
2. Captures `CT-NF-12_1_actions.png` (liste des tâches et leur résultat) et `CT-NF-12_2_couverture.png` (rapport de couverture ou résumé de la tâche « Tests API »).
3. Réussi si Ruff, les tests d'API, les tests d'interface et la couverture sont exécutés et visibles pour le commit (la tâche de tests peut être en échec si des anomalies sont détectées : c'est alors le rôle attendu de l'intégration continue).

### 6. Consolidation

```bash
python 05_Execution_Preuves/consolider.py
python 03_Cas_Test/generer_catalogue.py --statuts 05_Execution_Preuves/statuts_cas.csv
```
La première commande affiche Te, Tr, Tf, Tc et produit le bilan ; la seconde reporte le statut de chaque cas dans le catalogue (Markdown et Excel).
