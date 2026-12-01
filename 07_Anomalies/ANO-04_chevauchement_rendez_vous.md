# ANO-04 — Chevauchement accepté quand le nouveau rendez-vous commence avant l'existant

| Champ | Valeur |
|---|---|
| Type | **Simulée** (défaut introduit volontairement dans la version 1.0, hypothèse H11) |
| Module | Gestion des rendez-vous |
| Exigences | EF-RDV-08, RG-RDV-05 |
| Risque | R05 — double réservation d'un médecin (moyen) |
| Cas de test | CT-RDV-08 (P2) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11 (Chromium, Firefox), Ubuntu (API, Chromium, Firefox, WebKit) |
| Détection | 30/11/2026, KABORE Mohamed (tests automatisés d'API et d'interface) |
| Gravité | Majeure |
| Priorité | Haute |
| Statut | **Validée (fermée)** le 01/12/2026, version 1.1 |

## Description

Un médecin peut recevoir deux rendez-vous simultanés lorsque le nouveau rendez-vous **commence avant** un rendez-vous existant et se termine pendant celui-ci, ou l'englobe. Un nouveau rendez-vous qui commence pendant l'existant est bien refusé (CT-RDV-07 réussi), et les rendez-vous consécutifs restent acceptés (CT-RDV-09 réussi).

## Reproduction

Rendez-vous existant n° 13 : médecin n° 1, J+1 de 10 h 00 à 10 h 30. Profil « accueil », planifier pour le médecin n° 1 à J+1 :

| Variante (table de décision § 3.1) | Attendu | Obtenu |
|---|---|---|
| R3 : 09 h 45, 30 min (finit pendant le n° 13) | 409 « Le médecin a déjà un rendez-vous sur ce créneau. » | **201**, rendez-vous créé |
| R4 : 09 h 30, 120 min (englobe les n° 13 et 14) | 409 | **201**, rendez-vous créé |

Dans l'interface (Rendez-vous > Nouveau rendez-vous, 09:45), le message « Rendez-vous planifié. » s'affiche au lieu de l'erreur.

## Preuves

`resultats/api.csv` (PR-169) : `test_chevauchement_commence_avant[commence-avant-finit-pendant]` et `[englobe]` — « chevauchement accepté : 201 » ; captures de l'interface après planification à 09 h 45 : PR-031 (Chromium), PR-032 (Firefox), PR-033 (WebKit).

## Analyse

`app/regles.py`, `chevauche` : la fonction teste seulement si le **début** du nouveau créneau tombe dans le créneau existant (`autre_debut <= debut < autre_fin`), au lieu de tester l'intersection des deux intervalles.

**Impact.** Double réservation du médecin ; un des deux patients attend ou n'est pas reçu. Contournement : consulter les disponibilités du médecin (CT-MED-07, correctes) avant de planifier.

## Correction (version 1.1)

`chevauche` teste l'intersection des intervalles semi-ouverts : `debut < autre_fin and autre_debut < fin`. Les créneaux consécutifs (fin de l'un = début de l'autre) restent autorisés.

## Vérification (version 1.1)

CT-RDV-08 : 409 à 09 h 45 et pour le rendez-vous englobant, message affiché dans l'interface ; CT-RDV-07, 09, 10, 11 et CT-MED-07 réussis. Campagne de régression complète sans nouvelle anomalie. Preuves de la régression (`08_Regression/index_preuves.md`) : PR-163, PR-031 à 033.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-RDV-08 (API, Chromium, Firefox, WebKit) |
| 01/12/2026 | Documentée, affectée | Gravité majeure, priorité haute |
| 01/12/2026 | Corrigée | Version 1.1 |
| 01/12/2026 | Retestée | Cas d'origine réussi sur la version 1.1 |
| 01/12/2026 | Validée (fermée) | Régression sans nouvelle anomalie (`08_Regression/rapport_regression.md`) |
