"""Interface web (connexion, patients, rendez-vous, tableau de bord) — hypothèse H01."""

from datetime import date, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app import config, services
from app.db import obtenir_connexion
from app.erreurs import AccesRefuse, ErreurMetier
from app.schemas import PatientCreation, PatientModification, RendezVousCreation
from app.securite import Utilisateur, authentifier, deconnecter, utilisateur_courant

router = APIRouter(include_in_schema=False)
modeles = Jinja2Templates(directory=Path(__file__).parent / "templates")
modeles.env.globals["version"] = config.VERSION

LIBELLES_ROLES = {
    "administrateur": "Administrateur",
    "medecin": "Médecin",
    "accueil": "Agent d'accueil",
    "responsable": "Responsable hospitalier",
}
modeles.env.globals["libelles_roles"] = LIBELLES_ROLES


def _page(request: Request, gabarit: str, u: Utilisateur | None, **contexte):
    return modeles.TemplateResponse(request, gabarit, {"u": u, **contexte})


def _exiger(u: Utilisateur, *roles: str) -> None:
    if u.role not in roles:
        raise AccesRefuse()


def _erreurs(exc: ValidationError) -> list[str]:
    from app.main import details_validation

    return [f"{d['champ']} : {d['message']}" for d in details_validation(exc.errors())]


# ================================================================== connexion
@router.get("/")
def accueil(request: Request):
    return RedirectResponse("/tableau-de-bord" if request.cookies.get(config.NOM_COOKIE) else "/connexion", 303)


@router.get("/connexion")
def page_connexion(request: Request):
    return _page(request, "connexion.html", None, erreur=None)


@router.post("/connexion")
async def connexion(request: Request, db=Depends(obtenir_connexion)):
    formulaire = await request.form()
    jeton = authentifier(db, str(formulaire.get("identifiant", "")), str(formulaire.get("mot_de_passe", "")))
    if jeton is None:
        return modeles.TemplateResponse(
            request,
            "connexion.html",
            {"u": None, "erreur": "Identifiant ou mot de passe incorrect, ou compte temporairement verrouillé."},
            status_code=401,
        )
    reponse = RedirectResponse("/tableau-de-bord", status_code=303)
    reponse.set_cookie(
        config.NOM_COOKIE,
        jeton,
        httponly=True,
        samesite="lax",
        secure=request.url.scheme == "https",
        max_age=config.DUREE_SESSION_MIN * 60,
    )
    return reponse


@router.post("/deconnexion")
def deconnexion(u: Utilisateur = Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    deconnecter(db, u.jeton)
    reponse = RedirectResponse("/connexion", status_code=303)
    reponse.delete_cookie(config.NOM_COOKIE)
    return reponse


# ================================================================== tableau de bord
@router.get("/tableau-de-bord")
def tableau_de_bord(
    request: Request, debut: str = "", fin: str = "", u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)
):
    defaut_debut, defaut_fin = services.periode_par_defaut()
    erreur = None
    try:
        d = date.fromisoformat(debut) if debut else defaut_debut
        f = date.fromisoformat(fin) if fin else defaut_fin
        donnees = services.tableau_de_bord(db, u, d, f)
    except (ValueError, ErreurMetier) as exc:
        erreur = getattr(exc, "message", "Période invalide (format AAAA-MM-JJ).")
        donnees = services.tableau_de_bord(db, u, defaut_debut, defaut_fin)
    return _page(request, "tableau_de_bord.html", u, donnees=donnees, erreur=erreur)


# ================================================================== patients
@router.get("/patients")
def patients(request: Request, q: str = "", u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "administrateur", "accueil", "medecin")
    return _page(request, "patients.html", u, patients=services.lister_patients(db, u, q), q=q)


@router.get("/patients/nouveau")
def nouveau_patient(request: Request, u=Depends(utilisateur_courant)):
    _exiger(u, "administrateur", "accueil")
    return _page(request, "patient_formulaire.html", u, patient={}, erreurs=[], titre="Nouveau patient")


@router.post("/patients/nouveau")
async def creer_patient(request: Request, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "administrateur", "accueil")
    saisie = {k: str(v) for k, v in (await request.form()).items()}
    try:
        patient = services.creer_patient(db, u, PatientCreation(**saisie).model_dump())
    except ValidationError as exc:
        return _page(
            request, "patient_formulaire.html", u, patient=saisie, erreurs=_erreurs(exc), titre="Nouveau patient"
        )
    except ErreurMetier as exc:
        return _page(
            request, "patient_formulaire.html", u, patient=saisie, erreurs=[exc.message], titre="Nouveau patient"
        )
    return RedirectResponse(f"/patients/{patient['id']}?message=cree", status_code=303)


@router.get("/patients/{patient_id}")
def fiche_patient(
    request: Request, patient_id: int, message: str = "", u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)
):
    _exiger(u, "administrateur", "accueil", "medecin")
    patient = services.obtenir_patient(db, u, patient_id)
    historique = services.historique_patient(db, u, patient_id)
    return _page(request, "patient.html", u, patient=patient, historique=historique, message=message)


