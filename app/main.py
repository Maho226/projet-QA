"""SIGH-Démo — application de démonstration de gestion hospitalière (données fictives).

Lancement : uvicorn app.main:app --reload    (base : variable SIGH_DB, par défaut sigh.db)
"""

import logging
import time
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app import config
from app.api import router as routeur_api
from app.erreurs import AccesRefuse, ErreurMetier, NonAuthentifie
from app.web import modeles
from app.web import router as routeur_web

Path("logs").mkdir(exist_ok=True)
journal = logging.getLogger("sigh")
if not journal.handlers:
    gestionnaire = logging.FileHandler("logs/sigh.log", encoding="utf-8")
    gestionnaire.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    journal.addHandler(gestionnaire)
    journal.setLevel(logging.INFO)

app = FastAPI(
    title="SIGH-Démo",
    version=config.VERSION,
    description="Plateforme de gestion hospitalière de démonstration — données entièrement fictives.",
)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.include_router(routeur_api)
app.include_router(routeur_web)


def _est_api(request: Request) -> bool:
    return request.url.path.startswith("/api")


@app.middleware("http")
async def journal_technique(request: Request, call_next):
    """Journal technique : méthode, chemin (sans paramètres de requête), code, durée — aucune donnée saisie."""
    debut = time.perf_counter()
    response = await call_next(request)
    journal.info(
        "%s %s %s %.1fms", request.method, request.url.path, response.status_code, (time.perf_counter() - debut) * 1000
    )
    return response


@app.exception_handler(ErreurMetier)
async def erreur_metier(request: Request, exc: ErreurMetier):
    if _est_api(request):
        return JSONResponse(status_code=exc.code_http, content=exc.corps())
    if isinstance(exc, NonAuthentifie):
        return RedirectResponse("/connexion", status_code=303)
    return modeles.TemplateResponse(
        request, "erreur.html", {"code": exc.code_http, "message": exc.message}, status_code=exc.code_http
    )


MESSAGES_VALIDATION = {
    "missing": "champ obligatoire manquant",
    "extra_forbidden": "champ non autorisé",
    "int_parsing": "doit être un nombre entier",
    "int_type": "doit être un nombre entier",
    "date_from_datetime_parsing": "date invalide (format AAAA-MM-JJ)",
    "date_parsing": "date invalide (format AAAA-MM-JJ)",
    "datetime_parsing": "date et heure invalides (format AAAA-MM-JJTHH:MM)",
    "datetime_from_date_parsing": "date et heure invalides (format AAAA-MM-JJTHH:MM)",
    "literal_error": "valeur non autorisée",
    "string_too_short": "ne doit pas être vide",
    "string_too_long": "texte trop long",
    "greater_than_equal": "valeur trop petite",
    "less_than_equal": "valeur trop grande",
    "json_invalid": "corps de requête JSON mal formé",
    "model_attributes_type": "un objet JSON est attendu",
    "dict_type": "un objet JSON est attendu",
}


def details_validation(erreurs) -> list[dict]:
    """Messages en français, sans jamais reprendre la valeur saisie (ENF-04)."""
    details = []
    for err in erreurs:
        champ = ".".join(
            str(p) for p in err.get("loc", ()) if p not in ("body", "query", "path") and not isinstance(p, int)
        )
        if err["type"] == "value_error":
            message = str(err.get("ctx", {}).get("error", "valeur invalide"))
        else:
            message = MESSAGES_VALIDATION.get(err["type"], "valeur invalide")
        details.append({"champ": champ or "requete", "message": message})
    return details


@app.exception_handler(RequestValidationError)
async def donnees_invalides(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422, content={"erreur": "donnees_invalides", "details": details_validation(exc.errors())}
    )


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception):
    """ENF-04 : aucune trace technique ni donnée dans la réponse ; le détail reste dans le journal technique."""
    journal.error("Erreur interne sur %s %s : %s", request.method, request.url.path, type(exc).__name__)
    if _est_api(request):
        return JSONResponse(
            status_code=500,
            content={"erreur": "erreur_interne", "message": "Une erreur interne est survenue. Réessayez plus tard."},
        )
    return modeles.TemplateResponse(
        request, "erreur.html", {"code": 500, "message": "Une erreur interne est survenue."}, status_code=500
    )


__all__ = ["app", "AccesRefuse"]
