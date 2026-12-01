# Dossier de synthèse — Projet QA, plateforme de gestion hospitalière

**Étudiant :** Mohamed KABORE — **Module :** Test logiciel (ESMT) — **Enseignant :** M. Moustapha DER — **Date :** 1er décembre 2026
**Dépôt :** `github.com/Maho226/projet-QA` (étiquettes `v1.0` et `v1.1`)

## 1. La mission en une page

Une plateforme de gestion hospitalière (patients, médecins, rendez-vous, authentification, dossiers médicaux, hospitalisations, tableau de bord) doit être validée avant sa mise en production. Aucune application n'étant fournie, la campagne a porté sur **SIGH-Démo**, application de démonstration construite pour le projet, avec des **données entièrement fictives**. La campagne a suivi le processus ISO/IEC/IEEE 29119 et les techniques de l'ISTQB, la qualité a été évaluée selon l'ISO/IEC 25010, et une attention particulière a été portée à la protection des données de santé (loi n° 2008-12).

| Résultat clé | Valeur |
|---|---|
| Exigences analysées | 94 (50 fonctionnelles, 34 règles de gestion, 10 non fonctionnelles), 15 risques |
| Cas de test conçus | 88 (31 P1, 44 P2, 13 P3), 6 techniques de conception |
| Tests automatisés | 174 tests d'API, 35 tests d'interface par navigateur, campagne de performance ; 85 cas sur 88 automatisés |
| Anomalies | 7 (1 critique, 3 majeures, 2 moyennes, 1 mineure ; 6 simulées, 1 réelle), toutes corrigées et validées |
| Version 1.0 | Te 100 %, Tr 90,9 %, Tc 100 % ; faille critique de confidentialité → **recette défavorable** |
| Version 1.1 | Te 97,7 %, Tr 100 %, Tc 100 % ; 0 anomalie ouverte ; P95 49 ms sous 20 utilisateurs → **recette favorable** |

## 2. Démarche suivie

