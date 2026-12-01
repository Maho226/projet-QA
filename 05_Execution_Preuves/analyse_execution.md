# Partie 4 — Bilan de l'exécution sur SIGH-Démo 1.0

Ce document commente les résultats de la campagne exécutée les 30 novembre et 1er décembre 2026. Les chiffres proviennent de `bilan_execution.md`, produit par `consolider.py` à partir des résultats bruts ; chaque preuve citée (PR-nnn) figure dans `index_preuves.md`.

## 1. Environnement d'exécution

| Élément | Valeur |
|---|---|
| Version testée | SIGH-Démo 1.0 (commit `89aea80`, étiquette `v1.0`) |
| Poste du testeur | Windows 11, processeur Intel 12 cœurs logiques, 31,6 Go de mémoire ; Python 3.14.0 ; VS Code, Git Bash |
| Navigateurs | Chromium et Firefox (Playwright) sur le poste ; Google Chrome et Microsoft Edge installés sur le poste ; WebKit (Playwright) sur Ubuntu, dans l'intégration continue (§ 4.1) |
| Intégration continue | GitHub Actions, Ubuntu, Python 3.14 (`.github/workflows/ci.yml`) |
| Données | Jeu fictif régénéré pour chaque test (`04_Jeux_Donnees`, graine 2026, dates relatives au jour J) |

## 2. Indicateurs

| Indicateur | Calcul | Valeur |
|---|---|---|
| Te — taux d'exécution | 88 exécutés / 88 conçus | **100 %** |
| Tr — taux de réussite | 80 réussis / 88 exécutés | **90,9 %** |
| Tf — taux d'échec | 8 échoués / 88 exécutés | **9,1 %** |
| Tc — couverture des exigences | 94 exigences couvertes par un cas exécuté / 94 identifiées | **100 %** |
| Cas bloqués | — | **0** |
| Cas non exécutés | — | **0** |

| Priorité | Conçus | Réussis | Échoués |
|---|---:|---:|---:|
| P1 | 31 | 26 | **5** |
| P2 | 44 | 42 | 2 |
| P3 | 13 | 12 | 1 |
| Total | 88 | 80 | 8 |

**Volume exécuté.** 174 tests d'API (78 cas), 70 tests d'interface sur Chromium et Firefox, 35 tests d'interface sur WebKit, 2 parcours sur Chrome et Edge, 3 mesures de performance et 3 cas manuels. La couverture de code de l'application par les tests d'API est de **88 %** (intégration continue, run du commit `89aea80`) ; le module de l'interface web (`app/web.py`, 52 %) est exercé par les tests Playwright, qui ne sont pas instrumentés.

## 3. Cas en échec

Les 8 échecs ont été reproduits à l'identique sur le poste Windows et dans l'intégration continue (Linux), et, pour ceux qui passent par l'interface, sur les trois moteurs : ils ne dépendent ni de l'environnement ni du navigateur. Chacun fait l'objet d'une fiche d'anomalie (`07_Anomalies`).

| Cas | Priorité | Résultat obtenu | Anomalie |
|---|---|---|---|
| CT-DOS-05 | P1 | Accueil, responsable et administrateur lisent le dossier médical du patient n° 1 (200 au lieu de 403) | ANO-01 |
| CT-AUT-11 | P1 | Même défaut, vu par la matrice des droits : 6 combinaisons sur 48 en écart, toutes sur les dossiers médicaux | ANO-01 |
| CT-AUT-04 | P1 | Après déconnexion, l'ancien jeton reste accepté par l'API (200 au lieu de 401) | ANO-02 |
| CT-PAT-07 | P1 | « DIOP astou » et « Toure Abdoulaye » sont acceptés alors que les patients existent (201 au lieu de 409) | ANO-03 |
| CT-RDV-08 | P2 | Un rendez-vous qui commence avant un rendez-vous existant et le chevauche, ou qui l'englobe, est accepté | ANO-04 |
| CT-HOS-06 | P1 | Une sortie le jour de l'admission mais une heure avant est acceptée ; la veille est bien refusée | ANO-05 |
| CT-TDB-03 | P2 | « Rendez-vous aujourd'hui » vaut 4 au lieu de 3 : le rendez-vous annulé est compté | ANO-06 |
| CT-NF-06 | P3 | À 390 px, les pages Patients, Fiche patient et Rendez-vous débordent de l'écran (591 à 617 px) | ANO-07 |

**Faille critique de confidentialité (ANO-01).** Conformément au plan de test (§ 7.3), elle a été remontée dès sa détection. Elle ne bloquait aucun autre cas : l'exécution a été poursuivie, et la recette de cette version ne peut pas être favorable.

## 4. Incidents d'exécution (hors anomalies de l'application)

Ces incidents concernent l'outillage de test ; ils ont été analysés, puis corrigés ou contournés, et n'ont pas été comptés comme anomalies.

### 4.1 WebKit sous Windows

