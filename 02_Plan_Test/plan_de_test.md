# Plan de test

**Projet :** campagne de validation de la plateforme de gestion hospitalière — **Application testée :** SIGH-Démo
**Ingénieur QA :** Mohamed KABORE — **Référence :** ISO/IEC/IEEE 29119-3 (plan de test), ISTQB Foundation Level
**Documents liés :** `01_Analyse_Exigences/analyse_exigences.md` (exigences, risques, priorités, critères d'acceptation)

## 1. Objectifs du plan de test

### 1.1 Objectifs de la campagne

1. Vérifier que la plateforme satisfait les **50 exigences fonctionnelles** et les **34 règles de gestion** des 7 modules.
2. Vérifier les **10 exigences non fonctionnelles** : sécurité et confidentialité des données médicales, traçabilité, performance, fiabilité, compatibilité, utilisabilité, maintenabilité, conformité à la loi n° 2008-12.
3. Couvrir en priorité les **risques critiques et élevés** (R01, R02, R03, R06, R07, R09).
4. Détecter, documenter et suivre les anomalies jusqu'à leur validation, puis vérifier par une **campagne de régression** que les corrections n'ont pas introduit de nouveaux défauts.
5. Mesurer la qualité avec des indicateurs (Te, Tr, Tf, Tc) et fonder une **décision de recette** argumentée.

### 1.2 Résultats attendus

| Résultat | Livrable |
|---|---|
| Catalogue d'au moins 60 cas de test, rattachés aux exigences | `03_Cas_Test` |
| Jeu de données fictif reproductible | `04_Jeux_Donnees` |
| Résultats d'exécution et preuves numérotées | `05_Execution_Preuves` |
| Au moins 10 tests automatisés, exécutés en intégration continue | `06_Tests_Automatises` |
| Au moins 5 rapports d'anomalies | `07_Anomalies` |
| Rapport de régression | `08_Regression` |
| Rapport de recette avec indicateurs et décision | `09_Rapport_Recette` |

## 2. Périmètre des tests

### 2.1 Modules et fonctionnalités couverts

| Module | Interface testée | Fonctionnalités couvertes |
|---|---|---|
| 1. Patients | Web et API | Création, modification, consultation, recherche, archivage, historique, doublons |
| 2. Médecins | API | Création, modification, consultation, spécialité, liste par spécialité, activation / suspension, disponibilités |
| 3. Rendez-vous | Web et API | Planification, modification, report, annulation, consultation par patient et par médecin, disponibilités, chevauchements |
| 4. Authentification et accès | Web et API | Connexion, déconnexion, réinitialisation et modification du mot de passe, sessions, verrouillage, rôles |
| 5. Dossiers médicaux | API | Création, consultation autorisée, antécédents, observations, historique, modification tracée, journal d'audit |
| 6. Hospitalisations | API | Admission, service, médecin responsable, sortie, séjours en cours, historique |
| 7. Tableau de bord | Web et API | Indicateurs, statistiques, filtre par période, indicateurs selon le profil |

### 2.2 Fonctionnalités exclues

| Exclusion | Raison |
|---|---|
| Envoi réel de courriels (réinitialisation du mot de passe) | Pas de serveur de messagerie en démonstration ; le jeton est remis par l'API (hypothèse H07) |
| Interfaces web des médecins, dossiers médicaux et hospitalisations | Testées par l'API, qui porte les mêmes règles (hypothèse H01) |
| Interconnexion avec d'autres systèmes (laboratoire, facturation, état civil) | Hors du cahier des charges |
| Sauvegarde et restauration de production, haute disponibilité | Hors de l'environnement de démonstration |
| Certificat TLS de production, tests d'intrusion approfondis | Réservés à un audit de sécurité spécialisé (hypothèse H09) |

### 2.3 Limites de la campagne

- Application de **démonstration**, développée par le testeur lui-même : l'indépendance entre développement et test est réduite. Ce biais est atténué par des cas de test rédigés à partir des exigences, avant le code (approche boîte noire), et par l'automatisation.
- Environnement **local** (un seul poste, serveur sur la machine du testeur) : les mesures de performance ne tiennent pas compte d'un vrai réseau.
- Base **SQLite** : représentative pour les règles de gestion et les transactions, pas pour la montée en charge d'une base de production.
- Données **fictives** de petit volume (30 patients) : suffisantes pour les règles, pas pour les volumes réels d'un hôpital.
- Tests de sécurité **limités** à l'application de démonstration, avec des charges d'injection connues (environnement autorisé).

## 3. Stratégie de test

### 3.1 Niveaux et types de test

| Niveau ou type | Objectif | Application à SIGH-Démo | Outil | Exécution |
|---|---|---|---|---|
| Tests unitaires | Vérifier les composants individuels | Fonctions de validation (téléphone, dates, doublons, chevauchement, mot de passe) | Pytest | Automatique (CI) |
| Tests d'intégration | Vérifier les échanges entre modules | Rendez-vous ↔ patients et médecins ; dossiers ↔ patients ; hospitalisations ↔ médecins ; tableau de bord ↔ base | Pytest (client HTTP) | Automatique |
| Tests système | Vérifier le fonctionnement global | Parcours complets dans l'application démarrée, sur la base de test | Playwright, manuel | Automatique et manuel |
| Tests fonctionnels | Vérifier le respect des exigences | Les 60 cas du catalogue | Manuel, Pytest, Playwright | Manuel et automatique |
| Tests de régression | Vérifier que les corrections ne provoquent pas de nouvelles anomalies | Rejeu du cas initial, puis de la suite automatisée et des cas P1 | Pytest, Playwright, CI | Automatique à chaque modification |
| Tests de sécurité | Vérifier les accès et la protection des données | Autorisations par profil, accès directs, sessions, verrouillage, injections, absence de fuite | Pytest, navigateur, manuel | Automatique et manuel |
| Tests de performance | Évaluer les temps de réponse et la capacité | Temps de réponse unitaires, charge de 1 à 20 utilisateurs, ressources consommées | Locust, script de mesure | Manuel |
| Tests d'acceptation | Vérifier la réponse aux besoins des utilisateurs | Scénarios métier par profil (accueil, médecin, responsable, administrateur) | Manuel | Manuel |

### 3.2 Techniques de conception

Partitionnement en classes d'équivalence, analyse des valeurs limites, tables de décision, tests basés sur les scénarios, tests négatifs et tests basés sur les risques. Le détail et la justification de chaque technique figurent dans le catalogue des cas de test (`03_Cas_Test`).

### 3.3 Approche basée sur les risques

L'effort de test et l'ordre d'exécution suivent la criticité des risques (analyse des exigences, § 3 et § 4) :
1. **P1** : sécurité, confidentialité, identité du patient, intégrité des données médicales. Ces tests sont exécutés en premier et rejoués à chaque campagne de régression.
2. **P2** : règles fonctionnelles importantes (rendez-vous, médecins, tableau de bord), injections, performance.
3. **P3** : affichage, compatibilité, libellés.

### 3.4 Automatisation

Les cas répétitifs, ou critiques et stables, sont automatisés : contrôles d'accès par profil, validations, règles de chevauchement, parcours d'interface principaux. L'objectif est d'en automatiser au moins 10. Ils sont exécutés par **GitHub Actions** à chaque modification (Ruff, Pytest, Playwright), ce qui fournit aussi la base de la régression. Les tests d'acceptation, d'utilisabilité et une partie des tests de robustesse (coupure réseau, redémarrage) restent manuels.

### 3.5 Gestion des anomalies

Chaque écart entre le résultat obtenu et le résultat attendu donne lieu à une anomalie (`07_Anomalies`). Sa gravité est **critique**, **majeure**, **moyenne** ou **mineure**, et elle suit le cycle de vie : détectée → documentée → affectée → en correction → corrigée → retestée → validée ou rouverte. Les anomalies **simulées** (défauts introduits volontairement dans la version 1.0 de démonstration, hypothèse H11) sont identifiées comme telles.

## 4. Environnement de test

| Élément | Description |
|---|---|
| Système d'exploitation | Windows (poste du testeur) ; Ubuntu (exécution automatisée sur GitHub Actions) |
| Navigateurs | Google Chrome et Microsoft Edge installés sur le poste ; moteurs Playwright Chromium, Firefox et WebKit |
| Tailles d'écran | 1 920 × 1 080 (bureau), 1 366 × 768 (portable), 768 × 1 024 (tablette d'accueil), 390 × 844 (téléphone) |
| Serveur applicatif | SIGH-Démo : Python 3.14, FastAPI, serveur ASGI Uvicorn, `http://127.0.0.1:8000` ; démarrage en HTTPS avec un certificat de test pour les contrôles de transport |
| Base de données | SQLite 3, fichier local réinitialisé à partir du jeu de données avant chaque campagne |
| Réseau | Boucle locale (127.0.0.1) ; interruptions simulées par l'arrêt du serveur et par le mode hors ligne du navigateur (Playwright) |
| Outils de test | Pytest et pytest-cov (unitaires, intégration, API) ; Playwright (interface, compatibilité, captures) ; Locust (charge) ; Ruff (analyse de code) ; outils de développement du navigateur (cookies, réseau) ; GitHub Actions (intégration continue) |
| Gestion | Git et GitHub (versions, intégration continue) ; catalogue et suivi des tests dans des tableaux Markdown et Excel |
| Jeux de données | Données fictives générées par script avec une graine fixe : 30 patients, 10 médecins, 5 spécialités, 20 rendez-vous (dont des conflits volontaires), 10 dossiers médicaux, 10 hospitalisations, comptes utilisateurs |
| Comptes utilisateurs | Un compte par profil (administrateur, médecin, agent d'accueil, responsable hospitalier), plus un second médecin (pour tester l'accès aux patients d'un autre médecin) et un compte réservé aux tests de verrouillage |

Les mots de passe des comptes de test sont des valeurs de démonstration, documentées dans `04_Jeux_Donnees`, et n'ont aucun usage en dehors de l'environnement de test.

## 5. Ressources nécessaires

| Type | Ressources |
|---|---|
| Humaines | 1 ingénieur QA (rédaction, conception, exécution, suivi des anomalies, rapport). Il joue aussi le rôle de développeur de l'application de démonstration (limite d'indépendance, § 2.3). Le responsable du projet et la direction hospitalière, destinataires du rapport de recette, sont représentés par l'enseignant. |
| Matérielles | 1 ordinateur portable Windows (processeur multicœur, mémoire suffisante pour le serveur, les navigateurs et l'outil de charge) ; connexion Internet pour GitHub |
| Logicielles | Python 3.14 ; FastAPI, Uvicorn, Jinja2 ; Pytest, pytest-cov, Playwright, Locust, Ruff ; Visual Studio Code ; Git ; navigateurs Chrome et Edge ; compte GitHub (dépôt et Actions) ; Microsoft Word et Excel pour les livrables |

## 6. Calendrier prévisionnel

| Phase | Activités | Durée | Résultat attendu |
|---|---|---|---|
| 1. Analyse | Exigences, risques, priorités, hypothèses, critères d'acceptation | 1 jour | Analyse des exigences validée |
| 2. Planification | Plan de test | 0,5 jour | Plan de test |
| 3. Préparation de l'environnement | Installation du poste, application de démonstration, dépôt et intégration continue | 1,5 jour | Environnement opérationnel (critères d'entrée vérifiés) |
| 4. Conception | Cas de test, techniques, jeux de données | 1,5 jour | Catalogue (≥ 60 cas) et données fictives |
| 5. Automatisation | Scripts Pytest et Playwright, exécution en CI | 1 jour | ≥ 10 tests automatisés opérationnels |
| 6. Exécution (version 1.0) | Exécution des cas (P1, puis P2, puis P3), tests non fonctionnels, collecte des preuves | 1,5 jour | Résultats, preuves, anomalies détectées |
| 7. Gestion des anomalies et correction | Rapports d'anomalies, correction (version 1.1) | 1 jour | Anomalies documentées et corrigées |
| 8. Régression | Rejeu des cas initiaux, de la suite automatisée et des cas P1 sur la version 1.1 | 0,5 jour | Rapport de régression |
| 9. Clôture | Indicateurs, évaluation ISO/IEC 25010, rapport de recette, synthèse | 1 jour | Rapport de recette et décision |
| **Total** | | **≈ 9,5 jours** | |

