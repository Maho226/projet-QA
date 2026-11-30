# Matrice de traçabilité exigences – cas de test

> Fichier généré par `generer_catalogue.py` : les exigences sont lues dans `01_Analyse_Exigences/analyse_exigences.md`, les cas dans `cas_de_test.py`.

**Exigences identifiées : 94** (exigences fonctionnelles EF, règles de gestion RG, exigences non fonctionnelles ENF) — **couvertes par au moins un cas : 94** — **Tc = 94 / 94 × 100 = 100,0 %**.

| Exigence | Libellé | Cas de test |
|---|---|---|
| EF-PAT-01 | Le système enregistre un nouveau patient avec ses informations obligatoires (nom, prénom, date de naissance, sexe, adresse, téléphone, personne à contacter en cas d'urgence) ; il attribue automatiquement un identifiant unique et la date d'enregistrement. | CT-PAT-01 |
| EF-PAT-02 | Le système permet de modifier les informations d'un patient, à l'exception de l'identifiant et de la date d'enregistrement. | CT-PAT-08 |
| EF-PAT-03 | Le système affiche la fiche complète d'un patient à partir de son identifiant. | CT-PAT-12 |
| EF-PAT-04 | Le système recherche un patient par identifiant, nom, prénom ou téléphone (recherche partielle, insensible à la casse et aux accents). | CT-PAT-09 |
| EF-PAT-05 | Le système archive un patient ; un patient archivé n'apparaît plus dans les listes actives mais son historique est conservé. | CT-PAT-10, CT-PAT-11 |
| EF-PAT-06 | Le système affiche l'historique des consultations et des hospitalisations d'un patient. | CT-PAT-12 |
| EF-PAT-07 | Le système détecte et refuse la création d'un doublon de patient. | CT-PAT-06, CT-PAT-07 |
| RG-PAT-01 | Nom, prénom, date de naissance, sexe, adresse, téléphone et contact d'urgence sont obligatoires ; l'adresse électronique est facultative mais, si elle est renseignée, son format doit être valide. | CT-PAT-01, CT-PAT-02, CT-PAT-05 |
| RG-PAT-02 | La date de naissance ne peut être ni future ni antérieure de plus de 120 ans. | CT-PAT-04 |
| RG-PAT-03 | Le sexe prend les valeurs `M` ou `F`. | CT-PAT-02 |
| RG-PAT-04 | Le téléphone respecte le format sénégalais : 9 chiffres commençant par 7 ou 3, précédés ou non de l'indicatif +221. | CT-PAT-03 |
| RG-PAT-05 | Deux patients actifs ne peuvent pas avoir le même nom, le même prénom et la même date de naissance (règle de doublon). | CT-PAT-06, CT-PAT-07 |
| RG-PAT-06 | Un patient ayant un historique (rendez-vous, dossier, hospitalisation) n'est jamais supprimé physiquement : il est archivé. Un patient archivé ne peut recevoir ni rendez-vous ni admission. | CT-PAT-10 |
| EF-MED-01 | Le système enregistre un médecin avec ses informations obligatoires (nom, prénom, numéro professionnel, spécialité, téléphone, adresse électronique) ; il attribue un identifiant unique et le statut « actif ». | CT-MED-01, CT-MED-03 |
| EF-MED-02 | Le système permet de modifier les informations d'un médecin, à l'exception de l'identifiant. | CT-MED-04 |
| EF-MED-03 | Le système affiche la fiche d'un médecin. | CT-MED-04 |
| EF-MED-04 | Le système affecte à un médecin une spécialité choisie dans le référentiel des spécialités. | CT-MED-04 |
| EF-MED-05 | Le système liste les médecins d'une spécialité donnée. | CT-MED-05 |
| EF-MED-06 | Le système permet d'activer ou de suspendre un médecin. | CT-MED-06 |
| EF-MED-07 | Le système affiche les créneaux disponibles d'un médecin pour une date donnée. | CT-MED-07 |
| RG-MED-01 | Le numéro professionnel et l'adresse électronique d'un médecin sont uniques. | CT-MED-02 |
| RG-MED-02 | La spécialité doit exister dans le référentiel. | CT-MED-03 |
| RG-MED-03 | Un médecin suspendu ne peut plus recevoir de nouveau rendez-vous, ni être désigné médecin responsable d'une hospitalisation. | CT-MED-06 |
| RG-MED-04 | Les disponibilités sont calculées sur les horaires de consultation (08 h 00 – 18 h 00), en excluant les rendez-vous actifs. | CT-MED-07 |
| EF-RDV-01 | Le système planifie un rendez-vous pour un patient, avec un médecin, une date, une heure et une durée. | CT-RDV-01 |
| EF-RDV-02 | Le système permet de modifier un rendez-vous (motif, durée). | CT-RDV-10 |
| EF-RDV-03 | Le système permet de reporter un rendez-vous à une nouvelle date et heure, en appliquant les mêmes contrôles qu'à la planification. | CT-RDV-10 |
| EF-RDV-04 | Le système permet d'annuler un rendez-vous ; un rendez-vous annulé n'apparaît plus parmi les rendez-vous actifs. | CT-RDV-11 |
| EF-RDV-05 | Le système affiche les rendez-vous d'un patient. | CT-RDV-12 |
| EF-RDV-06 | Le système affiche les rendez-vous d'un médecin, par date. | CT-RDV-12 |
| EF-RDV-07 | Le système vérifie la disponibilité du médecin avant d'enregistrer un rendez-vous. | CT-RDV-01 |
| EF-RDV-08 | Le système empêche deux rendez-vous incompatibles pour un même médecin. | CT-RDV-07, CT-RDV-08 |
| RG-RDV-01 | Un rendez-vous est associé à un patient existant et non archivé. | CT-RDV-02 |
| RG-RDV-02 | Un rendez-vous est associé à un médecin actif. | CT-RDV-03 |
| RG-RDV-03 | La date et l'heure sont valides, dans le futur, pendant les horaires de consultation (08 h 00 – 18 h 00, le rendez-vous devant se terminer au plus tard à 18 h 00). | CT-RDV-04, CT-RDV-05 |
| RG-RDV-04 | La durée est comprise entre 15 et 120 minutes. | CT-RDV-06 |
| RG-RDV-05 | Deux rendez-vous actifs d'un même médecin ne peuvent pas se chevaucher : [début₁, fin₁[ ∩ [début₂, fin₂[ doit être vide. Deux rendez-vous consécutifs (fin₁ = début₂) sont autorisés. | CT-RDV-07, CT-RDV-08, CT-RDV-09 |
| RG-RDV-06 | Un rendez-vous annulé libère son créneau et ne peut plus être modifié ni reporté. | CT-RDV-11 |
| EF-AUT-01 | Le système authentifie un utilisateur par identifiant et mot de passe. | CT-AUT-01 |
| EF-AUT-02 | La déconnexion invalide immédiatement la session côté serveur. | CT-AUT-04 |
| EF-AUT-03 | Le système permet de réinitialiser un mot de passe oublié par un jeton à usage unique et à durée limitée. | CT-AUT-08 |
| EF-AUT-04 | L'utilisateur connecté peut modifier son mot de passe en fournissant l'ancien. | CT-AUT-07 |
| EF-AUT-05 | Le système gère les sessions : expiration après inactivité, jeton de session imprévisible, cookie protégé. | CT-AUT-05, CT-AUT-06 |
| EF-AUT-06 | Le système limite les tentatives de connexion infructueuses. | CT-AUT-03 |
| EF-AUT-07 | Le système applique les autorisations de chaque rôle (§ 1.8) à toutes les pages et à tous les points d'accès de l'API. | CT-PAT-13, CT-MED-08, CT-RDV-13, CT-AUT-10, CT-AUT-11, CT-HOS-10 |
| RG-AUT-01 | Après 5 échecs consécutifs, le compte est verrouillé pendant 15 minutes. | CT-AUT-03 |
| RG-AUT-02 | Une session expire après 30 minutes d'inactivité. | CT-AUT-05 |
| RG-AUT-03 | Le jeton de réinitialisation est valable 15 minutes et n'est utilisable qu'une fois ; la réponse à une demande de réinitialisation est identique, que le compte existe ou non. | CT-AUT-08 |
| RG-AUT-04 | Un mot de passe comporte au moins 10 caractères, dont une majuscule, une minuscule et un chiffre ; il n'est jamais stocké en clair (hachage avec sel). | CT-AUT-07, CT-AUT-09 |
| RG-AUT-05 | Un échec de connexion renvoie le même message, que l'identifiant existe ou non. | CT-AUT-02 |
| RG-AUT-06 | Chaque utilisateur n'accède qu'aux informations nécessaires à ses fonctions (moindre privilège). | CT-PAT-13, CT-MED-08, CT-RDV-13, CT-AUT-11, CT-HOS-10 |
| EF-DOS-01 | Le système crée un dossier médical associé à un patient. | CT-DOS-01 |
| EF-DOS-02 | Le système affiche un dossier médical aux seuls utilisateurs autorisés. | CT-DOS-03 |
| EF-DOS-03 | Le système enregistre les antécédents médicaux. | CT-DOS-06 |
| EF-DOS-04 | Le système ajoute des observations médicales datées et signées (auteur). | CT-DOS-07 |
| EF-DOS-05 | Le système affiche l'historique des consultations du patient. | CT-DOS-08 |
| EF-DOS-06 | Le système permet de modifier une information médicale en conservant la trace de la modification. | CT-DOS-06 |
| EF-DOS-07 | Le système journalise chaque consultation et chaque modification d'un dossier médical. | CT-DOS-01, CT-DOS-03 |
| RG-DOS-01 | Chaque dossier est associé à un patient unique ; un patient n'a qu'un seul dossier. | CT-DOS-02 |
| RG-DOS-02 | Seul un médecin ayant le patient en charge (§ 1.8) peut consulter ou modifier un dossier ; un accès refusé est lui aussi journalisé. | CT-DOS-04, CT-DOS-05 |
| RG-DOS-03 | Toute modification conserve la version précédente, son auteur et sa date (historique des versions, réservé aux médecins) ; le journal d'audit enregistre qui, quoi et quand, sans contenu médical, et n'est ni modifiable ni supprimable. | CT-DOS-06, CT-DOS-10, CT-NF-08 |
| RG-DOS-04 | Aucune donnée médicale n'apparaît dans les journaux techniques ni dans les messages d'erreur. | CT-DOS-09 |
| EF-HOS-01 | Le système enregistre l'admission d'un patient (date et heure d'admission). | CT-HOS-01 |
| EF-HOS-02 | Le système associe l'hospitalisation à un patient existant et à son dossier. | CT-HOS-01 |
| EF-HOS-03 | Le système affecte l'hospitalisation à un service hospitalier du référentiel. | CT-HOS-01, CT-HOS-04, CT-HOS-09 |
| EF-HOS-04 | Le système affecte un médecin responsable. | CT-HOS-01, CT-HOS-09 |
| EF-HOS-05 | Le système enregistre la sortie d'un patient (date et heure de sortie) et met à jour le statut. | CT-HOS-07 |
| EF-HOS-06 | Le système affiche les hospitalisations en cours. | CT-HOS-09 |
| EF-HOS-07 | Le système affiche l'historique des hospitalisations d'un patient. | CT-HOS-09 |
| RG-HOS-01 | Une hospitalisation concerne un patient existant et non archivé. | CT-HOS-02 |
| RG-HOS-02 | La date de sortie ne peut pas être antérieure à la date d'admission ; la date d'admission ne peut pas être dans le futur. | CT-HOS-05, CT-HOS-06 |
| RG-HOS-03 | Le statut est cohérent : `en_cours` sans date de sortie, `terminee` avec une date de sortie. | CT-HOS-07, CT-HOS-08 |
| RG-HOS-04 | Un patient ne peut avoir qu'une seule hospitalisation en cours. | CT-HOS-03 |
| RG-HOS-05 | Le médecin responsable est un médecin actif. | CT-HOS-04 |
| EF-TDB-01 | Le tableau de bord affiche le nombre total de patients (non archivés). | CT-TDB-01 |
| EF-TDB-02 | Il affiche le nombre de médecins actifs. | CT-TDB-02 |
| EF-TDB-03 | Il affiche les rendez-vous du jour (non annulés). | CT-TDB-03 |
| EF-TDB-04 | Il affiche le nombre d'hospitalisations en cours. | CT-TDB-04 |
| EF-TDB-05 | Il affiche les statistiques des consultations (nombre par spécialité). | CT-TDB-05 |
| EF-TDB-06 | Il permet de filtrer les statistiques par période. | CT-TDB-06 |
| EF-TDB-07 | Il affiche les indicateurs autorisés pour le profil de l'utilisateur connecté. | CT-AUT-01, CT-TDB-07 |
| RG-TDB-01 | Chaque indicateur est égal au résultat de la requête correspondante sur la base de données à l'instant de l'affichage. | CT-TDB-01, CT-TDB-02, CT-TDB-03, CT-TDB-04, CT-TDB-05 |
| RG-TDB-02 | La période de filtrage est valide : date de début ≤ date de fin. | CT-TDB-06 |
| RG-TDB-03 | Le responsable hospitalier ne voit que des données agrégées, jamais de données nominatives ou médicales. | CT-TDB-08 |
| ENF-01 | Les données médicales ne sont accessibles qu'aux profils autorisés ; aucun accès direct par URL ou par l'API ne contourne les contrôles. | CT-AUT-10, CT-DOS-05, CT-TDB-08 |
| ENF-02 | Mots de passe hachés avec sel ; champs de saisie protégés contre l'injection SQL et le script intersite (XSS) ; cookie de session `HttpOnly` et `SameSite`. | CT-AUT-06, CT-AUT-09, CT-AUT-12, CT-AUT-13, CT-NF-10 |
| ENF-03 | Chaque consultation et modification d'un dossier médical est tracée (qui, quoi, quand). | CT-DOS-10 |
| ENF-04 | Les erreurs n'exposent ni trace technique, ni requête SQL, ni donnée personnelle ou médicale. | CT-DOS-09, CT-NF-11 |
| ENF-05 | Avec 20 utilisateurs simultanés, 95 % des requêtes (P95) répondent en moins de 1 s, et le tableau de bord en moins de 2 s. | CT-NF-01, CT-NF-02, CT-NF-03 |
| ENF-06 | Une opération interrompue ne laisse aucune donnée incohérente (transactions) ; le service redémarre sans perte de données. | CT-NF-07, CT-NF-08, CT-NF-09 |
| ENF-07 | Fonctions principales opérationnelles sous Chrome, Edge, Firefox et WebKit, sur des écrans de 1 920, 1 366, 768 et 390 pixels de large. | CT-NF-04, CT-NF-05, CT-NF-06 |
| ENF-08 | Messages d'erreur clairs en français, champs obligatoires signalés, saisie invalide refusée avec indication du champ. | CT-PAT-02, CT-NF-06 |
| ENF-09 | Code analysé automatiquement (Ruff), tests automatisés exécutés à chaque modification (intégration continue). | CT-NF-12 |
| ENF-10 | Les essais utilisent exclusivement des données fictives ; les données de santé, données sensibles au sens de l'article 4, sont protégées par des mesures de sécurité (article 71 : contrôle des accès, protection en transit, sauvegarde). | CT-NF-13 |
