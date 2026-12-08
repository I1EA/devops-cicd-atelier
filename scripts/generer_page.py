"""Génère la page statique publiée par l'étape Déploiement."""

import html
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

import reservation  # noqa: E402

MOIS = (
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
)


def date_fr(moment: datetime) -> str:
    return (
        f"{moment.day} {MOIS[moment.month - 1]} {moment.year}, "
        f"{moment.strftime('%H:%M')} UTC"
    )


def lire_tests(chemin: Path) -> tuple[list[dict], str]:
    if not chemin.is_file():
        raise SystemExit(f"Rapport de tests introuvable : {chemin}")
    racine = ET.parse(chemin).getroot()
    cas = []
    for noeud in racine.findall(".//testcase"):
        echec = noeud.find("failure") is not None or noeud.find("error") is not None
        ignore = noeud.find("skipped") is not None
        if ignore:
            statut = "ignoré"
        elif echec:
            statut = "échec"
        else:
            statut = "réussi"
        cas.append(
            {
                "nom": noeud.attrib.get("name", "test"),
                "classe": noeud.attrib.get("classname", ""),
                "duree": noeud.attrib.get("time", ""),
                "statut": statut,
            }
        )
    if not cas:
        raise SystemExit("Le rapport pytest ne contient aucun test.")
    journal = RACINE / "rapports" / "pytest.txt"
    texte = journal.read_text(encoding="utf-8").strip() if journal.is_file() else ""
    return cas, texte


def main() -> int:
    sha = os.environ["GIT_SHA"]
    ref = os.environ.get("GIT_REF", "main")
    run_id = os.environ["RUN_ID"]
    run_number = os.environ.get("RUN_NUMBER", "?")
    repo = os.environ["REPO"]
    serveur = os.environ.get("SERVER_URL", "https://github.com").rstrip("/")

    cas, journal = lire_tests(RACINE / "rapports" / "pytest.xml")
    nb_ok = sum(1 for c in cas if c["statut"] == "réussi")
    nb_ko = sum(1 for c in cas if c["statut"] == "échec")
    if nb_ko:
        raise SystemExit("Des tests sont en échec : la page ne doit pas être publiée.")

    moment = datetime.now(timezone.utc)
    date = date_fr(moment)
    court = sha[:7]
    url_commit = f"{serveur}/{repo}/commit/{sha}"
    url_run = f"{serveur}/{repo}/actions/runs/{run_id}"
    url_repo = f"{serveur}/{repo}"

    lignes = []
    for c in cas:
        lignes.append(
            "<li><span class=\"ok\">réussi</span>"
            f"<code>{html.escape(c['nom'])}</code></li>"
        )
    journal_html = (
        f"<pre>{html.escape(journal)}</pre>" if journal else ""
    )

    page = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Réservation de salle — build {html.escape(run_number)}</title>
  <style>
    :root {{
      color-scheme: light;
      --encre: #1c2430;
      --muted: #5d6b7c;
      --papier: #f3efe6;
      --carte: #fffdf8;
      --filet: #e4d9c8;
      --vert: #0c6b45;
      --vert-fond: #e7f6ee;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      color: var(--encre);
      background: var(--papier);
      line-height: 1.45;
    }}
    main {{
      max-width: 820px;
      margin: 0 auto;
      padding: 40px 20px 64px;
    }}
    header p {{
      margin: 0;
      color: var(--muted);
      letter-spacing: 0.04em;
      text-transform: uppercase;
      font-size: 0.82rem;
    }}
    h1 {{
      margin: 8px 0 16px;
      font-size: 2.4rem;
      line-height: 1.1;
    }}
    .etat {{
      display: inline-block;
      background: var(--vert-fond);
      color: var(--vert);
      font-weight: 700;
      border-radius: 999px;
      padding: 6px 14px;
    }}
    .grille {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin: 28px 0;
    }}
    .carte {{
      background: var(--carte);
      border: 1px solid var(--filet);
      border-radius: 14px;
      padding: 16px 18px;
    }}
    .carte span {{
      display: block;
      color: var(--muted);
      font-size: 0.85rem;
      margin-bottom: 4px;
    }}
    .carte strong {{
      font-size: 1.25rem;
      word-break: break-all;
    }}
    a {{ color: var(--vert); }}
    section {{
      background: var(--carte);
      border: 1px solid var(--filet);
      border-radius: 14px;
      padding: 8px 20px 16px;
    }}
    h2 {{ font-size: 1.15rem; }}
    ul {{ list-style: none; padding: 0; margin: 0; }}
    li {{
      display: flex;
      gap: 12px;
      align-items: baseline;
      padding: 8px 0;
      border-top: 1px solid var(--filet);
    }}
    .ok {{
      color: var(--vert);
      font-weight: 700;
      min-width: 4.5rem;
    }}
    code {{ font-size: 0.95rem; }}
    pre {{
      overflow: auto;
      background: #f7f4ee;
      border-radius: 8px;
      padding: 12px;
      font-size: 0.85rem;
    }}
    footer {{
      margin-top: 22px;
      color: var(--muted);
      font-size: 0.92rem;
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <p>SupMTI Meknès · DevOps et CI/CD</p>
      <h1>Réservation de salle</h1>
      <span class="etat">Déployé · {nb_ok} tests réussis</span>
    </header>
    <div class="grille">
      <div class="carte"><span>Version</span><strong>{html.escape(reservation.VERSION)}</strong></div>
      <div class="carte"><span>Build</span><strong>#{html.escape(str(run_number))}</strong></div>
      <div class="carte"><span>Commit</span><strong><a href="{html.escape(url_commit)}">{html.escape(court)}</a></strong></div>
      <div class="carte"><span>Date</span><strong>{html.escape(date)}</strong></div>
      <div class="carte"><span>Branche</span><strong>{html.escape(ref)}</strong></div>
      <div class="carte"><span>Capacité max.</span><strong>{reservation.CAPACITE_MAX} personnes</strong></div>
    </div>
    <section>
      <h2>Résultats des tests</h2>
      <ul>
        {''.join(lignes)}
      </ul>
      {journal_html}
    </section>
    <footer>
      Page générée par le pipeline CI/CD
      (Build, Tests, Analyse, Docker, Déploiement)
      lors de l'exécution <a href="{html.escape(url_run)}">#{html.escape(str(run_id))}</a>.
      Code source : <a href="{html.escape(url_repo)}">{html.escape(repo)}</a>.
      Commit complet : <code>{html.escape(sha)}</code>.
    </footer>
  </main>
</body>
</html>
"""
    destination = RACINE / "site"
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "index.html").write_text(page, encoding="utf-8")
    print(f"Page écrite : {destination / 'index.html'}")
    print(f"Version {reservation.VERSION} · build #{run_number} · {court} · {nb_ok} tests")
    return 0


if __name__ == "__main__":
    sys.exit(main())
