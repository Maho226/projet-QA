# Rapport de recette — Plateforme de gestion hospitalière (SIGH-Démo)

**Destinataires :** responsable du projet, direction hospitalière
**Rédacteur :** Mohamed KABORE, ingénieur QA — **Date :** 1er décembre 2026
**Versions évaluées :** SIGH-Démo 1.0 (étiquette `v1.0`) et 1.1 (étiquette `v1.1`) — dépôt `github.com/Maho226/projet-QA`
**Références :** ISTQB Foundation Level ; ISO/IEC/IEEE 29119 ; ISO/IEC 25010 ; loi sénégalaise n° 2008-12 du 25 janvier 2008

## Décision en bref

| Version | Décision | Motif principal |
|---|---|---|
| 1.0 | **Recette défavorable** | Faille critique de confidentialité : les dossiers médicaux sont lisibles par l'accueil, le responsable et l'administrateur (ANO-01) ; 5 cas P1 en échec |
| **1.1** | **Recette favorable** | Tous les critères d'acceptation atteints : Tc 100 %, 100 % des cas P1 exécutés et réussis, Tr 100 %, aucune anomalie ouverte, P95 < 1 s sous 20 utilisateurs. Mise en production soumise aux préalables du § 12 |

## 1. Présentation de la mission

L'établissement hospitalier prépare la mise en production d'une plateforme qui centralise les patients, les médecins, les rendez-vous, les dossiers médicaux, les hospitalisations et les indicateurs de pilotage. La mission QA consiste à organiser, exécuter, contrôler et documenter la campagne de validation, puis à recommander ou non la mise en production.

Aucune application n'étant fournie, la campagne porte sur **SIGH-Démo**, application de démonstration qui implémente les 7 modules du cahier des charges, développée pour le projet (hypothèse H01). Toutes les données sont fictives.

## 2. Rappel des objectifs

1. Vérifier les 50 exigences fonctionnelles, les 34 règles de gestion et les 10 exigences non fonctionnelles des 7 modules.
2. Couvrir en priorité les risques critiques et élevés : accès aux dossiers (R01), fuite dans les erreurs (R02), doublons (R03), compromission de compte (R06), sessions (R07), traçabilité médicale (R09).
3. Détecter, documenter et suivre les anomalies jusqu'à leur validation, puis vérifier l'absence de régression.
4. Mesurer la qualité (Te, Tr, Tf, Tc) et fonder une décision de recette argumentée.

## 3. Périmètre des tests

| Module | Interface testée | Cas de test |
|---|---|---:|
| 1. Patients | Web et API | 13 |
| 2. Médecins | API | 8 |
| 3. Rendez-vous | Web et API | 13 |
| 4. Authentification et accès | Web et API | 13 |
| 5. Dossiers médicaux | API | 10 |
| 6. Hospitalisations | API | 10 |
| 7. Tableau de bord | Web et API | 8 |
| Non fonctionnel (performance, compatibilité, fiabilité, sécurité, maintenabilité, conformité) | — | 13 |
| **Total** | | **88** |

