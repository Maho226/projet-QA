"""Consolide les résultats d'exécution : statut de chaque cas, indicateurs, index numéroté des preuves.

    python 05_Execution_Preuves/consolider.py                                   # campagne initiale (1.0)
    python 05_Execution_Preuves/consolider.py --dossier 08_Regression --version 1.1   # régression

Entrées (dans le dossier traité) :
  resultats/*.csv           résultats des tests automatisés (option --resultats de pytest)
  performance/*.csv         résultats de 06_Tests_Automatises/performance/mesurer.py (CT-NF-01 à 03)
  resultats_manuels.csv     cas exécutés à la main (ID;Résultat;Commentaire)
  captures/, preuves_manuelles/, performance/, rapports/   fichiers de preuve, nommés « CT-…_description »
Sorties : statuts_cas.csv, bilan_execution.md, index_preuves.md
Règle : un cas est « Échoué » si l'un de ses tests échoue, « Bloqué » si l'un est bloqué et aucun n'échoue,
« Réussi » si tous réussissent ; un cas sans aucun résultat reste « Non exécuté ».
"""

import argparse
import csv
import importlib.util
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
ICI = RACINE / "05_Execution_Preuves"  # dossier traité ; remplacé par l'option --dossier
VERSION = "1.0"
_spec = importlib.util.spec_from_file_location("catalogue", RACINE / "03_Cas_Test" / "generer_catalogue.py")
catalogue = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catalogue)

ORDRE = {"Échoué": 3, "Bloqué": 2, "Réussi": 1}
DOSSIERS_PREUVES = ["resultats", "rapports", "captures", "preuves_manuelles", "performance"]


def lire_csv(chemin: Path) -> list[dict]:
    with chemin.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


FICHIERS_RESULTATS: dict[str, set[Path]] = defaultdict(set)  # cas -> fichiers de résultats qui le contiennent


def resultats_automatises() -> dict[str, list[str]]:
    resultats = defaultdict(list)
    for fichier in sorted((ICI / "resultats").glob("*.csv")):
        for ligne in lire_csv(fichier):
            resultats[ligne["ID"]].append(ligne["Résultat"])
            FICHIERS_RESULTATS[ligne["ID"]].add(fichier)
    return resultats