| Étape | Ce qui a été fait | Livrable |
|---|---|---|
| 1. Analyse des exigences | Exigences fonctionnelles et règles de gestion des 7 modules, matrice des droits par profil, exigences non fonctionnelles rattachées à l'ISO 25010, 8 fonctionnalités critiques, 15 risques cotés (probabilité × impact), priorités P1 à P3, hypothèses, critères d'acceptation chiffrés | `01_Analyse_Exigences` |
| 2. Plan de test | Objectifs, périmètre et exclusions, stratégie par niveau et type de test, environnement, ressources, calendrier, critères d'entrée, de sortie, de suspension et de reprise | `02_Plan_Test` |
| 3. Conception | 88 cas au format imposé, issus des classes d'équivalence, valeurs limites, tables de décision, scénarios, tests négatifs et tests basés sur les risques ; matrice de traçabilité ; catalogue Markdown et Excel produits d'une source unique | `03_Cas_Test` |
| 4. Données | Générateur à graine fixe, dates relatives au jour d'exécution : 30 patients, 10 médecins, 5 spécialités, 20 rendez-vous, 10 dossiers, 10 hospitalisations, 6 comptes ; cas particuliers (homonymes, archivés, médecin suspendu, créneaux consécutifs) | `04_Jeux_Donnees` |
| 5. Exécution | Campagne sur la version 1.0 (poste Windows et intégration continue), résultats consolidés par script, 173 preuves numérotées, bilan commenté | `05_Execution_Preuves` |
| 6. Automatisation | Pytest (API, règles, sécurité, fiabilité), Playwright (interface, 5 navigateurs, 4 tailles d'écran), Locust (charge), GitHub Actions (Ruff, tests, couverture) | `06_Tests_Automatises` |
| 7. Anomalies | 7 fiches avec reproduction, preuves, cause, impact, contournement, correction ; cycle de vie complet | `07_Anomalies` |
| 8. Régression | Analyse d'impact des corrections, campagne complète sur la version 1.1, comparaison des performances | `08_Regression` |
| 9. Recette | Indicateurs, évaluation ISO 25010, risques résiduels, recommandations, décision argumentée | `09_Rapport_Recette` |

## 3. Choix techniques et leur justification

| Choix | Justification |
|---|---|
| Application de démonstration (FastAPI, SQLite, interface web) | Aucune application fournie ; l'interface web couvre la connexion, les patients, les rendez-vous et le tableau de bord, l'API couvre les autres modules, qui portent les mêmes règles |
| Défauts introduits volontairement dans la version 1.0 (H11) | Exercer réellement la détection, le cycle de vie des anomalies et la régression ; les anomalies simulées sont identifiées comme telles |
| Cas de test écrits à partir des exigences, avant l'exécution | Limiter le biais d'un testeur qui est aussi le développeur |
| Horloge simulée | Tester les délais (session de 30 min, verrouillage de 15 min) sans attendre, de façon reproductible |
| Oracle SQL indépendant pour le tableau de bord | Comparer chaque indicateur à la base, non à une valeur recopiée de l'écran |
| Rattachement de chaque test à son cas (`CT-…`) et consolidation automatique | Indicateurs et preuves calculés, jamais saisis à la main ; résultats non inventés |
| Intégration continue | Rejouer toute la suite à chaque modification : elle était rouge sur la 1.0, verte sur la 1.1 |
| WebKit vérifié sous Linux | La version Windows de WebKit (Playwright) s'est révélée instable ; Linux donne des résultats stables et identiques aux autres moteurs |

## 4. Conclusions

1. **Les cas de test ont détecté toutes les anomalies**, y compris la faille de confidentialité la plus grave (ANO-01), grâce aux tests d'accès direct à l'API par chaque profil : une interface qui masque un menu ne suffit pas à protéger des données.
2. **Une anomalie réelle a été trouvée** (affichage sur téléphone, ANO-07) en plus des défauts simulés.
3. **La régression a joué son rôle** : lors de la correction, une première version mal placée de la correction d'ANO-01 a fait échouer 26 tests et a été reprise avant la livraison.
4. **La version 1.0 est refusée, la version 1.1 est acceptée**, chaque fois sur des critères chiffrés fixés avant l'exécution.
5. **La décision reste conditionnée à l'environnement réel** : test de charge en préproduction, certificat TLS de production, formalités auprès de la CDP, recette utilisateur et audit de sécurité.

## 5. Limites

- Testeur et développeur confondus : indépendance réduite, atténuée par la conception à partir des exigences et l'automatisation.
- Environnement local (SQLite, un poste, petit volume) : performance et fiabilité à confirmer en préproduction.
- Pas de test d'utilisabilité avec des utilisateurs réels, ni de test d'intrusion.
- Deux cas manuels (P2) non rejoués sur la version 1.1, justifiés par l'analyse d'impact.

## 6. Déclaration d'utilisation de l'intelligence artificielle

Conformément aux consignes du module, je déclare avoir utilisé un assistant d'intelligence artificielle, **Claude (Anthropic)**, pendant ce projet :

- **Usages :** aide à la structuration et à la rédaction des documents (analyse des exigences, plan de test, cas de test, fiches d'anomalies, rapports) ; écriture du code de l'application de démonstration, du générateur de données et des scripts de tests automatisés ; proposition des défauts simulés de la version 1.0 et de leurs corrections ; analyse des journaux d'exécution et diagnostic des incidents d'outillage.
- **Ce que j'ai fait moi-même :** choix du périmètre de l'interface web, de l'environnement de test et des outils ; installation et exécution de toute la campagne sur mon poste (tests d'API, d'interface, Chrome et Edge, performance) ; exécution des cas manuels et captures d'écran ; gestion du dépôt GitHub et de l'intégration continue ; relecture et validation de chaque livrable ; choix de la décision de recette.
- **Vérification :** aucun résultat n'a été saisi à la main ; tous les chiffres proviennent des exécutions réelles, enregistrées dans le dépôt et recalculées par script. Les écarts constatés pendant l'exécution (WebKit sous Windows, mesure des ressources, cookie HTTPS) ont été analysés et corrigés, et sont documentés.

Je reste responsable du contenu de ce dossier, que je suis en mesure d'expliquer et de défendre.
