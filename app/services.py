"""Logique métier partagée par l'API et l'interface web.

Chaque fonction applique les règles de gestion et les autorisations de la matrice § 1.8
de l'analyse des exigences, puis lève une ErreurMetier explicite en cas de refus.
"""

from datetime import date, datetime, timedelta

from app import config, regles
from app.db import transaction
from app.erreurs import AccesRefuse, Conflit, Introuvable, RegleNonRespectee
from app.securite import Utilisateur, journaliser, patient_en_charge


def _dict(ligne) -> dict | None:
    return dict(ligne) if ligne is not None else None


# ================================================================== patients
def lister_patients(db, u: Utilisateur, recherche: str = "", archives: bool = False) -> list[dict]:
    lignes = db.execute(
        "SELECT * FROM patients WHERE archive = ? ORDER BY nom, prenom", (1 if archives else 0,)
    ).fetchall()
    patients = [dict(p) for p in lignes]
    if u.role == "medecin":
        patients = [p for p in patients if patient_en_charge(db, u.medecin_id, p["id"])]
    if recherche:
        cle = regles.sans_accents(recherche.strip())
        patients = [
            p
            for p in patients
            if cle == str(p["id"])
            or cle in regles.sans_accents(p["nom"])
            or cle in regles.sans_accents(p["prenom"])
            or cle in p["telephone"]
        ]
    return patients


def obtenir_patient(db, u: Utilisateur, patient_id: int) -> dict:
    patient = _dict(db.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone())
    if patient is None:
        raise Introuvable("Patient introuvable.")
    if u.role == "medecin" and not patient_en_charge(db, u.medecin_id, patient_id):
        raise AccesRefuse()
    return patient


def _doublon(db, nom: str, prenom: str, date_naissance: str, sauf_id: int | None = None) -> bool:
    cle = regles.cle_doublon(nom, prenom, date_naissance)
    for p in db.execute("SELECT id, nom, prenom, date_naissance FROM patients WHERE archive = 0").fetchall():
        if p["id"] != sauf_id and regles.cle_doublon(p["nom"], p["prenom"], p["date_naissance"]) == cle:
            return True
    return False


def creer_patient(db, u: Utilisateur, donnees: dict) -> dict:
    donnees = {**donnees, "date_naissance": donnees["date_naissance"].isoformat()}
    with transaction(db):
        if _doublon(db, donnees["nom"], donnees["prenom"], donnees["date_naissance"]):
            raise Conflit("Un patient portant ces nom, prénom et date de naissance existe déjà (doublon).")
        curseur = db.execute(
            "INSERT INTO patients (nom, prenom, date_naissance, sexe, adresse, telephone, email, contact_urgence, "
            "date_enregistrement) VALUES (:nom, :prenom, :date_naissance, :sexe, :adresse, :telephone, :email, "
            ":contact_urgence, :date_enregistrement)",
            {**donnees, "date_enregistrement": config.maintenant().isoformat()},
        )
    return obtenir_patient(db, u, curseur.lastrowid)


def modifier_patient(db, u: Utilisateur, patient_id: int, modifications: dict) -> dict:
    patient = obtenir_patient(db, u, patient_id)
    if "date_naissance" in modifications:
        modifications["date_naissance"] = modifications["date_naissance"].isoformat()
    nouveau = {**patient, **modifications}
    with transaction(db):
        if _doublon(db, nouveau["nom"], nouveau["prenom"], nouveau["date_naissance"], sauf_id=patient_id):
            raise Conflit("Un autre patient porte déjà ces nom, prénom et date de naissance (doublon).")
        if modifications:
            colonnes = ", ".join(f"{c} = :{c}" for c in modifications)
            db.execute(f"UPDATE patients SET {colonnes} WHERE id = :id", {**modifications, "id": patient_id})
    return obtenir_patient(db, u, patient_id)


def a_un_historique(db, patient_id: int) -> bool:
    return (
        db.execute(
            "SELECT 1 FROM rendez_vous WHERE patient_id = ? UNION SELECT 1 FROM hospitalisations WHERE patient_id = ? "
            "UNION SELECT 1 FROM dossiers WHERE patient_id = ?",
            (patient_id, patient_id, patient_id),
        ).fetchone()
        is not None
    )


