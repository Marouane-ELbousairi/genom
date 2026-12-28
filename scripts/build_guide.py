"""Construit le guide d'utilisation HTML autonome (imprimable en PDF) à partir de GUIDE_UTILISATEUR.md.

Usage : python scripts/build_guide.py          -> app/static/guide-utilisateur.html
(nécessite le paquet `markdown` : pip install markdown)
"""
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
md_text = (ROOT / "GUIDE_UTILISATEUR.md").read_text(encoding="utf-8")
# le sommaire Markdown est remplacé par un menu latéral généré
md_text = re.sub(r"## Sommaire.*?\n---\n", "", md_text, count=1, flags=re.S)
title = re.search(r"^# (.+)$", md_text, re.M).group(1)


def slug(value, sep):
    import unicodedata
    v = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^\w\s-]", "", v).strip().lower().replace(" ", sep) or "section"


md = markdown.Markdown(extensions=["tables", "toc", "sane_lists", "attr_list"],
                       extension_configs={"toc": {"slugify": slug, "toc_depth": "2-3"}})
body = md.convert(md_text)
nav = []
for t in md.toc_tokens:
    nav.append(f'<li><a href="#{t["id"]}">{t["name"]}</a>')
    if t["children"]:
        nav.append("<ul>" + "".join(f'<li><a href="#{c["id"]}">{c["name"]}</a></li>' for c in t["children"]) + "</ul>")
    nav.append("</li>")

css = """
:root{--ink:#14222e;--muted:#52606d;--line:#d6e2ea;--accent:#1b6f8a;--accent2:#2c9a8a;--bg:#f3f8fb;--card:#fff}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:16px}
body{margin:0;font:16px/1.65 "Source Sans 3",-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);
 background:linear-gradient(135deg,#f3f8fb,#e9f1f7 55%,#eef6f4) fixed}
.layout{display:flex;gap:28px;max-width:1280px;margin:0 auto;padding:24px}
nav.toc{position:sticky;top:16px;align-self:flex-start;width:290px;flex:none;max-height:calc(100vh - 32px);overflow:auto;
 background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;font-size:14px}
nav.toc p{margin:0 0 8px;font-weight:700;color:var(--accent);text-transform:uppercase;letter-spacing:.06em;font-size:12px}
nav.toc ul{list-style:none;margin:0;padding:0}nav.toc ul ul{padding-left:14px;margin:2px 0 6px}
nav.toc a{color:var(--ink);text-decoration:none;display:block;padding:3px 0}nav.toc a:hover{color:var(--accent)}
main{flex:1;min-width:0;background:rgba(255,255,255,.92);border:1px solid var(--line);border-radius:14px;padding:34px 44px 48px;
 box-shadow:0 6px 24px rgba(27,111,138,.08)}
h1{font-size:2rem;line-height:1.2;color:#12384a;margin:0 0 .4rem}
h2{font-size:1.55rem;color:#12384a;border-bottom:2px solid #2c9a8a55;padding-bottom:.3rem;margin-top:2.6rem}
h3{font-size:1.25rem;color:var(--accent);margin-top:2rem}h4{font-size:1.05rem;color:#12384a;margin-top:1.5rem}
a{color:var(--accent)}code{background:#eaf2f7;border-radius:4px;padding:1px 5px;font-size:.92em}
blockquote{margin:1.2rem 0;padding:.7rem 1.1rem;border-left:4px solid var(--accent2);background:#f0f8f7;border-radius:0 8px 8px 0}
blockquote p{margin:.3rem 0}
table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.94rem;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:7px 11px;text-align:left;vertical-align:top}
th{background:#e4eef5;color:#12384a}tr:nth-child(even) td{background:#f8fbfd}
hr{border:0;border-top:1px solid var(--line);margin:2rem 0}em{color:#33444f}
.btn{display:inline-block;margin:0 0 14px;padding:6px 12px;border:1px solid var(--accent);border-radius:8px;color:var(--accent);
 text-decoration:none;font-size:13px}
@media(max-width:900px){.layout{display:block;padding:12px}nav.toc{position:static;width:auto;max-height:none;margin-bottom:14px}main{padding:20px 18px}}
@media print{body{background:#fff}nav.toc,.btn{display:none}.layout{display:block;padding:0}main{border:0;box-shadow:0;padding:0}
 h2{page-break-after:avoid}table{page-break-inside:avoid;display:table}}
"""
html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{css}</style></head>
<body><div class="layout">
<nav class="toc"><p>Sommaire</p><ul>{''.join(nav)}</ul></nav>
<main><a class="btn" href="javascript:window.print()">🖨 Imprimer / enregistrer en PDF</a>
{body}</main></div></body></html>"""
out = ROOT / "app" / "static" / "guide-utilisateur.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding="utf-8")
print(f"écrit {out} ({len(html) / 1024:.0f} Ko)")
