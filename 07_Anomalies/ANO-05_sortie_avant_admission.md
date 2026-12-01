# ANO-05 — Sortie acceptée le jour de l'admission à une heure antérieure

| Champ | Valeur |
|---|---|
| Type | **Simulée** (défaut introduit volontairement dans la version 1.0, hypothèse H11) |
| Module | Gestion des hospitalisations |
| Exigences | RG-HOS-02, EF-HOS-05 |
| Risque | R10 — hospitalisation incohérente (moyen) |
| Cas de test | CT-HOS-06 (P1) |
| Version, environnement | SIGH-Démo 1.0 — Windows 11, Python 3.14.0 ; reproduit dans l'intégration continue (Ubuntu) |
| Détection | 30/11/2026, KABORE Mohamed (test automatisé d'API, valeurs limites) |
| Gravité | Moyenne |
| Priorité | Normale |
| Statut | Corrigée dans la version 1.1, à retester |

## Description

La règle « la date de sortie ne peut pas être antérieure à l'admission » ne compare que les dates, sans les heures. Une sortie enregistrée le jour de l'admission, mais à une heure antérieure, est acceptée, et le séjour passe au statut « terminée » avec une durée négative. Une sortie la veille de l'admission est bien refusée.

## Reproduction

Séjour n° 8 : admission à J−2, 10 h 00. Profil « accueil », `POST /api/hospitalisations/8/sortie` :

| Valeur limite | Attendu | Obtenu |
|---|---|---|
| J−3, 12 h 00 (veille) | 422 « antérieure à l'admission » | 422 (conforme) |
| **J−2, 09 h 00 (même jour, une heure avant)** | 422 | **200**, statut « terminée » |
| J−2, 10 h 00 (égale à l'admission) | 200 | 200 (conforme) |

## Preuves

`resultats/api.csv` (PR-169), `rapports/rapport_api.xml` (PR-166) : `test_sortie_anterieure_a_admission[meme-jour-heure-avant]` — « sortie du 2026-11-28T09:00:00 : 200 ».

## Analyse

`app/services.py`, `enregistrer_sortie` : la comparaison porte sur `sortie.date()` et `admission.date()`.

**Impact.** Séjour clôturé avec une durée négative, visible dans l'historique du patient et les statistiques. Gravité moyenne : l'écart est limité à quelques heures le même jour, et l'erreur de saisie est visible dans l'historique. Contournement : contrôle visuel de l'heure de sortie à la saisie.

## Correction (version 1.1)

`enregistrer_sortie` compare les dates **et** heures complètes : `sortie < admission` est refusé.

## Vérification prévue

Rejeu de CT-HOS-06 (trois valeurs limites), CT-HOS-07 et CT-HOS-08 (sortie nominale et séjour terminé), CT-TDB-04 et de la campagne de régression complète.

## Historique

| Date | État | Commentaire |
|---|---|---|
| 30/11/2026 | Détectée | Échec de CT-HOS-06, valeur « même jour, une heure avant » |
| 01/12/2026 | Documentée, affectée | Gravité moyenne, priorité normale |
| 01/12/2026 | Corrigée | Version 1.1 |