def archiver_patient(db, u: Utilisateur, patient_id: int) -> dict:
    obtenir_patient(db, u, patient_id)
    db.execute("UPDATE patients SET archive = 1 WHERE id = ?", (patient_id,))
    return obtenir_patient(db, u, patient_id)


def supprimer_patient(db, u: Utilisateur, patient_id: int) -> None:
    """H03 : suppression physique seulement sans historique ; sinon archivage obligatoire."""
    obtenir_patient(db, u, patient_id)
    if a_un_historique(db, patient_id):
        raise Conflit("Ce patient a un historique : il doit être archivé, pas supprimé.")
    db.execute("DELETE FROM patients WHERE id = ?", (patient_id,))


def historique_patient(db, u: Utilisateur, patient_id: int) -> dict:
    obtenir_patient(db, u, patient_id)
    consultations = db.execute(
        "SELECT r.id, r.debut, r.fin, r.statut, r.motif, m.nom || ' ' || m.prenom AS medecin, s.libelle AS specialite "
        "FROM rendez_vous r JOIN medecins m ON m.id = r.medecin_id JOIN specialites s ON s.id = m.specialite_id "
        "WHERE r.patient_id = ? ORDER BY r.debut DESC",
        (patient_id,),
    ).fetchall()
    sejours = db.execute(
        "SELECT h.id, h.admission, h.sortie, h.statut, sv.libelle AS service, m.nom || ' ' || m.prenom AS medecin "
        "FROM hospitalisations h JOIN services sv ON sv.id = h.service_id JOIN medecins m ON m.id = h.medecin_id "
        "WHERE h.patient_id = ? ORDER BY h.admission DESC",
        (patient_id,),
    ).fetchall()
    return {"consultations": [dict(c) for c in consultations], "hospitalisations": [dict(h) for h in sejours]}


def _patient_actif(db, patient_id: int) -> dict:
    patient = _dict(db.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone())
    if patient is None:
        raise RegleNonRespectee("Le patient n'existe pas.", champ="patient_id")
    if patient["archive"]:
        raise RegleNonRespectee("Le patient est archivé.", champ="patient_id")
    return patient


# ================================================================== médecins
def lister_specialites(db) -> list[dict]:
    return [dict(s) for s in db.execute("SELECT * FROM specialites ORDER BY libelle")]


def lister_medecins(db, specialite_id: int | None = None) -> list[dict]:
    requete = "SELECT m.*, s.libelle AS specialite FROM medecins m JOIN specialites s ON s.id = m.specialite_id"
    if specialite_id is not None:
        return [dict(m) for m in db.execute(requete + " WHERE m.specialite_id = ? ORDER BY m.nom", (specialite_id,))]
    return [dict(m) for m in db.execute(requete + " ORDER BY m.nom")]


def obtenir_medecin(db, medecin_id: int) -> dict:
    medecin = _dict(
        db.execute(
            "SELECT m.*, s.libelle AS specialite FROM medecins m JOIN specialites s ON s.id = m.specialite_id "
            "WHERE m.id = ?",
            (medecin_id,),
        ).fetchone()
    )
    if medecin is None:
        raise Introuvable("Médecin introuvable.")
    return medecin


def _verifier_specialite(db, specialite_id: int) -> None:
    if db.execute("SELECT 1 FROM specialites WHERE id = ?", (specialite_id,)).fetchone() is None:
        raise RegleNonRespectee("La spécialité n'existe pas dans le référentiel.", champ="specialite_id")


def _unicite_medecin(db, donnees: dict, sauf_id: int | None = None) -> None:
    for champ, libelle in (("numero_professionnel", "numéro professionnel"), ("email", "adresse électronique")):
        if champ in donnees and donnees[champ] is not None:
            existe = db.execute(
                f"SELECT id FROM medecins WHERE {champ} = ? AND id != ?", (donnees[champ], sauf_id or -1)
            ).fetchone()
            if existe:
                raise Conflit(f"Ce {libelle} est déjà utilisé par un autre médecin.", champ=champ)