@router.get("/patients/{patient_id}/modifier")
def page_modifier_patient(
    request: Request, patient_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)
):
    _exiger(u, "administrateur", "accueil")
    patient = services.obtenir_patient(db, u, patient_id)
    return _page(request, "patient_formulaire.html", u, patient=patient, erreurs=[], titre="Modifier le patient")


@router.post("/patients/{patient_id}/modifier")
async def modifier_patient(
    request: Request, patient_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)
):
    _exiger(u, "administrateur", "accueil")
    saisie = {k: str(v) for k, v in (await request.form()).items()}
    try:
        services.modifier_patient(db, u, patient_id, PatientModification(**saisie).model_dump(exclude_unset=True))
    except ValidationError as exc:
        saisie["id"] = patient_id
        return _page(
            request, "patient_formulaire.html", u, patient=saisie, erreurs=_erreurs(exc), titre="Modifier le patient"
        )
    except ErreurMetier as exc:
        saisie["id"] = patient_id
        return _page(
            request, "patient_formulaire.html", u, patient=saisie, erreurs=[exc.message], titre="Modifier le patient"
        )
    return RedirectResponse(f"/patients/{patient_id}?message=modifie", status_code=303)


@router.post("/patients/{patient_id}/archiver")
def archiver_patient(patient_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "administrateur", "accueil")
    services.archiver_patient(db, u, patient_id)
    return RedirectResponse(f"/patients/{patient_id}?message=archive", status_code=303)


# ================================================================== rendez-vous
@router.get("/rendez-vous")
def rendez_vous(
    request: Request, jour: str = "", message: str = "", u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)
):
    _exiger(u, "administrateur", "accueil", "medecin")
    try:
        j = date.fromisoformat(jour) if jour else None
    except ValueError:
        j = None
    return _page(request, "rendez_vous.html", u, rdvs=services.lister_rdv(db, u, jour=j), jour=jour, message=message)


def _formulaire_rdv(request, u, db, saisie, erreurs):
    return _page(
        request,
        "rdv_formulaire.html",
        u,
        saisie=saisie,
        erreurs=erreurs,
        patients=services.lister_patients(db, u),
        medecins=[m for m in services.lister_medecins(db) if m["statut"] == "actif"],
    )


@router.get("/rendez-vous/nouveau")
def nouveau_rdv(request: Request, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "accueil")
    return _formulaire_rdv(request, u, db, {"duree_minutes": "30"}, [])


@router.post("/rendez-vous/nouveau")
async def creer_rdv(request: Request, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "accueil")
    saisie = {k: str(v) for k, v in (await request.form()).items()}
    try:
        donnees = RendezVousCreation(
            patient_id=saisie.get("patient_id") or None,
            medecin_id=saisie.get("medecin_id") or None,
            debut=f"{saisie.get('date', '')}T{saisie.get('heure', '')}",
            duree_minutes=saisie.get("duree_minutes") or None,
            motif=saisie.get("motif", ""),
        )
        services.creer_rdv(db, donnees.model_dump())
    except ValidationError as exc:
        return _formulaire_rdv(request, u, db, saisie, _erreurs(exc))
    except ErreurMetier as exc:
        return _formulaire_rdv(request, u, db, saisie, [exc.message])
    return RedirectResponse(f"/rendez-vous?jour={saisie['date']}&message=cree", status_code=303)


@router.post("/rendez-vous/{rdv_id}/annuler")
async def annuler_rdv(request: Request, rdv_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "accueil")
    motif = str((await request.form()).get("motif_annulation", "")).strip() or "Annulé à l'accueil"
    services.annuler_rdv(db, rdv_id, motif)
    return RedirectResponse("/rendez-vous?message=annule", status_code=303)


@router.get("/rendez-vous/{rdv_id}/reporter")
def page_reporter(request: Request, rdv_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "accueil")
    rdv = services.obtenir_rdv(db, u, rdv_id)
    return _page(request, "rdv_reporter.html", u, rdv=rdv, erreurs=[])


@router.post("/rendez-vous/{rdv_id}/reporter")
async def reporter(request: Request, rdv_id: int, u=Depends(utilisateur_courant), db=Depends(obtenir_connexion)):
    _exiger(u, "accueil")
    saisie = await request.form()
    rdv = services.obtenir_rdv(db, u, rdv_id)
    try:
        debut = datetime.fromisoformat(f"{saisie.get('date', '')}T{saisie.get('heure', '')}")
        services.reporter_rdv(db, rdv_id, debut)
    except ValueError:
        return _page(request, "rdv_reporter.html", u, rdv=rdv, erreurs=["Date ou heure invalide."])
    except ErreurMetier as exc:
        return _page(request, "rdv_reporter.html", u, rdv=rdv, erreurs=[exc.message])
    return RedirectResponse(f"/rendez-vous?jour={saisie.get('date')}&message=reporte", status_code=303)
