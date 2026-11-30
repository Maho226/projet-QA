# Analyse des exigences et des risques

**Projet :** campagne de validation de la plateforme de gestion hospitalière — **Ingénieur QA :** Mohamed KABORE
**Application testée :** SIGH-Démo, application de démonstration construite pour la campagne (aucune application n'étant fournie), alimentée exclusivement par des données fictives.
**Référentiels :** ISTQB Foundation Level ; ISO/IEC/IEEE 29119 ; ISO/IEC 25010 ; loi sénégalaise n° 2008-12 du 25 janvier 2008 sur la protection des données à caractère personnel.

## 1. Identification des exigences

Convention d'identification : `EF-<module>-nn` pour une exigence fonctionnelle, `RG-<module>-nn` pour une règle de gestion, `ENF-nn` pour une exigence non fonctionnelle. Les exigences sont formulées de façon **testable** : chacune décrit un comportement observable et vérifiable.

### 1.1 Module 1 — Gestion des patients (PAT)

| ID | Exigence fonctionnelle |
|---|---|
| EF-PAT-01 | Le système enregistre un nouveau patient avec ses informations obligatoires (nom, prénom, date de naissance, sexe, adresse, téléphone, personne à contacter en cas d'urgence) ; il attribue automatiquement un identifiant unique et la date d'enregistrement. |
| EF-PAT-02 | Le système permet de modifier les informations d'un patient, à l'exception de l'identifiant et de la date d'enregistrement. |
| EF-PAT-03 | Le système affiche la fiche complète d'un patient à partir de son identifiant. |
| EF-PAT-04 | Le système recherche un patient par identifiant, nom, prénom ou téléphone (recherche partielle, insensible à la casse et aux accents). |
| EF-PAT-05 | Le système archive un patient ; un patient archivé n'apparaît plus dans les listes actives mais son historique est conservé. |
| EF-PAT-06 | Le système affiche l'historique des consultations et des hospitalisations d'un patient. |
| EF-PAT-07 | Le système détecte et refuse la création d'un doublon de patient. |

| ID | Règle de gestion |
|---|---|
| RG-PAT-01 | Nom, prénom, date de naissance, sexe, adresse, téléphone et contact d'urgence sont obligatoires ; l'adresse électronique est facultative mais, si elle est renseignée, son format doit être valide. |
| RG-PAT-02 | La date de naissance ne peut être ni future ni antérieure de plus de 120 ans. |
| RG-PAT-03 | Le sexe prend les valeurs `M` ou `F`. |
| RG-PAT-04 | Le téléphone respecte le format sénégalais : 9 chiffres commençant par 7 ou 3, précédés ou non de l'indicatif +221. |
| RG-PAT-05 | Deux patients actifs ne peuvent pas avoir le même nom, le même prénom et la même date de naissance (règle de doublon). |
| RG-PAT-06 | Un patient ayant un historique (rendez-vous, dossier, hospitalisation) n'est jamais supprimé physiquement : il est archivé. Un patient archivé ne peut recevoir ni rendez-vous ni admission. |

### 1.2 Module 2 — Gestion des médecins (MED)

| ID | Exigence fonctionnelle |
|---|---|
| EF-MED-01 | Le système enregistre un médecin avec ses informations obligatoires (nom, prénom, numéro professionnel, spécialité, téléphone, adresse électronique) ; il attribue un identifiant unique et le statut « actif ». |
| EF-MED-02 | Le système permet de modifier les informations d'un médecin, à l'exception de l'identifiant. |
| EF-MED-03 | Le système affiche la fiche d'un médecin. |
| EF-MED-04 | Le système affecte à un médecin une spécialité choisie dans le référentiel des spécialités. |
| EF-MED-05 | Le système liste les médecins d'une spécialité donnée. |
| EF-MED-06 | Le système permet d'activer ou de suspendre un médecin. |
| EF-MED-07 | Le système affiche les créneaux disponibles d'un médecin pour une date donnée. |

| ID | Règle de gestion |
|---|---|
| RG-MED-01 | Le numéro professionnel et l'adresse électronique d'un médecin sont uniques. |
| RG-MED-02 | La spécialité doit exister dans le référentiel. |
| RG-MED-03 | Un médecin suspendu ne peut plus recevoir de nouveau rendez-vous, ni être désigné médecin responsable d'une hospitalisation. |
| RG-MED-04 | Les disponibilités sont calculées sur les horaires de consultation (08 h 00 – 18 h 00), en excluant les rendez-vous actifs. |

### 1.3 Module 3 — Gestion des rendez-vous (RDV)

| ID | Exigence fonctionnelle |
|---|---|
| EF-RDV-01 | Le système planifie un rendez-vous pour un patient, avec un médecin, une date, une heure et une durée. |
| EF-RDV-02 | Le système permet de modifier un rendez-vous (motif, durée). |
| EF-RDV-03 | Le système permet de reporter un rendez-vous à une nouvelle date et heure, en appliquant les mêmes contrôles qu'à la planification. |
| EF-RDV-04 | Le système permet d'annuler un rendez-vous ; un rendez-vous annulé n'apparaît plus parmi les rendez-vous actifs. |
| EF-RDV-05 | Le système affiche les rendez-vous d'un patient. |
| EF-RDV-06 | Le système affiche les rendez-vous d'un médecin, par date. |
| EF-RDV-07 | Le système vérifie la disponibilité du médecin avant d'enregistrer un rendez-vous. |
| EF-RDV-08 | Le système empêche deux rendez-vous incompatibles pour un même médecin. |

| ID | Règle de gestion |
|---|---|
| RG-RDV-01 | Un rendez-vous est associé à un patient existant et non archivé. |
| RG-RDV-02 | Un rendez-vous est associé à un médecin actif. |
| RG-RDV-03 | La date et l'heure sont valides, dans le futur, pendant les horaires de consultation (08 h 00 – 18 h 00, le rendez-vous devant se terminer au plus tard à 18 h 00). |
| RG-RDV-04 | La durée est comprise entre 15 et 120 minutes. |
| RG-RDV-05 | Deux rendez-vous actifs d'un même médecin ne peuvent pas se chevaucher : [début₁, fin₁[ ∩ [début₂, fin₂[ doit être vide. Deux rendez-vous consécutifs (fin₁ = début₂) sont autorisés. |
| RG-RDV-06 | Un rendez-vous annulé libère son créneau et ne peut plus être modifié ni reporté. |

### 1.4 Module 4 — Authentification et gestion des accès (AUT)

| ID | Exigence fonctionnelle |
|---|---|
| EF-AUT-01 | Le système authentifie un utilisateur par identifiant et mot de passe. |
| EF-AUT-02 | La déconnexion invalide immédiatement la session côté serveur. |
| EF-AUT-03 | Le système permet de réinitialiser un mot de passe oublié par un jeton à usage unique et à durée limitée. |
| EF-AUT-04 | L'utilisateur connecté peut modifier son mot de passe en fournissant l'ancien. |
| EF-AUT-05 | Le système gère les sessions : expiration après inactivité, jeton de session imprévisible, cookie protégé. |
| EF-AUT-06 | Le système limite les tentatives de connexion infructueuses. |
| EF-AUT-07 | Le système applique les autorisations de chaque rôle (§ 1.8) à toutes les pages et à tous les points d'accès de l'API. |

| ID | Règle de gestion |
|---|---|
| RG-AUT-01 | Après 5 échecs consécutifs, le compte est verrouillé pendant 15 minutes. |
| RG-AUT-02 | Une session expire après 30 minutes d'inactivité. |
| RG-AUT-03 | Le jeton de réinitialisation est valable 15 minutes et n'est utilisable qu'une fois ; la réponse à une demande de réinitialisation est identique, que le compte existe ou non. |
| RG-AUT-04 | Un mot de passe comporte au moins 10 caractères, dont une majuscule, une minuscule et un chiffre ; il n'est jamais stocké en clair (hachage avec sel). |
| RG-AUT-05 | Un échec de connexion renvoie le même message, que l'identifiant existe ou non. |
| RG-AUT-06 | Chaque utilisateur n'accède qu'aux informations nécessaires à ses fonctions (moindre privilège). |

### 1.5 Module 5 — Gestion des dossiers médicaux (DOS)

| ID | Exigence fonctionnelle |
|---|---|
| EF-DOS-01 | Le système crée un dossier médical associé à un patient. |
| EF-DOS-02 | Le système affiche un dossier médical aux seuls utilisateurs autorisés. |
| EF-DOS-03 | Le système enregistre les antécédents médicaux. |
| EF-DOS-04 | Le système ajoute des observations médicales datées et signées (auteur). |
| EF-DOS-05 | Le système affiche l'historique des consultations du patient. |
| EF-DOS-06 | Le système permet de modifier une information médicale en conservant la trace de la modification. |
| EF-DOS-07 | Le système journalise chaque consultation et chaque modification d'un dossier médical. |

| ID | Règle de gestion |
|---|---|
| RG-DOS-01 | Chaque dossier est associé à un patient unique ; un patient n'a qu'un seul dossier. |
| RG-DOS-02 | Seul un médecin ayant le patient en charge (§ 1.8) peut consulter ou modifier un dossier ; un accès refusé est lui aussi journalisé. |
| RG-DOS-03 | Toute modification conserve la version précédente, son auteur et sa date (historique des versions, réservé aux médecins) ; le journal d'audit enregistre qui, quoi et quand, sans contenu médical, et n'est ni modifiable ni supprimable. |
| RG-DOS-04 | Aucune donnée médicale n'apparaît dans les journaux techniques ni dans les messages d'erreur. |

### 1.6 Module 6 — Gestion des hospitalisations (HOS)

| ID | Exigence fonctionnelle |
|---|---|
| EF-HOS-01 | Le système enregistre l'admission d'un patient (date et heure d'admission). |
| EF-HOS-02 | Le système associe l'hospitalisation à un patient existant et à son dossier. |
| EF-HOS-03 | Le système affecte l'hospitalisation à un service hospitalier du référentiel. |
| EF-HOS-04 | Le système affecte un médecin responsable. |
| EF-HOS-05 | Le système enregistre la sortie d'un patient (date et heure de sortie) et met à jour le statut. |
| EF-HOS-06 | Le système affiche les hospitalisations en cours. |
| EF-HOS-07 | Le système affiche l'historique des hospitalisations d'un patient. |

| ID | Règle de gestion |
|---|---|
| RG-HOS-01 | Une hospitalisation concerne un patient existant et non archivé. |
| RG-HOS-02 | La date de sortie ne peut pas être antérieure à la date d'admission ; la date d'admission ne peut pas être dans le futur. |
| RG-HOS-03 | Le statut est cohérent : `en_cours` sans date de sortie, `terminee` avec une date de sortie. |
| RG-HOS-04 | Un patient ne peut avoir qu'une seule hospitalisation en cours. |
| RG-HOS-05 | Le médecin responsable est un médecin actif. |

### 1.7 Module 7 — Tableau de bord et statistiques (TDB)

| ID | Exigence fonctionnelle |
|---|---|
| EF-TDB-01 | Le tableau de bord affiche le nombre total de patients (non archivés). |
| EF-TDB-02 | Il affiche le nombre de médecins actifs. |
| EF-TDB-03 | Il affiche les rendez-vous du jour (non annulés). |
| EF-TDB-04 | Il affiche le nombre d'hospitalisations en cours. |
| EF-TDB-05 | Il affiche les statistiques des consultations (nombre par spécialité). |
| EF-TDB-06 | Il permet de filtrer les statistiques par période. |
| EF-TDB-07 | Il affiche les indicateurs autorisés pour le profil de l'utilisateur connecté. |

| ID | Règle de gestion |
|---|---|
| RG-TDB-01 | Chaque indicateur est égal au résultat de la requête correspondante sur la base de données à l'instant de l'affichage. |
| RG-TDB-02 | La période de filtrage est valide : date de début ≤ date de fin. |
| RG-TDB-03 | Le responsable hospitalier ne voit que des données agrégées, jamais de données nominatives ou médicales. |

### 1.8 Matrice des droits par profil (règle essentielle du moindre privilège)

L = lecture ; É = écriture (création, modification) ; A = archivage, annulation ou suspension ; — = aucun accès.

| Ressource | Administrateur | Médecin | Agent d'accueil | Responsable hospitalier |
|---|---|---|---|---|
| Patients (données administratives) | L É A | L (ses patients) | L É A | — |
| Médecins et spécialités | L É A | L | L | — |
| Rendez-vous | L | L (les siens) | L É A | — |
| Dossiers médicaux | — | L É (ses patients) | — | — |
| Journal d'audit des dossiers | L | — | — | — |
| Hospitalisations | L | L É (ses patients) | L É (admission, sortie) | — |
| Tableau de bord | complet | ses indicateurs | indicateurs d'accueil | indicateurs agrégés |
| Comptes utilisateurs | L É A | son mot de passe | son mot de passe | son mot de passe |

« Ses patients » : patients ayant un rendez-vous ou une hospitalisation avec ce médecin. L'administrateur gère la plateforme mais **n'accède pas au contenu médical** : il consulte uniquement le journal d'audit (qui a accédé à quel dossier, et quand).

### 1.9 Exigences non fonctionnelles (ISO/IEC 25010)

| ID | Caractéristique ISO/IEC 25010 | Exigence | Mesure de conformité |
|---|---|---|---|
| ENF-01 | Sécurité — confidentialité | Les données médicales ne sont accessibles qu'aux profils autorisés ; aucun accès direct par URL ou par l'API ne contourne les contrôles. | 100 % des tentatives d'accès non autorisé refusées (403) |
| ENF-02 | Sécurité — intégrité, authenticité | Mots de passe hachés avec sel ; champs de saisie protégés contre l'injection SQL et le script intersite (XSS) ; cookie de session `HttpOnly` et `SameSite`. | Aucune injection exploitable ; aucun mot de passe en clair en base |
| ENF-03 | Sécurité — responsabilité (traçabilité) | Chaque consultation et modification d'un dossier médical est tracée (qui, quoi, quand). | 100 % des opérations tracées |
| ENF-04 | Sécurité — confidentialité des erreurs | Les erreurs n'exposent ni trace technique, ni requête SQL, ni donnée personnelle ou médicale. | Aucune fuite dans les réponses ni dans les journaux |
| ENF-05 | Performance — comportement temporel | Avec 20 utilisateurs simultanés, 95 % des requêtes (P95) répondent en moins de 1 s, et le tableau de bord en moins de 2 s. | P95 mesuré sous charge |
| ENF-06 | Fiabilité — tolérance aux pannes, récupérabilité | Une opération interrompue ne laisse aucune donnée incohérente (transactions) ; le service redémarre sans perte de données. | Aucune incohérence après coupure ; données intactes après redémarrage |
| ENF-07 | Compatibilité / portabilité | Fonctions principales opérationnelles sous Chrome, Edge, Firefox et WebKit, sur des écrans de 1 920, 1 366, 768 et 390 pixels de large. | Parcours réussis sur chaque combinaison |
| ENF-08 | Utilisabilité | Messages d'erreur clairs en français, champs obligatoires signalés, saisie invalide refusée avec indication du champ. | Messages vérifiés par les cas de test |
| ENF-09 | Maintenabilité | Code analysé automatiquement (Ruff), tests automatisés exécutés à chaque modification (intégration continue). | CI verte, couverture mesurée |
| ENF-10 | Conformité (loi n° 2008-12) | Les essais utilisent exclusivement des données fictives ; les données de santé, données sensibles au sens de l'article 4, sont protégées par des mesures de sécurité (article 71 : contrôle des accès, protection en transit, sauvegarde). | Aucun jeu de données réel ; contrôles ENF-01 à ENF-04 réussis |

## 2. Fonctionnalités critiques

| Fonctionnalité critique | Pourquoi elle est critique |
|---|---|
| Contrôle des accès aux dossiers médicaux (EF-DOS-02, EF-AUT-07) | Une faille expose des données de santé, données sensibles au sens de la loi n° 2008-12 (article 4) : atteinte à la vie privée des patients, responsabilité juridique de l'établissement, perte de confiance. L'énoncé exclut toute recette favorable en cas de faille critique de confidentialité. |
| Authentification et sessions (EF-AUT-01 à 06) | Porte d'entrée de toutes les données : un mot de passe devinable, une session non expirée sur un poste d'accueil partagé ou un verrouillage absent donnent accès à l'ensemble du système. |
| Identification unique du patient et contrôle des doublons (EF-PAT-01, EF-PAT-07) | Un doublon ou une confusion d'identité peut conduire à soigner un patient avec les antécédents d'un autre (allergie, traitement) : risque direct pour la sécurité du patient. |
| Association dossier médical – patient (RG-DOS-01) | Une observation enregistrée dans le mauvais dossier fausse le diagnostic et la prise en charge. |
| Traçabilité des modifications médicales (EF-DOS-06, EF-DOS-07) | Sans trace, on ne peut ni établir qui a modifié une information médicale ni la rétablir : exigence d'auditabilité et de responsabilité médico-légale. |
| Gestion des hospitalisations (EF-HOS-01, EF-HOS-05, RG-HOS-02 à 04) | Un statut incohérent fausse le suivi des lits et la localisation des patients ; une sortie non enregistrée bloque un lit. |
| Prévention des doubles réservations (EF-RDV-08) | Des rendez-vous qui se chevauchent désorganisent les consultations et retardent la prise en charge. |
| Exactitude du tableau de bord (RG-TDB-01) | Les responsables pilotent l'établissement avec ces chiffres : un indicateur faux entraîne de mauvaises décisions (effectifs, lits). |

## 3. Analyse des risques

**Échelle.** Probabilité et impact : faible = 1, moyen(ne) = 2, élevé(e) = 3. **Criticité = probabilité × impact** : 1–2 faible, 3–4 moyenne, 6 élevée, 9 critique.

| ID | Description du risque | Probabilité | Impact | Criticité | Prévention ou contrôle | Tests permettant de le détecter |
|---|---|---|---|---|---|---|
| R01 | Accès d'un utilisateur non autorisé à un dossier médical (rôle mal contrôlé, accès direct par URL ou identifiant deviné) | Moyenne (2) | Élevé (3) | **6 — élevée** | Contrôle d'autorisation côté serveur sur chaque route ; refus par défaut | Accès direct à `/dossiers/{id}` avec chaque profil non autorisé ; modification de l'identifiant dans l'URL ; accès sans session |
| R02 | Divulgation de données médicales ou techniques dans les messages d'erreur ou les journaux | Moyenne (2) | Élevé (3) | **6 — élevée** | Gestionnaire d'erreurs générique ; journaux sans contenu médical | Provoquer des erreurs (saisie invalide, ressource absente, panne simulée) et inspecter réponses et journaux |
| R03 | Création de doublons de patients ou confusion d'identité | Élevée (3) | Élevé (3) | **9 — critique** | Contrôle de doublon nom + prénom + date de naissance ; recherche avant création | Création d'un patient existant, avec variation de casse ou d'accents ; vérification du refus |
| R04 | Observation médicale enregistrée dans le dossier d'un autre patient | Faible (1) | Élevé (3) | 3 — moyenne | Dossier lié par identifiant unique ; un dossier par patient | Créer un second dossier pour le même patient ; vérifier l'association après ajout d'observation |
| R05 | Double réservation d'un médecin sur des créneaux qui se chevauchent | Moyenne (2) | Moyen (2) | 4 — moyenne | Contrôle de chevauchement à la planification et au report | Tables de décision et valeurs limites sur les créneaux (chevauchement partiel, inclus, consécutif) |
| R06 | Compromission de compte : mot de passe faible, attaque par force brute, mot de passe stocké en clair | Moyenne (2) | Élevé (3) | **6 — élevée** | Politique de mot de passe ; verrouillage après 5 échecs ; hachage avec sel | Tentatives répétées ; mots de passe trop simples ; inspection de la base |
| R07 | Session non expirée ou non invalidée sur un poste partagé (accueil) | Moyenne (2) | Élevé (3) | **6 — élevée** | Expiration après 30 min ; invalidation à la déconnexion ; cookie `HttpOnly` | Réutiliser un jeton après déconnexion ; simuler l'inactivité ; inspecter les attributs du cookie |
| R08 | Injection SQL ou script intersite (XSS) par les champs de saisie | Faible (1) | Élevé (3) | 3 — moyenne | Requêtes paramétrées ; échappement des affichages | Saisie de charges d'injection dans la recherche et les formulaires (environnement autorisé) |
| R09 | Modification d'une information médicale sans trace | Moyenne (2) | Élevé (3) | **6 — élevée** | Journal d'audit écrit dans la même transaction que la modification | Modifier une information, vérifier la version précédente conservée et l'entrée d'audit (auteur, date, action) |
| R10 | Hospitalisation incohérente : sortie avant admission, deux séjours en cours, statut non mis à jour | Moyenne (2) | Moyen (2) | 4 — moyenne | Contrôles de dates et de statut ; contrainte d'unicité du séjour en cours | Valeurs limites sur les dates ; double admission ; vérification du statut après sortie |
| R11 | Indicateurs du tableau de bord différents des données réelles | Moyenne (2) | Moyen (2) | 4 — moyenne | Indicateurs calculés par requête directe, sans cache | Comparer chaque indicateur à une requête indépendante sur la base, avant et après modification des données |
| R12 | Temps de réponse dégradés aux heures de pointe | Moyenne (2) | Moyen (2) | 4 — moyenne | Index sur les champs de recherche ; mesure régulière | Test de charge avec utilisateurs simultanés ; identification des opérations lentes |
| R13 | Données incohérentes après une interruption (coupure réseau, arrêt du serveur) | Faible (1) | Élevé (3) | 3 — moyenne | Transactions atomiques ; écriture du journal d'audit dans la même transaction | Interruption pendant une opération ; redémarrage ; contrôle de cohérence |
| R14 | Fonction inutilisable sur un navigateur ou un écran (tablette d'accueil) | Moyenne (2) | Faible (1) | 2 — faible | Interface simple et adaptable à la taille d'écran | Parcours principaux sur 4 moteurs et 4 tailles d'écran |
| R15 | Utilisation de données personnelles réelles pendant les essais | Faible (1) | Élevé (3) | 3 — moyenne | Jeu de données entièrement fictif, généré par script | Revue du jeu de données ; vérification de la provenance |

**Risques prioritaires :** R03 (critique), puis R01, R02, R06, R07 et R09 (élevés). Ils concentrent l'effort de test et déterminent les priorités P1.

## 4. Définition des priorités

| Priorité | Définition | Périmètre | Justification |
|---|---|---|---|
| **P1 — critique** | Une défaillance met en danger la sécurité du patient, la confidentialité ou l'intégrité des données médicales, ou rend la plateforme inutilisable. | Autorisations par profil et accès directs (R01) ; absence de fuite dans les erreurs (R02) ; doublons et identité du patient (R03) ; association dossier – patient (R04) ; authentification, verrouillage, sessions, mots de passe (R06, R07) ; traçabilité médicale (R09) ; cohérence après interruption (R13) ; règles bloquantes des hospitalisations | Risques de criticité élevée ou critique, ou à impact élevé ; obligations de la loi n° 2008-12 ; condition explicite de l'énoncé (pas de recette favorable en cas de faille de confidentialité) |
| **P2 — important** | Une défaillance empêche ou fausse une fonctionnalité importante, sans danger direct pour le patient ni pour les données. | Rendez-vous (chevauchements, disponibilités, annulation) ; validation des saisies ; médecins (statut, spécialité) ; exactitude du tableau de bord ; injections ; performance sous charge | Risques de criticité moyenne ; perturbent l'activité de l'établissement |
| **P3 — secondaire** | Une défaillance a un impact limité ou un contournement simple. | Affichage et compatibilité (R14) ; filtres et tris ; messages et libellés ; recherche partielle | Criticité faible ; n'empêche pas la prise en charge |

Ordre d'exécution : tous les tests P1, puis P2, puis P3. Les tests P1 sont aussi rejoués intégralement à chaque campagne de régression.

## 5. Hypothèses et critères d'acceptation

### 5.1 Hypothèses retenues (règles non définies explicitement dans le cahier des charges)

| ID | Hypothèse |
|---|---|
| H01 | Aucune application n'étant fournie, la campagne porte sur **SIGH-Démo**, une application de démonstration qui implémente les 7 modules : interface web pour l'authentification, les patients, les rendez-vous et le tableau de bord ; API pour les médecins, les dossiers médicaux et les hospitalisations. |
| H02 | Un doublon de patient est défini par l'égalité du nom, du prénom (insensible à la casse et aux accents) et de la date de naissance. |
| H03 | « Supprimer ou archiver selon les règles de gestion » : un patient avec historique est archivé, jamais supprimé ; un patient sans historique peut être supprimé par l'administrateur. |
| H04 | Les horaires de consultation sont de 08 h 00 à 18 h 00, et la durée d'un rendez-vous est comprise entre 15 et 120 minutes. |
| H05 | Deux rendez-vous sont « incompatibles » s'ils concernent le même médecin et que leurs intervalles se chevauchent ; des rendez-vous consécutifs sont compatibles. |
| H06 | Seuls les médecins accèdent au contenu des dossiers médicaux, et uniquement pour leurs patients ; l'administrateur consulte le journal d'audit sans accéder au contenu médical. |
| H07 | Politique de sécurité : verrouillage de 15 min après 5 échecs, session de 30 min, mot de passe d'au moins 10 caractères (majuscule, minuscule, chiffre), jeton de réinitialisation de 15 min à usage unique. En démonstration, le jeton est remis par l'API au lieu d'être envoyé par courriel. |
| H08 | Les spécialités et les services hospitaliers sont des référentiels fixes, chargés avec les données de test. |
| H09 | La « sécurisation des échanges » est vérifiée en préproduction locale par la configuration des cookies et par un démarrage en HTTPS avec un certificat de test ; un certificat de production n'entre pas dans le périmètre. |
| H10 | Les données de test sont entièrement fictives, générées par un script reproductible ; tout nom ressemblant à une personne réelle est fortuit. |
| H11 | Les anomalies sont réelles (détectées pendant les tests) ou **simulées** (défauts introduits volontairement dans une version 1.0 de démonstration pour exercer le cycle de vie et la régression) ; les anomalies simulées sont identifiées comme telles. |

### 5.2 Critères de conformité d'une fonctionnalité

Une fonctionnalité est **conforme** lorsque :
1. chacune de ses exigences est couverte par au moins un cas de test exécuté ;
2. tous ses cas de test **P1** sont réussis ;
3. au moins 95 % de ses cas P2 et P3 sont réussis, et chaque échec restant fait l'objet d'une anomalie documentée de gravité mineure ou moyenne ;
4. aucune anomalie critique ou majeure n'est ouverte sur cette fonctionnalité ;
5. les messages d'erreur ne divulguent aucune information sensible.

### 5.3 Critères d'acceptation de la plateforme (décision de recette)

| Indicateur | Recette favorable | Favorable sous réserves | Défavorable |
|---|---|---|---|
| Taux de couverture des exigences Tc | 100 % | ≥ 95 % | < 95 % |
| Taux d'exécution Te | 100 % des P1 et ≥ 95 % de l'ensemble | 100 % des P1 et ≥ 90 % | un P1 non exécuté |
| Taux de réussite Tr | 100 % des P1 et ≥ 95 % de l'ensemble | 100 % des P1 et ≥ 90 % | un P1 en échec |
| Anomalies critiques ouvertes | 0 | 0 | ≥ 1 |
| Anomalies majeures ouvertes | 0 | ≤ 2, avec plan de correction et contournement | > 2 |
| Performance (ENF-05) | P95 < 1 s sous 20 utilisateurs | P95 < 2 s | P95 ≥ 2 s |

Conformément à l'énoncé, toute faille critique de confidentialité ou toute anomalie compromettant l'intégrité des données médicales entraîne une recette **défavorable**, quels que soient les autres indicateurs.
