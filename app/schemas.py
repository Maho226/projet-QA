"""Contrats d'entrée de l'API : champs obligatoires, types, formats (RG-PAT-01 à 04, RG-RDV-04…)."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app import config, regles

Texte = Field(min_length=1, max_length=200)


class Modele(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


# ------------------------------------------------------------------ authentification
class Connexion(Modele):
    identifiant: str = Field(min_length=1, max_length=50)
    mot_de_passe: str = Field(min_length=1, max_length=200)


class DemandeReinitialisation(Modele):
    identifiant: str = Field(min_length=1, max_length=50)


class ConfirmationReinitialisation(Modele):
    jeton: str = Field(min_length=1, max_length=200)
    nouveau_mot_de_passe: str = Field(min_length=1, max_length=200)


class ChangementMotDePasse(Modele):
    ancien_mot_de_passe: str = Field(min_length=1, max_length=200)
    nouveau_mot_de_passe: str = Field(min_length=1, max_length=200)


# ------------------------------------------------------------------ patients
def _verifier_telephone(valeur: str) -> str:
    if not regles.telephone_valide(valeur):
        raise ValueError("format de téléphone invalide (9 chiffres commençant par 7 ou 3, avec ou sans +221)")
    return regles.normaliser_telephone(valeur)


def _verifier_email(valeur: str | None) -> str | None:
    if valeur in (None, ""):
        return None
    if not regles.email_valide(valeur):
        raise ValueError("format d'adresse électronique invalide")
    return valeur


def _verifier_naissance(valeur: date) -> date:
    if not regles.date_naissance_valide(valeur, config.maintenant().date()):
        raise ValueError("la date de naissance ne peut être ni future ni antérieure de plus de 120 ans")
    return valeur


class PatientCreation(Modele):
    nom: str = Texte
    prenom: str = Texte
    date_naissance: date
    sexe: Literal["M", "F"]
    adresse: str = Texte
    telephone: str = Field(min_length=1, max_length=20)
    email: str | None = Field(default=None, max_length=200)
    contact_urgence: str = Texte

    _tel = field_validator("telephone")(_verifier_telephone)
    _mail = field_validator("email")(_verifier_email)
    _naiss = field_validator("date_naissance")(_verifier_naissance)


class PatientModification(Modele):
    nom: str | None = Field(default=None, min_length=1, max_length=200)
    prenom: str | None = Field(default=None, min_length=1, max_length=200)
    date_naissance: date | None = None
    sexe: Literal["M", "F"] | None = None
    adresse: str | None = Field(default=None, min_length=1, max_length=200)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    email: str | None = Field(default=None, max_length=200)
    contact_urgence: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator("telephone")
    @classmethod
    def _tel(cls, v):
        return None if v is None else _verifier_telephone(v)

    _mail = field_validator("email")(_verifier_email)

    @field_validator("date_naissance")
    @classmethod
    def _naiss(cls, v):
        return None if v is None else _verifier_naissance(v)


# ------------------------------------------------------------------ médecins
class MedecinCreation(Modele):
    nom: str = Texte
    prenom: str = Texte
    numero_professionnel: str = Field(min_length=3, max_length=30)
    specialite_id: int
    telephone: str = Field(min_length=1, max_length=20)
    email: str = Field(min_length=3, max_length=200)

    _tel = field_validator("telephone")(_verifier_telephone)

    @field_validator("email")
    @classmethod
    def _mail(cls, v):
        if not regles.email_valide(v):
            raise ValueError("format d'adresse électronique invalide")
        return v


class MedecinModification(Modele):
    nom: str | None = Field(default=None, min_length=1, max_length=200)
    prenom: str | None = Field(default=None, min_length=1, max_length=200)
    specialite_id: int | None = None
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    email: str | None = Field(default=None, min_length=3, max_length=200)

    @field_validator("telephone")
    @classmethod
    def _tel(cls, v):
        return None if v is None else _verifier_telephone(v)

    @field_validator("email")
    @classmethod
    def _mail(cls, v):
        if v is not None and not regles.email_valide(v):
            raise ValueError("format d'adresse électronique invalide")
        return v


# ------------------------------------------------------------------ rendez-vous
class RendezVousCreation(Modele):
    patient_id: int
    medecin_id: int
    debut: datetime
    duree_minutes: int = Field(ge=config.DUREE_RDV_MIN, le=config.DUREE_RDV_MAX)
    motif: str = Field(default="", max_length=500)


class RendezVousModification(Modele):
    duree_minutes: int | None = Field(default=None, ge=config.DUREE_RDV_MIN, le=config.DUREE_RDV_MAX)
    motif: str | None = Field(default=None, max_length=500)


class Report(Modele):
    debut: datetime


class Annulation(Modele):
    motif_annulation: str = Field(min_length=1, max_length=500)


# ------------------------------------------------------------------ dossiers médicaux
class DossierCreation(Modele):
    patient_id: int
    antecedents: str = Field(default="", max_length=5000)


class DossierModification(Modele):
    antecedents: str = Field(max_length=5000)


class Observation(Modele):
    texte: str = Field(min_length=1, max_length=5000)
    rendez_vous_id: int | None = None


# ------------------------------------------------------------------ hospitalisations
class Admission(Modele):
    patient_id: int
    service_id: int
    medecin_id: int
    admission: datetime


class HospitalisationModification(Modele):
    service_id: int | None = None
    medecin_id: int | None = None


class Sortie(Modele):
    sortie: datetime