Lors des exécutions sur le poste, les tests WebKit ont donné 3, puis 13 échecs supplémentaires, presque tous par dépassement de délai (30 s), variables d'une exécution à l'autre ; les mêmes tests réussissaient sous WebKit lorsqu'ils étaient lancés seuls, ainsi que sur Chromium, Firefox et sous WebKit dans l'intégration continue (PR-076). La version Windows de WebKit fournie par Playwright n'est pas un navigateur réel (Safari n'existe que sur les systèmes Apple). **Décision :** le moteur WebKit est vérifié dans l'intégration continue, sous Ubuntu (`resultats/ui_webkit_ci.csv`, `captures/webkit_ci/`), où il est stable et donne exactement les mêmes échecs que Chromium et Firefox.

### 4.2 Corrections de l'outillage

| Élément | Constat | Correction |
|---|---|---|
| CT-AUT-06 (test d'interface) | WebKit ne renvoie pas l'attribut SameSite dans son magasin de cookies sous Windows, ni l'en-tête `Set-Cookie` dans ses réponses | L'en-tête est lu par le client HTTP de Playwright, puis l'effet HttpOnly est vérifié dans le navigateur ; le test d'API CT-AUT-06 vérifiait déjà l'en-tête et réussissait |
| CT-NF-03 (mesure des ressources) | Processeur à 0 % et mémoire figée à 4,6 Mo : sous Windows, le `python.exe` d'un environnement virtuel est un lanceur qui démarre l'interpréteur dans un processus enfant | Mesure de l'arbre de processus ; nouvelle mesure, seule retenue |
| CT-NF-06 (oracle précisé avant exécution) | « Aucune donnée coupée » n'était pas mesurable | Critère : la largeur du document ne dépasse pas celle de l'écran |
| CT-DOS-09 (donnée précisée avant exécution) | Avec un patient inexistant, le contrôle d'accès répond avant la recherche du dossier | Patient n° 13, pris en charge mais sans dossier |
| CT-NF-10 (première tentative) | Le cookie observé venait de la session HTTP de CT-NF-07 (même hôte, même base) | Cookies effacés, nouvelle connexion en HTTPS ; seule la seconde observation est retenue (PR-145) |

## 5. Tests non fonctionnels

| Cas | Résultat | Mesure |
|---|---|---|
| CT-NF-01 Temps de réponse | Réussi | P95 entre 9,6 ms (recherche) et 46,2 ms (connexion), 0 erreur sur 500 appels |
| CT-NF-02 Charge de 20 utilisateurs | Réussi | 1 339 requêtes, 0 échec, P95 global 50 ms, débit 7,5 requêtes/s |
| CT-NF-03 Ressources | Réussi | Processeur 10 % en moyenne (19,9 % au maximum) ; mémoire de 65,5 à 68,8 Mo (+5 %), sans croissance continue |
| CT-NF-04, 05 Navigateurs | Réussi | Parcours réussi sur Chromium, Firefox, WebKit (CI), Chrome et Edge |
| CT-NF-06 Tailles d'écran | **Échoué** | Correct à 1 920, 1 366 et 768 px ; débordement à 390 px (ANO-07) |
| CT-NF-07 Arrêt du serveur | Réussi | Pas de donnée exposée, service rétabli, données et session conservées |
| CT-NF-08 Transaction interrompue | Réussi | Erreur 500 générique, dossier inchangé, aucune version ni entrée d'audit orpheline |
| CT-NF-09 Coupure réseau | Réussi | Rien n'est créé hors ligne ; une seule création au nouvel envoi |
| CT-NF-10 HTTPS | Réussi | TLS avec certificat de test ; cookie HttpOnly, Secure, SameSite=Lax |
| CT-NF-11 Erreur interne | Réussi | Message générique, sans trace technique |
| CT-NF-12 Intégration continue | Réussi | Ruff, tests d'API avec couverture et tests d'interface sur 3 moteurs à chaque commit |
| CT-NF-13 Données fictives | Réussi | Adresses en `.test`, textes médicaux marqués « [FICTIF] », génération reproductible |

La connexion est l'opération la plus lente : c'est voulu, le hachage PBKDF2 du mot de passe est volontairement coûteux pour freiner les attaques par force brute. Les mesures ont été prises sur un poste de développement (serveur et client sur la même machine) ; elles montrent une marge importante par rapport aux seuils, mais ne remplacent pas une mesure sur l'infrastructure de production.

## 6. Conclusion de l'exécution

Toutes les exigences ont été exercées (Tc = 100 %) et tous les cas exécutés (Te = 100 %), sans cas bloqué. Les performances, la fiabilité, la sécurité des échanges et la compatibilité des navigateurs sont conformes. En revanche, **5 cas P1 sont en échec**, dont une faille critique de confidentialité (ANO-01) : en l'état, la version 1.0 ne satisfait pas les critères d'acceptation (analyse des exigences, § 5.3). Les 7 anomalies sont documentées dans `07_Anomalies`, corrigées dans la version 1.1 et vérifiées par la campagne de régression (`08_Regression`).
