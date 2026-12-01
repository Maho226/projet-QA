# ANO-02 — La déconnexion n'invalide pas la session

| Champ | Valeur |
|---|---|
| Type | **Simulée** (défaut introduit volontairement dans la version 1.0, hypothèse H11) |
| Module | Authentification et gestion des accès |
| Exigences | EF-AUT-02, ENF-02 |
| Risque | R07 — session non invalidée sur un poste partagé (élevé) |
| Cas de test | CT-AUT-04 (P1) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11, Python 3.14.0 ; reproduit dans l'intégration continue (Ubuntu) |
| Détection | 30/11/2026, KABORE Mohamed (test automatisé d'API) |
| Gravité | Majeure |
| Priorité | Haute |
| Statut | **Validée (fermée)** le 01/12/2026, version 1.1 |

## Description

Après une déconnexion, le jeton de session reste valide côté serveur : toute requête qui le présente est encore acceptée jusqu'à l'expiration normale (30 minutes d'inactivité). Dans l'interface, le navigateur supprime son cookie, ce qui masque le défaut à l'utilisateur ; mais un jeton copié (en-tête `Authorization`, cookie intercepté sur un poste partagé) reste utilisable.

## Reproduction

1. `POST /api/auth/connexion` avec le compte « accueil » ; relever le jeton.
2. `GET /api/patients` avec ce jeton : 200.
3. `POST /api/auth/deconnexion` avec ce jeton : 204.
4. `GET /api/patients` avec le même jeton.

| Attendu | Obtenu |
|---|---|
| 401 « Authentification requise » | **200** et la liste des patients |

Le volet « interface » de CT-AUT-04 (retour arrière du navigateur après déconnexion) réussit, car le cookie est supprimé côté navigateur (PR-061 à PR-063).

## Preuves

`resultats/api.csv` (PR-169), `rapports/rapport_api.xml` (PR-166) : `test_deconnexion_invalide_le_jeton` — « jeton encore accepté après déconnexion : 200 ». Le journal capturé par Pytest montre la séquence `POST /api/auth/deconnexion 204` puis `GET /api/patients 200`.

## Analyse

`app/securite.py`, fonction `deconnecter` : elle ne modifie pas la table `sessions`, si bien que la session reste marquée valide.

**Impact.** Sur un poste d'accueil partagé, la session d'un agent peut être réutilisée après sa déconnexion ; accès aux données administratives des patients sous l'identité d'un autre utilisateur. Contournement partiel : fermer le navigateur (le cookie est supprimé), sans effet sur un jeton déjà copié.

## Correction (version 1.1)

`deconnecter` marque la session comme invalide (`UPDATE sessions SET valide = 0`), dans une transaction ; `utilisateur_courant` refuse déjà toute session invalide (401).

## Vérification (version 1.1)

CT-AUT-04 : l'ancien jeton est refusé (401) après déconnexion ; le retour arrière du navigateur renvoie à la connexion ; CT-AUT-05 et CT-AUT-01 à 13 réussis. Campagne de régression complète sans nouvelle anomalie. Preuves de la régression (`08_Regression/index_preuves.md`) : PR-163, PR-061 à 063.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-AUT-04 (volet API) |
| 01/12/2026 | Documentée, affectée | Gravité majeure, priorité haute |
| 01/12/2026 | Corrigée | Version 1.1 |
| 01/12/2026 | Retestée | Cas d'origine réussi sur la version 1.1 |
| 01/12/2026 | Validée (fermée) | Régression sans nouvelle anomalie (`08_Regression/rapport_regression.md`) |