def resultats_performance(resultats: dict[str, list[str]]) -> None:
    dossier = ICI / "performance"
    for cas, fichier in (("CT-NF-01", "nf01_temps_reponse.csv"), ("CT-NF-02", "nf02_charge_20_utilisateurs.csv")):
        if (dossier / fichier).exists():
            conformes = {ligne["conforme"] for ligne in lire_csv(dossier / fichier)}
            resultats[cas].append("Réussi" if conformes == {"oui"} else "Échoué")
    if (dossier / "nf03_ressources.csv").exists():
        memoire = [float(ligne["memoire_mo"]) for ligne in lire_csv(dossier / "nf03_ressources.csv")]
        dixieme = max(1, len(memoire) // 10)
        stable = statistics.mean(memoire[-dixieme:]) <= 1.2 * statistics.mean(memoire[:dixieme])
        resultats["CT-NF-03"].append("Réussi" if stable else "Échoué")


def resultats_manuels(resultats: dict[str, list[str]]) -> dict[str, str]:
    commentaires = {}
    chemin = ICI / "resultats_manuels.csv"
    if chemin.exists():
        for ligne in lire_csv(chemin):
            if ligne["Résultat"] in ORDRE:
                resultats[ligne["ID"]].append(ligne["Résultat"])
                commentaires[ligne["ID"]] = ligne.get("Commentaire", "")
    return commentaires


def preuves() -> list[tuple[str, str, Path]]:
    """(numéro, cas, fichier) ; numérotation stable : ordre du catalogue, puis chemin du fichier."""
    ordre_cas = {cas[0]: i for i, cas in enumerate(catalogue.CAS)}
    trouvees = []
    for dossier in DOSSIERS_PREUVES:
        for fichier in sorted((ICI / dossier).rglob("*")) if (ICI / dossier).exists() else []:
            if not fichier.is_file():
                continue
            if "couverture" in fichier.parts and fichier.name != "index.html":
                continue  # du rapport de couverture HTML, seule la page d'accueil est indexée
            m = re.match(r"(CT-[A-Z]+-\d+)", fichier.name) or re.match(r"(nf0\d)", fichier.name)
            if m is None:
                cas = "général"
            elif m.group(1).startswith("nf0"):
                cas = f"CT-NF-0{m.group(1)[-1]}"
            else:
                cas = m.group(1)
            trouvees.append((cas, fichier))
    trouvees.sort(key=lambda t: (ordre_cas.get(t[0], 999), str(t[1])))
    return [(f"PR-{i:03d}", cas, f) for i, (cas, f) in enumerate(trouvees, start=1)]


def main() -> None:
    global ICI, VERSION
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--dossier", default="05_Execution_Preuves", help="dossier des résultats, depuis la racine")
    parseur.add_argument("--version", default="1.0", help="version de SIGH-Démo testée")
    options = parseur.parse_args()
    ICI, VERSION = RACINE / options.dossier, options.version
    resultats = resultats_automatises()
    resultats_performance(resultats)
    commentaires = resultats_manuels(resultats)
    statuts = {
        cas[0]: max(resultats[cas[0]], key=ORDRE.get) if resultats.get(cas[0]) else "Non exécuté"
        for cas in catalogue.CAS
    }
    with (ICI / "statuts_cas.csv").open("w", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f, delimiter=";", lineterminator="\n")
        ecrivain.writerow(["ID", "Statut"])
        ecrivain.writerows(statuts.items())

    liste_preuves = preuves()
    par_cas = defaultdict(list)
    for numero, cas, _ in liste_preuves:
        par_cas[cas].append(numero)
    numero_fichier = {f: n for n, _, f in liste_preuves}

    def preuves_du_cas(cas: str) -> str:
        """Résultats bruts qui contiennent le cas, puis ses fichiers de preuve propres (captures, mesures)."""
        fichiers = sorted(numero_fichier[f] for f in FICHIERS_RESULTATS[cas] if f in numero_fichier)
        propres = par_cas[cas]
        return " ; ".join(x for x in (", ".join(fichiers), plage(propres) if propres else "") if x)

    def plage(numeros):
        return f"{numeros[0]} à {numeros[-1]}" if len(numeros) > 2 else ", ".join(numeros)

    # ------------------------------------------------------------------ indicateurs (§ 6.1 de l'énoncé)
    compte = Counter(statuts.values())
    concus = len(statuts)
    executes = compte["Réussi"] + compte["Échoué"]
    identifiees = catalogue.exigences_identifiees()
    couvertes = {
        e
        for cas in catalogue.CAS
        if statuts[cas[0]] in ("Réussi", "Échoué")
        for e in catalogue.exigences_du_cas(cas[2])
        if e in identifiees
    }

    def pct(a, b):
        return f"{100 * a / b:.1f} %".replace(".", ",") if b else "—"

    md = [
        f"# Bilan d'exécution — SIGH-Démo {VERSION}",
        "",
        "> Fichier généré par `consolider.py` à partir des résultats bruts de ce dossier.",
        "",
        "## Indicateurs",
        "",
        "| Indicateur | Formule | Valeur |",
        "|---|---|---|",
        f"| Taux d'exécution Te | exécutés / conçus × 100 = {executes} / {concus} | **{pct(executes, concus)}** |",
        f"| Taux de réussite Tr | réussis / exécutés × 100 = {compte['Réussi']} / {executes} | "
        f"**{pct(compte['Réussi'], executes)}** |",
        f"| Taux d'échec Tf | échoués / exécutés × 100 = {compte['Échoué']} / {executes} | "
        f"**{pct(compte['Échoué'], executes)}** |",
        f"| Taux de couverture des exigences Tc | exigences couvertes par un cas exécuté / identifiées × 100 = "
        f"{len(couvertes)} / {len(identifiees)} | **{pct(len(couvertes), len(identifiees))}** |",
        "",
        f"Cas conçus : {concus} — réussis : {compte['Réussi']} — échoués : {compte['Échoué']} — "
        f"**bloqués : {compte['Bloqué']}** — **non exécutés : {compte['Non exécuté']}** "
        "(les cas bloqués et non exécutés ne sont pas comptés parmi les exécutés).",
        "",
        "## Résultats par module",
        "",
        "| Module | Conçus | Réussis | Échoués | Bloqués | Non exécutés |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    modules = defaultdict(Counter)
    for cas in catalogue.CAS:
        modules[cas[1]][statuts[cas[0]]] += 1
    for module, c in modules.items():
        md.append(
            f"| {module} | {sum(c.values())} | {c['Réussi']} | {c['Échoué']} | {c['Bloqué']} | {c['Non exécuté']} |"
        )
    md += [
        "",
        "## Cas échoués, bloqués ou non exécutés",
        "",
        "| ID | Priorité | Objectif | Statut |",
        "|---|---|---|---|",
    ]
    md += [f"| {c[0]} | {c[8]} | {c[3]} | {statuts[c[0]]} |" for c in catalogue.CAS if statuts[c[0]] != "Réussi"]
    md += [
        "",
        "## Détail par cas",
        "",
        "| ID | Module | Priorité | Mode | Tests réussis / exécutés | Statut | Preuves |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in catalogue.CAS:
        r = resultats.get(c[0], [])
        detail = f"{r.count('Réussi')} / {len(r)}" if r else "—"
        commentaire = f" ({commentaires[c[0]]})" if commentaires.get(c[0]) else ""
        md.append(
            f"| {c[0]} | {c[1]} | {c[8]} | {c[10]} | {detail} | {statuts[c[0]]}{commentaire} | "
            f"{preuves_du_cas(c[0]) or '—'} |"
        )
    (ICI / "bilan_execution.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")

    index = [
        "# Index des preuves",
        "",
        "> Fichier généré par `consolider.py`. Chaque preuve porte un numéro "
        "unique PR-nnn et l'identifiant du cas de test qu'elle justifie.",
        "",
        "| N° | Cas de test | Fichier |",
        "|---|---|---|",
    ]
    index += [
        f"| {n} | {cas} | [{f.relative_to(ICI).as_posix()}]({f.relative_to(ICI).as_posix()}) |"
        for n, cas, f in liste_preuves
    ]
    (ICI / "index_preuves.md").write_text("\n".join(index) + "\n", encoding="utf-8", newline="\n")

    print(
        f"Te = {pct(executes, concus)} ; Tr = {pct(compte['Réussi'], executes)} ; "
        f"Tf = {pct(compte['Échoué'], executes)} ; Tc = {pct(len(couvertes), len(identifiees))} ; "
        f"bloqués = {compte['Bloqué']} ; non exécutés = {compte['Non exécuté']} ; preuves = {len(liste_preuves)}"
    )


if __name__ == "__main__":
    main()
