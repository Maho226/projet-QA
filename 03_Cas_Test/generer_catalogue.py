"""Génère le catalogue (Markdown et Excel) et la matrice de traçabilité à partir de cas_de_test.py.

Usage : python 03_Cas_Test/generer_catalogue.py [--statuts fichier.csv]
Le fichier de statuts (ID;Statut) est produit après l'exécution (05_Execution_Preuves).
"""

import argparse
import csv
import importlib.util
import re
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ICI = Path(__file__).parent
spec = importlib.util.spec_from_file_location("cas_de_test", ICI / "cas_de_test.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
CAS, CHAMPS = module.CAS, module.CHAMPS

EXIGENCES = ICI.parent / "01_Analyse_Exigences" / "analyse_exigences.md"
POLICE = "Candara"
LARGEURS = [11, 15, 18, 34, 30, 40, 46, 46, 9, 20, 8, 13]


def lire_statuts(chemin: Path | None) -> dict[str, str]:
    if chemin is None:
        return {}
    with chemin.open(encoding="utf-8") as f:
        return {ligne["ID"]: ligne["Statut"] for ligne in csv.DictReader(f, delimiter=";")}


def lignes(statuts: dict[str, str]) -> list[list[str]]:
    return [[*cas, statuts.get(cas[0], "Non exécuté")] for cas in CAS]


def ecrire_markdown(donnees: list[list[str]]) -> None:
    par_module = Counter(d[1] for d in donnees)
    par_priorite = Counter(d[8] for d in donnees)
    par_technique = Counter(d[9].split(" (")[0] for d in donnees)
    md = [
        "# Catalogue des cas de test — SIGH-Démo",
        "",
        "> Fichier généré par `generer_catalogue.py` à partir de `cas_de_test.py` (ne pas modifier à la main).",
        "> Version Excel identique : `catalogue_cas_de_test.xlsx`.",
        "",
        "**Conventions.** J = jour de génération des données ; « PC » = préconditions communes : base régénérée "
        "par `python 04_Jeux_Donnees/generer_donnees.py` le jour J, application démarrée sur "
        "http://127.0.0.1:8000. Mode : M = manuel, A = automatisé, M+A = les deux. "
        "Priorités et techniques : voir `techniques_conception.md`.",
        "",
        "## Synthèse",
        "",
        f"**{len(donnees)} cas de test.**",
        "",
        "| Module | Cas |",
        "|---|---:|",
        *[f"| {m} | {n} |" for m, n in par_module.items()],
        "",
        "| Priorité | Cas |",
        "|---|---:|",
        *[f"| {p} | {par_priorite[p]} |" for p in sorted(par_priorite)],
        "",
        "| Technique | Cas |",
        "|---|---:|",
        *[f"| {t} | {n} |" for t, n in sorted(par_technique.items(), key=lambda x: -x[1])],
        "",
        "## Vue d'ensemble",
        "",
        "| ID | Module | Objectif | Priorité | Technique | Mode | Statut |",
        "|---|---|---|---|---|---|---|",
        *[f"| [{d[0]}](#{d[0].lower()}) | {d[1]} | {d[3]} | {d[8]} | {d[9]} | {d[10]} | {d[11]} |" for d in donnees],
        "",
        "## Fiches détaillées",
    ]
    module_courant = None
    for d in donnees:
        if d[1] != module_courant:
            module_courant = d[1]
            md += ["", f"### {module_courant}"]
        md += ["", f"#### {d[0]}", "", "| Champ | Valeur |", "|---|---|"]
        md += [f"| {champ} | {str(v).replace('|', '/')} |" for champ, v in zip(CHAMPS, d, strict=True)]
    (ICI / "catalogue_cas_de_test.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")


def exigences_identifiees() -> dict[str, str]:
    """Identifiant -> libellé, lus dans les tableaux de l'analyse des exigences."""
    texte = EXIGENCES.read_text(encoding="utf-8", newline="\n")
    return {
        m.group(1): (parties[1] if len(parties := m.group(2).split(" | ")) > 2 else parties[0]).strip()
        for m in re.finditer(r"^\| ((?:EF|RG|ENF)-[A-Z]*-?\d+) \| (.+?) \|\s*$", texte, re.M)
    }


def exigences_du_cas(texte: str) -> set[str]:
    ids = set(re.findall(r"(?:EF|RG|ENF)-[A-Z]*-?\d+", texte))
    for prefixe, debut, fin in re.findall(r"((?:EF|RG)-[A-Z]+)-(\d+) à (\d+)", texte):
        ids |= {f"{prefixe}-{i:02d}" for i in range(int(debut), int(fin) + 1)}
    return ids


def ecrire_tracabilite(donnees: list[list[str]]) -> float:
    identifiees = exigences_identifiees()
    couverture = {e: [d[0] for d in donnees if e in exigences_du_cas(d[2])] for e in identifiees}
    couvertes = sum(1 for cas in couverture.values() if cas)
    tc = 100 * couvertes / len(identifiees)
    md = [
        "# Matrice de traçabilité exigences – cas de test",
        "",
        "> Fichier généré par `generer_catalogue.py` : les exigences sont lues dans "
        "`01_Analyse_Exigences/analyse_exigences.md`, les cas dans `cas_de_test.py`.",
        "",
        f"**Exigences identifiées : {len(identifiees)}** (exigences fonctionnelles EF, règles de gestion RG, "
        f"exigences non fonctionnelles ENF) — **couvertes par au moins un cas : {couvertes}** — "
        f"**Tc = {couvertes} / {len(identifiees)} × 100 = {tc:.1f} %**.".replace(".", ",", 1),
        "",
        "| Exigence | Libellé | Cas de test |",
        "|---|---|---|",
        *[
            f"| {e} | {libelle.replace('|', '/')} | {', '.join(couverture[e]) or '**non couverte**'} |"
            for e, libelle in identifiees.items()
        ],
    ]
    (ICI / "matrice_tracabilite.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    return tc


def ecrire_excel(donnees: list[list[str]]) -> None:
    classeur = Workbook()
    feuille = classeur.active
    feuille.title = "Cas de test"
    trait = Side(style="thin", color="A6A6A6")
    bordure = Border(left=trait, right=trait, top=trait, bottom=trait)
    feuille.append(CHAMPS)
    for cellule in feuille[1]:
        cellule.font = Font(name=POLICE, bold=True, color="FFFFFF", size=10)
        cellule.fill = PatternFill("solid", start_color="1F4E79")
        cellule.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cellule.border = bordure
    for d in donnees:
        feuille.append(d)
    for ligne in feuille.iter_rows(min_row=2):
        for cellule in ligne:
            cellule.font = Font(name=POLICE, size=10, bold=cellule.column == 1)
            cellule.alignment = Alignment(vertical="top", wrap_text=True)
            cellule.border = bordure
    for i, largeur in enumerate(LARGEURS, start=1):
        feuille.column_dimensions[get_column_letter(i)].width = largeur
    feuille.freeze_panes = "B2"
    feuille.auto_filter.ref = feuille.dimensions

    synthese = classeur.create_sheet("Synthèse")
    synthese.append(["Module", "Cas", "P1", "P2", "P3"])
    modules = list(dict.fromkeys(d[1] for d in donnees))
    for n, m in enumerate(modules, start=2):
        synthese.append(
            [m, f"=COUNTIF('Cas de test'!B:B,A{n})"]
            + [f"=COUNTIFS('Cas de test'!B:B,A{n},'Cas de test'!I:I,\"{p}\")" for p in ("P1", "P2", "P3")]
        )
    fin = len(modules) + 1
    synthese.append(["Total", *[f"=SUM({c}2:{c}{fin})" for c in "BCDE"]])
    for ligne in synthese.iter_rows():
        for cellule in ligne:
            cellule.font = Font(name=POLICE, size=10, bold=cellule.row in (1, fin + 1))
            cellule.border = bordure
    synthese.column_dimensions["A"].width = 22
    classeur.save(ICI / "catalogue_cas_de_test.xlsx")


def main() -> None:
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--statuts", type=Path, help="CSV ID;Statut issu de l'exécution")
    donnees = lignes(lire_statuts(parseur.parse_args().statuts))
    ids = [d[0] for d in donnees]
    assert len(ids) == len(set(ids)), "identifiants en double"
    ecrire_markdown(donnees)
    ecrire_excel(donnees)
    tc = ecrire_tracabilite(donnees)
    print(f"{len(donnees)} cas de test écrits (Markdown et Excel) ; Tc = {tc:.1f} %.")


if __name__ == "__main__":
    main()