def creer_medecin(db, donnees: dict) -> dict:
    _verifier_specialite(db, donnees["specialite_id"])
    _unicite_medecin(db, donnees)
    curseur = db.execute(
        "INSERT INTO medecins (nom, prenom, numero_professionnel, specialite_id, telephone, email) "
        "VALUES (:nom, :prenom, :numero_professionnel, :specialite_id, :telephone, :email)",
        donnees,
    )
    return obtenir_medecin(db, curseur.lastrowid)


def modifier_medecin(db, medecin_id: int, modifications: dict) -> dict:
    obtenir_medecin(db, medecin_id)
    if modifications.get("specialite_id") is not None:
        _verifier_specialite(db, modifications["specialite_id"])
    _unicite_medecin(db, modifications, sauf_id=medecin_id)
    if modifications:
        colonnes = ", ".join(f"{c} = :{c}" for c in modifications)
        db.execute(f"UPDATE medecins SET {colonnes} WHERE id = :id", {**modifications, "id": medecin_id})
    return obtenir_medecin(db, medecin_id)


def changer_statut_medecin(db, medecin_id: int, statut: str) -> dict:
    obtenir_medecin(db, medecin_id)
    db.execute("UPDATE medecins SET statut = ? WHERE id = ?", (statut, medecin_id))
    return obtenir_medecin(db, medecin_id)


def _medecin_actif(db, medecin_id: int) -> dict:
    medecin = _dict(db.execute("SELECT * FROM medecins WHERE id = ?", (medecin_id,)).fetchone())
    if medecin is None:
        raise RegleNonRespectee("Le médecin n'existe pas.", champ="medecin_id")
    if medecin["statut"] != "actif":
        raise RegleNonRespectee("Le médecin est suspendu.", champ="medecin_id")
    return medecin


def disponibilites(db, medecin_id: int, jour: date) -> list[dict]:
    obtenir_medecin(db, medecin_id)
    occupes = [
        (datetime.fromisoformat(r["debut"]), datetime.fromisoformat(r["fin"]))
        for r in db.execute(
            "SELECT debut, fin FROM rendez_vous WHERE medecin_id = ? AND statut != 'annule' AND date(debut) = ?",
            (medecin_id, jour.isoformat()),
        )
    ]
    return [{"debut": d.isoformat(), "fin": f.isoformat()} for d, f in regles.creneaux_libres(jour, occupes)]


# ================================================================== rendez-vous
def _rdv(db, rdv_id: int) -> dict:
    rdv = _dict(db.execute("SELECT * FROM rendez_vous WHERE id = ?", (rdv_id,)).fetchone())
    if rdv is None:
        raise Introuvable("Rendez-vous introuvable.")
    return rdv


def obtenir_rdv(db, u: Utilisateur, rdv_id: int) -> dict:
    rdv = _rdv(db, rdv_id)
    if u.role == "medecin" and rdv["medecin_id"] != u.medecin_id:
        raise AccesRefuse()
    return rdv


def lister_rdv(db, u: Utilisateur, patient_id=None, medecin_id=None, jour: date | None = None, annules=False):
    conditions, parametres = [], []
    if u.role == "medecin":
        conditions.append("r.medecin_id = ?")
        parametres.append(u.medecin_id)
    if patient_id is not None:
        conditions.append("r.patient_id = ?")
        parametres.append(patient_id)
    if medecin_id is not None:
        conditions.append("r.medecin_id = ?")
        parametres.append(medecin_id)
    if jour is not None:
        conditions.append("date(r.debut) = ?")
        parametres.append(jour.isoformat())
    if not annules:
        conditions.append("r.statut != 'annule'")
    clause = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    lignes = db.execute(
        "SELECT r.*, p.nom || ' ' || p.prenom AS patient, m.nom || ' ' || m.prenom AS medecin "
        "FROM rendez_vous r JOIN patients p ON p.id = r.patient_id JOIN medecins m ON m.id = r.medecin_id"
        + clause
        + " ORDER BY r.debut",
        parametres,
    ).fetchall()
    return [dict(r) for r in lignes]