**Exclusions** (plan de test, § 2.2) : envoi réel de courriels, interfaces web des médecins, dossiers et hospitalisations (testés par l'API), interconnexions, sauvegarde et haute disponibilité de production, certificat TLS de production et tests d'intrusion approfondis.

## 4. Méthodologie

- **Processus** ISO/IEC/IEEE 29119 : analyse des exigences et des risques → plan de test → conception → exécution sur la version 1.0 → gestion des anomalies → correction (1.1) → régression → rapport.
- **Conception** (ISTQB) : classes d'équivalence, valeurs limites, tables de décision (chevauchement, droits par profil, connexion, suppression, suspension), scénarios, tests négatifs, tests basés sur les risques ; chaque cas est rattaché à ses exigences (matrice de traçabilité, `03_Cas_Test`).
- **Priorisation** : P1 (31 cas) — sécurité du patient, confidentialité, intégrité ; P2 (44) ; P3 (13).
- **Oracle indépendant** : les indicateurs du tableau de bord sont comparés à des requêtes SQL de contrôle ; les délais (sessions, verrouillage) sont testés avec une horloge simulée.
- **Automatisation** : 85 cas sur 88 exécutés par des tests automatisés (Pytest, Playwright, Locust), dont 82 rejoués à chaque modification par l'intégration continue ; 3 cas manuels (CT-NF-07, 10, 12) ; chaque test est rattaché à son cas, et les résultats et preuves sont consolidés par script.
- **Anomalies** : gravité (critique, majeure, moyenne, mineure), priorité et cycle de vie documentés (`07_Anomalies`).

## 5. Environnement de test

| Élément | Valeur |
|---|---|
| Application | SIGH-Démo 1.0 puis 1.1 — FastAPI, SQLite, interface web Jinja2 |
| Poste du testeur | Windows 11, 12 cœurs logiques, 31,6 Go ; Python 3.14.0 ; VS Code, Git Bash |
| Navigateurs | Chromium et Firefox (Playwright), Google Chrome et Microsoft Edge (poste) ; WebKit (Playwright, intégration continue) |
| Intégration continue | GitHub Actions, Ubuntu, Python 3.14 : Ruff, tests d'API avec couverture, tests d'interface sur 3 moteurs |
| Outils | Pytest 9.2, Playwright 1.65, Locust 2.47, pytest-cov 7.1, Ruff 0.17, httpx |
| Données | Jeu fictif reproductible (graine fixe) : 30 patients, 10 médecins, 5 spécialités, 20 rendez-vous, 10 dossiers, 10 hospitalisations, 6 comptes couvrant les 4 profils |
| Sécurité des échanges | Démarrage HTTPS local avec certificat de test auto-signé (hypothèse H09) |

## 6. Synthèse des cas de test

| Technique principale | Cas |
|---|---:|
| Scénario | 26 |
| Basée sur les risques | 23 |
| Test négatif | 16 |
| Valeurs limites | 9 |
| Classes d'équivalence | 7 |
| Table de décision | 7 |
| **Total** | **88** |

Mode prévu au catalogue : 58 automatisés, 28 mixtes (automatisés, avec vérification manuelle possible dans l'interface), 2 manuels. Mode effectif : 85 cas vérifiés par des tests automatisés, 3 manuellement (CT-NF-07, CT-NF-10 et CT-NF-12, ce dernier par la lecture des exécutions de l'intégration continue). Traçabilité : 94 exigences identifiées (50 EF, 34 RG, 10 ENF), toutes couvertes par au moins un cas.

## 7. Résultats des tests

### 7.1 Indicateurs

| Indicateur | Définition | Version 1.0 | Version 1.1 |
|---|---|---|---|
| **Te** — taux d'exécution | exécutés / conçus × 100 | 88 / 88 = **100 %** | 86 / 88 = **97,7 %** |
| **Tr** — taux de réussite | réussis / exécutés × 100 | 80 / 88 = **90,9 %** | 86 / 86 = **100 %** |
| **Tf** — taux d'échec | échoués / exécutés × 100 | 8 / 88 = **9,1 %** | 0 / 86 = **0 %** |
| **Tc** — couverture des exigences | exigences couvertes / identifiées × 100 | 94 / 94 = **100 %** | 94 / 94 = **100 %** |
| Cas **bloqués** | signalés séparément | **0** | **0** |
| Cas **non exécutés** | signalés séparément | **0** | **2** (CT-NF-07, CT-NF-10) |
| Cas P1 réussis / P1 conçus | | 26 / 31 | **31 / 31** |
| Couverture de code (tests d'API) | instructions exécutées | 88 % | 88 % |

**Interprétation.** Sur la version 1.0, la campagne a été exécutée intégralement (Te = 100 %) et a détecté 8 cas en échec, dont 5 P1 : les cas de test ont rempli leur rôle. Sur la version 1.1, tous les cas rejoués réussissent ; Te est inférieur à 100 % parce que la régression a été ciblée par une analyse d'impact, et non parce que des cas ont échoué ou ont été bloqués.

**Limites des indicateurs.**
- Tc mesure la couverture **des exigences par des cas**, pas l'exhaustivité des tests : une exigence est « couverte » dès qu'un cas l'exerce, quelle que soit la profondeur du test.
- Un cas vérifié par plusieurs tests (variantes, navigateurs) n'est réussi que si **tous** ses tests réussissent : Tr est un indicateur exigeant, mais il donne le même poids à un cas P1 et à un cas P3 ; c'est pourquoi les P1 sont suivis à part.
- Les 2 cas non rejoués en 1.1 sont réussis en 1.0 et hors de l'impact des corrections ; leur résultat en 1.1 est déduit, non mesuré.
- La couverture de code n'inclut pas l'interface web (52 % sur `app/web.py`), exercée par les tests Playwright non instrumentés.

### 7.2 Résultats par module (version 1.0 → version 1.1)

| Module | Cas | Échecs en 1.0 | Échecs en 1.1 |
|---|---:|---|---|
| Patients | 13 | 1 (CT-PAT-07) | 0 |
| Médecins | 8 | 0 | 0 |
| Rendez-vous | 13 | 1 (CT-RDV-08) | 0 |
| Authentification | 13 | 2 (CT-AUT-04, CT-AUT-11) | 0 |
| Dossiers médicaux | 10 | 1 (CT-DOS-05) | 0 |
| Hospitalisations | 10 | 1 (CT-HOS-06) | 0 |
| Tableau de bord | 8 | 1 (CT-TDB-03) | 0 |
| Non fonctionnel | 13 | 1 (CT-NF-06) | 0 (2 non rejoués) |

Volumes exécutés : 174 tests d'API, 70 tests d'interface (Chromium, Firefox), 35 tests WebKit, 2 parcours Chrome et Edge, 3 mesures de performance, 3 cas manuels — à chaque version. Preuves : `05_Execution_Preuves/index_preuves.md` (1.0) et `08_Regression/index_preuves.md` (1.1).

## 8. Anomalies détectées

| ID | Anomalie | Type | Gravité | Statut |
|---|---|---|---|---|
| ANO-01 | Dossier médical lisible par l'accueil, le responsable et l'administrateur | Simulée | **Critique** | Validée (fermée) |
| ANO-02 | La déconnexion n'invalide pas la session | Simulée | Majeure | Validée (fermée) |
| ANO-03 | Doublon de patient non détecté (casse, accents) | Simulée | Majeure | Validée (fermée) |
| ANO-04 | Chevauchement de rendez-vous accepté (début avant l'existant) | Simulée | Majeure | Validée (fermée) |
| ANO-05 | Sortie acceptée le jour de l'admission à une heure antérieure | Simulée | Moyenne | Validée (fermée) |
| ANO-06 | « Rendez-vous aujourd'hui » compte les annulés | Simulée | Moyenne | Validée (fermée) |
| ANO-07 | Pages plus larges que l'écran à 390 px | **Réelle** | Mineure | Validée (fermée) |

**Anomalies simulées** (hypothèse H11) : ANO-01 à ANO-06 sont des défauts introduits volontairement dans la version 1.0 pour exercer la détection, le cycle de vie et la régression ; elles ont été détectées par des cas conçus à partir des exigences. ANO-07 est une anomalie réelle, découverte par la campagne.

Toutes ont suivi le cycle complet — détectée, documentée, affectée, corrigée (1.1), retestée, validée — sans réouverture. Les incidents de l'outillage (instabilité de WebKit sous Windows, mesure CT-NF-03, magasin de cookies de WebKit) ont été analysés et rejetés comme anomalies de l'application (`05_Execution_Preuves/analyse_execution.md`, § 4).

## 9. Résultats des tests de sécurité et de performance

### 9.1 Sécurité (version 1.1)

| Exigence de l'énoncé | Vérification | Résultat |
|---|---|---|
| Confidentialité des données médicales | Accès direct à l'API par chaque profil (CT-DOS-04, 05) | Seul le médecin en charge lit le dossier ; 403 pour les autres profils (faille ANO-01 corrigée) |
| Limitation des accès selon les rôles | Matrice des droits, 48 combinaisons profil × ressource (CT-AUT-11), pages web par profil | 48 / 48 conformes |
| Traçabilité | Journal d'audit des consultations, modifications et refus ; inaltérabilité (CT-DOS-01, 03, 04, 06, 10) | Tout est tracé, sans contenu médical ; UPDATE et DELETE refusés par la base |
| Protection des identifiants et mots de passe | Hachage PBKDF2 salé, politique de mot de passe, verrouillage après 5 échecs, message d'échec unique, réinitialisation à usage unique (CT-AUT-02, 03, 07, 08, 09) | Conforme ; aucun mot de passe en clair |
| Sessions | Expiration à 30 min, invalidation à la déconnexion, cookie HttpOnly, SameSite=Lax (CT-AUT-04, 05, 06) | Conforme (ANO-02 corrigée) |
| Sécurisation des échanges | HTTPS de préproduction (CT-NF-10) | TLS actif, cookie avec l'attribut Secure ; certificat de test auto-signé |
| Erreurs sans divulgation | Erreurs 404, 422, 403 et 500, journal technique (CT-DOS-09, CT-NF-11) | Aucun contenu médical, aucune trace technique ni requête SQL |
| Injection SQL, XSS | Charges connues, environnement autorisé (CT-AUT-12, 13) | Aucune injection exploitable ; texte échappé à l'affichage |
| Données fictives | Contrôle du jeu de données (CT-NF-13) | Adresses `.test`, textes médicaux marqués « [FICTIF] », génération reproductible |

### 9.2 Performance (version 1.1, 20 utilisateurs simultanés)

| Mesure | Résultat | Seuil (ENF-05) |
|---|---|---|
| Temps de réponse, 100 appels par opération (CT-NF-01) | P95 de 8,3 ms (recherche) à 75,6 ms (connexion), 0 erreur | P95 < 1 000 ms |
| Charge, 20 utilisateurs pendant 3 min (CT-NF-02) | 1 355 requêtes, 0 échec, P95 global 49 ms, tableau de bord 41 ms, 7,6 requêtes/s | P95 < 1 s, tableau de bord < 2 s, 0 % d'erreur |
| Ressources du serveur (CT-NF-03) | Processeur 9 % en moyenne, 21,5 % au maximum ; mémoire 65,5 → 68,9 Mo, sans croissance continue | Stabilité |

La connexion est l'opération la plus lente, volontairement : le hachage des mots de passe est coûteux pour freiner les attaques par force brute. Les mesures ont été prises sur un poste de développement (client et serveur sur la même machine).

## 10. Évaluation globale de la qualité (ISO/IEC 25010)

Échelle : **satisfaisant** (exigences vérifiées sans réserve), **satisfaisant avec limites** (vérifié, mais dans un périmètre restreint), **non évalué**.

| Caractéristique | Sous-caractéristiques examinées | Éléments mesurés (version 1.1) | Appréciation |
|---|---|---|---|
| **Adéquation fonctionnelle** | Complétude, exactitude, pertinence | 50 EF et 34 RG couvertes ; 75 cas fonctionnels réussis ; règles métier (doublons, chevauchements, hospitalisations, indicateurs) correctes contre un oracle SQL ; 6 défauts fonctionnels de la 1.0 corrigés | Satisfaisant |
| **Performance** | Comportement temporel, utilisation des ressources, capacité | P95 ≤ 76 ms pour un seuil de 1 s ; 0 erreur sous 20 utilisateurs ; 9 % de processeur, mémoire stable | Satisfaisant avec limites : poste de développement, SQLite, petit volume de données |
| **Compatibilité** | Coexistence, interopérabilité (navigateurs) | Parcours réussi sur Chromium, Firefox, WebKit, Chrome, Edge ; API REST documentée (OpenAPI) | Satisfaisant ; WebKit vérifié sous Linux uniquement |
| **Utilisabilité** (capacité d'interaction) | Protection contre les erreurs de l'utilisateur, accessibilité de l'information | Messages en français nommant le champ (ENF-08) ; champs obligatoires signalés ; affichage correct de 390 à 1 920 px (ANO-07 corrigée) | Satisfaisant avec limites : aucun test avec des utilisateurs réels |
| **Fiabilité** | Tolérance aux pannes, récupérabilité, disponibilité | Transaction interrompue sans incohérence (CT-NF-08) ; reprise après arrêt du serveur sans perte (CT-NF-07) ; coupure réseau sans double création (CT-NF-09) | Satisfaisant avec limites : pas de test de longue durée ni de sauvegarde |
| **Sécurité** | Confidentialité, intégrité, non-répudiation, responsabilité, authenticité | § 9.1 : 100 % des accès non autorisés refusés, traçabilité complète, mots de passe hachés, sessions maîtrisées | Satisfaisant (critique en 1.0, corrigé et validé en 1.1) |
| **Maintenabilité** | Modularité, analysabilité, testabilité, modifiabilité | Code structuré (règles, services, API, interface) ; Ruff sans erreur ; 88 % de couverture ; 82 cas (API et interface) rejoués automatiquement à chaque commit ; les 7 corrections ont été localisées et validées en une journée | Satisfaisant |
| **Flexibilité** (portabilité) | Installabilité, adaptabilité | Installation reproductible (`requirements.txt`, versions figées) sous Windows et Linux | Satisfaisant avec limites : pas de test de montée de version ni d'autre base de données |
| **Sûreté** (safety) | — | Risques pour le patient couverts indirectement (identité, accès au dossier, cohérence des séjours) | Non évalué en tant que tel |

**Appréciation globale.** La version 1.1 atteint un niveau de qualité conforme aux critères d'acceptation, en particulier sur les caractéristiques les plus sensibles pour un système hospitalier — sécurité et adéquation fonctionnelle. Les limites portent sur la représentativité de l'environnement (performance, fiabilité), pas sur des défauts constatés.

## 11. Risques résiduels

| Risque résiduel | Origine | Niveau | Mesure proposée |
|---|---|---|---|
| Performances non vérifiées sur l'infrastructure réelle (réseau, base de production, volumes) | Tests sur poste local, SQLite, 30 patients | Moyen | Test de charge en préproduction, avec un volume représentatif |
| Certificat TLS de production non vérifié | Certificat de test (H09) | Moyen | Vérification du certificat et de la configuration TLS avant ouverture |
| Pas de jeton anti-falsification de requête (CSRF) sur les formulaires web | Observation de conception ; protection actuelle reposant sur l'attribut SameSite=Lax du cookie | Faible | Ajouter un jeton anti-CSRF (défense en profondeur) |
| CT-NF-07 et CT-NF-10 non rejoués sur la 1.1 | Régression ciblée par analyse d'impact | Faible | Les rejouer en préproduction |
| Indépendance réduite entre développement et test | Testeur et développeur de la démonstration confondus | Moyen | Revue des cas P1 par un tiers ; recette utilisateur par le personnel hospitalier |
| Pas de test d'utilisabilité avec les utilisateurs | Hors périmètre | Faible | Session de recette utilisateur (accueil, médecins, direction) |
| Tests de sécurité limités | Charges d'injection connues, pas de test d'intrusion | Moyen | Audit de sécurité spécialisé avant production |

## 12. Recommandations

**Préalables à la mise en production** (à réaliser sur l'environnement cible, sans nouveau développement) :
1. Rejouer la suite automatisée en préproduction, avec CT-NF-07 et CT-NF-10, et y mesurer la charge (CT-NF-02) sur un volume représentatif.
2. Installer un certificat TLS de production et vérifier la configuration (HTTPS obligatoire, cookie Secure).
3. Accomplir les formalités auprès de la Commission de protection des données personnelles (CDP) pour le traitement de données de santé, et définir la politique de conservation et de sauvegarde.
4. Organiser une recette utilisateur avec le personnel d'accueil, des médecins et la direction.

**Améliorations recommandées :**
5. Ajouter un jeton anti-CSRF aux formulaires web.
6. Faire réaliser un audit de sécurité (test d'intrusion) par une équipe indépendante.
7. Maintenir l'intégration continue comme condition de livraison : aucune version n'est livrée si une tâche est rouge.
8. Instrumenter les tests d'interface pour mesurer la couverture de l'interface web.

## 13. Décision de recette

### Version 1.0 — Recette défavorable

| Critère (analyse des exigences, § 5.3) | Mesure | Niveau atteint |
|---|---|---|
| Tc | 100 % | Favorable |
| Te | 100 % (P1 : 31 / 31) | Favorable |
| Tr | 90,9 % ; **5 cas P1 en échec** | **Défavorable** |
| Anomalies critiques ouvertes | **1** (ANO-01) | **Défavorable** |
| Anomalies majeures ouvertes | **3** | **Défavorable** |
| Performance | P95 50 ms | Favorable |

La faille de confidentialité ANO-01 suffit, à elle seule, à interdire une recette favorable (énoncé, § 6.4).

### Version 1.1 — Recette favorable

| Critère (analyse des exigences, § 5.3) | Seuil « favorable » | Mesure | Niveau atteint |
|---|---|---|---|
| Tc | 100 % | 94 / 94 = 100 % | Favorable |
| Te | 100 % des P1 et ≥ 95 % | P1 : 31 / 31 ; total 97,7 % | Favorable |
| Tr | 100 % des P1 et ≥ 95 % | P1 : 31 / 31 ; total 100 % | Favorable |
| Anomalies critiques ouvertes | 0 | 0 | Favorable |
| Anomalies majeures ouvertes | 0 | 0 | Favorable |
| Performance | P95 < 1 s sous 20 utilisateurs | P95 49 ms | Favorable |
| Faille critique de confidentialité ou atteinte à l'intégrité des données médicales | aucune | aucune (ANO-01 corrigée et validée) | Favorable |

**Décision : recette favorable pour SIGH-Démo 1.1.** La version satisfait l'ensemble des critères d'acceptation mesurables et peut être proposée à la mise en production, une fois réalisés les **préalables 1 à 4 du § 12**, qui portent sur l'environnement de production et non sur le produit. Les risques résiduels (§ 11) relèvent de la représentativité de l'environnement de test et font l'objet des recommandations 5 à 8.

*Mohamed KABORE, ingénieur QA — 1er décembre 2026*
