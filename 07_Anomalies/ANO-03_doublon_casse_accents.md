# ANO-03 — Doublon de patient non détecté si la casse ou les accents diffèrent

| Champ | Valeur |
|---|---|
| Type | **Simulée** (défaut introduit volontairement dans la version 1.0, hypothèse H11) |
| Module | Gestion des patients |
| Exigences | EF-PAT-07, RG-PAT-05, hypothèse H02 |
| Risque | R03 — doublons de patients, confusion d'identité (critique) |
| Cas de test | CT-PAT-07 (P1) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11, Python 3.14.0 ; reproduit dans l'intégration continue (Ubuntu) |
| Détection | 30/11/2026, KABORE Mohamed (test automatisé d'API) |
| Gravité | Majeure |
| Priorité | Haute |
| Statut | **Validée (fermée)** le 01/12/2026, version 1.1 |

## Description

Le contrôle des doublons (même nom, même prénom, même date de naissance) ne reconnaît que l'écriture strictement identique. Un patient déjà enregistré peut être créé une seconde fois en changeant la casse (« DIOP astou ») ou en omettant un accent (« Toure » pour « Touré »), situations courantes à l'accueil. Le doublon exact est bien refusé (CT-PAT-06 réussi).

## Reproduction

Profil « accueil », `POST /api/patients` (autres champs valides) :

| Variante | Patient existant | Attendu | Obtenu |
|---|---|---|---|
| a) « DIOP » / « astou » / 2002-11-11 | n° 1 Diop Astou, 2002-11-11 | 409 « doublon » | **201**, patient créé |
| b) « Toure » / « Abdoulaye » / 1948-05-11 | n° 19 Touré Abdoulaye, 1948-05-11 | 409 « doublon » | **201**, patient créé |

## Preuves

`resultats/api.csv` (PR-169), `rapports/rapport_api.xml` (PR-166) : `test_doublon_casse_accents[casse]` et `[accents]` — « doublon accepté : 201 ».

## Analyse

`app/regles.py`, `cle_doublon` : la clé de comparaison reprend le nom et le prénom tels quels ; la fonction de normalisation `sans_accents` existe mais n'est pas utilisée.

**Impact.** Deux fiches pour une même personne : historique médical scindé, risque de soins sur un dossier incomplet (R03, criticité 9). Contournement : rechercher systématiquement le patient avant toute création (la recherche, elle, ignore la casse et les accents).

## Correction (version 1.1)

`cle_doublon` normalise le nom et le prénom avant comparaison : suppression des accents, casse ignorée (`casefold`), espaces multiples réduits.

## Vérification (version 1.1)

CT-PAT-07 : 409 « doublon » pour « DIOP astou » et « Toure » ; CT-PAT-06, 08 et 09 réussis (les homonymes de dates différentes restent acceptés). Campagne de régression complète sans nouvelle anomalie. Preuves de la régression (`08_Regression/index_preuves.md`) : PR-163.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-PAT-07 (2 variantes) |
| 01/12/2026 | Documentée, affectée | Gravité majeure, priorité haute |
| 01/12/2026 | Corrigée | Version 1.1 |
| 01/12/2026 | Retestée | Cas d'origine réussi sur la version 1.1 |
| 01/12/2026 | Validée (fermée) | Régression sans nouvelle anomalie (`08_Regression/rapport_regression.md`) |
