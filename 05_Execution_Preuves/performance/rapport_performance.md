# Résultats de performance (CT-NF-01 à CT-NF-03)

Exécution du 2026-11-30 18:09 — poste : Windows 11, Intel64 Family 6 Model 186 Stepping 3, GenuineIntel, 12 cœurs logiques, 31.6 Go de mémoire — Python 3.14.0 — serveur Uvicorn (1 processus) et client sur le même poste.

## CT-NF-01 — Temps de réponse (100 appels séquentiels par opération)

| operation | appels | erreurs | moyenne_ms | p50_ms | p95_ms | max_ms | seuil_ms | conforme |
|---|---|---|---|---|---|---|---|---|
| Connexion | 100 | 0 | 36.2 | 34.0 | 46.2 | 52.9 | 1000 | oui |
| Liste des patients | 100 | 0 | 8.8 | 8.4 | 17.7 | 32.4 | 1000 | oui |
| Recherche de patient | 100 | 0 | 7.8 | 7.7 | 9.6 | 13.6 | 1000 | oui |
| Création de rendez-vous | 100 | 0 | 17.3 | 17.1 | 22.2 | 27.9 | 1000 | oui |
| Tableau de bord | 100 | 0 | 7.9 | 7.5 | 10.2 | 17.7 | 2000 | oui |

## CT-NF-02 — Charge de 20 utilisateurs simultanés (montée 60 s, durée totale 180 s)

| requete | requetes | echecs | taux_erreur_pct | moyenne_ms | p95_ms | debit_req_s | seuil_ms | conforme |
|---|---|---|---|---|---|---|---|---|
| GET /api/patients | 260 | 0 | 0.0 | 24.3 | 46.0 | 1.46 | 1000 | oui |
| GET /api/patients/{id} | 198 | 0 | 0.0 | 21.3 | 43.0 | 1.11 | 1000 | oui |
| GET /api/patients?q= | 257 | 0 | 0.0 | 21.3 | 41.0 | 1.44 | 1000 | oui |
| GET /api/rendez-vous | 207 | 0 | 0.0 | 26.4 | 49.0 | 1.16 | 1000 | oui |
| GET /api/tableau-de-bord | 340 | 0 | 0.0 | 22.0 | 46.0 | 1.9 | 2000 | oui |
| POST /api/auth/connexion | 20 | 0 | 0.0 | 66.1 | 85.0 | 0.11 | 1000 | oui |
| POST /api/patients | 57 | 0 | 0.0 | 28.5 | 40.0 | 0.32 | 1000 | oui |
| Aggregated | 1339 | 0 | 0.0 | 23.8 | 50.0 | 7.5 | 1000 | oui |

## CT-NF-03 — Ressources du processus serveur pendant la charge

- Mesures : 177 (une par seconde, processus serveur et ses processus enfants) — détail dans `nf03_ressources.csv`.
- Processeur : moyenne 10.0 %, maximum 19.9 % (100 % = un cœur).
- Mémoire : 65.5 Mo au début, 68.8 Mo à la fin, maximum 68.8 Mo ; moyenne du premier dixième 65.7 Mo, du dernier dixième 68.7 Mo.

Seuils (ENF-05) : P95 < 1 000 ms, tableau de bord < 2 000 ms, 0 % d'erreur.
