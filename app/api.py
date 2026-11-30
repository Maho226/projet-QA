"""API REST de SIGH-Démo (préfixe /api). Autorisations : matrice § 1.8 de l'analyse des exigences."""

from datetime import date, timedelta

from fastapi import APIRouter, Depends, Request, Response, status

from app import config, regles, services
from app.db import obtenir_connexion, transaction
from app.erreurs import NonAuthentifie, RegleNonRespectee
from app.schemas import (
    Admission,
    Annulation,
    ChangementMotDePasse,
    ConfirmationReinitialisation,
    Connexion,
    DemandeReinitialisation,
    DossierCreation,
    DossierModification,
    HospitalisationModification,
    MedecinCreation,
    MedecinModification,
    Observation,
    PatientCreation,
    PatientModification,
    RendezVousCreation,
    RendezVousModification,
    Report,
    Sortie,
)
from app.securite import Utilisateur, authentifier, deconnecter, exiger_roles, utilisateur_courant

router = APIRouter(prefix="/api")

ADMIN, MEDECIN, ACCUEIL, RESPONSABLE = config.ROLES
TOUS = config.ROLES
GESTION_PATIENTS = (ADMIN, ACCUEIL)
LECTURE_PATIENTS = (ADMIN, ACCUEIL, MEDECIN)


def _cookie(response: Response, jeton: str, https: bool) -> None:
    response.set_cookie(
        config.NOM_COOKIE, jeton, httponly=True, samesite="lax", secure=https, max_age=config.DUREE_SESSION_MIN * 60
    )


# ================================================================== santé et authentification
@router.get("/sante")
def sante():
    return {"statut": "ok", "version": config.VERSION}


@router.post("/auth/connexion")
def connexion(corps: Connexion, request: Request, response: Response, db=Depends(obtenir_connexion)):
    jeton = authentifier(db, corps.identifiant, corps.mot_de_passe)
    if jeton is None:
        # RG-AUT-05 : même message que l'identifiant existe ou non, que le compte soit verrouillé ou non
        raise NonAuthentifie("Identifiant ou mot de passe incorrect, ou compte temporairement verrouillé.")
    _cookie(response, jeton, https=request.url.scheme == "https")
    return {"jeton": jeton}


