# Partie 5 — Régression (SIGH-Démo 1.1)

La version 1.1 corrige les 7 anomalies de la version 1.0 (`07_Anomalies`). La campagne de régression vérifie que chaque anomalie est corrigée (**retest** des cas d'origine) et que les corrections n'ont pas introduit de nouveau défaut (**régression**).

## 1. Modifications de la version 1.1 et analyse d'impact

| Anomalie | Fichier modifié | Modification | Fonctions potentiellement touchées | Cas à rejouer en priorité |
|---|---|---|---|---|
| ANO-01 | `app/services.py` (`_controler_acces_dossier`) | Accès au dossier réservé au médecin qui a le patient en charge, refus journalisés | Toutes les opérations sur les dossiers, journal d'audit | CT-DOS-01 à 10, CT-AUT-11 |
| ANO-02 | `app/securite.py` (`deconnecter`) | Session invalidée à la déconnexion | Connexion, sessions, déconnexion web | CT-AUT-01 à 06, CT-AUT-10 |
| ANO-03 | `app/regles.py` (`cle_doublon`) | Comparaison sans casse ni accents | Création et modification de patients | CT-PAT-01, 06 à 09 |
| ANO-04 | `app/regles.py` (`chevauche`) | Intersection des intervalles | Planification, report, disponibilités | CT-RDV-01, 05 à 11, CT-MED-06, 07 |
| ANO-05 | `app/services.py` (`enregistrer_sortie`) | Comparaison date et heure | Sorties d'hospitalisation | CT-HOS-06 à 08, CT-TDB-04 |
| ANO-06 | `app/services.py` (`tableau_de_bord`) | Rendez-vous annulés exclus | Indicateurs de tous les profils | CT-TDB-01 à 08 |
| ANO-07 | `app/templates/*.html`, `app/static/style.css` | Tableaux défilants, fiche sur une colonne en petit écran | Toutes les pages de l'interface | CT-NF-04 à 06, tests d'interface |

Le numéro de version affiché passe à 1.1 (`app/config.py`). Aucune modification du schéma de la base ni du jeu de données.

## 2. Périmètre

- **Rejoués :** toute la suite automatisée (API : 78 cas ; interface : 27 cas sur Chromium et Firefox sur le poste, WebKit dans l'intégration continue, parcours Chrome et Edge) et la performance (CT-NF-01 à 03), car les corrections touchent des règles transverses (doublons, chevauchement, droits, sessions) et toutes les pages de l'interface.
- **Intégration continue (CT-NF-12) :** vérifiée sur le commit de la version 1.1.
- **Non rejoués, justifiés par l'analyse d'impact :** CT-NF-07 (arrêt et reprise du serveur) et CT-NF-10 (HTTPS) : le démarrage du serveur et la création du cookie de session ne sont pas modifiés ; seule la déconnexion l'est, et elle est couverte par CT-AUT-04.

## 3. Procédure (Git Bash, racine du dépôt, environnement virtuel activé)

```bash
export SIGH_PREUVES=08_Regression     # les captures et la performance vont dans 08_Regression
mkdir -p 08_Regression/resultats 08_Regression/rapports 08_Regression/preuves_manuelles

pytest 06_Tests_Automatises/api --cov=app --cov-report=term --cov-report=html:08_Regression/rapports/couverture \
  --junitxml=08_Regression/rapports/rapport_api.xml --resultats=08_Regression/resultats/api.csv
rm -f 08_Regression/rapports/couverture/.gitignore

pytest 06_Tests_Automatises/ui --browser chromium --browser firefox \
  --junitxml=08_Regression/rapports/rapport_ui.xml --resultats=08_Regression/resultats/ui_moteurs.csv
pytest 06_Tests_Automatises/ui -k parcours --browser-channel chrome --resultats=08_Regression/resultats/ui_chrome.csv
pytest 06_Tests_Automatises/ui -k parcours --browser-channel msedge --resultats=08_Regression/resultats/ui_edge.csv

python 06_Tests_Automatises/performance/mesurer.py
```

Puis, après le `git push` de la version 1.1 :
1. Onglet Actions : capture du run sous `08_Regression/preuves_manuelles/CT-NF-12_1_actions_v1.1.png` ; téléchargement de l'artefact `rapports-ui-webkit`, à placer comme pour la version 1.0 (`resultats/ui_webkit_ci.csv`, `rapports/rapport_ui_webkit_ci.xml`, `captures/webkit_ci/`).
2. `resultats_manuels.csv` : CT-NF-12.
3. Consolidation : `python 05_Execution_Preuves/consolider.py --dossier 08_Regression --version 1.1`.

Le rapport de régression (`rapport_regression.md`) est rédigé à partir de ces résultats.
