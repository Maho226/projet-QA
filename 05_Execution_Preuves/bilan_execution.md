# Bilan d'exécution — SIGH-Démo 1.0

> Fichier généré par `consolider.py` à partir des résultats bruts de ce dossier.

## Indicateurs

| Indicateur | Formule | Valeur |
|---|---|---|
| Taux d'exécution Te | exécutés / conçus × 100 = 88 / 88 | **100,0 %** |
| Taux de réussite Tr | réussis / exécutés × 100 = 80 / 88 | **90,9 %** |
| Taux d'échec Tf | échoués / exécutés × 100 = 8 / 88 | **9,1 %** |
| Taux de couverture des exigences Tc | exigences couvertes par un cas exécuté / identifiées × 100 = 94 / 94 | **100,0 %** |

Cas conçus : 88 — réussis : 80 — échoués : 8 — **bloqués : 0** — **non exécutés : 0** (les cas bloqués et non exécutés ne sont pas comptés parmi les exécutés).

## Résultats par module

| Module | Conçus | Réussis | Échoués | Bloqués | Non exécutés |
|---|---:|---:|---:|---:|---:|
| Patients | 13 | 12 | 1 | 0 | 0 |
| Médecins | 8 | 8 | 0 | 0 | 0 |
| Rendez-vous | 13 | 12 | 1 | 0 | 0 |
| Authentification | 13 | 11 | 2 | 0 | 0 |
| Dossiers médicaux | 10 | 9 | 1 | 0 | 0 |
| Hospitalisations | 10 | 9 | 1 | 0 | 0 |
| Tableau de bord | 8 | 7 | 1 | 0 | 0 |
| Performance | 3 | 3 | 0 | 0 | 0 |
| Compatibilité | 3 | 2 | 1 | 0 | 0 |
| Fiabilité | 3 | 3 | 0 | 0 | 0 |
| Sécurité | 2 | 2 | 0 | 0 | 0 |
| Maintenabilité | 1 | 1 | 0 | 0 | 0 |
| Conformité | 1 | 1 | 0 | 0 | 0 |

## Cas échoués, bloqués ou non exécutés

| ID | Priorité | Objectif | Statut |
|---|---|---|---|
| CT-PAT-07 | P1 | Refuser un doublon écrit avec une autre casse ou d'autres accents | Échoué |
| CT-RDV-08 | P2 | Refuser un rendez-vous qui commence avant un rendez-vous existant et le chevauche | Échoué |
| CT-AUT-04 | P1 | Invalider la session à la déconnexion | Échoué |
| CT-AUT-11 | P1 | Appliquer la matrice des droits par accès direct à l'API | Échoué |
| CT-DOS-05 | P1 | Refuser le dossier aux profils non médicaux (accès direct) | Échoué |
| CT-HOS-06 | P1 | Refuser une date de sortie antérieure à l'admission (valeurs limites) | Échoué |
| CT-TDB-03 | P2 | Afficher les rendez-vous du jour sans les rendez-vous annulés | Échoué |
| CT-NF-06 | P3 | Vérifier l'affichage sur quatre tailles d'écran | Échoué |

## Détail par cas

