# Partie 3 — Techniques de conception des cas de test

Ce document justifie la conception du catalogue (`catalogue_cas_de_test.md` / `.xlsx`, 88 cas) : quelle technique a produit quels cas, et avec quelles données. Les exigences (EF, RG, ENF), les risques (R01 à R15) et les priorités (P1 à P3) sont ceux de `01_Analyse_Exigences/analyse_exigences.md`. La couverture des exigences est calculée automatiquement dans `matrice_tracabilite.md`.

**Convention des dates.** Le jeu de données est généré relativement au jour de génération J (`04_Jeux_Donnees`). J+1 désigne le lendemain, J−12 douze jours plus tôt, etc. Les cas restent ainsi valables quel que soit le jour d'exécution.

## 1. Démarche

1. Chaque exigence fonctionnelle et chaque règle de gestion est couverte par au moins un cas : un scénario nominal, puis les cas négatifs qu'elle implique.
2. Les règles portant sur des **domaines de valeurs** (téléphone, e-mail, mot de passe) sont traitées par **classes d'équivalence**, et celles portant sur des **bornes** (dates, horaires, durées, délais) par **valeurs limites**.
3. Les règles qui **combinent plusieurs conditions** (chevauchement, droits par profil, connexion, suppression) sont traitées par **tables de décision** : une colonne de la table = un cas ou une variante de cas.
4. Les **risques** élevés et critiques (R01, R02, R03, R06, R07, R09) reçoivent des cas dédiés, en priorité P1.
5. La priorité d'un cas est celle de l'exigence ou du risque qu'il vérifie (P1 = sécurité du patient, confidentialité, intégrité ; P2 = fonctionnalité importante ; P3 = impact limité).