def _controler_creneau(db, medecin_id: int, debut: datetime, fin: datetime, sauf_id: int | None = None) -> None:
    """RG-RDV-03 et RG-RDV-05 : futur, dans les horaires, sans chevauchement."""
    if debut <= config.maintenant():
        raise RegleNonRespectee("Le rendez-vous doit être fixé dans le futur.", champ="debut")
    if not regles.dans_horaires(debut, fin):
        raise RegleNonRespectee(
            "Le rendez-vous doit se dérouler entre 08 h 00 et 18 h 00, le même jour.", champ="debut"
        )
    for autre in db.execute(
        "SELECT id, debut, fin FROM rendez_vous WHERE medecin_id = ? AND statut != 'annule' AND id != ?",
        (medecin_id, sauf_id or -1),
    ):
        if regles.chevauche(debut, fin, datetime.fromisoformat(autre["debut"]), datetime.fromisoformat(autre["fin"])):
            raise Conflit("Le médecin a déjà un rendez-vous sur ce créneau.", champ="debut")


def creer_rdv(db, donnees: dict) -> dict:
    debut = donnees["debut"].replace(second=0, microsecond=0, tzinfo=None)
    fin = debut + timedelta(minutes=donnees["duree_minutes"])
    with transaction(db):
        _patient_actif(db, donnees["patient_id"])
        _medecin_actif(db, donnees["medecin_id"])
        _controler_creneau(db, donnees["medecin_id"], debut, fin)
        curseur = db.execute(
            "INSERT INTO rendez_vous (patient_id, medecin_id, debut, fin, motif) VALUES (?, ?, ?, ?, ?)",
            (donnees["patient_id"], donnees["medecin_id"], debut.isoformat(), fin.isoformat(), donnees["motif"]),
        )
    return _rdv(db, curseur.lastrowid)


def _rdv_modifiable(rdv: dict) -> None:
    if rdv["statut"] != "planifie":
        raise RegleNonRespectee("Un rendez-vous annulé ou effectué ne peut plus être modifié.", champ="statut")


def modifier_rdv(db, rdv_id: int, modifications: dict) -> dict:
    with transaction(db):
        rdv = _rdv(db, rdv_id)
        _rdv_modifiable(rdv)
        if modifications.get("duree_minutes") is not None:
            debut = datetime.fromisoformat(rdv["debut"])
            fin = debut + timedelta(minutes=modifications["duree_minutes"])
            _controler_creneau(db, rdv["medecin_id"], debut, fin, sauf_id=rdv_id)
            db.execute("UPDATE rendez_vous SET fin = ? WHERE id = ?", (fin.isoformat(), rdv_id))
        if modifications.get("motif") is not None:
            db.execute("UPDATE rendez_vous SET motif = ? WHERE id = ?", (modifications["motif"], rdv_id))
    return _rdv(db, rdv_id)


def reporter_rdv(db, rdv_id: int, nouveau_debut: datetime) -> dict:
    with transaction(db):
        rdv = _rdv(db, rdv_id)
        _rdv_modifiable(rdv)
        duree = datetime.fromisoformat(rdv["fin"]) - datetime.fromisoformat(rdv["debut"])
        debut = nouveau_debut.replace(second=0, microsecond=0, tzinfo=None)
        _medecin_actif(db, rdv["medecin_id"])
        _controler_creneau(db, rdv["medecin_id"], debut, debut + duree, sauf_id=rdv_id)
        db.execute(
            "UPDATE rendez_vous SET debut = ?, fin = ? WHERE id = ?",
            (debut.isoformat(), (debut + duree).isoformat(), rdv_id),
        )
    return _rdv(db, rdv_id)


def annuler_rdv(db, rdv_id: int, motif: str) -> dict:
    with transaction(db):
        rdv = _rdv(db, rdv_id)
        _rdv_modifiable(rdv)
        db.execute("UPDATE rendez_vous SET statut = 'annule', motif_annulation = ? WHERE id = ?", (motif, rdv_id))
    return _rdv(db, rdv_id)


