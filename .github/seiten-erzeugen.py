"""Erzeugt die Seiten der Musterlösungen: je Übung der Pull Request mit seinem Diff.

Aufruf: python3 seiten-erzeugen.py <prs.json> <git-repo> <ausgabe>

<prs.json> ist die Antwort von GET /repos/{repo}/pulls (Medientyp „full“, damit
body_html dabei ist). Die Reihenfolge der Übungen ergibt sich aus der Kette der Pull
Requests selbst – der erste geht gegen main, jeder weitere gegen den Branch des
vorigen. Ein PR, dessen Branch auf „-openshift“ endet und gegen einen Branch der Kette
geht, ist dessen OpenShift-Ableger. Es gibt also nirgends eine Liste der Übungen.

Gebraucht wird nur die Standardbibliothek von Python und git.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

PRS, REPO, AUS = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ABLEGER = "-openshift"
# Unveränderte Zeilen am Stück, ab denen sie eingeklappt werden
EINKLAPPEN_AB = 8


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], check=True,
                          capture_output=True, text=True).stdout


def kette(prs):
    """Die Kubernetes-PRs in Reihenfolge, jeder mit seinem Ableger (oder None)."""
    nach_basis = {}
    for pr in prs:
        if not pr["head"]["ref"].endswith(ABLEGER):
            nach_basis.setdefault(pr["base"]["ref"], []).append(pr)
    ableger = {pr["base"]["ref"]: pr for pr in prs if pr["head"]["ref"].endswith(ABLEGER)}
    schritte, basis, gesehen = [], "main", set()
    while nach_basis.get(basis):
        pr = min(nach_basis[basis], key=lambda p: p["number"])
        if pr["number"] in gesehen:
            break
        gesehen.add(pr["number"])
        schritte.append((pr, ableger.get(pr["head"]["ref"])))
        basis = pr["head"]["ref"]
    return schritte


def titel(pr):
    return re.sub(r"^(Lösung|OpenShift):\s*", "", pr["title"])


def slug(pr):
    return pr["head"]["ref"].removeprefix("loesung/")


def beschreibung(pr):
    """Der Text des PR ohne die Zeile zur Herkunft („Generated with …“)."""
    body = pr.get("body_html") or ""
    return re.sub(r"<p[^>]*>(?:(?!</p>).)*Generated with(?:(?!</p>).)*</p>", "", body, flags=re.S)


# ---------------------------------------------------------------- Diff

def dateien(pr):
    """Zerlegt den Diff des PR (wie GitHub: gegen die gemeinsame Basis) in Dateien."""
    roh = git("diff", "--no-color", "-M", "-U100000",
              f"origin/{pr['base']['ref']}...origin/{pr['head']['ref']}")
    ergebnis, akt = [], None
    for zeile in roh.splitlines():
        if zeile.startswith("diff --git "):
            akt = {"alt": None, "neu": None, "art": "geändert", "zeilen": []}
            ergebnis.append(akt)
            m = re.match(r"diff --git a/(.*) b/(.*)", zeile)
            akt["alt"], akt["neu"] = m.group(1), m.group(2)
        elif akt is None:
            continue
        elif zeile.startswith("new file"):
            akt["art"] = "neu"
        elif zeile.startswith("deleted file"):
            akt["art"] = "gelöscht"
        elif zeile.startswith("rename from"):
            akt["art"] = "umbenannt"
        elif zeile.startswith(("index ", "--- ", "+++ ", "similarity", "rename to",
                               "old mode", "new mode", "Binary files")):
            continue
        elif zeile.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", zeile)
            akt["a"], akt["b"] = int(m.group(1)), int(m.group(2))
        elif zeile.startswith("\\"):
            continue
        else:
            zeichen, text = zeile[:1], zeile[1:]
            if zeichen == "+":
                akt["zeilen"].append(("neu", None, akt["b"], text)); akt["b"] += 1
            elif zeichen == "-":
                akt["zeilen"].append(("weg", akt["a"], None, text)); akt["a"] += 1
            else:
                akt["zeilen"].append(("", akt["a"], akt["b"], text)); akt["a"] += 1; akt["b"] += 1
    return ergebnis


def zeile_html(art, a, b, text):
    vor = {"neu": "+", "weg": "−"}.get(art, " ")
    return (f'<tr class="{art}"><td class="nr">{a or ""}</td><td class="nr">{b or ""}</td>'
            f'<td class="code"><span class="vz">{vor}</span>{html.escape(text) or " "}</td></tr>')


def datei_html(d):
    name = d["neu"] if d["art"] != "gelöscht" else d["alt"]
    if d["art"] == "umbenannt":
        kopf = f'{html.escape(d["alt"])} → {html.escape(d["neu"])}'
    else:
        kopf = html.escape(name)
    plus = sum(1 for z in d["zeilen"] if z[0] == "neu")
    minus = sum(1 for z in d["zeilen"] if z[0] == "weg")
    teile, gleich = [], []

    def gleich_ausgeben(vorne, hinten):
        """Unveränderte Zeilen am Stück: um eine Änderung herum je drei zeigen, den Rest einklappen."""
        if len(gleich) - vorne - hinten < EINKLAPPEN_AB:
            teile.extend(zeile_html(*z) for z in gleich)
        else:
            mitte = gleich[vorne:len(gleich) - hinten]
            teile.extend(zeile_html(*z) for z in gleich[:vorne])
            teile.append(
                f'</tbody><tbody class="zu"><tr class="mehr"><td colspan="3"><button type="button">'
                f'{len(mitte)} unveränderte Zeilen zeigen</button></td></tr>'
                + "".join(zeile_html(*z) for z in mitte) + "</tbody><tbody>")
            teile.extend(zeile_html(*z) for z in gleich[len(gleich) - hinten:])
        gleich.clear()

    vor_erster = True
    for z in d["zeilen"]:
        if z[0] == "":
            gleich.append(z)
            continue
        if gleich:
            gleich_ausgeben(0 if vor_erster else 3, 3)
        vor_erster = False
        teile.append(zeile_html(*z))
    if gleich:
        gleich_ausgeben(0 if vor_erster else 3, 0)
    return (f'<details class="datei" open><summary><span class="art art-{d["art"]}">{d["art"]}</span> '
            f'<code>{kopf}</code> <span class="zahl"><span class="p">+{plus}</span> '
            f'<span class="m">−{minus}</span></span></summary>'
            f'<div class="tabelle"><table><tbody>{"".join(teile)}</tbody></table></div></details>')


def pr_abschnitt(pr, ueberschrift, anker):
    url = html.escape(pr["html_url"])
    ds = dateien(pr)
    return (f'<section id="{anker}"><h2>{ueberschrift}</h2>'
            f'<p class="meta">Pull Request <a href="{url}">#{pr["number"]}</a> · Branch '
            f'<code>{html.escape(pr["head"]["ref"])}</code> gegen <code>{html.escape(pr["base"]["ref"])}</code> · '
            f'{len(ds)} {"Datei" if len(ds) == 1 else "Dateien"}</p>'
            f'<div class="text">{beschreibung(pr)}</div>'
            + "".join(datei_html(d) for d in ds) + "</section>")


# ---------------------------------------------------------------- Seiten

CSS = """
:root{--bg:#fff;--fg:#1f2328;--leise:#59636e;--rand:#d1d9e0;--flaeche:#f6f8fa;--akzent:#0b5cad;
--neu:#dafbe1;--neu-nr:#aceebb;--weg:#ffebe9;--weg-nr:#ffcecb;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--fg:#e6edf3;--leise:#9198a1;--rand:#3d444d;
--flaeche:#151b23;--akzent:#58a6ff;--neu:#12261e;--neu-nr:#1f4a2c;--weg:#25171c;--weg-nr:#542426;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:72rem;margin:0 auto;padding:1.5rem 16px 4rem}
a{color:var(--akzent)}
h1{font-size:1.75rem;line-height:1.25;margin:.5rem 0 1rem}
h2{font-size:1.35rem;margin:2.5rem 0 .5rem;padding-top:1rem;border-top:1px solid var(--rand)}
code{font:.9em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.text pre{background:var(--flaeche);padding:.75rem;border-radius:6px;overflow-x:auto}
.meta,.pfad{color:var(--leise);font-size:.9rem}
.hinweis{background:var(--flaeche);border-left:4px solid var(--akzent);padding:.75rem 1rem;border-radius:4px}
.uebungen{list-style:none;padding:0;margin:1.5rem 0;display:grid;gap:.5rem}
.uebungen li{border:1px solid var(--rand);border-radius:8px;padding:.75rem 1rem;display:flex;flex-wrap:wrap;gap:.25rem 1rem;align-items:baseline}
.uebungen .nr{color:var(--leise);font-variant-numeric:tabular-nums;min-width:1.5rem}
.uebungen .titel{flex:1 1 16rem;font-weight:600}
.weiter{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;margin-top:3rem}
.datei{border:1px solid var(--rand);border-radius:8px;margin:1rem 0;overflow:hidden}
.datei>summary{background:var(--flaeche);padding:.5rem .75rem;cursor:pointer;display:flex;flex-wrap:wrap;gap:.5rem;align-items:baseline}
.datei code{word-break:break-all}
.zahl{margin-left:auto;font-size:.85rem}.p{color:#1a7f37}.m{color:#d1242f}
@media (prefers-color-scheme:dark){.p{color:#3fb950}.m{color:#f85149}}
.art{font-size:.75rem;border:1px solid var(--rand);border-radius:1em;padding:0 .5em;color:var(--leise)}
.tabelle{overflow-x:auto}
table{border-collapse:collapse;width:100%;font:13px/1.45 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
td{padding:0 .5rem;vertical-align:top}
td.nr{width:1%;min-width:2.5rem;text-align:right;color:var(--leise);user-select:none;white-space:nowrap}
td.code{white-space:pre}
.vz{display:inline-block;width:1.25em;user-select:none;color:var(--leise)}
tr.neu td{background:var(--neu)}tr.neu td.nr{background:var(--neu-nr)}
tr.weg td{background:var(--weg)}tr.weg td.nr{background:var(--weg-nr)}
tbody.zu tr:not(.mehr){display:none}
tbody:not(.zu) tr.mehr{display:none}
tr.mehr td{background:var(--flaeche);padding:.25rem .5rem}
tr.mehr button{font:inherit;color:var(--akzent);background:none;border:0;cursor:pointer;padding:0}
"""

JS = """document.addEventListener('click',e=>{const b=e.target.closest('tr.mehr button');
if(b)b.closest('tbody').classList.remove('zu')});"""

KURSE = ("https://atvantage-academy.github.io/training-material-container-technologies/kubernetes-grundlagen/",
         "https://atvantage-academy.github.io/training-material-container-technologies/openshift-grundlagen/")


def seite(titel_, inhalt, unterseite=False):
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titel_)}</title>
<link rel="stylesheet" href="stil.css"></head>
<body><main>
{'<p class="pfad"><a href="index.html">Musterlösungen</a></p>' if unterseite else ''}
{inhalt}
</main><script src="seite.js"></script></body></html>
"""


def main():
    prs = json.loads(PRS.read_text())
    schritte = kette(prs)
    AUS.mkdir(parents=True, exist_ok=True)
    (AUS / "stil.css").write_text(CSS)
    (AUS / "seite.js").write_text(JS)
    (AUS / ".nojekyll").write_text("")

    eintraege = []
    for i, (pr, abl) in enumerate(schritte, 1):
        s = slug(pr)
        os_link = f' · <a href="{s}.html#openshift">OpenShift</a>' if abl else ""
        eintraege.append(
            f'<li><span class="nr">{i}</span><span class="titel">{html.escape(titel(pr))}</span>'
            f'<span><a href="{s}.html#kubernetes">Kubernetes</a>{os_link}</span></li>')

        inhalt = [f"<h1>{html.escape(titel(pr))}</h1>",
                  '<p class="hinweis">Sieh hier erst nach, wenn Du es selbst versucht hast. '
                  "Der Diff zeigt genau das, was diese eine Übung hinzufügt.</p>",
                  pr_abschnitt(pr, "Kubernetes", "kubernetes")]
        if abl:
            inhalt.append(pr_abschnitt(abl, "OpenShift – Route statt Ingress", "openshift"))
        vor = schritte[i - 2][0] if i > 1 else None
        nach = schritte[i][0] if i < len(schritte) else None
        inhalt.append('<nav class="weiter">'
                      + (f'<a href="{slug(vor)}.html">← {html.escape(titel(vor))}</a>' if vor else "<span></span>")
                      + (f'<a href="{slug(nach)}.html">{html.escape(titel(nach))} →</a>' if nach else "")
                      + "</nav>")
        (AUS / f"{s}.html").write_text(seite(f"{titel(pr)} · Musterlösung", "\n".join(inhalt), True))

    start = f"""<h1>Musterlösungen · Kubernetes- und OpenShift-Grundlagen</h1>
<p>Die Musterlösungen zu den Übungen der Schulungen
<a href="{KURSE[0]}">„Kubernetes – Grundlagen für Entwickler“</a> und
<a href="{KURSE[1]}">„OpenShift – Grundlagen für Entwickler“</a> der ATVANTAGE Academy.</p>
<p class="hinweis"><strong>Sieh hier erst nach, wenn Du es selbst versucht hast.</strong>
Der Wert einer Übung liegt im Suchen, nicht im Ergebnis.</p>
<p>Je Übung zeigt eine Seite, was sie an den Manifesten ändert – als Diff gegenüber der
vorigen Übung. Die Dateien liegen in Ordnern je Komponente (<code>backend/</code>,
<code>frontend/</code>, <code>postgres/</code>, später <code>helm-charts/</code>) und
wachsen von Übung zu Übung mit. Unter „OpenShift“ steht, was dort anders ist: eine
Route statt des Ingress.</p>
<ol class="uebungen">{"".join(eintraege)}</ol>
<p class="meta">Die Quelle sind die Pull Requests im Repository
<a href="https://github.com/atvantage-academy/code-template-kubernetes-basics">code-template-kubernetes-basics</a>.</p>"""
    (AUS / "index.html").write_text(seite("Musterlösungen Kubernetes und OpenShift", start))
    print(f"{len(schritte)} Übungen, {sum(1 for _, a in schritte if a)} Ableger")


main()