| Technique | Cas | Exemples |
|---|---:|---|
| Scénario (cas d'utilisation) | 26 | CT-PAT-01, CT-RDV-01, CT-HOS-07, CT-NF-04 |
| Basé sur les risques | 23 | CT-DOS-04, CT-DOS-05, CT-AUT-04, CT-NF-08 |
| Test négatif | 16 | CT-PAT-13, CT-MED-08, CT-HOS-02 |
| Valeurs limites | 9 | CT-PAT-04, CT-RDV-05, CT-AUT-03, CT-HOS-06 |
| Classes d'équivalence | 7 | CT-PAT-03, CT-PAT-09, CT-AUT-07 |
| Table de décision | 7 | CT-RDV-07 à 09, CT-AUT-11, CT-PAT-11 |

Chaque cas est classé sous sa technique **principale** ; de nombreux cas en combinent plusieurs (un cas basé sur les risques est souvent aussi un test négatif).

## 2. Classes d'équivalence et valeurs limites

### 2.1 Classes d'équivalence

| Donnée (règle) | Classes valides | Classes invalides | Cas |
|---|---|---|---|
| Téléphone (RG-PAT-04 : `^(\+221)?[73]\d{8}$` après suppression des espaces) | Mobile 7x sans indicatif (771234567) ; avec indicatif +221 ; fixe 33 avec espaces | Trop court (12345) ; préfixe non autorisé (871234567) ; trop long (10 chiffres) ; non numérique (« abc ») | CT-PAT-03 |
| E-mail patient (RG-PAT-01, facultatif) | Absent ; adresse bien formée | Adresse incomplète (« fatou@ ») | CT-PAT-05 |
| Sexe (RG-PAT-03) | M ; F | Absent ; « X » | CT-PAT-02 |
| Mot de passe (RG-AUT-04) | ≥ 10 caractères avec majuscule, minuscule, chiffre (« Nouveau2026demo ») | Trop court (« Court1a ») ; sans majuscule (« sansmajuscule1 ») | CT-AUT-07 |
| Terme de recherche (EF-PAT-04) | Nom en minuscules ; en majuscules ; sans accent ; identifiant ; fragment de téléphone | — | CT-PAT-09 |
| Filtre de liste (EF-MED-05, EF-RDV-05/06) | Spécialité existante ; patient ; médecin | — | CT-MED-05, CT-RDV-12 |
| Taille d'écran (ENF-07) | Grand écran 1 920 ; portable 1 366 ; tablette 768 ; téléphone 390 | — | CT-NF-06 |

Une seule valeur par classe suffit en principe ; deux valeurs valides sont parfois prises pour couvrir les deux formats admis (avec ou sans indicatif).

### 2.2 Valeurs limites

Pour chaque borne, on teste la valeur à la limite et la première valeur au-delà (et, quand c'est utile, la dernière valeur en deçà).

| Règle | Borne | Valeurs testées | Attendu | Cas |
|---|---|---|---|---|
| RG-PAT-02 date de naissance | ≤ J et ≥ J − 120 ans | J ; J+1 ; J − 120 ans ; J − 120 ans − 1 jour | accepté ; refusé ; accepté ; refusé | CT-PAT-04 |
| RG-RDV-03 horaires | début ≥ 08 h 00, fin ≤ 18 h 00 | 08 h 00 ; 07 h 45 ; 17 h 30 + 30 min ; 17 h 45 + 30 min | accepté ; refusé ; accepté ; refusé | CT-RDV-05 |
| RG-RDV-04 durée | 15 ≤ durée ≤ 120 | 14 ; 15 ; 120 ; 121 | refusé ; accepté ; accepté ; refusé | CT-RDV-06 |
| RG-RDV-05 chevauchement | fin₁ = début₂ | 09 h 30–10 h 00 avant un rendez-vous à 10 h 00 | accepté (consécutif) | CT-RDV-09 |
| RG-HOS-02 admission | ≤ maintenant | maintenant + 1 h | refusé | CT-HOS-05 |
| RG-HOS-02 sortie | ≥ admission (date **et** heure) | veille ; même jour une heure avant ; égale à l'admission | refusé ; refusé ; accepté | CT-HOS-06 |
| RG-AUT-01 verrouillage | 5 échecs ; 15 min | 4 échecs ; 5 échecs ; + 16 min | connexion possible ; verrouillé ; déverrouillé | CT-AUT-03 |
| RG-AUT-02 session | 30 min d'inactivité | 29 min ; 31 min | session valide ; expirée | CT-AUT-05 |
| RG-AUT-03 jeton de réinitialisation | 15 min, usage unique | 2e utilisation ; utilisation après 16 min | refusé ; refusé | CT-AUT-08 |
| RG-TDB-02 période | début ≤ fin | un seul jour (début = fin) ; début > fin d'un jour | accepté ; refusé | CT-TDB-06 |
| EF-MED-07 disponibilités | 08 h 00 – 18 h 00 moins les créneaux occupés | médecin n° 1 à J+1, occupé de 10 h 00 à 11 h 00 | 08 h 00–10 h 00 et 11 h 00–18 h 00 | CT-MED-07 |

Les délais (15 et 30 minutes) sont testés avec une **horloge simulée** : l'application lit l'heure par une seule fonction (`app.config.maintenant`), que les tests automatisés remplacent. On évite ainsi d'attendre réellement 30 minutes, et le test est reproductible.

## 3. Tables de décision

### 3.1 Chevauchement de rendez-vous (RG-RDV-05)

Rendez-vous existant de référence : n° 13, médecin n° 1, J+1 de 10 h 00 à 10 h 30. Le nouveau rendez-vous [d, f[ chevauche l'existant [D, F[ si et seulement si **d < F et f > D**.

| Condition / règle | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|
| Même médecin | O | O | O | O | O | N |
| Rendez-vous existant actif (non annulé) | O | O | O | O | O | — |
| d < F (commence avant la fin de l'existant) | O | O | O | O | O | O |
| f > D (finit après le début de l'existant) | O | O | O | O | N | O |
| Position | même début | commence pendant | commence avant, finit pendant | englobe | consécutif (f = D) | autre médecin |
| Données | 10 h 00, 30 min | 10 h 15, 30 min | 09 h 45, 30 min | 09 h 30, 120 min | 09 h 30, 30 min | médecin n° 2, 10 h 00 |
| **Action attendue** | **409** | **409** | **409** | **409** | **201** | **201** |
| Cas | CT-RDV-07 a | CT-RDV-07 b | CT-RDV-08 a | CT-RDV-08 b | CT-RDV-09 a | CT-RDV-09 b |

La règle « rendez-vous annulé » (existant annulé : créneau libre) est couverte par CT-RDV-11.

### 3.2 Droits d'accès par profil (EF-AUT-07, RG-AUT-06, matrice § 1.8)

Accès direct à l'API avec le jeton de chaque profil (CT-AUT-11). Code attendu : 2xx = autorisé, 403 = refusé. « Ses patients » : patients ayant un rendez-vous ou une hospitalisation avec le médecin (dr.diallo = médecin n° 1).

| Ressource (requête) | Administrateur | Médecin (dr.diallo) | Accueil | Responsable |
|---|---|---|---|---|
| Lire les patients — `GET /api/patients` | 200 | 200 (ses patients) | 200 | 403 |
| Créer un patient — `POST /api/patients` | 201 | 403 | 201 | 403 |
| Lire les médecins — `GET /api/medecins` | 200 | 200 | 200 | 403 |
| Créer un médecin — `POST /api/medecins` | 201 | 403 | 403 | 403 |
| Lire les rendez-vous — `GET /api/rendez-vous` | 200 | 200 (les siens) | 200 | 403 |
| Planifier — `POST /api/rendez-vous` | 403 | 403 | 201 | 403 |
| Dossier de son patient — `GET /api/dossiers/1` | **403** | 200 | **403** | **403** |
| Dossier d'un autre médecin — `GET /api/dossiers/3` | 403 | **403** | 403 | 403 |
| Journal d'audit — `GET /api/audit` | 200 | 403 | 403 | 403 |
| Lire les hospitalisations — `GET /api/hospitalisations` | 200 | 200 (ses patients) | 200 | 403 |
| Admettre — `POST /api/hospitalisations` | 403 | 201 | 201 | 403 |
| Tableau de bord — `GET /api/tableau-de-bord` | 200 (complet) | 200 (ses indicateurs) | 200 (accueil) | 200 (agrégé) |

Les cellules en gras portent sur le contenu médical, refusé à tout profil autre que le médecin en charge (risque R01, P1) ; elles sont aussi vérifiées isolément par CT-DOS-04 et CT-DOS-05. La différence de **contenu** du tableau de bord selon le profil est vérifiée par CT-TDB-07 et CT-TDB-08, et l'interface web par CT-AUT-01 et CT-PAT-13.

### 3.3 Connexion (EF-AUT-01, EF-AUT-06, RG-AUT-01, RG-AUT-05)

| Condition / règle | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Identifiant existant | O | O | O | O | N |
| Compte verrouillé | N | N | O | N (verrou expiré) | — |
| Mot de passe correct | O | N | O | O | — |
| **Résultat** | session ouverte, compteur remis à 0 | échec, compteur + 1 (verrou au 5e) | refus | session ouverte | refus |
| **Message** | — | message unique | message unique | — | message unique |
| Cas | CT-AUT-01 | CT-AUT-02 a, CT-AUT-03 | CT-AUT-03 | CT-AUT-03 | CT-AUT-02 b |

### 3.4 Suppression d'un patient (EF-PAT-05, hypothèse H03)

| Condition / règle | R1 | R2 | R3 |
|---|---|---|---|
| Profil administrateur | O | O | N |
| Patient avec historique (rendez-vous, dossier, hospitalisation) | O | N | — |
| **Action attendue** | 409 : archivage obligatoire | 204 : suppression | 403 |
| Cas | CT-PAT-11 étape 1 | CT-PAT-11 étape 3 | CT-PAT-11 étape 2 |

### 3.5 Suspension d'un médecin (RG-MED-03, RG-RDV-02)

| Condition / règle | R1 | R2 |
|---|---|---|
| Médecin actif | O | N |
| **Planification ou admission** | acceptée | refusée (422) |
| Cas | CT-MED-06 étape 4 | CT-MED-06 étape 2, CT-RDV-03, CT-HOS-04 |

## 4. Scénarios

Les scénarios suivent un cas d'utilisation de bout en bout, tel qu'un utilisateur le réalise, et vérifient l'état final dans toutes les vues concernées :

| Scénario | Cas |
|---|---|
| Accueil d'un nouveau patient : création, fiche, modification, recherche | CT-PAT-01, CT-PAT-08, CT-PAT-09, CT-PAT-12 |
| Fin de suivi : archivage, archives consultables, planification refusée | CT-PAT-10 |
| Cycle de vie d'un rendez-vous : planification, modification, report, annulation et libération du créneau | CT-RDV-01, CT-RDV-10, CT-RDV-11 |
| Prise en charge médicale : création du dossier, consultation, modification versionnée, observation, audit | CT-DOS-01, CT-DOS-03, CT-DOS-06, CT-DOS-07 |
| Séjour hospitalier : admission, réaffectation, sortie, mise à jour du tableau de bord | CT-HOS-01, CT-HOS-09, CT-HOS-07, CT-TDB-04 |
| Session de travail : connexion, travail, déconnexion, retour arrière du navigateur | CT-AUT-01, CT-AUT-04 |
| Parcours principal multi-navigateurs | CT-NF-04, CT-NF-05 |

## 5. Tests négatifs

Les tests négatifs vérifient que le système **refuse** proprement une entrée ou une action interdite : bon code de réponse (401, 403, 404, 409, 422), message clair en français nommant le champ (ENF-08), aucune donnée créée ou modifiée, aucune trace technique (ENF-04).

| Famille | Cas |
|---|---|
| Champs obligatoires manquants ou hors domaine | CT-PAT-02, CT-MED-03 |
| Unicité (numéro professionnel, e-mail, dossier unique) | CT-MED-02, CT-DOS-02 |
| Références inexistantes ou inactives (patient, médecin, service, archivé, suspendu) | CT-RDV-02, CT-RDV-03, CT-HOS-02, CT-HOS-04 |
| Dates invalides ou passées | CT-RDV-04 |
| États interdits (séjour terminé, rendez-vous annulé) | CT-HOS-08, CT-RDV-11 étape 4 |
| Accès sans authentification ou hors profil | CT-AUT-10, CT-PAT-13, CT-MED-08, CT-RDV-13, CT-HOS-10 |

## 6. Tests basés sur les risques

| Risque (criticité) | Cas qui le couvrent | Priorité |
|---|---|---|
| R01 Accès non autorisé à un dossier (6, élevée) | CT-DOS-04, CT-DOS-05, CT-AUT-11, CT-TDB-08, CT-HOS-10 | P1 |
| R02 Fuite dans les erreurs ou journaux (6, élevée) | CT-DOS-09, CT-NF-11 | P1 |
| R03 Doublons de patients (9, critique) | CT-PAT-06, CT-PAT-07 | P1 |
| R04 Observation dans le mauvais dossier (3) | CT-DOS-07 (observation rattachée au dossier du patient indiqué) | P2 |
| R05 Double réservation d'un médecin (4) | CT-RDV-07, CT-RDV-08, CT-RDV-09 | P2 |
| R06 Compromission de compte (6, élevée) | CT-AUT-03, CT-AUT-07, CT-AUT-09 | P1 |
| R07 Session non invalidée (6, élevée) | CT-AUT-04, CT-AUT-05, CT-AUT-06, CT-NF-10 | P1 |
| R08 Injection SQL et XSS (3) | CT-AUT-12, CT-AUT-13 | P2 |
| R09 Modification médicale sans trace (6, élevée) | CT-DOS-06, CT-DOS-10, CT-DOS-01, CT-DOS-03 | P1 |
| R10 Hospitalisation incohérente (4) | CT-HOS-03, CT-HOS-06, CT-HOS-07, CT-HOS-08 | P1 |
| R11 Indicateurs faux (4) | CT-TDB-01 à CT-TDB-05 (comparaison à une requête de contrôle) | P2 |
| R12 Temps de réponse dégradés (4) | CT-NF-01, CT-NF-02, CT-NF-03 | P2 |
| R13 Incohérence après interruption (3) | CT-NF-07, CT-NF-08, CT-NF-09 | P1 |
| R14 Incompatibilité navigateur ou écran (2) | CT-NF-04, CT-NF-05, CT-NF-06 | P3 |
| R15 Données réelles dans les essais (3) | CT-NF-13 | P2 |

**Oracle des indicateurs (R11).** Chaque indicateur du tableau de bord est comparé à une requête SQL de contrôle écrite indépendamment de l'application, plutôt qu'à une valeur recopiée de l'écran.

## 7. Jeux de données utilisés

Les données de test proviennent du jeu fictif `04_Jeux_Donnees` (30 patients, 10 médecins, 5 spécialités, 20 rendez-vous, 10 dossiers, 10 hospitalisations, 6 comptes couvrant les 4 profils). Les cas de test s'appuient sur ses situations particulières :

| Situation du jeu de données | Utilisée par |
|---|---|
| Patients n° 1 et n° 14 : même nom « Diop Astou », dates de naissance différentes (homonymes légitimes) | CT-PAT-06, CT-PAT-07, CT-PAT-09 |
| Patient n° 19 « Touré » (nom accentué) | CT-PAT-07, CT-PAT-09 |
| Patients n° 29 et 30 archivés | CT-RDV-02, CT-HOS-02 |
| Médecin n° 10 suspendu | CT-RDV-03, CT-HOS-04 |
| Rendez-vous n° 13 et 14 consécutifs (médecin n° 1, J+1, 10 h 00–11 h 00) | CT-RDV-07 à 09, CT-MED-07 |
| Rendez-vous n° 12 annulé le jour J | CT-TDB-03, CT-RDV-12 |
| Patient n° 3, suivi uniquement par dr.sarr (rendez-vous et séjour n° 10) ; patient n° 1, suivi uniquement par dr.diallo | CT-PAT-12, CT-HOS-09, CT-DOS-04, CT-AUT-11 (§ 3.2) |
| Patient n° 26 avec une hospitalisation en cours | CT-HOS-03 |
| Compte « accueil.verrou » réservé aux essais de verrouillage | CT-AUT-03 |

Les cas qui modifient les données (création, annulation, sortie…) sont exécutés sur une base régénérée, dans l'ordre du catalogue ; les tests automatisés régénèrent une base neuve pour chaque test.
