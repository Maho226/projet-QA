# ANO-07 — Pages plus larges que l'écran sur un téléphone (390 px)

| Champ | Valeur |
|---|---|
| Type | **Réelle** (défaut non introduit volontairement, découvert par la campagne) |
| Module | Interface web — compatibilité (Patients, Fiche patient, Rendez-vous) |
| Exigences | ENF-07, ENF-08 |
| Risque | R14 — fonction difficile à utiliser sur un écran (faible) |
| Cas de test | CT-NF-06 (P3) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11 (Chromium, Firefox), Ubuntu (WebKit) ; écran émulé 390 × 844 |
| Détection | 30/11/2026, KABORE Mohamed (test automatisé Playwright) |
| Gravité | Mineure |
| Priorité | Basse |
| Statut | **Validée (fermée)** le 01/12/2026, version 1.1 |

## Description

Sur un écran de 390 px de large, la liste des patients, la fiche patient et la liste des rendez-vous sont plus larges que l'écran : toute la page défile horizontalement, l'en-tête et le menu restent à 390 px, et les dernières colonnes (téléphone, adresse, actions « Annuler » et « Reporter ») sortent de l'écran. Les affichages à 1 920, 1 366 et 768 px sont corrects, ainsi que le tableau de bord et le formulaire de rendez-vous à 390 px.

## Reproduction

1. Se connecter avec le compte « accueil ».
2. Réduire la fenêtre à 390 × 844 (outils de développement > mode appareil).
3. Ouvrir Patients, la fiche du patient n° 3, puis Rendez-vous.

| Page | Attendu | Obtenu (largeur du document) |
|---|---|---|
| Patients | ≤ 390 px, tableau défilant dans son cadre | **591 px** (Chromium), 606 px (Firefox), 676 px (WebKit) |
| Fiche patient | ≤ 390 px | **437 px**, 440 px, 493 px |
| Rendez-vous | ≤ 390 px | **596 px**, 617 px, 665 px |

## Preuves

Captures à 390 px : PR-091, PR-089, PR-092 (Chromium), PR-111, PR-109, PR-112 (Firefox), PR-131, PR-129, PR-132 (WebKit) ; `resultats/ui_moteurs.csv` (PR-172) : `test_tailles_ecran[…-390-844]`.

## Analyse

Les tableaux (`width: 100%`) ne peuvent pas être plus étroits que leur contenu et ne sont placés dans aucun conteneur défilant ; sur la fiche patient, les tableaux d'historique et la liste des informations (deux colonnes de largeur fixe) produisent le même débordement.

**Impact.** Utilisation pénible sur téléphone ; risque de ne pas voir les actions de fin de ligne. Contournement : faire défiler la page horizontalement, ou utiliser une tablette ou un poste (768 px et plus : correct).

## Correction (version 1.1)

- Chaque tableau est placé dans un conteneur `.defilement` (`overflow-x: auto`) : il défile dans son propre cadre, la page garde la largeur de l'écran.
- Sur petit écran, la fiche patient passe sur une colonne et les valeurs longues (adresse électronique) peuvent être coupées à la ligne.

## Vérification (version 1.1)

CT-NF-06 : à 390 px, les pages gardent la largeur de l'écran et les tableaux défilent dans leur cadre, sur Chromium, Firefox et WebKit ; parcours d'interface réussis. Campagne de régression complète sans nouvelle anomalie. Preuves de la régression (`08_Regression/index_preuves.md`) : PR-100 à 103, PR-120 à 123, PR-140 à 143.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-NF-06 à 390 px, identique sur les trois moteurs |
| 01/12/2026 | Documentée, affectée | Gravité mineure, priorité basse |
| 01/12/2026 | Corrigée | Version 1.1 |
| 01/12/2026 | Retestée | Cas d'origine réussi sur la version 1.1 |
| 01/12/2026 | Validée (fermée) | Régression sans nouvelle anomalie (`08_Regression/rapport_regression.md`) |