Les phases 4 et 5 peuvent commencer dès que le contrat de l'application est stable. La phase 8 est répétée autant de fois que nécessaire, jusqu'à la validation des corrections.

## 7. Critères d'entrée et de sortie

### 7.1 Critères d'entrée (démarrage de l'exécution)

1. L'analyse des exigences et le plan de test sont disponibles.
2. Le catalogue des cas de test est rédigé, et chaque cas est rattaché à une exigence.
3. L'application démarre et répond au contrôle de santé.
4. La base est chargée avec le jeu de données fictif, et les comptes des 4 profils permettent de se connecter.
5. Les outils sont installés et l'intégration continue s'exécute.
6. **Test de fumée réussi** : connexion, création d'un patient, planification d'un rendez-vous, affichage du tableau de bord.

### 7.2 Critères de sortie (clôture de la campagne)

1. 100 % des cas P1 et au moins 95 % de l'ensemble des cas exécutés (Te).
2. Toutes les exigences couvertes par au moins un cas de test (Tc = 100 %).
3. Toute anomalie documentée, avec une gravité et un statut.
4. Aucune anomalie critique ouverte ; toute anomalie majeure restante est assortie d'un plan de correction et d'un contournement.
5. Régression exécutée sur la dernière version, sans nouvelle anomalie.
6. Indicateurs calculés et rapport de recette rédigé. La décision applique les seuils de l'analyse des exigences (§ 5.3).

### 7.3 Critères de suspension

L'exécution est suspendue lorsque :
- l'application ne démarre pas, ou le test de fumée échoue ;
- une anomalie **bloquante** empêche l'exécution d'au moins 20 % des cas restants (par exemple, une connexion impossible) ;
- la base de test est corrompue, ou ne correspond plus au jeu de données de référence ;
- une **faille critique de confidentialité** est découverte : les tests dépendants sont arrêtés et l'anomalie est remontée immédiatement ;
- l'environnement est indisponible (poste, outils, intégration continue).

Les cas qui ne peuvent pas être exécutés pendant la suspension sont marqués **« bloqué »**, et non « échoué ».

### 7.4 Critères de reprise

L'exécution reprend lorsque :
- la cause de la suspension est corrigée, et la correction est livrée dans une nouvelle version identifiée ;
- la base est réinitialisée à partir du jeu de données de référence ;
- le test de fumée est de nouveau réussi ;
- les cas bloqués sont replanifiés, puis exécutés en priorité, avec le cas de test qui avait révélé l'anomalie.
