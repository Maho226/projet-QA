# ANO-06 — « Rendez-vous aujourd'hui » compte les rendez-vous annulés

| Champ | Valeur |
|---|---|
| Type | **Simulée** (défaut introduit volontairement dans la version 1.0, hypothèse H11) |
| Module | Tableau de bord |
| Exigences | EF-TDB-03, RG-TDB-01 |
| Risque | R11 — indicateurs différents des données réelles (moyen) |
| Cas de test | CT-TDB-03 (P2) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11 (API, Chromium, Firefox), Ubuntu (API, Chromium, Firefox, WebKit) |
| Détection | 30/11/2026, KABORE Mohamed (tests automatisés, oracle SQL indépendant) |
| Gravité | Moyenne |
| Priorité | Normale |
| Statut | Corrigée dans la version 1.1, à retester |

## Description

L'indicateur « rendez-vous aujourd'hui » inclut les rendez-vous annulés. Les autres indicateurs (patients, médecins actifs, hospitalisations en cours, consultations par spécialité) sont conformes à la base.

## Reproduction

Données initiales du jour J : 4 rendez-vous, dont le n° 12 annulé.

1. Se connecter avec le compte « responsable » et ouvrir le tableau de bord.
2. Requête de contrôle : `SELECT COUNT(*) FROM rendez_vous WHERE date(debut) = J AND statut != 'annule'`.

| Attendu | Obtenu |
|---|---|
| 3 (égal à la requête de contrôle) | **4** (API et page) |

Le défaut touche aussi le compte « accueil » et le médecin concerné (dr.diallo), dont le tableau de bord inclut le même rendez-vous annulé.

## Preuves

`resultats/api.csv` (PR-169) : `test_rendez_vous_du_jour_sans_annules` — « indicateur 4, base 3 » ; captures de la page du responsable : PR-149 (Chromium), PR-153 (Firefox), PR-157 (WebKit).

## Analyse

`app/services.py`, `tableau_de_bord` : la requête de comptage filtre sur la date mais pas sur le statut.

**Impact.** Activité du jour surévaluée pour la direction et l'accueil ; décisions d'organisation (effectifs, salles) faussées. Contournement : consulter la liste des rendez-vous du jour, qui exclut les annulés.

## Correction (version 1.1)

La requête exclut les rendez-vous de statut « annule », pour tous les profils.

## Vérification prévue

Rejeu de CT-TDB-01 à CT-TDB-08 (tous les indicateurs, contre l'oracle SQL) et de la campagne de régression complète.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-TDB-03 (API et interface, trois moteurs) |
| 01/12/2026 | Documentée, affectée | Gravité moyenne, priorité normale |
| 01/12/2026 | Corrigée | Version 1.1 |
