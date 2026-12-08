"""Contrôle de sécurité : un secret écrit en dur bloque le pipeline.

Même idée que l'étape Analyse de l'atelier : une ligne du type
password = "...", mot_de_passe = "...", api_key = "..." ou secret = "..."
dans le code de l'application fait échouer cette étape.
"""

import ast
import sys
from pathlib import Path

CLES = ("password=", "mot_de_passe=", "api_key=", "secret=")


def fichiers_applicatifs() -> list[Path]:
    chemins = [Path("reservation.py")]
    tests = Path("tests")
    if tests.is_dir():
        chemins.extend(sorted(p for p in tests.rglob("*.py") if p.is_file()))
    return chemins


def ligne_secrete(texte: str) -> str | None:
    for ligne in texte.splitlines():
        compacte = ligne.lower().replace(" ", "")
        if any(cle in compacte for cle in CLES) and ("'" in ligne or '"' in ligne):
            return ligne.strip()
    return None


def appelle_eval_ou_exec(texte: str) -> bool:
    arbre = ast.parse(texte)
    for noeud in ast.walk(arbre):
        if (
            isinstance(noeud, ast.Call)
            and isinstance(noeud.func, ast.Name)
            and noeud.func.id in {"eval", "exec"}
        ):
            return True
    return False


def main() -> int:
    cibles = fichiers_applicatifs()
    if not cibles or not cibles[0].is_file():
        print("Fichier reservation.py introuvable.")
        return 1

    tests_presents = False
    for chemin in cibles:
        texte = chemin.read_text(encoding="utf-8")
        if "def test_" in texte:
            tests_presents = True
        secret = ligne_secrete(texte)
        if secret:
            print(f"Secret potentiel écrit en dur dans {chemin} : {secret}")
            print(
                "Les secrets doivent aller dans des variables d'environnement, "
                "pas dans le code."
            )
            return 1
        if appelle_eval_ou_exec(texte):
            print(f"Appel à eval/exec détecté dans {chemin} (risque de sécurité).")
            return 1

    if not tests_presents:
        print("Aucun test pytest n'a été trouvé.")
        return 1

    print("Pas de secret en dur, tests présents, pas d'appel eval/exec.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
