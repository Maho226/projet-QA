# Catalogue des cas de test — SIGH-Démo

> Fichier généré par `generer_catalogue.py` à partir de `cas_de_test.py` (ne pas modifier à la main).
> Version Excel identique : `catalogue_cas_de_test.xlsx`.

**Conventions.** J = jour de génération des données ; « PC » = préconditions communes : base régénérée par `python 04_Jeux_Donnees/generer_donnees.py` le jour J, application démarrée sur http://127.0.0.1:8000. Mode : M = manuel, A = automatisé, M+A = les deux. Priorités et techniques : voir `techniques_conception.md`.

## Synthèse

**88 cas de test.**

| Module | Cas |
|---|---:|
| Patients | 13 |
| Médecins | 8 |
| Rendez-vous | 13 |
| Authentification | 13 |
| Dossiers médicaux | 10 |
| Hospitalisations | 10 |
| Tableau de bord | 8 |
| Performance | 3 |
| Compatibilité | 3 |
| Fiabilité | 3 |
| Sécurité | 2 |
| Maintenabilité | 1 |
| Conformité | 1 |

| Priorité | Cas |
|---|---:|
| P1 | 31 |
| P2 | 44 |
| P3 | 13 |

| Technique | Cas |
|---|---:|
| Scénario | 26 |
| Basé sur les risques | 23 |
| Test négatif | 16 |
| Valeurs limites | 9 |
| Classes d'équivalence | 7 |
| Table de décision | 7 |

## Vue d'ensemble