def effectuer_rdv(db, u: Utilisateur, rdv_id: int) -> dict:
    rdv = obtenir_rdv(db, u, rdv_id)
    _rdv_modifiable(rdv)
    db.execute("UPDATE rendez_vous SET statut = 'effectue' WHERE id = ?", (rdv_id,))
    return _rdv(db, rdv_id)


# ================================================================== dossiers médicaux
def _dossier_par_patient(db, patient_id: int) -> dict:
    dossier = _dict(db.execute("SELECT * FROM dossiers WHERE patient_id = ?", (patient_id,)).fetchone())
    if dossier is None:
        raise Introuvable("Dossier médical introuvable.")
    return dossier


def _controler_acces_dossier(db, u: Utilisateur, patient_id: int, action: str) -> None:
    """RG-DOS-02 : seul un médecin ayant le patient en charge accède au dossier ; tout refus est journalisé."""
    if u.role != "medecin" or not patient_en_charge(db, u.medecin_id, patient_id):
        journaliser(db, u, action, "dossier", patient_id, "refuse")
        raise AccesRefuse()


def creer_dossier(db, u: Utilisateur, patient_id: int, antecedents: str) -> dict:
    _controler_acces_dossier(db, u, patient_id, "creation")
    with transaction(db):
        _patient_actif(db, patient_id)
        if db.execute("SELECT 1 FROM dossiers WHERE patient_id = ?", (patient_id,)).fetchone():
            raise Conflit("Ce patient possède déjà un dossier médical.", champ="patient_id")
        db.execute(
            "INSERT INTO dossiers (patient_id, antecedents, cree_le, cree_par) VALUES (?, ?, ?, ?)",
            (patient_id, antecedents, config.maintenant().isoformat(), u.id),
        )
        journaliser(db, u, "creation", "dossier", patient_id)
    return _dossier_par_patient(db, patient_id)


def consulter_dossier(db, u: Utilisateur, patient_id: int) -> dict:
    _controler_acces_dossier(db, u, patient_id, "consultation")
    dossier = _dossier_par_patient(db, patient_id)
    dossier["observations"] = [
        dict(o) for o in db.execute("SELECT * FROM observations WHERE dossier_id = ? ORDER BY date", (dossier["id"],))
    ]
    journaliser(db, u, "consultation", "dossier", patient_id)
    return dossier


def modifier_dossier(db, u: Utilisateur, patient_id: int, antecedents: str) -> dict:
    """EF-DOS-06 : la version précédente est conservée, la modification est journalisée (même transaction)."""
    _controler_acces_dossier(db, u, patient_id, "modification")
    with transaction(db):
        dossier = _dossier_par_patient(db, patient_id)
        db.execute(
            "INSERT INTO dossier_versions (dossier_id, version, antecedents, remplacee_le, remplacee_par) "
            "VALUES (?, ?, ?, ?, ?)",
            (dossier["id"], dossier["version"], dossier["antecedents"], config.maintenant().isoformat(), u.id),
        )
        db.execute(
            "UPDATE dossiers SET antecedents = ?, version = version + 1 WHERE id = ?", (antecedents, dossier["id"])
        )
        journaliser(db, u, "modification", "dossier", patient_id)
    return _dossier_par_patient(db, patient_id)


def ajouter_observation(db, u: Utilisateur, patient_id: int, texte: str, rendez_vous_id: int | None) -> dict:
    _controler_acces_dossier(db, u, patient_id, "observation")
    with transaction(db):
        dossier = _dossier_par_patient(db, patient_id)
        curseur = db.execute(
            "INSERT INTO observations (dossier_id, rendez_vous_id, date, auteur_id, texte) VALUES (?, ?, ?, ?, ?)",
            (dossier["id"], rendez_vous_id, config.maintenant().isoformat(), u.id, texte),
        )
        journaliser(db, u, "observation", "dossier", patient_id)
    return dict(db.execute("SELECT * FROM observations WHERE id = ?", (curseur.lastrowid,)).fetchone())


def versions_dossier(db, u: Utilisateur, patient_id: int) -> list[dict]:
    _controler_acces_dossier(db, u, patient_id, "consultation_versions")
    dossier = _dossier_par_patient(db, patient_id)
    journaliser(db, u, "consultation_versions", "dossier", patient_id)
    return [
        dict(v)
        for v in db.execute("SELECT * FROM dossier_versions WHERE dossier_id = ? ORDER BY version", (dossier["id"],))
    ]


