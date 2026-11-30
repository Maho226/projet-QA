"""Erreurs métier et format unique des réponses d'erreur (ENF-04, ENF-08).

Les messages ne reprennent jamais les valeurs saisies ni de contenu médical.
"""


class ErreurMetier(Exception):
    code_http = 400
    code = "requete_invalide"

    def __init__(self, message: str | None = None, champ: str | None = None):
        super().__init__(message or self.message_defaut)
        self.message = message or self.message_defaut
        self.champ = champ

    message_defaut = "Requête invalide."

    def corps(self) -> dict:
        corps = {"erreur": self.code, "message": self.message}
        if self.champ:
            corps["champ"] = self.champ
        return corps


class NonAuthentifie(ErreurMetier):
    code_http, code = 401, "non_authentifie"
    message_defaut = "Authentification requise."


class AccesRefuse(ErreurMetier):
    code_http, code = 403, "acces_refuse"
    message_defaut = "Accès refusé : votre profil ne permet pas cette opération."


class Introuvable(ErreurMetier):
    code_http, code = 404, "introuvable"
    message_defaut = "Ressource introuvable."


class Conflit(ErreurMetier):
    code_http, code = 409, "conflit"
    message_defaut = "L'opération entre en conflit avec des données existantes."


class RegleNonRespectee(ErreurMetier):
    code_http, code = 422, "regle_de_gestion"
    message_defaut = "Une règle de gestion n'est pas respectée."
