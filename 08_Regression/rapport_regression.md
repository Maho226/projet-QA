# Rapport de régression — SIGH-Démo 1.1

Campagne exécutée le 1er décembre 2026 sur la version 1.1 (étiquette `v1.1`, commit `9b046a0`), selon le périmètre et la procédure de `README.md`. Les résultats bruts sont dans ce dossier ; `bilan_execution.md` et `index_preuves.md` sont produits par `consolider.py` (preuves PR-nnn de la régression).

## 1. Résultat global

| Indicateur | Version 1.0 | Version 1.1 |
|---|---|---|
| Cas exécutés / conçus (Te) | 88 / 88 — 100 % | 86 / 88 — **97,7 %** (CT-NF-07 et CT-NF-10 non rejoués, § 4) |
| Cas réussis / exécutés (Tr) | 80 / 88 — 90,9 % | 86 / 86 — **100 %** |
| Cas échoués / exécutés (Tf) | 8 / 88 — 9,1 % | 0 / 86 — **0 %** |
| Exigences couvertes / identifiées (Tc) | 94 / 94 — 100 % | 94 / 94 — **100 %** |
| Cas P1 réussis | 26 / 31 | **31 / 31** |
| Cas bloqués | 0 | 0 |
| Couverture de code (tests d'API) | 88 % | 88 % |

| Exécution | Version 1.0 | Version 1.1 |
|---|---|---|
| Tests d'API (poste Windows) | 158 réussis, 16 échoués | **174 réussis** (PR-163) |
| Interface Chromium + Firefox (poste) | 64 réussis, 6 échoués | **70 réussis** (PR-166) |
| Interface WebKit (intégration continue) | 32 réussis, 3 échoués | **35 réussis** (PR-167) |
| Parcours Chrome et Edge (poste) | 2 réussis | **2 réussis** (PR-164, PR-165) |
| Intégration continue (CT-NF-12) | Ruff vert, tests rouges | **Entièrement verte** (PR-153) |

## 2. Retest des anomalies

| Anomalie | Cas d'origine | Résultat en 1.0 | Résultat en 1.1 | Preuves 1.1 | Décision |
|---|---|---|---|---|---|
| ANO-01 Dossier médical lisible par d'autres profils | CT-DOS-05, CT-AUT-11 | 200 pour accueil, responsable, administrateur ; 6 écarts sur 48 dans la matrice | 403 pour les trois profils, refus journalisés ; 48 / 48 conformes | PR-163, PR-160 | **Validée** |
| ANO-02 Session non invalidée | CT-AUT-04 | Ancien jeton accepté (200) | Ancien jeton refusé (401) ; retour arrière renvoie à la connexion | PR-163, PR-061 à 063 | **Validée** |
| ANO-03 Doublon casse et accents | CT-PAT-07 | « DIOP astou » et « Toure » acceptés (201) | 409 « doublon » pour les deux variantes | PR-163 | **Validée** |
| ANO-04 Chevauchement de rendez-vous | CT-RDV-08 | 09 h 45 et rendez-vous englobant acceptés | 409 dans les deux cas ; message affiché dans l'interface | PR-163, PR-031 à 033 | **Validée** |
| ANO-05 Sortie avant l'admission | CT-HOS-06 | Sortie le même jour, une heure avant : 200 | 422 ; la veille refusée, l'heure d'admission acceptée | PR-163 | **Validée** |
| ANO-06 Rendez-vous du jour | CT-TDB-03 | 4 (annulé compté) | 3, égal à la requête de contrôle, API et page | PR-163, PR-073 à 075 | **Validée** |
| ANO-07 Affichage à 390 px | CT-NF-06 | Pages de 437 à 676 px | Pages à la largeur de l'écran ; tableaux défilant dans leur cadre, sur les trois moteurs | PR-100 à 103, PR-120 à 123, PR-140 à 143 | **Validée** |

## 3. Non-régression

- **Cas voisins des corrections**, rejoués et réussis : CT-PAT-06, 08, 09 (doublon exact, modification, homonymes légitimes) ; CT-RDV-07, 09, 10, 11 et CT-MED-07 (autres lignes de la table de décision, report, annulation, disponibilités) ; CT-DOS-01 à 10 (accès du médecin en charge, audit) ; CT-AUT-01 à 13 (connexion, verrouillage, expiration, cookie) ; CT-HOS-07, 08 et CT-TDB-01 à 08 (sortie nominale, autres indicateurs).
- **Suite complète** : les 86 cas rejoués réussissent ; **aucune nouvelle anomalie**.
- **Contrôle avant livraison** : lors du développement de la version 1.1, une première version de la correction d'ANO-01, placée dans la mauvaise fonction, a fait échouer 26 tests d'API (création et consultation des patients refusées). Elle a été reprise avant la livraison : c'est le rôle attendu de la suite automatisée, et cet état intermédiaire n'a jamais été livré.

### Performance

| Mesure | Version 1.0 | Version 1.1 | Seuil |
|---|---|---|---|
| CT-NF-01 — P95 le plus élevé (connexion) | 46,2 ms | 75,6 ms | 1 000 ms |
| CT-NF-01 — P95 du tableau de bord | 10,2 ms | 8,8 ms | 2 000 ms |
| CT-NF-02 — requêtes, échecs, P95 global, débit | 1 339 ; 0 ; 50 ms ; 7,5 req/s | 1 355 ; 0 ; 49 ms ; 7,6 req/s | P95 < 1 000 ms, 0 échec |
| CT-NF-03 — processeur moyen / maximal | 10,0 % / 19,9 % | 9,0 % / 21,5 % | — |
| CT-NF-03 — mémoire début → fin | 65,5 → 68,8 Mo | 65,5 → 68,9 Mo | pas de croissance continue |

Tous les seuils restent respectés. La hausse du P95 de la connexion (46 → 76 ms) ne provient pas des corrections : le code de la connexion n'a pas été modifié. Elle reflète la variabilité des mesures sur un poste de travail (autres processus actifs), sans approcher le seuil.

## 4. Cas non rejoués

| Cas | Justification (analyse d'impact) | Risque résiduel |
|---|---|---|
| CT-NF-07 Arrêt et reprise du serveur | Démarrage, connexion à la base et transactions inchangés | Faible |
| CT-NF-10 HTTPS | Création du cookie et configuration TLS inchangées ; seule la déconnexion est modifiée, couverte par CT-AUT-04 | Faible |

Ces deux cas (P2) restent réussis en version 1.0 ; ils sont à rejouer lors de toute modification du démarrage, de la configuration du serveur ou de la création des sessions.

## 5. Conclusion

Les 7 anomalies sont corrigées et **validées** ; elles passent à l'état « Validée (fermée) » dans `07_Anomalies`. La régression ne révèle aucune nouvelle anomalie, et les performances restent conformes. La version 1.1 satisfait les critères de sortie du plan de test (§ 7.2) ; la décision de recette est prise dans le rapport de recette (`09_Rapport_Recette`).