def historique_consultations(db, u: Utilisateur, patient_id: int) -> list[dict]:
    _controler_acces_dossier(db, u, patient_id, "consultation_historique")
    journaliser(db, u, "consultation_historique", "dossier", patient_id)
    return historique_patient(db, u, patient_id)["consultations"]


def journal_audit(db, ressource_id: int | None = None) -> list[dict]:
    if ressource_id is None:
        return [dict(e) for e in db.execute("SELECT * FROM journal_audit ORDER BY id")]
    return [
        dict(e) for e in db.execute("SELECT * FROM journal_audit WHERE ressource_id = ? ORDER BY id", (ressource_id,))
    ]


# ================================================================== hospitalisations
def lister_services(db) -> list[dict]:
    return [dict(s) for s in db.execute("SELECT * FROM services ORDER BY libelle")]


def _hospitalisation(db, hosp_id: int) -> dict:
    hosp = _dict(db.execute("SELECT * FROM hospitalisations WHERE id = ?", (hosp_id,)).fetchone())
    if hosp is None:
        raise Introuvable("Hospitalisation introuvable.")
    return hosp


def obtenir_hospitalisation(db, u: Utilisateur, hosp_id: int) -> dict:
    hosp = _hospitalisation(db, hosp_id)
    if u.role == "medecin" and not patient_en_charge(db, u.medecin_id, hosp["patient_id"]):
        raise AccesRefuse()
    return hosp


def lister_hospitalisations(db, u: Utilisateur, en_cours: bool | None = None, patient_id: int | None = None):
    conditions, parametres = [], []
    if en_cours is not None:
        conditions.append("statut = ?")
        parametres.append("en_cours" if en_cours else "terminee")
    if patient_id is not None:
        conditions.append("patient_id = ?")
        parametres.append(patient_id)
    clause = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    sejours = [
        dict(h) for h in db.execute("SELECT * FROM hospitalisations" + clause + " ORDER BY admission", parametres)
    ]
    if u.role == "medecin":
        sejours = [h for h in sejours if patient_en_charge(db, u.medecin_id, h["patient_id"])]
    return sejours


def _verifier_service(db, service_id: int) -> None:
    if db.execute("SELECT 1 FROM services WHERE id = ?", (service_id,)).fetchone() is None:
        raise RegleNonRespectee("Le service n'existe pas dans le référentiel.", champ="service_id")


def admettre(db, donnees: dict) -> dict:
    admission = donnees["admission"].replace(microsecond=0, tzinfo=None)
    with transaction(db):
        _patient_actif(db, donnees["patient_id"])
        _verifier_service(db, donnees["service_id"])
        _medecin_actif(db, donnees["medecin_id"])
        if admission > config.maintenant():
            raise RegleNonRespectee("La date d'admission ne peut pas être dans le futur.", champ="admission")
        if db.execute(
            "SELECT 1 FROM hospitalisations WHERE patient_id = ? AND statut = 'en_cours'", (donnees["patient_id"],)
        ).fetchone():
            raise Conflit("Ce patient a déjà une hospitalisation en cours.", champ="patient_id")
        curseur = db.execute(
            "INSERT INTO hospitalisations (patient_id, service_id, medecin_id, admission) VALUES (?, ?, ?, ?)",
            (donnees["patient_id"], donnees["service_id"], donnees["medecin_id"], admission.isoformat()),
        )
    return _hospitalisation(db, curseur.lastrowid)


def modifier_hospitalisation(db, hosp_id: int, modifications: dict) -> dict:
    with transaction(db):
        hosp = _hospitalisation(db, hosp_id)
        if hosp["statut"] != "en_cours":
            raise RegleNonRespectee("Une hospitalisation terminée ne peut plus être modifiée.", champ="statut")
        if modifications.get("service_id") is not None:
            _verifier_service(db, modifications["service_id"])
            db.execute(
                "UPDATE hospitalisations SET service_id = ? WHERE id = ?", (modifications["service_id"], hosp_id)
            )
        if modifications.get("medecin_id") is not None:
            _medecin_actif(db, modifications["medecin_id"])
            db.execute(
                "UPDATE hospitalisations SET medecin_id = ? WHERE id = ?", (modifications["medecin_id"], hosp_id)
            )
    return _hospitalisation(db, hosp_id)