| ID | Module | Priorité | Mode | Tests réussis / exécutés | Statut | Preuves |
|---|---|---|---|---|---|---|
| CT-PAT-01 | Patients | P1 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-001 à PR-006 |
| CT-PAT-02 | Patients | P2 | M+A | 7 / 7 | Réussi | PR-169, PR-172, PR-173 ; PR-007 à PR-009 |
| CT-PAT-03 | Patients | P2 | A | 7 / 7 | Réussi | PR-169 |
| CT-PAT-04 | Patients | P2 | A | 4 / 4 | Réussi | PR-169 |
| CT-PAT-05 | Patients | P3 | A | 3 / 3 | Réussi | PR-169 |
| CT-PAT-06 | Patients | P1 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-010 à PR-012 |
| CT-PAT-07 | Patients | P1 | A | 0 / 2 | Échoué | PR-169 |
| CT-PAT-08 | Patients | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-013 à PR-015 |
| CT-PAT-09 | Patients | P3 | M+A | 8 / 8 | Réussi | PR-169, PR-172, PR-173 ; PR-016 à PR-018 |
| CT-PAT-10 | Patients | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-019 à PR-021 |
| CT-PAT-11 | Patients | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-PAT-12 | Patients | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-022 à PR-024 |
| CT-PAT-13 | Patients | P1 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-025 à PR-027 |
| CT-MED-01 | Médecins | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-MED-02 | Médecins | P2 | A | 2 / 2 | Réussi | PR-169 |
| CT-MED-03 | Médecins | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-MED-04 | Médecins | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-MED-05 | Médecins | P3 | A | 1 / 1 | Réussi | PR-169 |
| CT-MED-06 | Médecins | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-MED-07 | Médecins | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-MED-08 | Médecins | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-RDV-01 | Rendez-vous | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-028 à PR-030 |
| CT-RDV-02 | Rendez-vous | P2 | A | 2 / 2 | Réussi | PR-169 |
| CT-RDV-03 | Rendez-vous | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-RDV-04 | Rendez-vous | P2 | A | 3 / 3 | Réussi | PR-169 |
| CT-RDV-05 | Rendez-vous | P2 | A | 4 / 4 | Réussi | PR-169 |
| CT-RDV-06 | Rendez-vous | P3 | A | 4 / 4 | Réussi | PR-169 |
| CT-RDV-07 | Rendez-vous | P2 | A | 2 / 2 | Réussi | PR-169 |
| CT-RDV-08 | Rendez-vous | P2 | M+A | 0 / 5 | Échoué | PR-169, PR-172, PR-173 ; PR-031 à PR-033 |
| CT-RDV-09 | Rendez-vous | P2 | A | 2 / 2 | Réussi | PR-169 |
| CT-RDV-10 | Rendez-vous | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-034 à PR-039 |
| CT-RDV-11 | Rendez-vous | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-040 à PR-042 |
| CT-RDV-12 | Rendez-vous | P3 | A | 1 / 1 | Réussi | PR-169 |
| CT-RDV-13 | Rendez-vous | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-01 | Authentification | P1 | M+A | 16 / 16 | Réussi | PR-169, PR-172, PR-173 ; PR-043 à PR-054 |
| CT-AUT-02 | Authentification | P1 | M+A | 7 / 7 | Réussi | PR-169, PR-172, PR-173 ; PR-055 à PR-060 |
| CT-AUT-03 | Authentification | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-04 | Authentification | P1 | M+A | 3 / 4 | Échoué | PR-169, PR-172, PR-173 ; PR-061 à PR-063 |
| CT-AUT-05 | Authentification | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-06 | Authentification | P1 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 |
| CT-AUT-07 | Authentification | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-08 | Authentification | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-09 | Authentification | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-10 | Authentification | P1 | M+A | 15 / 15 | Réussi | PR-169, PR-172, PR-173 |
| CT-AUT-11 | Authentification | P1 | A | 42 / 48 | Échoué | PR-169 |
| CT-AUT-12 | Authentification | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-AUT-13 | Authentification | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-064 à PR-066 |
| CT-DOS-01 | Dossiers médicaux | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-02 | Dossiers médicaux | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-03 | Dossiers médicaux | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-04 | Dossiers médicaux | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-05 | Dossiers médicaux | P1 | A | 0 / 3 | Échoué | PR-169 |
| CT-DOS-06 | Dossiers médicaux | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-07 | Dossiers médicaux | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-08 | Dossiers médicaux | P3 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-09 | Dossiers médicaux | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-DOS-10 | Dossiers médicaux | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-01 | Hospitalisations | P1 | M+A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-02 | Hospitalisations | P2 | A | 2 / 2 | Réussi | PR-169 |
| CT-HOS-03 | Hospitalisations | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-04 | Hospitalisations | P2 | A | 2 / 2 | Réussi | PR-169 |
| CT-HOS-05 | Hospitalisations | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-06 | Hospitalisations | P1 | A | 2 / 3 | Échoué | PR-169 |
| CT-HOS-07 | Hospitalisations | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-08 | Hospitalisations | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-09 | Hospitalisations | P3 | A | 1 / 1 | Réussi | PR-169 |
| CT-HOS-10 | Hospitalisations | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-TDB-01 | Tableau de bord | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 |
| CT-TDB-02 | Tableau de bord | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 |
| CT-TDB-03 | Tableau de bord | P2 | M+A | 0 / 4 | Échoué | PR-169, PR-172, PR-173 |
| CT-TDB-04 | Tableau de bord | P2 | A | 1 / 1 | Réussi | PR-169 |
| CT-TDB-05 | Tableau de bord | P2 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 |
| CT-TDB-06 | Tableau de bord | P3 | M+A | 4 / 4 | Réussi | PR-169, PR-172, PR-173 ; PR-067 à PR-069 |
| CT-TDB-07 | Tableau de bord | P2 | A | 4 / 4 | Réussi | PR-169 |
| CT-TDB-08 | Tableau de bord | P1 | M+A | 1 / 1 | Réussi | PR-169 |
| CT-NF-01 | Performance | P2 | A | 1 / 1 | Réussi | PR-070 |
| CT-NF-02 | Performance | P2 | A | 1 / 1 | Réussi | PR-071 |
| CT-NF-03 | Performance | P3 | M+A | 1 / 1 | Réussi | PR-072 |
| CT-NF-04 | Compatibilité | P3 | A | 3 / 3 | Réussi | PR-172, PR-173 ; PR-073 à PR-076 |
| CT-NF-05 | Compatibilité | P3 | M+A | 2 / 2 | Réussi | PR-170, PR-171 ; PR-077, PR-078 |
| CT-NF-06 | Compatibilité | P3 | M+A | 9 / 12 | Échoué | PR-172, PR-173 ; PR-079 à PR-138 |
| CT-NF-07 | Fiabilité | P2 | M | 1 / 1 | Réussi (Serveur arrêté sans exposer de données, service rétabli, patient conservé, session toujours valide) | PR-139 à PR-141 |
| CT-NF-08 | Fiabilité | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-NF-09 | Fiabilité | P2 | A | 3 / 3 | Réussi | PR-172, PR-173 ; PR-142 à PR-144 |
| CT-NF-10 | Sécurité | P2 | M | 1 / 1 | Réussi (Connexion TLS (certificat de test auto-signé), cookie avec HttpOnly, Secure et SameSite=Lax) | PR-145, PR-146 |
| CT-NF-11 | Sécurité | P1 | A | 1 / 1 | Réussi | PR-169 |
| CT-NF-12 | Maintenabilité | P3 | A | 1 / 1 | Réussi (Ruff, tests d'API avec couverture et tests d'interface sur 3 moteurs exécutés pour chaque commit) | PR-147 |
| CT-NF-13 | Conformité | P2 | A | 1 / 1 | Réussi | PR-169 |