@router.post("/auth/deconnexion", status_code=status.HTTP_204_NO_CONTENT)
def deconnexion(response: Response, u: Utilisateur = Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    deconnecter(db, u.jeton)
    response.delete_cookie(config.NOM_COOKIE)


@router.get("/auth/moi")
def moi(u: Utilisateur = Depends(utilisateur_courant)):
    return {"identifiant": u.identifiant, "role": u.role, "medecin_id": u.medecin_id}


@router.post("/auth/mot-de-passe", status_code=status.HTTP_204_NO_CONTENT)
def changer_mot_de_passe(corps: ChangementMotDePasse, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    compte = db.execute("SELECT hash_mot_de_passe FROM utilisateurs WHERE id = ?", (u.id,)).fetchone()
    if not regles.verifier_mot_de_passe(corps.ancien_mot_de_passe, compte["hash_mot_de_passe"]):
        raise RegleNonRespectee("L'ancien mot de passe est incorrect.", champ="ancien_mot_de_passe")
    if not regles.mot_de_passe_conforme(corps.nouveau_mot_de_passe):
        raise RegleNonRespectee(MESSAGE_MOT_DE_PASSE, champ="nouveau_mot_de_passe")
    db.execute(
        "UPDATE utilisateurs SET hash_mot_de_passe = ? WHERE id = ?",
        (regles.hacher_mot_de_passe(corps.nouveau_mot_de_passe), u.id),
    )


MESSAGE_MOT_DE_PASSE = (
    "Le mot de passe doit comporter au moins 10 caractères, dont une majuscule, une minuscule et un chiffre."
)
MESSAGE_REINIT = "Si le compte existe, un message de réinitialisation a été envoyé."


@router.post("/auth/reinitialisation", status_code=status.HTTP_202_ACCEPTED)
def demander_reinitialisation(corps: DemandeReinitialisation, db=Depends(obtenir_connexion)):
    """RG-AUT-03 : réponse identique que le compte existe ou non ; jeton déposé dans la boîte d'envoi simulée."""
    compte = db.execute("SELECT id FROM utilisateurs WHERE identifiant = ?", (corps.identifiant,)).fetchone()
    if compte is not None:
        jeton = regles.nouveau_jeton()
        instant = config.maintenant()
        with transaction(db):
            db.execute(
                "INSERT INTO jetons_reinitialisation (jeton, utilisateur_id, expire_le) VALUES (?, ?, ?)",
                (jeton, compte["id"], (instant + timedelta(minutes=config.DUREE_JETON_REINIT_MIN)).isoformat()),
            )
            db.execute(
                "INSERT INTO boite_envoi (destinataire, contenu, envoye_le) VALUES (?, ?, ?)",
                (corps.identifiant, f"Jeton de réinitialisation : {jeton}", instant.isoformat()),
            )
    return {"message": MESSAGE_REINIT}


@router.post("/auth/reinitialisation/confirmer", status_code=status.HTTP_204_NO_CONTENT)
def confirmer_reinitialisation(corps: ConfirmationReinitialisation, db=Depends(obtenir_connexion)):
    with transaction(db):
        ligne = db.execute("SELECT * FROM jetons_reinitialisation WHERE jeton = ?", (corps.jeton,)).fetchone()
        if ligne is None or ligne["utilise"] or ligne["expire_le"] < config.maintenant().isoformat():
            raise RegleNonRespectee("Jeton de réinitialisation invalide ou expiré.", champ="jeton")
        if not regles.mot_de_passe_conforme(corps.nouveau_mot_de_passe):
            raise RegleNonRespectee(MESSAGE_MOT_DE_PASSE, champ="nouveau_mot_de_passe")
        db.execute("UPDATE jetons_reinitialisation SET utilise = 1 WHERE jeton = ?", (corps.jeton,))
        db.execute(
            "UPDATE utilisateurs SET hash_mot_de_passe = ?, echecs = 0, verrouille_jusqua = NULL WHERE id = ?",
            (regles.hacher_mot_de_passe(corps.nouveau_mot_de_passe), ligne["utilisateur_id"]),
        )


# ================================================================== patients
@router.get("/patients")
def lister_patients(
    q: str = "", archives: bool = False, u=Depends(exiger_roles(*LECTURE_PATIENTS)), db=Depends(obtenir_connexion)
):
    return services.lister_patients(db, u, q, archives)


@router.post("/patients", status_code=status.HTTP_201_CREATED)
def creer_patient(corps: PatientCreation, u=Depends(exiger_roles(*GESTION_PATIENTS)), db=Depends(obtenir_connexion)):
    return services.creer_patient(db, u, corps.model_dump())


@router.get("/patients/{patient_id}")
def obtenir_patient(patient_id: int, u=Depends(exiger_roles(*LECTURE_PATIENTS)), db=Depends(obtenir_connexion)):
    return services.obtenir_patient(db, u, patient_id)


@router.patch("/patients/{patient_id}")
def modifier_patient(
    patient_id: int,
    corps: PatientModification,
    u=Depends(exiger_roles(*GESTION_PATIENTS)),
    db=Depends(obtenir_connexion),
):
    return services.modifier_patient(db, u, patient_id, corps.model_dump(exclude_unset=True))


@router.post("/patients/{patient_id}/archiver")
def archiver_patient(patient_id: int, u=Depends(exiger_roles(*GESTION_PATIENTS)), db=Depends(obtenir_connexion)):
    return services.archiver_patient(db, u, patient_id)


@router.delete("/patients/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_patient(patient_id: int, u=Depends(exiger_roles(ADMIN)), db=Depends(obtenir_connexion)):
    services.supprimer_patient(db, u, patient_id)


@router.get("/patients/{patient_id}/historique")
def historique_patient(patient_id: int, u=Depends(exiger_roles(*LECTURE_PATIENTS)), db=Depends(obtenir_connexion)):
    return services.historique_patient(db, u, patient_id)


# ================================================================== médecins
@router.get("/specialites")
def specialites(u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.lister_specialites(db)


@router.get("/medecins")
def lister_medecins(
    specialite_id: int | None = None, u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)
):
    return services.lister_medecins(db, specialite_id)


@router.post("/medecins", status_code=status.HTTP_201_CREATED)
def creer_medecin(corps: MedecinCreation, u=Depends(exiger_roles(ADMIN)), db=Depends(obtenir_connexion)):
    return services.creer_medecin(db, corps.model_dump())


@router.get("/medecins/{medecin_id}")
def obtenir_medecin(medecin_id: int, u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.obtenir_medecin(db, medecin_id)


@router.patch("/medecins/{medecin_id}")
def modifier_medecin(
    medecin_id: int, corps: MedecinModification, u=Depends(exiger_roles(ADMIN)), db=Depends(obtenir_connexion)
):
    return services.modifier_medecin(db, medecin_id, corps.model_dump(exclude_unset=True))


@router.post("/medecins/{medecin_id}/suspendre")
def suspendre_medecin(medecin_id: int, u=Depends(exiger_roles(ADMIN)), db=Depends(obtenir_connexion)):
    return services.changer_statut_medecin(db, medecin_id, "suspendu")


@router.post("/medecins/{medecin_id}/activer")
def activer_medecin(medecin_id: int, u=Depends(exiger_roles(ADMIN)), db=Depends(obtenir_connexion)):
    return services.changer_statut_medecin(db, medecin_id, "actif")


@router.get("/medecins/{medecin_id}/disponibilites")
def disponibilites(
    medecin_id: int, jour: date, u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)
):
    return services.disponibilites(db, medecin_id, jour)


# ================================================================== rendez-vous
@router.get("/rendez-vous")
def lister_rdv(
    patient_id: int | None = None,
    medecin_id: int | None = None,
    jour: date | None = None,
    inclure_annules: bool = False,
    u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)),
    db=Depends(obtenir_connexion),
):
    return services.lister_rdv(db, u, patient_id, medecin_id, jour, inclure_annules)


@router.post("/rendez-vous", status_code=status.HTTP_201_CREATED)
def creer_rdv(corps: RendezVousCreation, u=Depends(exiger_roles(ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.creer_rdv(db, corps.model_dump())


@router.get("/rendez-vous/{rdv_id}")
def obtenir_rdv(rdv_id: int, u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.obtenir_rdv(db, u, rdv_id)


@router.patch("/rendez-vous/{rdv_id}")
def modifier_rdv(
    rdv_id: int, corps: RendezVousModification, u=Depends(exiger_roles(ACCUEIL)), db=Depends(obtenir_connexion)
):
    return services.modifier_rdv(db, rdv_id, corps.model_dump(exclude_unset=True))


@router.post("/rendez-vous/{rdv_id}/reporter")
def reporter_rdv(rdv_id: int, corps: Report, u=Depends(exiger_roles(ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.reporter_rdv(db, rdv_id, corps.debut)


@router.post("/rendez-vous/{rdv_id}/annuler")
def annuler_rdv(rdv_id: int, corps: Annulation, u=Depends(exiger_roles(ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.annuler_rdv(db, rdv_id, corps.motif_annulation)


@router.post("/rendez-vous/{rdv_id}/effectuer")
def effectuer_rdv(rdv_id: int, u=Depends(exiger_roles(MEDECIN)), db=Depends(obtenir_connexion)):
    return services.effectuer_rdv(db, u, rdv_id)


# ================================================================== dossiers médicaux
@router.post("/dossiers", status_code=status.HTTP_201_CREATED)
def creer_dossier(corps: DossierCreation, u=Depends(exiger_roles(MEDECIN)), db=Depends(obtenir_connexion)):
    return services.creer_dossier(db, u, corps.patient_id, corps.antecedents)


@router.get("/dossiers/{patient_id}")
def consulter_dossier(patient_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    return services.consulter_dossier(db, u, patient_id)


@router.patch("/dossiers/{patient_id}")
def modifier_dossier(
    patient_id: int, corps: DossierModification, u=Depends(exiger_roles(MEDECIN)), db=Depends(obtenir_connexion)
):
    return services.modifier_dossier(db, u, patient_id, corps.antecedents)


@router.post("/dossiers/{patient_id}/observations", status_code=status.HTTP_201_CREATED)
def ajouter_observation(
    patient_id: int, corps: Observation, u=Depends(exiger_roles(MEDECIN)), db=Depends(obtenir_connexion)
):
    return services.ajouter_observation(db, u, patient_id, corps.texte, corps.rendez_vous_id)


@router.get("/dossiers/{patient_id}/versions")
def versions_dossier(patient_id: int, u=Depends(exiger_roles(MEDECIN)), db=Depends(obtenir_connexion)):
    return services.versions_dossier(db, u, patient_id)


@router.get("/dossiers/{patient_id}/historique")
def historique_dossier(patient_id: int, u=Depends(exiger_roles(MEDECIN)), db=Depends(obtenir_connexion)):
    return services.historique_consultations(db, u, patient_id)


@router.get("/audit")
def audit(ressource_id: int | None = None, u=Depends(exiger_roles(ADMIN)), db=Depends(obtenir_connexion)):
    return services.journal_audit(db, ressource_id)


# ================================================================== hospitalisations
@router.get("/services")
def services_hospitaliers(u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.lister_services(db)


@router.get("/hospitalisations")
def lister_hospitalisations(
    en_cours: bool | None = None,
    patient_id: int | None = None,
    u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)),
    db=Depends(obtenir_connexion),
):
    return services.lister_hospitalisations(db, u, en_cours, patient_id)


@router.post("/hospitalisations", status_code=status.HTTP_201_CREATED)
def admettre(corps: Admission, u=Depends(exiger_roles(MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.admettre(db, corps.model_dump())


@router.get("/hospitalisations/{hosp_id}")
def obtenir_hospitalisation(
    hosp_id: int, u=Depends(exiger_roles(ADMIN, MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)
):
    return services.obtenir_hospitalisation(db, u, hosp_id)


@router.patch("/hospitalisations/{hosp_id}")
def modifier_hospitalisation(
    hosp_id: int,
    corps: HospitalisationModification,
    u=Depends(exiger_roles(MEDECIN, ACCUEIL)),
    db=Depends(obtenir_connexion),
):
    return services.modifier_hospitalisation(db, hosp_id, corps.model_dump(exclude_unset=True))


@router.post("/hospitalisations/{hosp_id}/sortie")
def sortie(hosp_id: int, corps: Sortie, u=Depends(exiger_roles(MEDECIN, ACCUEIL)), db=Depends(obtenir_connexion)):
    return services.enregistrer_sortie(db, hosp_id, corps.sortie)


# ================================================================== tableau de bord
@router.get("/tableau-de-bord")
def tableau_de_bord(
    debut: date | None = None, fin: date | None = None, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)
):
    defaut_debut, defaut_fin = services.periode_par_defaut()
    return services.tableau_de_bord(db, u, debut or defaut_debut, fin or defaut_fin)