def enregistrer_sortie(db, hosp_id: int, sortie: datetime) -> dict:
    """RG-HOS-02 et RG-HOS-03 : sortie postérieure à l'admission ; statut mis à jour."""
    sortie = sortie.replace(microsecond=0, tzinfo=None)
    with transaction(db):
        hosp = _hospitalisation(db, hosp_id)
        if hosp["statut"] != "en_cours":
            raise RegleNonRespectee("Cette hospitalisation est déjà terminée.", champ="statut")
        if sortie < datetime.fromisoformat(hosp["admission"]):
            raise RegleNonRespectee("La date de sortie ne peut pas être antérieure à l'admission.", champ="sortie")
        if sortie > config.maintenant():
            raise RegleNonRespectee("La date de sortie ne peut pas être dans le futur.", champ="sortie")
        db.execute(
            "UPDATE hospitalisations SET sortie = ?, statut = 'terminee' WHERE id = ?", (sortie.isoformat(), hosp_id)
        )
    return _hospitalisation(db, hosp_id)


# ================================================================== tableau de bord
def tableau_de_bord(db, u: Utilisateur, debut: date, fin: date) -> dict:
    """RG-TDB-01 : chaque indicateur est calculé directement sur la base, à l'instant de la requête."""
    if debut > fin:
        raise RegleNonRespectee("La date de début doit précéder la date de fin.", champ="debut")
    aujourd_hui = config.maintenant().date().isoformat()
    filtre_medecin = " AND medecin_id = ?" if u.role == "medecin" else ""
    p_medecin = (u.medecin_id,) if u.role == "medecin" else ()

    rdv_jour = db.execute(
        "SELECT COUNT(*) FROM rendez_vous WHERE date(debut) = ? AND statut != 'annule'" + filtre_medecin,
        (aujourd_hui, *p_medecin),
    ).fetchone()[0]
    hosp_en_cours = db.execute(
        "SELECT COUNT(*) FROM hospitalisations WHERE statut = 'en_cours'" + filtre_medecin, p_medecin
    ).fetchone()[0]
    indicateurs = {"rendez_vous_du_jour": rdv_jour, "hospitalisations_en_cours": hosp_en_cours}

    if u.role in ("administrateur", "responsable", "accueil"):
        indicateurs["total_patients"] = db.execute("SELECT COUNT(*) FROM patients WHERE archive = 0").fetchone()[0]
    if u.role in ("administrateur", "responsable"):
        indicateurs["medecins_actifs"] = db.execute("SELECT COUNT(*) FROM medecins WHERE statut = 'actif'").fetchone()[
            0
        ]
    if u.role in ("administrateur", "responsable", "medecin"):
        lignes = db.execute(
            "SELECT s.libelle AS specialite, COUNT(r.id) AS consultations FROM specialites s "
            "LEFT JOIN medecins m ON m.specialite_id = s.id "
            "LEFT JOIN rendez_vous r ON r.medecin_id = m.id AND r.statut = 'effectue' "
            "AND date(r.debut) BETWEEN ? AND ?"
            + (" AND r.medecin_id = ?" if u.role == "medecin" else "")
            + " GROUP BY s.id ORDER BY s.libelle",
            (debut.isoformat(), fin.isoformat(), *p_medecin),
        ).fetchall()
        indicateurs["consultations_par_specialite"] = {ligne["specialite"]: ligne["consultations"] for ligne in lignes}
    return {
        "profil": u.role,
        "periode": {"debut": debut.isoformat(), "fin": fin.isoformat()},
        "indicateurs": indicateurs,
    }


def periode_par_defaut() -> tuple[date, date]:
    aujourd_hui = config.maintenant().date()
    return aujourd_hui - timedelta(days=30), aujourd_hui
