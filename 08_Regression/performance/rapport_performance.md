# Résultats de performance (CT-NF-01 à CT-NF-03)

Exécution du 2026-12-01 09:29 — poste : Windows 11, Intel64 Family 6 Model 186 Stepping 3, GenuineIntel, 12 cœurs logiques, 31.6 Go de mémoire — Python 3.14.0 — serveur Uvicorn (1 processus) et client sur le même poste.

## CT-NF-01 — Temps de réponse (100 appels séquentiels par opération)

| operation | appels | erreurs | moyenne_ms | p50_ms | p95_ms | max_ms | seuil_ms | conforme |
|---|---|---|---|---|---|---|---|---|
| Connexion | 100 | 0 | 64.4 | 64.9 | 75.6 | 86.7 | 1000 | oui |
| Liste des patients | 100 | 0 | 11.0 | 9.6 | 17.9 | 27.8 | 1000 | oui |
| Recherche de patient | 100 | 0 | 6.8 | 6.6 | 8.3 | 9.9 | 1000 | oui |
| Création de rendez-vous | 100 | 0 | 19.4 | 17.9 | 26.0 | 29.6 | 1000 | oui |
| Tableau de bord | 100 | 0 | 7.2 | 6.8 | 8.8 | 18.3 | 2000 | oui |

## CT-NF-02 — Charge de 20 utilisateurs simultanés (montée 60 s, durée totale 180 s)

| requete | requetes | echecs | taux_erreur_pct | moyenne_ms | p95_ms | debit_req_s | seuil_ms | conforme |
|---|---|---|---|---|---|---|---|---|
| GET /api/patients | 229 | 0 | 0.0 | 21.6 | 45.0 | 1.28 | 1000 | oui |
| GET /api/patients/{id} | 209 | 0 | 0.0 | 19.6 | 46.0 | 1.17 | 1000 | oui |
| GET /api/patients?q= | 271 | 0 | 0.0 | 22.8 | 42.0 | 1.52 | 1000 | oui |
| GET /api/rendez-vous | 213 | 0 | 0.0 | 25.7 | 49.0 | 1.19 | 1000 | oui |
| GET /api/tableau-de-bord | 344 | 0 | 0.0 | 20.1 | 41.0 | 1.93 | 2000 | oui |
| POST /api/auth/connexion | 20 | 0 | 0.0 | 59.1 | 86.0 | 0.11 | 1000 | oui |
| POST /api/patients | 69 | 0 | 0.0 | 27.6 | 46.0 | 0.39 | 1000 | oui |
| Aggregated | 1355 | 0 | 0.0 | 22.7 | 49.0 | 7.6 | 1000 | oui |

## CT-NF-03 — Ressources du processus serveur pendant la charge

- Mesures : 178 (une par seconde, processus serveur et ses processus enfants) — détail dans `nf03_ressources.csv`.
- Processeur : moyenne 9.0 %, maximum 21.5 % (100 % = un cœur).
- Mémoire : 65.5 Mo au début, 68.9 Mo à la fin, maximum 68.9 Mo ; moyenne du premier dixième 65.7 Mo, du dernier dixième 68.7 Mo.

Seuils (ENF-05) : P95 < 1 000 ms, tableau de bord < 2 000 ms, 0 % d'erreur.
