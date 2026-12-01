# ANO-01 — Dossier médical lisible par l'accueil, le responsable et l'administrateur

| Champ | Valeur |
|---|---|
| Type | **Simulée** (défaut introduit volontairement dans la version 1.0, hypothèse H11) |
| Module | Dossiers médicaux — contrôle d'accès |
| Exigences | RG-DOS-02, EF-AUT-07, ENF-01, matrice des droits (§ 1.8), hypothèse H06 |
| Risque | R01 — accès non autorisé à un dossier médical (élevé) |
| Cas de test | CT-DOS-05 (P1), CT-AUT-11 (P1) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11, Python 3.14.0 ; reproduit dans l'intégration continue (Ubuntu) |
| Détection | 30/11/2026, KABORE Mohamed (tests automatisés d'API) |
| Gravité | **Critique** — exposition de données de santé, données sensibles (loi n° 2008-12, art. 4) |
| Priorité | Immédiate |
| Statut | **Validée (fermée)** le 01/12/2026, version 1.1 |

## Description

Un utilisateur authentifié dont le profil n'est pas « médecin » (agent d'accueil, responsable hospitalier, administrateur) obtient le contenu complet d'un dossier médical — antécédents et observations — en appelant directement l'API. Seul le médecin qui n'a pas le patient en charge est refusé.

## Reproduction

1. Base régénérée (`python 04_Jeux_Donnees/generer_donnees.py`), serveur démarré.
2. `POST /api/auth/connexion` avec `{"identifiant": "accueil", "mot_de_passe": "Accueil2026demo"}` ; relever le jeton.
3. `GET /api/dossiers/1` avec l'en-tête `Authorization: Bearer <jeton>`.
4. Recommencer avec les comptes « responsable » et « admin ».

| Attendu | Obtenu |
|---|---|
| 403 « acces_refuse » pour les trois profils, aucun contenu médical, refus tracé dans le journal d'audit | **200** et le dossier complet (antécédents, observations) pour les trois profils |

CT-AUT-11 confirme que l'écart est limité aux dossiers médicaux : 6 combinaisons profil × ressource sur 48 sont en écart, toutes sur `GET /api/dossiers/{id}` : accueil, responsable et administrateur, pour le patient n° 1 comme pour le patient n° 3 ; les refus attendus pour le médecin (patient n° 3) et pour toutes les autres ressources sont corrects.

## Preuves

`05_Execution_Preuves/resultats/api.csv` (PR-169) et `rapports/rapport_api.xml` (PR-166) : `test_profils_non_medicaux[accueil|responsable|admin]` — « dossier médical lu par le profil … : 200 » ; `test_matrice_des_droits[GET /api/dossiers/1 accueil]` — « assert 200 == 403 ». Même résultat dans l'intégration continue (runs des commits `379af74` à `89aea80`).

## Analyse

La route `GET /api/dossiers/{patient_id}` n'impose pas de profil (dépendance `utilisateur_courant`), contrairement aux autres routes des dossiers (`exiger_roles(MEDECIN)`). Le contrôle délégué au service (`services._controler_acces_dossier`) ne refuse que le cas « médecin sans prise en charge » : tout autre profil passe.

**Impact.** Divulgation de données de santé à des agents qui n'en ont pas besoin pour leur mission (principe du moindre privilège) ; manquement aux mesures de sécurité exigées par la loi n° 2008-12 (art. 71). Aucun contournement acceptable côté utilisateur.

## Correction (version 1.1)

`app/services.py`, `_controler_acces_dossier` : l'accès est refusé à **tout profil autre que médecin**, et au médecin qui n'a pas le patient en charge ; chaque refus reste journalisé (« refuse ») dans le journal d'audit. Le contrôle s'applique à toutes les opérations sur le dossier (consultation, création, modification, observation, versions).

## Vérification (version 1.1)

CT-DOS-05 : 403 pour accueil, responsable et administrateur, refus journalisés ; CT-AUT-11 : 48 combinaisons sur 48 conformes ; CT-DOS-01 à 10 réussis. Campagne de régression complète sans nouvelle anomalie. Preuves de la régression (`08_Regression/index_preuves.md`) : PR-163, PR-160.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-DOS-05 et CT-AUT-11 ; faille de confidentialité remontée immédiatement (plan de test, § 7.3) ; aucun autre cas bloqué |
| 01/12/2026 | Documentée | Fiche et preuves |
| 01/12/2026 | Affectée | Gravité critique, priorité immédiate |
| 01/12/2026 | Corrigée | Version 1.1 |
| 01/12/2026 | Retestée | Cas d'origine réussi sur la version 1.1 |
| 01/12/2026 | Validée (fermée) | Régression sans nouvelle anomalie (`08_Regression/rapport_regression.md`) |
