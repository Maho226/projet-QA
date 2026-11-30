"""Lecture de la boîte d'envoi simulée (hypothèse H07) : python -m app.boite_envoi [identifiant].

En démonstration, les messages de réinitialisation ne sont pas envoyés par courriel : ils sont déposés
dans la table boite_envoi, consultable uniquement depuis le poste du serveur, jamais par l'API.
"""

import sys

from app.db import connecter

if __name__ == "__main__":
    db = connecter()
    filtre = sys.argv[1] if len(sys.argv) > 1 else None
    for m in db.execute("SELECT * FROM boite_envoi ORDER BY id"):
        if filtre is None or m["destinataire"] == filtre:
            print(f"[{m['envoye_le']}] à {m['destinataire']} : {m['contenu']}")