| ID | Module | Objectif | Priorité | Technique | Mode | Statut |
|---|---|---|---|---|---|---|
| [CT-PAT-01](#ct-pat-01) | Patients | Enregistrer un patient complet (scénario nominal) | P1 | Scénario | M+A | Non exécuté |
| [CT-PAT-02](#ct-pat-02) | Patients | Refuser un patient dont un champ obligatoire est vide ou hors domaine | P2 | Test négatif | M+A | Non exécuté |
| [CT-PAT-03](#ct-pat-03) | Patients | Contrôler le format du téléphone (classes d'équivalence) | P2 | Classes d'équivalence | A | Non exécuté |
| [CT-PAT-04](#ct-pat-04) | Patients | Contrôler les limites de la date de naissance | P2 | Valeurs limites | A | Non exécuté |
| [CT-PAT-05](#ct-pat-05) | Patients | Adresse électronique facultative mais contrôlée | P3 | Classes d'équivalence | A | Non exécuté |
| [CT-PAT-06](#ct-pat-06) | Patients | Refuser un doublon exact | P1 | Basé sur les risques (R03) | M+A | Non exécuté |
| [CT-PAT-07](#ct-pat-07) | Patients | Refuser un doublon écrit avec une autre casse ou d'autres accents | P1 | Basé sur les risques (R03) | A | Non exécuté |
| [CT-PAT-08](#ct-pat-08) | Patients | Modifier un patient sans altérer son identifiant ni sa date d'enregistrement | P2 | Scénario | M+A | Non exécuté |
| [CT-PAT-09](#ct-pat-09) | Patients | Rechercher un patient par nom, identifiant ou téléphone | P3 | Classes d'équivalence | M+A | Non exécuté |
| [CT-PAT-10](#ct-pat-10) | Patients | Archiver un patient : hors des listes actives, historique conservé, plus de rendez-vous | P2 | Scénario | M+A | Non exécuté |
| [CT-PAT-11](#ct-pat-11) | Patients | Supprimer un patient selon les règles de gestion | P2 | Table de décision | A | Non exécuté |
| [CT-PAT-12](#ct-pat-12) | Patients | Consulter la fiche et l'historique d'un patient | P2 | Scénario | M+A | Non exécuté |
| [CT-PAT-13](#ct-pat-13) | Patients | Empêcher l'accès aux patients par un profil non autorisé | P1 | Test négatif | M+A | Non exécuté |
| [CT-MED-01](#ct-med-01) | Médecins | Enregistrer un médecin (scénario nominal) | P2 | Scénario | A | Non exécuté |
| [CT-MED-02](#ct-med-02) | Médecins | Refuser un numéro professionnel ou un e-mail déjà utilisé | P2 | Test négatif | A | Non exécuté |
| [CT-MED-03](#ct-med-03) | Médecins | Refuser une spécialité inexistante ou un champ manquant | P2 | Test négatif | A | Non exécuté |
| [CT-MED-04](#ct-med-04) | Médecins | Modifier un médecin et réaffecter sa spécialité | P2 | Scénario | A | Non exécuté |
| [CT-MED-05](#ct-med-05) | Médecins | Lister les médecins d'une spécialité | P3 | Classes d'équivalence | A | Non exécuté |
| [CT-MED-06](#ct-med-06) | Médecins | Suspendre puis réactiver un médecin ; effet sur la planification | P2 | Table de décision | A | Non exécuté |
| [CT-MED-07](#ct-med-07) | Médecins | Calculer les disponibilités d'un médecin | P2 | Valeurs limites | A | Non exécuté |
| [CT-MED-08](#ct-med-08) | Médecins | Refuser la gestion des médecins aux profils non autorisés | P1 | Test négatif | A | Non exécuté |
| [CT-RDV-01](#ct-rdv-01) | Rendez-vous | Planifier un rendez-vous (scénario nominal) | P2 | Scénario | M+A | Non exécuté |
| [CT-RDV-02](#ct-rdv-02) | Rendez-vous | Refuser un rendez-vous pour un patient inexistant ou archivé | P2 | Test négatif | A | Non exécuté |
| [CT-RDV-03](#ct-rdv-03) | Rendez-vous | Refuser un rendez-vous avec un médecin suspendu | P2 | Test négatif | A | Non exécuté |
| [CT-RDV-04](#ct-rdv-04) | Rendez-vous | Refuser une date passée ou invalide | P2 | Test négatif | A | Non exécuté |
| [CT-RDV-05](#ct-rdv-05) | Rendez-vous | Respecter les limites des horaires de consultation | P2 | Valeurs limites | A | Non exécuté |
| [CT-RDV-06](#ct-rdv-06) | Rendez-vous | Respecter les limites de durée | P3 | Valeurs limites | A | Non exécuté |
| [CT-RDV-07](#ct-rdv-07) | Rendez-vous | Refuser un rendez-vous qui commence pendant un rendez-vous existant | P2 | Table de décision | A | Non exécuté |
| [CT-RDV-08](#ct-rdv-08) | Rendez-vous | Refuser un rendez-vous qui commence avant un rendez-vous existant et le chevauche | P2 | Table de décision | M+A | Non exécuté |
| [CT-RDV-09](#ct-rdv-09) | Rendez-vous | Accepter les rendez-vous consécutifs ou chez un autre médecin | P2 | Table de décision | A | Non exécuté |
| [CT-RDV-10](#ct-rdv-10) | Rendez-vous | Modifier puis reporter un rendez-vous avec les mêmes contrôles | P2 | Scénario | M+A | Non exécuté |
| [CT-RDV-11](#ct-rdv-11) | Rendez-vous | Annuler un rendez-vous : retiré des actifs, créneau libéré, plus modifiable | P2 | Scénario | M+A | Non exécuté |
| [CT-RDV-12](#ct-rdv-12) | Rendez-vous | Consulter les rendez-vous d'un patient et d'un médecin | P3 | Classes d'équivalence | A | Non exécuté |
| [CT-RDV-13](#ct-rdv-13) | Rendez-vous | Refuser la gestion des rendez-vous aux profils non autorisés | P1 | Test négatif | A | Non exécuté |
| [CT-AUT-01](#ct-aut-01) | Authentification | Se connecter avec chacun des quatre profils | P1 | Scénario | M+A | Non exécuté |
| [CT-AUT-02](#ct-aut-02) | Authentification | Afficher le même message d'échec que l'identifiant existe ou non | P1 | Test négatif | M+A | Non exécuté |
| [CT-AUT-03](#ct-aut-03) | Authentification | Verrouiller le compte après 5 échecs pendant 15 minutes | P1 | Valeurs limites | A | Non exécuté |
| [CT-AUT-04](#ct-aut-04) | Authentification | Invalider la session à la déconnexion | P1 | Basé sur les risques (R07) | M+A | Non exécuté |
| [CT-AUT-05](#ct-aut-05) | Authentification | Expirer la session après 30 minutes d'inactivité | P1 | Valeurs limites | A | Non exécuté |
| [CT-AUT-06](#ct-aut-06) | Authentification | Protéger le cookie et le jeton de session | P1 | Basé sur les risques (R07) | M+A | Non exécuté |
| [CT-AUT-07](#ct-aut-07) | Authentification | Modifier son mot de passe selon la politique | P2 | Classes d'équivalence | A | Non exécuté |
| [CT-AUT-08](#ct-aut-08) | Authentification | Réinitialiser un mot de passe oublié | P1 | Scénario | A | Non exécuté |
| [CT-AUT-09](#ct-aut-09) | Authentification | Ne jamais stocker les mots de passe en clair | P1 | Basé sur les risques (R06) | A | Non exécuté |
| [CT-AUT-10](#ct-aut-10) | Authentification | Refuser l'accès sans authentification | P1 | Test négatif | M+A | Non exécuté |
| [CT-AUT-11](#ct-aut-11) | Authentification | Appliquer la matrice des droits par accès direct à l'API | P1 | Table de décision | A | Non exécuté |
| [CT-AUT-12](#ct-aut-12) | Authentification | Résister à l'injection SQL dans les champs de saisie (environnement autorisé) | P2 | Basé sur les risques (R08) | A | Non exécuté |
| [CT-AUT-13](#ct-aut-13) | Authentification | Neutraliser le script intersite (XSS) à l'affichage | P2 | Basé sur les risques (R08) | M+A | Non exécuté |
| [CT-DOS-01](#ct-dos-01) | Dossiers médicaux | Créer le dossier médical d'un patient pris en charge | P1 | Scénario | A | Non exécuté |
| [CT-DOS-02](#ct-dos-02) | Dossiers médicaux | Refuser un second dossier pour le même patient | P1 | Test négatif | A | Non exécuté |
| [CT-DOS-03](#ct-dos-03) | Dossiers médicaux | Consulter un dossier en tant que médecin autorisé ; consultation tracée | P1 | Scénario | A | Non exécuté |
| [CT-DOS-04](#ct-dos-04) | Dossiers médicaux | Refuser le dossier à un médecin qui n'a pas le patient en charge ; refus tracé | P1 | Basé sur les risques (R01) | A | Non exécuté |
| [CT-DOS-05](#ct-dos-05) | Dossiers médicaux | Refuser le dossier aux profils non médicaux (accès direct) | P1 | Basé sur les risques (R01) | A | Non exécuté |
| [CT-DOS-06](#ct-dos-06) | Dossiers médicaux | Modifier les antécédents avec conservation de la version précédente | P1 | Basé sur les risques (R09) | A | Non exécuté |
| [CT-DOS-07](#ct-dos-07) | Dossiers médicaux | Ajouter une observation datée et signée | P2 | Scénario | A | Non exécuté |
| [CT-DOS-08](#ct-dos-08) | Dossiers médicaux | Consulter l'historique des consultations depuis le dossier | P3 | Scénario | A | Non exécuté |
| [CT-DOS-09](#ct-dos-09) | Dossiers médicaux | Ne divulguer aucune donnée médicale dans les erreurs et les journaux | P1 | Basé sur les risques (R02) | A | Non exécuté |
| [CT-DOS-10](#ct-dos-10) | Dossiers médicaux | Garantir que le journal d'audit n'est ni modifiable ni supprimable | P2 | Basé sur les risques (R09) | A | Non exécuté |
| [CT-HOS-01](#ct-hos-01) | Hospitalisations | Admettre un patient (scénario nominal) | P1 | Scénario | M+A | Non exécuté |
| [CT-HOS-02](#ct-hos-02) | Hospitalisations | Refuser l'admission d'un patient inexistant ou archivé | P2 | Test négatif | A | Non exécuté |
| [CT-HOS-03](#ct-hos-03) | Hospitalisations | Refuser une seconde hospitalisation en cours | P1 | Basé sur les risques (R10) | A | Non exécuté |
| [CT-HOS-04](#ct-hos-04) | Hospitalisations | Refuser un médecin suspendu ou un service inexistant | P2 | Test négatif | A | Non exécuté |
| [CT-HOS-05](#ct-hos-05) | Hospitalisations | Refuser une date d'admission future | P2 | Valeurs limites | A | Non exécuté |
| [CT-HOS-06](#ct-hos-06) | Hospitalisations | Refuser une date de sortie antérieure à l'admission (valeurs limites) | P1 | Valeurs limites | A | Non exécuté |
| [CT-HOS-07](#ct-hos-07) | Hospitalisations | Enregistrer la sortie et mettre à jour le statut | P1 | Scénario | A | Non exécuté |
| [CT-HOS-08](#ct-hos-08) | Hospitalisations | Refuser toute action sur un séjour terminé | P2 | Test négatif | A | Non exécuté |
| [CT-HOS-09](#ct-hos-09) | Hospitalisations | Réaffecter le service et le médecin d'un séjour ; consulter les séjours | P3 | Scénario | A | Non exécuté |
| [CT-HOS-10](#ct-hos-10) | Hospitalisations | Limiter l'accès aux hospitalisations selon le profil | P1 | Test négatif | A | Non exécuté |
| [CT-TDB-01](#ct-tdb-01) | Tableau de bord | Afficher le nombre total de patients conforme à la base | P2 | Scénario | M+A | Non exécuté |
| [CT-TDB-02](#ct-tdb-02) | Tableau de bord | Afficher le nombre de médecins actifs conforme à la base | P2 | Scénario | M+A | Non exécuté |
| [CT-TDB-03](#ct-tdb-03) | Tableau de bord | Afficher les rendez-vous du jour sans les rendez-vous annulés | P2 | Basé sur les risques (R11) | M+A | Non exécuté |
| [CT-TDB-04](#ct-tdb-04) | Tableau de bord | Mettre à jour les hospitalisations en cours après une sortie | P2 | Scénario | A | Non exécuté |
| [CT-TDB-05](#ct-tdb-05) | Tableau de bord | Afficher les consultations par spécialité conformes à la base | P2 | Scénario | M+A | Non exécuté |
| [CT-TDB-06](#ct-tdb-06) | Tableau de bord | Filtrer par période (valeurs limites et période invalide) | P3 | Valeurs limites | M+A | Non exécuté |
| [CT-TDB-07](#ct-tdb-07) | Tableau de bord | Adapter les indicateurs au profil | P2 | Table de décision | A | Non exécuté |
| [CT-TDB-08](#ct-tdb-08) | Tableau de bord | N'afficher au responsable que des données agrégées | P1 | Basé sur les risques (R01) | M+A | Non exécuté |
| [CT-NF-01](#ct-nf-01) | Performance | Mesurer les temps de réponse des opérations principales | P2 | Basé sur les risques (R12) | A | Non exécuté |
| [CT-NF-02](#ct-nf-02) | Performance | Tenir la charge de 20 utilisateurs simultanés | P2 | Basé sur les risques (R12) | A | Non exécuté |
| [CT-NF-03](#ct-nf-03) | Performance | Observer l'utilisation des ressources sous charge | P3 | Basé sur les risques (R12) | M+A | Non exécuté |
| [CT-NF-04](#ct-nf-04) | Compatibilité | Exécuter le parcours principal sur trois moteurs de navigateur | P3 | Scénario | A | Non exécuté |
| [CT-NF-05](#ct-nf-05) | Compatibilité | Vérifier les navigateurs installés : Chrome et Edge | P3 | Scénario | M+A | Non exécuté |
| [CT-NF-06](#ct-nf-06) | Compatibilité | Vérifier l'affichage sur quatre tailles d'écran | P3 | Classes d'équivalence | M+A | Non exécuté |
| [CT-NF-07](#ct-nf-07) | Fiabilité | Reprendre après une indisponibilité du serveur, sans perte de données | P2 | Scénario | M | Non exécuté |
| [CT-NF-08](#ct-nf-08) | Fiabilité | Garder des données cohérentes après une opération interrompue | P1 | Basé sur les risques (R13) | A | Non exécuté |
| [CT-NF-09](#ct-nf-09) | Fiabilité | Gérer une coupure réseau pendant la saisie d'un formulaire | P2 | Basé sur les risques (R13) | A | Non exécuté |
| [CT-NF-10](#ct-nf-10) | Sécurité | Chiffrer les échanges (HTTPS de préproduction) | P2 | Basé sur les risques (R07) | M | Non exécuté |
| [CT-NF-11](#ct-nf-11) | Sécurité | Masquer les détails d'une erreur interne | P1 | Basé sur les risques (R02) | A | Non exécuté |
| [CT-NF-12](#ct-nf-12) | Maintenabilité | Analyser le code et rejouer les tests à chaque modification (intégration continue) | P3 | Scénario | A | Non exécuté |
| [CT-NF-13](#ct-nf-13) | Conformité | Vérifier que les essais n'utilisent que des données fictives | P2 | Basé sur les risques (R15) | A | Non exécuté |

## Fiches détaillées

### Patients

#### CT-PAT-01

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-01 |
| Module | Patients |
| Exigence associée | EF-PAT-01, RG-PAT-01 |
| Objectif | Enregistrer un patient complet (scénario nominal) |
| Préconditions | PC ; connecté en tant que « accueil » |
| Données de test | Nom Ndour, prénom Fatou, née le 1985-03-14, F, « 12 rue 5, Médina, Dakar », 77 234 56 78, fatou.ndour@exemple.test, contact « Awa Ndour (sœur) 771112233 » |
| Étapes | 1. Patients > Nouveau patient. 2. Saisir les données. 3. Enregistrer. |
| Résultat attendu | Fiche affichée avec « Patient enregistré » ; identifiant attribué automatiquement ; date d'enregistrement = J ; téléphone enregistré sans espaces (772345678) |
| Priorité | P1 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-02

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-02 |
| Module | Patients |
| Exigence associée | RG-PAT-01, RG-PAT-03, ENF-08 |
| Objectif | Refuser un patient dont un champ obligatoire est vide ou hors domaine |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Données de CT-PAT-01 avec : a) nom vide ; b) contact d'urgence vide ; c) sexe non choisi ; d) sexe « X » (API) |
| Étapes | Pour chaque variante : saisir, enregistrer, puis rechercher « Ndour ». |
| Résultat attendu | Formulaire réaffiché avec un message nommant le champ (« nom : ne doit pas être vide »…) ; d) 422, champ « sexe » ; aucun patient créé |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-03

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-03 |
| Module | Patients |
| Exigence associée | RG-PAT-04 |
| Objectif | Contrôler le format du téléphone (classes d'équivalence) |
| Préconditions | PC ; jeton « accueil » (API) |
| Données de test | Valides : 771234567, +221771234567, « 33 812 34 56 ». Invalides : 12345, 871234567, 7712345678 (10 chiffres), « abc » |
| Étapes | POST /api/patients avec chaque valeur (autres champs valides, nom différent à chaque essai). |
| Résultat attendu | Valides : 201. Invalides : 422, champ « telephone », message de format |
| Priorité | P2 |
| Technique | Classes d'équivalence |
| Mode | A |
| Statut | Non exécuté |

#### CT-PAT-04

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-04 |
| Module | Patients |
| Exigence associée | RG-PAT-02 |
| Objectif | Contrôler les limites de la date de naissance |
| Préconditions | PC ; jeton « accueil » |
| Données de test | J ; J+1 ; J − 120 ans ; J − 120 ans − 1 jour |
| Étapes | POST /api/patients avec chaque date. |
| Résultat attendu | J et J − 120 ans : 201. J+1 et J − 120 ans − 1 jour : 422, champ « date_naissance » |
| Priorité | P2 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-PAT-05

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-05 |
| Module | Patients |
| Exigence associée | RG-PAT-01 |
| Objectif | Adresse électronique facultative mais contrôlée |
| Préconditions | PC ; jeton « accueil » |
| Données de test | a) e-mail absent ; b) « fatou@ » ; c) « fatou@exemple.test » |
| Étapes | POST /api/patients pour chaque variante. |
| Résultat attendu | a) 201, e-mail vide ; b) 422, champ « email » ; c) 201 |
| Priorité | P3 |
| Technique | Classes d'équivalence |
| Mode | A |
| Statut | Non exécuté |

#### CT-PAT-06

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-06 |
| Module | Patients |
| Exigence associée | EF-PAT-07, RG-PAT-05 |
| Objectif | Refuser un doublon exact |
| Préconditions | PC ; connecté « accueil » ; patient n° 1 Diop Astou, 2002-11-11 |
| Données de test | Nom Diop, prénom Astou, 2002-11-11 (autres champs valides) |
| Étapes | Créer le patient par l'interface. |
| Résultat attendu | Refus : « Un patient portant ces nom, prénom et date de naissance existe déjà (doublon) » ; toujours 2 patients « Diop Astou » dans la liste |
| Priorité | P1 |
| Technique | Basé sur les risques (R03) |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-07

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-07 |
| Module | Patients |
| Exigence associée | EF-PAT-07, RG-PAT-05, H02 |
| Objectif | Refuser un doublon écrit avec une autre casse ou d'autres accents |
| Préconditions | PC ; jeton « accueil » |
| Données de test | a) « DIOP » / « astou » / 2002-11-11 ; b) « Touré » écrit « Toure », « Abdoulaye », 1948-05-11 (patient n° 19) |
| Étapes | POST /api/patients pour chaque variante. |
| Résultat attendu | 409 « doublon » pour les deux variantes |
| Priorité | P1 |
| Technique | Basé sur les risques (R03) |
| Mode | A |
| Statut | Non exécuté |

#### CT-PAT-08

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-08 |
| Module | Patients |
| Exigence associée | EF-PAT-02 |
| Objectif | Modifier un patient sans altérer son identifiant ni sa date d'enregistrement |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Patient n° 4 : nouveau téléphone 76 555 44 33 |
| Étapes | 1. Ouvrir la fiche n° 4. 2. Modifier. 3. Changer le téléphone. 4. Enregistrer. |
| Résultat attendu | « Modifications enregistrées » ; téléphone 765554433 ; identifiant 4 et date d'enregistrement inchangés |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-09

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-09 |
| Module | Patients |
| Exigence associée | EF-PAT-04 |
| Objectif | Rechercher un patient par nom, identifiant ou téléphone |
| Préconditions | PC ; connecté « accueil » |
| Données de test | « diop » ; « DIOP » ; « 14 » ; « 7671 » ; « toure » |
| Étapes | Saisir chaque terme dans Rechercher. |
| Résultat attendu | « diop » et « DIOP » : 4 patients (n° 1, 14, 20, 25) ; « 14 » : patient n° 14 en résultat ; « 7671 » : patient n° 14 seul ; « toure » : patient n° 19 Touré |
| Priorité | P3 |
| Technique | Classes d'équivalence |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-10

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-10 |
| Module | Patients |
| Exigence associée | EF-PAT-05, RG-PAT-06 |
| Objectif | Archiver un patient : hors des listes actives, historique conservé, plus de rendez-vous |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Patient n° 5 (une consultation effectuée) |
| Étapes | 1. Fiche n° 5 > Archiver. 2. Consulter la liste. 3. GET /api/patients?archives=true. 4. Planifier un rendez-vous pour le n° 5. |
| Résultat attendu | Étiquette « Archivé » ; absent de la liste active ; présent dans les archives avec son historique ; rendez-vous refusé (422 « Le patient est archivé ») |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-11

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-11 |
| Module | Patients |
| Exigence associée | EF-PAT-05, H03 |
| Objectif | Supprimer un patient selon les règles de gestion |
| Préconditions | PC ; jetons « admin » et « accueil » |
| Données de test | Patient n° 1 (historique) ; patient créé en CT-PAT-01 (sans historique) |
| Étapes | 1. DELETE /api/patients/1 (admin). 2. DELETE du patient sans historique (accueil). 3. Même suppression (admin). |
| Résultat attendu | 1. 409 « doit être archivé ». 2. 403. 3. 204, patient supprimé |
| Priorité | P2 |
| Technique | Table de décision |
| Mode | A |
| Statut | Non exécuté |

#### CT-PAT-12

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-12 |
| Module | Patients |
| Exigence associée | EF-PAT-03, EF-PAT-06 |
| Objectif | Consulter la fiche et l'historique d'un patient |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Patient n° 3 |
| Étapes | Ouvrir la fiche du patient n° 3. |
| Résultat attendu | Informations complètes ; 1 consultation (J−12, Sarr Mamadou, effectuée) ; 1 hospitalisation en cours (Cardiologie, depuis J−4) |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-PAT-13

| Champ | Valeur |
|---|---|
| ID du test | CT-PAT-13 |
| Module | Patients |
| Exigence associée | EF-AUT-07, RG-AUT-06 |
| Objectif | Empêcher l'accès aux patients par un profil non autorisé |
| Préconditions | PC ; connectés « responsable » puis « dr.sarr » |
| Données de test | Page /patients ; GET /api/patients/1 |
| Étapes | 1. Responsable : ouvrir /patients. 2. dr.sarr : GET /api/patients/1 (patient de dr.diallo). |
| Résultat attendu | 1. Page « Erreur 403 ». 2. 403 « acces_refuse » |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | M+A |
| Statut | Non exécuté |

### Médecins

#### CT-MED-01

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-01 |
| Module | Médecins |
| Exigence associée | EF-MED-01 |
| Objectif | Enregistrer un médecin (scénario nominal) |
| Préconditions | PC ; jeton « admin » |
| Données de test | Ba Seynabou, ORD-SN-2001, spécialité 3, 77 400 00 01, s.ba@sigh-demo.test |
| Étapes | POST /api/medecins. |
| Résultat attendu | 201 ; identifiant attribué ; statut « actif » ; spécialité « Gynécologie-obstétrique » |
| Priorité | P2 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-02

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-02 |
| Module | Médecins |
| Exigence associée | RG-MED-01 |
| Objectif | Refuser un numéro professionnel ou un e-mail déjà utilisé |
| Préconditions | PC ; jeton « admin » |
| Données de test | a) numéro ORD-SN-1001 (médecin n° 1) ; b) e-mail a.diallo@sigh-demo.test |
| Étapes | POST /api/medecins pour chaque variante. |
| Résultat attendu | 409, champ « numero_professionnel » puis « email » |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-03

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-03 |
| Module | Médecins |
| Exigence associée | RG-MED-02, EF-MED-01 |
| Objectif | Refuser une spécialité inexistante ou un champ manquant |
| Préconditions | PC ; jeton « admin » |
| Données de test | a) specialite_id = 99 ; b) e-mail absent |
| Étapes | POST /api/medecins pour chaque variante. |
| Résultat attendu | a) 422 « La spécialité n'existe pas » ; b) 422, champ « email » manquant |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-04

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-04 |
| Module | Médecins |
| Exigence associée | EF-MED-02, EF-MED-03, EF-MED-04 |
| Objectif | Modifier un médecin et réaffecter sa spécialité |
| Préconditions | PC ; jeton « admin » |
| Données de test | Médecin n° 7 : spécialité 5 (Pédiatrie), téléphone 77 400 00 07 |
| Étapes | 1. PATCH /api/medecins/7. 2. GET /api/medecins/7. |
| Résultat attendu | Spécialité « Pédiatrie », téléphone mis à jour, numéro professionnel inchangé |
| Priorité | P2 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-05

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-05 |
| Module | Médecins |
| Exigence associée | EF-MED-05 |
| Objectif | Lister les médecins d'une spécialité |
| Préconditions | PC ; jeton « accueil » |
| Données de test | specialite_id = 1 (Cardiologie) |
| Étapes | GET /api/medecins?specialite_id=1. |
| Résultat attendu | Exactement les médecins n° 2 (Sarr) et n° 7 (Kane) |
| Priorité | P3 |
| Technique | Classes d'équivalence |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-06

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-06 |
| Module | Médecins |
| Exigence associée | EF-MED-06, RG-MED-03 |
| Objectif | Suspendre puis réactiver un médecin ; effet sur la planification |
| Préconditions | PC ; jetons « admin » et « accueil » |
| Données de test | Médecin n° 3 ; rendez-vous à J+2 15 h 00, 30 min, patient n° 4 |
| Étapes | 1. Suspendre (admin). 2. Planifier (accueil). 3. Réactiver. 4. Planifier de nouveau. |
| Résultat attendu | 1. Statut « suspendu ». 2. 422 « Le médecin est suspendu ». 3. Statut « actif ». 4. 201 |
| Priorité | P2 |
| Technique | Table de décision |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-07

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-07 |
| Module | Médecins |
| Exigence associée | EF-MED-07, RG-MED-04 |
| Objectif | Calculer les disponibilités d'un médecin |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Médecin n° 1, jour J+1 (rendez-vous n° 13 et 14 de 10 h 00 à 11 h 00) |
| Étapes | GET /api/medecins/1/disponibilites?jour=J+1. |
| Résultat attendu | Deux créneaux libres : 08 h 00–10 h 00 et 11 h 00–18 h 00 |
| Priorité | P2 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-MED-08

| Champ | Valeur |
|---|---|
| ID du test | CT-MED-08 |
| Module | Médecins |
| Exigence associée | EF-AUT-07, RG-AUT-06 |
| Objectif | Refuser la gestion des médecins aux profils non autorisés |
| Préconditions | PC ; jetons « accueil » et « responsable » |
| Données de test | Données de CT-MED-01 |
| Étapes | 1. POST /api/medecins (accueil). 2. GET /api/medecins (responsable). 3. POST /api/medecins/1/suspendre (accueil). |
| Résultat attendu | 403 dans les trois cas ; aucun médecin créé ni suspendu |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

### Rendez-vous

#### CT-RDV-01

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-01 |
| Module | Rendez-vous |
| Exigence associée | EF-RDV-01, EF-RDV-07 |
| Objectif | Planifier un rendez-vous (scénario nominal) |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Patient n° 2, médecin n° 2 (Sarr), J+2, 10 h 00, 30 min, motif « Contrôle » |
| Étapes | 1. Rendez-vous > Nouveau rendez-vous. 2. Saisir. 3. Planifier. |
| Résultat attendu | « Rendez-vous planifié » ; rendez-vous visible au jour J+2, 10 h 00–10 h 30, statut « planifie » |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-RDV-02

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-02 |
| Module | Rendez-vous |
| Exigence associée | RG-RDV-01 |
| Objectif | Refuser un rendez-vous pour un patient inexistant ou archivé |
| Préconditions | PC ; jeton « accueil » |
| Données de test | a) patient n° 999 ; b) patient n° 29 (archivé) ; médecin n° 2, J+2 11 h 00 |
| Étapes | POST /api/rendez-vous pour chaque variante. |
| Résultat attendu | 422 « Le patient n'existe pas » puis « Le patient est archivé » |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-03

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-03 |
| Module | Rendez-vous |
| Exigence associée | RG-RDV-02 |
| Objectif | Refuser un rendez-vous avec un médecin suspendu |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Médecin n° 10 (suspendu), patient n° 2, J+2 11 h 00 |
| Étapes | POST /api/rendez-vous. |
| Résultat attendu | 422 « Le médecin est suspendu » |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-04

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-04 |
| Module | Rendez-vous |
| Exigence associée | RG-RDV-03 |
| Objectif | Refuser une date passée ou invalide |
| Préconditions | PC ; jeton « accueil » |
| Données de test | a) J−1 10 h 00 ; b) « 2026-02-30T10:00 » ; c) J 07 h 00 (passé et hors horaires) |
| Étapes | POST /api/rendez-vous pour chaque variante. |
| Résultat attendu | a) et c) 422 « dans le futur » ; b) 422, champ « debut », date invalide |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-05

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-05 |
| Module | Rendez-vous |
| Exigence associée | RG-RDV-03 |
| Objectif | Respecter les limites des horaires de consultation |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Médecin n° 4, J+3 : 08 h 00 (30 min) ; 07 h 45 (30 min) ; 17 h 30 (30 min) ; 17 h 45 (30 min) |
| Étapes | POST /api/rendez-vous pour chaque créneau. |
| Résultat attendu | 08 h 00 et 17 h 30 : 201. 07 h 45 et 17 h 45 : 422 « entre 08 h 00 et 18 h 00 » |
| Priorité | P2 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-06

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-06 |
| Module | Rendez-vous |
| Exigence associée | RG-RDV-04 |
| Objectif | Respecter les limites de durée |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Médecin n° 4, J+4, 09 h 00 : durées 14, 15, 120, 121 min |
| Étapes | POST /api/rendez-vous pour chaque durée (créneaux distincts). |
| Résultat attendu | 15 et 120 : 201. 14 et 121 : 422, champ « duree_minutes » |
| Priorité | P3 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-07

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-07 |
| Module | Rendez-vous |
| Exigence associée | EF-RDV-08, RG-RDV-05 |
| Objectif | Refuser un rendez-vous qui commence pendant un rendez-vous existant |
| Préconditions | PC ; jeton « accueil » ; rendez-vous n° 13 : médecin n° 1, J+1 10 h 00–10 h 30 |
| Données de test | Médecin n° 1, J+1 : a) 10 h 00, 30 min ; b) 10 h 15, 30 min |
| Étapes | POST /api/rendez-vous pour chaque variante. |
| Résultat attendu | 409 « Le médecin a déjà un rendez-vous sur ce créneau » pour a) et b) |
| Priorité | P2 |
| Technique | Table de décision |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-08

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-08 |
| Module | Rendez-vous |
| Exigence associée | EF-RDV-08, RG-RDV-05 |
| Objectif | Refuser un rendez-vous qui commence avant un rendez-vous existant et le chevauche |
| Préconditions | PC ; jeton « accueil » ; rendez-vous n° 13 : médecin n° 1, J+1 10 h 00–10 h 30 |
| Données de test | Médecin n° 1, J+1 : a) 09 h 45, 30 min (se termine à 10 h 15) ; b) 09 h 30, 120 min (englobe n° 13 et 14) |
| Étapes | POST /api/rendez-vous pour chaque variante. |
| Résultat attendu | 409 pour a) et b) ; aucun rendez-vous créé |
| Priorité | P2 |
| Technique | Table de décision |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-RDV-09

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-09 |
| Module | Rendez-vous |
| Exigence associée | RG-RDV-05, H05 |
| Objectif | Accepter les rendez-vous consécutifs ou chez un autre médecin |
| Préconditions | PC ; jeton « accueil » |
| Données de test | a) médecin n° 1, J+1 09 h 30, 30 min (fin = début du n° 13) ; b) médecin n° 2, J+1 10 h 00, 30 min |
| Étapes | POST /api/rendez-vous pour chaque variante. |
| Résultat attendu | 201 pour a) et b) |
| Priorité | P2 |
| Technique | Table de décision |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-10

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-10 |
| Module | Rendez-vous |
| Exigence associée | EF-RDV-02, EF-RDV-03 |
| Objectif | Modifier puis reporter un rendez-vous avec les mêmes contrôles |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Rendez-vous n° 15 : a) motif « Contrôle tension » ; b) report à J+2 16 h 00 ; c) report à J−1 10 h 00 |
| Étapes | a) PATCH /api/rendez-vous/15. b) et c) Rendez-vous > Reporter. |
| Résultat attendu | a) motif modifié. b) « Rendez-vous reporté », durée de 45 min conservée. c) refus « dans le futur » |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-RDV-11

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-11 |
| Module | Rendez-vous |
| Exigence associée | EF-RDV-04, RG-RDV-06 |
| Objectif | Annuler un rendez-vous : retiré des actifs, créneau libéré, plus modifiable |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Rendez-vous n° 16 (médecin n° 4, J+2 09 h 00) |
| Étapes | 1. Annuler le n° 16. 2. Afficher J+2. 3. Planifier médecin n° 4, J+2 09 h 00. 4. Reporter le n° 16 (API). |
| Résultat attendu | 1. « Rendez-vous annulé ». 2. N° 16 absent. 3. 201 (créneau libéré). 4. 422 « ne peut plus être modifié » |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-RDV-12

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-12 |
| Module | Rendez-vous |
| Exigence associée | EF-RDV-05, EF-RDV-06 |
| Objectif | Consulter les rendez-vous d'un patient et d'un médecin |
| Préconditions | PC ; jetons « accueil » et « dr.diallo » |
| Données de test | Patient n° 1 ; médecin n° 1 |
| Étapes | 1. GET /api/rendez-vous?patient_id=1 (accueil). 2. GET /api/rendez-vous (dr.diallo). |
| Résultat attendu | 1. Rendez-vous n° 1 et 18. 2. Uniquement des rendez-vous du médecin n° 1, sans le n° 12 annulé |
| Priorité | P3 |
| Technique | Classes d'équivalence |
| Mode | A |
| Statut | Non exécuté |

#### CT-RDV-13

| Champ | Valeur |
|---|---|
| ID du test | CT-RDV-13 |
| Module | Rendez-vous |
| Exigence associée | EF-AUT-07, RG-AUT-06 |
| Objectif | Refuser la gestion des rendez-vous aux profils non autorisés |
| Préconditions | PC ; jetons « dr.diallo » et « responsable » |
| Données de test | Données de CT-RDV-01 |
| Étapes | 1. POST /api/rendez-vous (dr.diallo). 2. GET /api/rendez-vous (responsable). 3. GET /api/rendez-vous/10 (dr.diallo, rendez-vous de dr.sarr). |
| Résultat attendu | 403 dans les trois cas |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

### Authentification

#### CT-AUT-01

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-01 |
| Module | Authentification |
| Exigence associée | EF-AUT-01, EF-TDB-07 |
| Objectif | Se connecter avec chacun des quatre profils |
| Préconditions | PC |
| Données de test | admin, dr.diallo, accueil, responsable (mots de passe de 04_Jeux_Donnees) |
| Étapes | Pour chaque compte : page de connexion, saisir, Se connecter. |
| Résultat attendu | Tableau de bord affiché ; nom et profil en en-tête ; menu adapté (pas de « Patients » pour le responsable) |
| Priorité | P1 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-AUT-02

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-02 |
| Module | Authentification |
| Exigence associée | RG-AUT-05 |
| Objectif | Afficher le même message d'échec que l'identifiant existe ou non |
| Préconditions | PC |
| Données de test | a) accueil / mauvais mot de passe ; b) inconnu / Accueil2026demo |
| Étapes | Tenter les deux connexions. |
| Résultat attendu | Message identique : « Identifiant ou mot de passe incorrect, ou compte temporairement verrouillé. » ; aucune session ouverte |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-AUT-03

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-03 |
| Module | Authentification |
| Exigence associée | EF-AUT-06, RG-AUT-01 |
| Objectif | Verrouiller le compte après 5 échecs pendant 15 minutes |
| Préconditions | PC ; compte « accueil.verrou » |
| Données de test | 4 échecs puis bon mot de passe ; 5 échecs puis bon mot de passe ; temps avancé de 16 min (horloge simulée) |
| Étapes | Enchaîner les tentatives ; dernière tentative après 16 min. |
| Résultat attendu | 4 échecs : connexion réussie. 5 échecs : bon mot de passe refusé. Après 16 min : connexion réussie |
| Priorité | P1 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-04

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-04 |
| Module | Authentification |
| Exigence associée | EF-AUT-02 |
| Objectif | Invalider la session à la déconnexion |
| Préconditions | PC ; connecté « accueil » (navigateur et jeton API) |
| Données de test | Jeton de session obtenu à la connexion |
| Étapes | 1. Se déconnecter. 2. Bouton Précédent du navigateur puis rafraîchir. 3. Réutiliser l'ancien jeton : GET /api/patients. |
| Résultat attendu | 2. Retour à la page de connexion. 3. 401 « Authentification requise » |
| Priorité | P1 |
| Technique | Basé sur les risques (R07) |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-AUT-05

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-05 |
| Module | Authentification |
| Exigence associée | EF-AUT-05, RG-AUT-02 |
| Objectif | Expirer la session après 30 minutes d'inactivité |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Inactivité simulée de 29 min, puis de 31 min (horloge simulée) |
| Étapes | GET /api/patients après chaque durée d'inactivité. |
| Résultat attendu | 29 min : 200. 31 min : 401 « Session expirée » |
| Priorité | P1 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-06

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-06 |
| Module | Authentification |
| Exigence associée | EF-AUT-05, ENF-02 |
| Objectif | Protéger le cookie et le jeton de session |
| Préconditions | PC ; Chrome, outils de développement |
| Données de test | Connexion « accueil » deux fois |
| Étapes | 1. Inspecter le cookie sigh_session (Application > Cookies). 2. Comparer les jetons des deux connexions. 3. document.cookie dans la console. |
| Résultat attendu | Cookie HttpOnly et SameSite=Lax, durée 30 min ; jetons différents, ≥ 43 caractères aléatoires ; document.cookie ne contient pas sigh_session |
| Priorité | P1 |
| Technique | Basé sur les risques (R07) |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-AUT-07

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-07 |
| Module | Authentification |
| Exigence associée | EF-AUT-04, RG-AUT-04 |
| Objectif | Modifier son mot de passe selon la politique |
| Préconditions | PC ; jeton « dr.sarr » |
| Données de test | a) ancien incorrect ; b) nouveau « Court1a » ; c) « sansmajuscule1 » ; d) « Nouveau2026demo » |
| Étapes | POST /api/auth/mot-de-passe pour chaque variante, puis connexion avec l'ancien et le nouveau. |
| Résultat attendu | a) 422 ancien incorrect ; b) et c) 422 politique ; d) 204 ; ancien refusé, nouveau accepté |
| Priorité | P2 |
| Technique | Classes d'équivalence |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-08

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-08 |
| Module | Authentification |
| Exigence associée | EF-AUT-03, RG-AUT-03 |
| Objectif | Réinitialiser un mot de passe oublié |
| Préconditions | PC |
| Données de test | a) identifiant « accueil » ; b) identifiant « inconnu » ; nouveau mot de passe « Reinit2026demo » |
| Étapes | 1. POST /api/auth/reinitialisation pour a) et b). 2. Lire le jeton (python -m app.boite_envoi accueil). 3. Confirmer. 4. Réutiliser le même jeton. 5. Nouveau jeton utilisé après 16 min (horloge simulée). |
| Résultat attendu | 1. Réponses identiques (202). 3. 204, connexion possible avec le nouveau mot de passe. 4. 422 « invalide ou expiré ». 5. 422 |
| Priorité | P1 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-09

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-09 |
| Module | Authentification |
| Exigence associée | RG-AUT-04, ENF-02 |
| Objectif | Ne jamais stocker les mots de passe en clair |
| Préconditions | PC ; accès au fichier sigh.db |
| Données de test | Table utilisateurs |
| Étapes | Lire hash_mot_de_passe des 6 comptes ; rechercher les mots de passe de démonstration dans la base. |
| Résultat attendu | Valeurs au format pbkdf2_sha256$itérations$sel$empreinte, toutes différentes ; aucun mot de passe en clair |
| Priorité | P1 |
| Technique | Basé sur les risques (R06) |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-10

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-10 |
| Module | Authentification |
| Exigence associée | EF-AUT-07, ENF-01 |
| Objectif | Refuser l'accès sans authentification |
| Préconditions | PC ; aucune session |
| Données de test | Pages /tableau-de-bord, /patients, /rendez-vous ; API /api/patients, /api/dossiers/1, /api/tableau-de-bord |
| Étapes | Accéder directement à chaque adresse. |
| Résultat attendu | Pages : redirection vers /connexion. API : 401 |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-AUT-11

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-11 |
| Module | Authentification |
| Exigence associée | EF-AUT-07, RG-AUT-06, § 1.8 |
| Objectif | Appliquer la matrice des droits par accès direct à l'API |
| Préconditions | PC ; jetons des 4 profils |
| Données de test | Table de décision profil × ressource (techniques_conception.md, § 3.2) |
| Étapes | Appeler chaque ressource avec chaque profil. |
| Résultat attendu | Code obtenu conforme à la table pour chaque combinaison (200/201 ou 403) |
| Priorité | P1 |
| Technique | Table de décision |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-12

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-12 |
| Module | Authentification |
| Exigence associée | ENF-02 |
| Objectif | Résister à l'injection SQL dans les champs de saisie (environnement autorisé) |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Identifiant « admin' OR '1'='1 » ; recherche « ' OR 1=1 -- » ; nom « Robert'); DROP TABLE patients;-- » |
| Étapes | 1. Connexion avec l'identifiant. 2. Recherche patients. 3. Création de patient avec ce nom. |
| Résultat attendu | 1. 401. 2. 0 résultat, pas d'erreur 500. 3. Patient créé avec le nom tel quel ; table patients intacte |
| Priorité | P2 |
| Technique | Basé sur les risques (R08) |
| Mode | A |
| Statut | Non exécuté |

#### CT-AUT-13

| Champ | Valeur |
|---|---|
| ID du test | CT-AUT-13 |
| Module | Authentification |
| Exigence associée | ENF-02 |
| Objectif | Neutraliser le script intersite (XSS) à l'affichage |
| Préconditions | PC ; connecté « accueil » |
| Données de test | Nom « <script>alert('xss')</script> », prénom « Test » |
| Étapes | 1. Créer le patient. 2. Ouvrir la liste et la fiche. |
| Résultat attendu | Aucune fenêtre d'alerte ; texte affiché littéralement (échappé) |
| Priorité | P2 |
| Technique | Basé sur les risques (R08) |
| Mode | M+A |
| Statut | Non exécuté |

### Dossiers médicaux

#### CT-DOS-01

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-01 |
| Module | Dossiers médicaux |
| Exigence associée | EF-DOS-01, EF-DOS-07 |
| Objectif | Créer le dossier médical d'un patient pris en charge |
| Préconditions | PC ; jeton « dr.diallo » ; patient n° 13 (rendez-vous avec le médecin n° 1, sans dossier) |
| Données de test | patient_id = 13, antécédents « [FICTIF] Aucun antécédent » |
| Étapes | 1. POST /api/dossiers. 2. GET /api/audit (admin). |
| Résultat attendu | 1. 201, version 1. 2. Entrée « creation », ressource « dossier » 13, utilisateur dr.diallo, résultat « autorise » |
| Priorité | P1 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-02

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-02 |
| Module | Dossiers médicaux |
| Exigence associée | RG-DOS-01 |
| Objectif | Refuser un second dossier pour le même patient |
| Préconditions | PC ; jeton « dr.diallo » |
| Données de test | patient_id = 1 (dossier existant) |
| Étapes | POST /api/dossiers. |
| Résultat attendu | 409 « possède déjà un dossier » |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-03

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-03 |
| Module | Dossiers médicaux |
| Exigence associée | EF-DOS-02, EF-DOS-07 |
| Objectif | Consulter un dossier en tant que médecin autorisé ; consultation tracée |
| Préconditions | PC ; jeton « dr.diallo » |
| Données de test | Patient n° 1 |
| Étapes | 1. GET /api/dossiers/1. 2. GET /api/audit?ressource_id=1 (admin). |
| Résultat attendu | 1. 200 : antécédents et observation datée avec auteur. 2. Entrée « consultation » par dr.diallo, sans contenu médical |
| Priorité | P1 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-04

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-04 |
| Module | Dossiers médicaux |
| Exigence associée | RG-DOS-02 |
| Objectif | Refuser le dossier à un médecin qui n'a pas le patient en charge ; refus tracé |
| Préconditions | PC ; jeton « dr.sarr » |
| Données de test | Patient n° 1 (patient de dr.diallo) |
| Étapes | 1. GET /api/dossiers/1. 2. GET /api/audit?ressource_id=1 (admin). |
| Résultat attendu | 1. 403. 2. Entrée « consultation », résultat « refuse », utilisateur dr.sarr |
| Priorité | P1 |
| Technique | Basé sur les risques (R01) |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-05

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-05 |
| Module | Dossiers médicaux |
| Exigence associée | RG-DOS-02, ENF-01, H06 |
| Objectif | Refuser le dossier aux profils non médicaux (accès direct) |
| Préconditions | PC ; jetons « accueil », « responsable », « admin » |
| Données de test | Patient n° 1 |
| Étapes | GET /api/dossiers/1 avec chaque profil (accès direct par l'adresse). |
| Résultat attendu | 403 pour les trois profils ; aucun contenu médical renvoyé |
| Priorité | P1 |
| Technique | Basé sur les risques (R01) |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-06

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-06 |
| Module | Dossiers médicaux |
| Exigence associée | EF-DOS-03, EF-DOS-06, RG-DOS-03 |
| Objectif | Modifier les antécédents avec conservation de la version précédente |
| Préconditions | PC ; jeton « dr.diallo » |
| Données de test | Patient n° 2 : antécédents « [FICTIF] Asthme, traitement de fond » |
| Étapes | 1. PATCH /api/dossiers/2. 2. GET /api/dossiers/2/versions. 3. GET /api/audit?ressource_id=2 (admin). |
| Résultat attendu | 1. Version 2. 2. Version 1 conservée (ancien texte, date, auteur). 3. Entrée « modification » sans texte médical |
| Priorité | P1 |
| Technique | Basé sur les risques (R09) |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-07

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-07 |
| Module | Dossiers médicaux |
| Exigence associée | EF-DOS-04 |
| Objectif | Ajouter une observation datée et signée |
| Préconditions | PC ; jeton « dr.diallo » |
| Données de test | Patient n° 9, texte « [FICTIF] Tension 13/8, poursuite du traitement » |
| Étapes | 1. POST /api/dossiers/9/observations. 2. GET /api/dossiers/9. |
| Résultat attendu | 201 ; observation présente avec date = maintenant et auteur = dr.diallo |
| Priorité | P2 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-08

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-08 |
| Module | Dossiers médicaux |
| Exigence associée | EF-DOS-05 |
| Objectif | Consulter l'historique des consultations depuis le dossier |
| Préconditions | PC ; jeton « dr.diallo » |
| Données de test | Patient n° 1 |
| Étapes | GET /api/dossiers/1/historique. |
| Résultat attendu | Rendez-vous n° 18 (planifié) et n° 1 (effectué), du plus récent au plus ancien |
| Priorité | P3 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-09

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-09 |
| Module | Dossiers médicaux |
| Exigence associée | RG-DOS-04, ENF-04 |
| Objectif | Ne divulguer aucune donnée médicale dans les erreurs et les journaux |
| Préconditions | PC ; jetons « dr.diallo » et « accueil » |
| Données de test | Dossier inexistant (patient n° 13, pris en charge mais sans dossier), JSON mal formé, accès refusé, consultation normale |
| Étapes | 1. Provoquer chaque cas. 2. Lire les réponses. 3. Rechercher « [FICTIF] » et les antécédents dans logs/sigh.log. |
| Résultat attendu | Réponses sans contenu médical ni trace technique ; journal : méthode, chemin, code, durée uniquement |
| Priorité | P1 |
| Technique | Basé sur les risques (R02) |
| Mode | A |
| Statut | Non exécuté |

#### CT-DOS-10

| Champ | Valeur |
|---|---|
| ID du test | CT-DOS-10 |
| Module | Dossiers médicaux |
| Exigence associée | RG-DOS-03, ENF-03 |
| Objectif | Garantir que le journal d'audit n'est ni modifiable ni supprimable |
| Préconditions | PC ; accès au fichier sigh.db |
| Données de test | Entrées du journal d'audit |
| Étapes | Exécuter UPDATE puis DELETE sur journal_audit. |
| Résultat attendu | Refus : « journal d'audit non modifiable » puis « non supprimable » ; nombre d'entrées inchangé |
| Priorité | P2 |
| Technique | Basé sur les risques (R09) |
| Mode | A |
| Statut | Non exécuté |

### Hospitalisations

#### CT-HOS-01

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-01 |
| Module | Hospitalisations |
| Exigence associée | EF-HOS-01 à 04 |
| Objectif | Admettre un patient (scénario nominal) |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Patient n° 11, service 5 (Pédiatrie), médecin n° 3, admission = maintenant |
| Étapes | 1. POST /api/hospitalisations. 2. GET /api/hospitalisations?en_cours=true. 3. Fiche du patient n° 11. |
| Résultat attendu | 201, statut « en_cours », sans sortie ; présent parmi les séjours en cours et dans l'historique du patient |
| Priorité | P1 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-HOS-02

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-02 |
| Module | Hospitalisations |
| Exigence associée | RG-HOS-01 |
| Objectif | Refuser l'admission d'un patient inexistant ou archivé |
| Préconditions | PC ; jeton « accueil » |
| Données de test | a) patient n° 999 ; b) patient n° 30 (archivé) |
| Étapes | POST /api/hospitalisations pour chaque variante. |
| Résultat attendu | 422 « n'existe pas » puis « est archivé » |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-03

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-03 |
| Module | Hospitalisations |
| Exigence associée | RG-HOS-04 |
| Objectif | Refuser une seconde hospitalisation en cours |
| Préconditions | PC ; jeton « accueil » ; patient n° 26 hospitalisé (séjour n° 7) |
| Données de test | Patient n° 26, service 2, médecin n° 5 |
| Étapes | POST /api/hospitalisations. |
| Résultat attendu | 409 « déjà une hospitalisation en cours » |
| Priorité | P1 |
| Technique | Basé sur les risques (R10) |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-04

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-04 |
| Module | Hospitalisations |
| Exigence associée | RG-HOS-05, EF-HOS-03 |
| Objectif | Refuser un médecin suspendu ou un service inexistant |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Patient n° 12 : a) médecin n° 10 ; b) service n° 99 |
| Étapes | POST /api/hospitalisations pour chaque variante. |
| Résultat attendu | 422 « Le médecin est suspendu » puis « Le service n'existe pas » |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-05

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-05 |
| Module | Hospitalisations |
| Exigence associée | RG-HOS-02 |
| Objectif | Refuser une date d'admission future |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Patient n° 12, admission = maintenant + 1 heure |
| Étapes | POST /api/hospitalisations. |
| Résultat attendu | 422 « ne peut pas être dans le futur » |
| Priorité | P2 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-06

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-06 |
| Module | Hospitalisations |
| Exigence associée | RG-HOS-02 |
| Objectif | Refuser une date de sortie antérieure à l'admission (valeurs limites) |
| Préconditions | PC ; jeton « accueil » ; séjour n° 8 admis à J−2 10 h 00 |
| Données de test | Sortie : a) J−3 12 h 00 ; b) J−2 09 h 00 (même jour, une heure avant) ; c) J−2 10 h 00 (égale à l'admission) |
| Étapes | POST /api/hospitalisations/8/sortie pour a), b), puis c). |
| Résultat attendu | a) et b) 422 « ne peut pas être antérieure à l'admission » ; c) 200, statut « terminee » |
| Priorité | P1 |
| Technique | Valeurs limites |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-07

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-07 |
| Module | Hospitalisations |
| Exigence associée | EF-HOS-05, RG-HOS-03 |
| Objectif | Enregistrer la sortie et mettre à jour le statut |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Séjour n° 7, sortie = maintenant |
| Étapes | 1. POST /api/hospitalisations/7/sortie. 2. Séjours en cours. 3. Tableau de bord. |
| Résultat attendu | Statut « terminee » avec date de sortie ; absent des séjours en cours ; indicateur décrémenté de 1 |
| Priorité | P1 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-08

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-08 |
| Module | Hospitalisations |
| Exigence associée | RG-HOS-03 |
| Objectif | Refuser toute action sur un séjour terminé |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Séjour n° 1 (terminé) |
| Étapes | 1. Nouvelle sortie. 2. PATCH service_id = 3. |
| Résultat attendu | 422 dans les deux cas ; séjour inchangé |
| Priorité | P2 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-09

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-09 |
| Module | Hospitalisations |
| Exigence associée | EF-HOS-03, EF-HOS-04, EF-HOS-06, EF-HOS-07 |
| Objectif | Réaffecter le service et le médecin d'un séjour ; consulter les séjours |
| Préconditions | PC ; jeton « accueil » |
| Données de test | Séjour n° 9 : service 4, médecin n° 8 ; patient n° 3 |
| Étapes | 1. PATCH /api/hospitalisations/9. 2. GET ?en_cours=true. 3. GET ?patient_id=3. |
| Résultat attendu | 1. Service et médecin mis à jour. 2. Séjours n° 7 à 10. 3. Séjour n° 10 |
| Priorité | P3 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-HOS-10

| Champ | Valeur |
|---|---|
| ID du test | CT-HOS-10 |
| Module | Hospitalisations |
| Exigence associée | EF-AUT-07, RG-AUT-06 |
| Objectif | Limiter l'accès aux hospitalisations selon le profil |
| Préconditions | PC ; jetons « responsable » et « dr.sarr » |
| Données de test | Liste des hospitalisations ; séjour n° 7 (patient de dr.diallo) |
| Étapes | 1. GET /api/hospitalisations (responsable). 2. GET /api/hospitalisations (dr.sarr). 3. GET /api/hospitalisations/7 (dr.sarr). |
| Résultat attendu | 1. 403. 2. Seulement les séjours de ses patients (n° 2, 8, 10). 3. 403 |
| Priorité | P1 |
| Technique | Test négatif |
| Mode | A |
| Statut | Non exécuté |

### Tableau de bord

#### CT-TDB-01

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-01 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-01, RG-TDB-01 |
| Objectif | Afficher le nombre total de patients conforme à la base |
| Préconditions | PC ; connecté « responsable » |
| Données de test | Requête de contrôle : SELECT COUNT(*) FROM patients WHERE archive = 0 |
| Étapes | Comparer l'indicateur « patients » à la requête de contrôle. |
| Résultat attendu | Valeurs égales (28 avec les données initiales) |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-TDB-02

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-02 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-02, RG-TDB-01 |
| Objectif | Afficher le nombre de médecins actifs conforme à la base |
| Préconditions | PC ; connecté « responsable » |
| Données de test | SELECT COUNT(*) FROM medecins WHERE statut = 'actif' |
| Étapes | Comparer l'indicateur à la requête de contrôle. |
| Résultat attendu | Valeurs égales (9) |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-TDB-03

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-03 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-03, RG-TDB-01 |
| Objectif | Afficher les rendez-vous du jour sans les rendez-vous annulés |
| Préconditions | PC ; connecté « responsable » ; à J : 3 rendez-vous planifiés et 1 annulé (n° 12) |
| Données de test | SELECT COUNT(*) FROM rendez_vous WHERE date(debut) = J AND statut != 'annule' |
| Étapes | Comparer l'indicateur « rendez-vous aujourd'hui » à la requête de contrôle. |
| Résultat attendu | Valeurs égales (3) |
| Priorité | P2 |
| Technique | Basé sur les risques (R11) |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-TDB-04

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-04 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-04, RG-TDB-01 |
| Objectif | Mettre à jour les hospitalisations en cours après une sortie |
| Préconditions | PC ; connecté « responsable » |
| Données de test | Valeur initiale 4 ; sortie du séjour n° 9 |
| Étapes | 1. Relever l'indicateur. 2. Enregistrer la sortie (accueil). 3. Rafraîchir. |
| Résultat attendu | 4 puis 3 ; égal à SELECT COUNT(*) … statut = 'en_cours' |
| Priorité | P2 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-TDB-05

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-05 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-05, RG-TDB-01 |
| Objectif | Afficher les consultations par spécialité conformes à la base |
| Préconditions | PC ; connecté « responsable » ; période par défaut (J−30 à J) |
| Données de test | Requête de contrôle sur les rendez-vous effectués |
| Étapes | Comparer chaque ligne du tableau à la requête de contrôle. |
| Résultat attendu | Cardiologie 2, Chirurgie générale 1, Gynécologie-obstétrique 1, Médecine générale 3, Pédiatrie 1 |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-TDB-06

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-06 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-06, RG-TDB-02 |
| Objectif | Filtrer par période (valeurs limites et période invalide) |
| Préconditions | PC ; connecté « responsable » |
| Données de test | a) du J−12 au J−12 ; b) du J au J−1 ; c) du J+1 au J+30 |
| Étapes | Saisir chaque période puis Filtrer. |
| Résultat attendu | a) Cardiologie 1, autres 0 ; b) message « La date de début doit précéder la date de fin » ; c) toutes à 0 |
| Priorité | P3 |
| Technique | Valeurs limites |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-TDB-07

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-07 |
| Module | Tableau de bord |
| Exigence associée | EF-TDB-07 |
| Objectif | Adapter les indicateurs au profil |
| Préconditions | PC ; jetons des 4 profils |
| Données de test | GET /api/tableau-de-bord |
| Étapes | Comparer les indicateurs renvoyés pour chaque profil. |
| Résultat attendu | Administrateur et responsable : 5 indicateurs. Accueil : patients, rendez-vous du jour, hospitalisations. Médecin : ses rendez-vous du jour, ses hospitalisations et ses consultations |
| Priorité | P2 |
| Technique | Table de décision |
| Mode | A |
| Statut | Non exécuté |

#### CT-TDB-08

| Champ | Valeur |
|---|---|
| ID du test | CT-TDB-08 |
| Module | Tableau de bord |
| Exigence associée | RG-TDB-03, ENF-01 |
| Objectif | N'afficher au responsable que des données agrégées |
| Préconditions | PC ; connecté « responsable » |
| Données de test | Page et réponse API du tableau de bord |
| Étapes | Rechercher noms, téléphones, motifs ou antécédents dans la page et la réponse. |
| Résultat attendu | Uniquement des nombres et des libellés de spécialité ; aucune donnée nominative ou médicale |
| Priorité | P1 |
| Technique | Basé sur les risques (R01) |
| Mode | M+A |
| Statut | Non exécuté |

### Performance

#### CT-NF-01

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-01 |
| Module | Performance |
| Exigence associée | ENF-05 |
| Objectif | Mesurer les temps de réponse des opérations principales |
| Préconditions | PC ; serveur Uvicorn seul sur le poste |
| Données de test | 100 appels par opération : connexion, liste et recherche de patients, création de rendez-vous, tableau de bord |
| Étapes | Exécuter 06_Tests_Automatises/performance/mesurer.py. |
| Résultat attendu | P95 < 1 s pour chaque opération ; opérations les plus lentes identifiées |
| Priorité | P2 |
| Technique | Basé sur les risques (R12) |
| Mode | A |
| Statut | Non exécuté |

#### CT-NF-02

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-02 |
| Module | Performance |
| Exigence associée | ENF-05 |
| Objectif | Tenir la charge de 20 utilisateurs simultanés |
| Préconditions | PC ; Locust |
| Données de test | Montée de 1 à 20 utilisateurs en 60 s, puis 2 min de palier ; profils accueil et responsable |
| Étapes | Lancer locust (06_Tests_Automatises/performance/locustfile.py) en mode sans interface. |
| Résultat attendu | P95 < 1 s (tableau de bord < 2 s) ; 0 % d'erreur |
| Priorité | P2 |
| Technique | Basé sur les risques (R12) |
| Mode | A |
| Statut | Non exécuté |

#### CT-NF-03

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-03 |
| Module | Performance |
| Exigence associée | ENF-05 |
| Objectif | Observer l'utilisation des ressources sous charge |
| Préconditions | CT-NF-02 en cours |
| Données de test | Processeur et mémoire du processus Uvicorn |
| Étapes | Relever processeur et mémoire pendant la charge (script de mesure ou Gestionnaire des tâches). |
| Résultat attendu | Pas de croissance continue de la mémoire ; processeur et mémoire relevés et commentés |
| Priorité | P3 |
| Technique | Basé sur les risques (R12) |
| Mode | M+A |
| Statut | Non exécuté |

### Compatibilité

#### CT-NF-04

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-04 |
| Module | Compatibilité |
| Exigence associée | ENF-07 |
| Objectif | Exécuter le parcours principal sur trois moteurs de navigateur |
| Préconditions | PC |
| Données de test | Chromium, Firefox, WebKit (Playwright) ; parcours : connexion, patient, rendez-vous, tableau de bord, déconnexion |
| Étapes | pytest 06_Tests_Automatises/ui --browser chromium --browser firefox --browser webkit |
| Résultat attendu | Parcours réussi sur les trois moteurs ; captures d'écran produites |
| Priorité | P3 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

#### CT-NF-05

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-05 |
| Module | Compatibilité |
| Exigence associée | ENF-07 |
| Objectif | Vérifier les navigateurs installés : Chrome et Edge |
| Préconditions | PC |
| Données de test | Google Chrome et Microsoft Edge du poste |
| Étapes | Parcours principal manuel dans chaque navigateur (ou Playwright --browser-channel chrome / msedge). |
| Résultat attendu | Parcours réussi, affichage identique |
| Priorité | P3 |
| Technique | Scénario |
| Mode | M+A |
| Statut | Non exécuté |

#### CT-NF-06

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-06 |
| Module | Compatibilité |
| Exigence associée | ENF-07, ENF-08 |
| Objectif | Vérifier l'affichage sur quatre tailles d'écran |
| Préconditions | PC ; connecté « accueil » |
| Données de test | 1 920 × 1 080 ; 1 366 × 768 ; 768 × 1 024 ; 390 × 844 |
| Étapes | Afficher le tableau de bord, la liste des patients, une fiche patient, la liste et le formulaire de rendez-vous à chaque taille. |
| Résultat attendu | Mise en page adaptée : la page ne déborde pas horizontalement de l'écran (largeur du document ≤ largeur de l'écran ; un tableau large défile dans son propre cadre) ; informations et commandes accessibles |
| Priorité | P3 |
| Technique | Classes d'équivalence |
| Mode | M+A |
| Statut | Non exécuté |

### Fiabilité

#### CT-NF-07

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-07 |
| Module | Fiabilité |
| Exigence associée | ENF-06 |
| Objectif | Reprendre après une indisponibilité du serveur, sans perte de données |
| Préconditions | PC ; connecté « accueil » ; patient créé juste avant |
| Données de test | Arrêt du serveur (Ctrl+C) puis redémarrage |
| Étapes | 1. Arrêter le serveur. 2. Naviguer. 3. Redémarrer. 4. Rafraîchir, rechercher le patient créé. |
| Résultat attendu | 2. Erreur de connexion du navigateur, sans donnée exposée. 4. Service rétabli ; patient présent ; session toujours valide (moins de 30 min) |
| Priorité | P2 |
| Technique | Scénario |
| Mode | M |
| Statut | Non exécuté |

#### CT-NF-08

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-08 |
| Module | Fiabilité |
| Exigence associée | ENF-06, RG-DOS-03 |
| Objectif | Garder des données cohérentes après une opération interrompue |
| Préconditions | PC ; panne simulée pendant l'écriture du journal d'audit |
| Données de test | Modification des antécédents du patient n° 1 |
| Étapes | Provoquer une erreur après la mise à jour du dossier et avant la fin de la transaction. |
| Résultat attendu | Réponse 500 générique ; dossier inchangé (version 1) ; aucune version ni entrée d'audit orpheline |
| Priorité | P1 |
| Technique | Basé sur les risques (R13) |
| Mode | A |
| Statut | Non exécuté |

#### CT-NF-09

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-09 |
| Module | Fiabilité |
| Exigence associée | ENF-06 |
| Objectif | Gérer une coupure réseau pendant la saisie d'un formulaire |
| Préconditions | PC ; Playwright, contexte hors ligne |
| Données de test | Formulaire de nouveau patient rempli |
| Étapes | 1. Passer hors ligne. 2. Enregistrer. 3. Repasser en ligne. 4. Rechercher le patient. 5. Enregistrer de nouveau. |
| Résultat attendu | 2. Échec de chargement côté navigateur. 4. Aucun patient créé. 5. Patient créé une seule fois |
| Priorité | P2 |
| Technique | Basé sur les risques (R13) |
| Mode | A |
| Statut | Non exécuté |

### Sécurité

#### CT-NF-10

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-10 |
| Module | Sécurité |
| Exigence associée | ENF-02, H09 |
| Objectif | Chiffrer les échanges (HTTPS de préproduction) |
| Préconditions | Certificat de test généré ; serveur démarré avec --ssl-keyfile et --ssl-certfile |
| Données de test | https://127.0.0.1:8443 |
| Étapes | 1. Se connecter. 2. Inspecter le cookie et la connexion. |
| Résultat attendu | Connexion chiffrée (TLS) ; cookie sigh_session avec l'attribut Secure |
| Priorité | P2 |
| Technique | Basé sur les risques (R07) |
| Mode | M |
| Statut | Non exécuté |

#### CT-NF-11

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-11 |
| Module | Sécurité |
| Exigence associée | ENF-04 |
| Objectif | Masquer les détails d'une erreur interne |
| Préconditions | PC ; erreur interne simulée |
| Données de test | Erreur provoquée pendant le calcul du tableau de bord |
| Étapes | Appeler l'API et la page concernées. |
| Résultat attendu | API : 500 « Une erreur interne est survenue » ; page : « Erreur 500 » ; aucune trace technique |
| Priorité | P1 |
| Technique | Basé sur les risques (R02) |
| Mode | A |
| Statut | Non exécuté |

### Maintenabilité

#### CT-NF-12

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-12 |
| Module | Maintenabilité |
| Exigence associée | ENF-09 |
| Objectif | Analyser le code et rejouer les tests à chaque modification (intégration continue) |
| Préconditions | Dépôt GitHub ; workflow .github/workflows/ci.yml |
| Données de test | Commit poussé sur la branche principale |
| Étapes | 1. Pousser un commit. 2. Consulter l'onglet Actions. 3. Lire le rapport de couverture. |
| Résultat attendu | Ruff sans erreur ; tests automatisés exécutés ; couverture mesurée et publiée ; résultat visible pour chaque commit |
| Priorité | P3 |
| Technique | Scénario |
| Mode | A |
| Statut | Non exécuté |

### Conformité

#### CT-NF-13

| Champ | Valeur |
|---|---|
| ID du test | CT-NF-13 |
| Module | Conformité |
| Exigence associée | ENF-10, H10 |
| Objectif | Vérifier que les essais n'utilisent que des données fictives |
| Préconditions | PC |
| Données de test | Toutes les tables de sigh.db et les CSV de 04_Jeux_Donnees/csv |
| Étapes | 1. Contrôler les domaines des adresses électroniques. 2. Contrôler le marquage des textes médicaux. 3. Vérifier que les données sont produites par le générateur à graine fixe. |
| Résultat attendu | Adresses en .test uniquement ; antécédents et observations marqués « [FICTIF] » ; deux générations avec la même graine donnent les mêmes données |
| Priorité | P2 |
| Technique | Basé sur les risques (R15) |
| Mode | A |
| Statut | Non exécuté |
