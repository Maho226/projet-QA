# Partie 5 — Anomalies

Ce dossier contient le registre des anomalies détectées pendant la campagne sur SIGH-Démo 1.0, une fiche par anomalie (`ANO-nn_….md`) et leur cycle de vie. Les preuves citées (PR-nnn) sont indexées dans `05_Execution_Preuves/index_preuves.md`.

> **Anomalies simulées et réelles (hypothèse H11).** Aucune application n'étant fournie, la campagne porte sur SIGH-Démo, développée pour l'occasion. Six défauts ont été **introduits volontairement** dans la version 1.0 afin d'exercer la détection, le cycle de vie et la régression : ce sont les anomalies **simulées** ANO-01 à ANO-06. Elles ont été détectées par les cas de test du catalogue, conçus à partir des exigences, sans référence à ces défauts. ANO-07 est une anomalie **réelle** : elle n'a pas été introduite volontairement et a été découverte par le cas CT-NF-06.

## 1. Registre

| ID | Titre | Type | Module | Cas de test | Gravité | Priorité | Statut |
|---|---|---|---|---|---|---|---|
| [ANO-01](ANO-01_dossier_medical_accessible.md) | Dossier médical lisible par l'accueil, le responsable et l'administrateur | Simulée | Dossiers médicaux | CT-DOS-05, CT-AUT-11 | **Critique** | Immédiate | **Validée (fermée)** |
| [ANO-02](ANO-02_session_non_invalidee.md) | La déconnexion n'invalide pas la session | Simulée | Authentification | CT-AUT-04 | Majeure | Haute | **Validée (fermée)** |
| [ANO-03](ANO-03_doublon_casse_accents.md) | Doublon de patient non détecté si la casse ou les accents diffèrent | Simulée | Patients | CT-PAT-07 | Majeure | Haute | **Validée (fermée)** |
| [ANO-04](ANO-04_chevauchement_rendez_vous.md) | Chevauchement accepté quand le nouveau rendez-vous commence avant l'existant | Simulée | Rendez-vous | CT-RDV-08 | Majeure | Haute | **Validée (fermée)** |
| [ANO-05](ANO-05_sortie_avant_admission.md) | Sortie acceptée le jour de l'admission à une heure antérieure | Simulée | Hospitalisations | CT-HOS-06 | Moyenne | Normale | **Validée (fermée)** |
| [ANO-06](ANO-06_rendez_vous_du_jour.md) | « Rendez-vous aujourd'hui » compte les rendez-vous annulés | Simulée | Tableau de bord | CT-TDB-03 | Moyenne | Normale | **Validée (fermée)** |
| [ANO-07](ANO-07_affichage_390px.md) | Pages plus larges que l'écran sur un téléphone (390 px) | **Réelle** | Interface (compatibilité) | CT-NF-06 | Mineure | Basse | **Validée (fermée)** |

**Synthèse :** 7 anomalies détectées sur la version 1.0 — 1 critique, 3 majeures, 2 moyennes, 1 mineure ; 6 simulées, 1 réelle. Toutes corrigées dans la version 1.1, retestées et **validées** le 01/12/2026 (`08_Regression/rapport_regression.md`) ; aucune anomalie ouverte, aucune rouverte.

## 2. Échelles

| Gravité | Définition |
|---|---|
| **Critique** | Atteinte à la confidentialité des données de santé, à la sécurité du patient ou à l'intégrité des données médicales, ou plateforme inutilisable. Interdit une recette favorable. |
| **Majeure** | Règle de gestion ou de sécurité importante non respectée, sans exposition directe de données médicales ; risque d'erreur de prise en charge ou de compromission. |
| **Moyenne** | Résultat erroné sur une fonction secondaire ou dans un cas limite ; un contournement existe. |
| **Mineure** | Gêne d'utilisation ou de présentation, sans perte de fonction ni de donnée. |

| Priorité de correction | Délai |
|---|---|
| Immédiate | Avant toute poursuite de la recette ; correctif livré seul si nécessaire |
| Haute | Dans la version corrective suivante |
| Normale | Dans la version corrective suivante, après les priorités hautes |
| Basse | Planifiée selon la charge |

## 3. Cycle de vie

```mermaid
stateDiagram-v2
    [*] --> Détectée
    Détectée --> Documentée : fiche rédigée, preuves jointes
    Documentée --> Rejetée : non reproductible ou hors application
    Documentée --> Affectée : gravité et priorité fixées
    Affectée --> Différée : correction reportée (décision tracée)
    Affectée --> EnCorrection
    Différée --> EnCorrection
    EnCorrection --> Corrigée : correctif livré dans une version identifiée
    Corrigée --> Retestée : cas de test d'origine rejoué
    Retestée --> Validée : cas réussi et régression sans nouvelle anomalie
    Retestée --> Rouverte : échec persistant ou effet de bord
    Rouverte --> EnCorrection
    Validée --> [*]
    Rejetée --> [*]
```

| État | Responsable | Condition de sortie |
|---|---|---|
| Détectée | Testeur | Écart entre le résultat obtenu et le résultat attendu d'un cas de test |
| Documentée | Testeur | Fiche complète : reproduction, attendu, obtenu, preuves, gravité proposée |
| Affectée | Responsable du projet | Gravité et priorité validées, développeur désigné |
| En correction / Corrigée | Développeur | Correctif livré dans une version identifiée (1.1) |
| Retestée | Testeur | Cas de test d'origine rejoué sur la nouvelle version |
| Validée (fermée) | Testeur | Cas réussi et campagne de régression sans nouvelle anomalie |
| Rouverte | Testeur | Échec persistant, ou nouvelle anomalie causée par la correction |
| Rejetée | Testeur et responsable | Écart non reproductible, ou dû à l'outillage de test et non à l'application |

**Écarts rejetés.** Les incidents de l'outillage relevés pendant l'exécution (instabilité de WebKit sous Windows, mesure CT-NF-03 sur le mauvais processus, magasin de cookies de WebKit) ont été analysés puis **rejetés** comme anomalies de l'application : ils sont décrits dans `05_Execution_Preuves/analyse_execution.md` (§ 4).

**Limite d'indépendance.** Le testeur est aussi le développeur de l'application de démonstration (plan de test, § 2.3) : les rôles d'affectation et de correction sont joués par la même personne, mais chaque correction n'est validée que par le rejeu des cas de test et la campagne de régression.
