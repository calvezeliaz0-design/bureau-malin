#!/usr/bin/env python3
"""Générateur de site statique pour Bureau Malin.

- Lit les articles dans articles/*.md (avec un en-tête "---").
- Ne publie que les articles dont la date est passée ou égale à aujourd'hui.
- Remplace {{amazon:mot clé}} par un lien d'affiliation Amazon.
- Écrit le site dans dist/.

Variable d'environnement optionnelle : BUILD_DATE=AAAA-MM-JJ (pour tester).
"""
import datetime
import html
import json
import os
import re
import shutil
from pathlib import Path
from string import Template
from urllib.parse import quote_plus

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "dist"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

TODAY = (
    datetime.date.fromisoformat(os.environ["BUILD_DATE"])
    if os.environ.get("BUILD_DATE")
    else datetime.date.today()
)

CSS = """
:root{--bg:#fafaf7;--fg:#1f2328;--muted:#5b6470;--accent:#1f6f5c;--card:#ffffff;--line:#e4e4de}
@media (prefers-color-scheme:dark){:root{--bg:#16181a;--fg:#e8e8e3;--muted:#9aa3ad;--accent:#5fc0a5;--card:#1d2023;--line:#2b2f33}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:18px/1.7 Georgia,'Times New Roman',serif}
a{color:var(--accent)}
header,footer,main{max-width:760px;margin:0 auto;padding:20px 16px}
header{border-bottom:1px solid var(--line)}
header a.brand{font:700 1.4rem/1.2 system-ui,sans-serif;text-decoration:none;color:var(--fg)}
header p{margin:.3rem 0 0;color:var(--muted);font:.95rem system-ui,sans-serif}
nav a{font:.95rem system-ui,sans-serif;margin-right:14px}
h1,h2,h3{font-family:system-ui,sans-serif;line-height:1.25}
h1{font-size:1.9rem}
.meta{color:var(--muted);font:.9rem system-ui,sans-serif}
.notice{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;font:.85rem/1.5 system-ui,sans-serif;color:var(--muted);margin:16px 0}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:14px 0;text-decoration:none;color:var(--fg)}
.card h2{margin:0 0 6px;font-size:1.2rem}
.card p{margin:0;color:var(--muted);font-size:.98rem}
footer{border-top:1px solid var(--line);color:var(--muted);font:.85rem/1.6 system-ui,sans-serif}
"""

PAGE = Template("""<!doctype html>
<html lang="$lang">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>$title</title>
<meta name="description" content="$description">
$canonical
<link rel="stylesheet" href="${root}style.css">
</head>
<body>
<header>
<a class="brand" href="${root}index.html">$site_name</a>
<p>$tagline</p>
<nav><a href="${root}index.html">Guides</a><a href="${root}a-propos.html">À propos</a></nav>
</header>
<main>
$content
</main>
<footer>
<p>Certains liens de ce site sont des liens d'affiliation : si tu achètes après avoir cliqué, nous touchons une petite commission, sans que le prix change pour toi.</p>
<p>&copy; $year $site_name</p>
</footer>
</body>
</html>
""")


def parse(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", raw, re.S)
    if not m:
        raise ValueError(f"{path.name} : en-tête '---' manquant")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    for required in ("title", "description", "date"):
        if required not in meta:
            raise ValueError(f"{path.name} : champ '{required}' manquant")
    return meta, m.group(2)


def amazon_link(match):
    query = quote_plus(match.group(1).strip())
    return f"https://{CFG['amazon_domain']}/s?k={query}&tag={CFG['amazon_tag']}"


def render_article_body(body):
    body = re.sub(r"\{\{amazon:([^}]+)\}\}", amazon_link, body)
    out = markdown.markdown(body, extensions=["extra"])
    domain = CFG["amazon_domain"]
    out = out.replace(
        f'<a href="https://{domain}',
        f'<a rel="sponsored nofollow noopener" target="_blank" href="https://{domain}',
    )
    return out


def page(title, description, content, root="", path=""):
    base = CFG.get("site_url", "").rstrip("/")
    canonical = f'<link rel="canonical" href="{base}/{path}">' if base else ""
    return PAGE.substitute(
        lang=CFG["language"],
        title=html.escape(title),
        description=html.escape(description),
        canonical=canonical,
        root=root,
        site_name=html.escape(CFG["site_name"]),
        tagline=html.escape(CFG["tagline"]),
        content=content,
        year=TODAY.year,
    )


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "guides").mkdir(parents=True)
    (OUT / "style.css").write_text(CSS, encoding="utf-8")

    articles = []
    for path in sorted((ROOT / "articles").glob("*.md")):
        meta, body = parse(path)
        date = datetime.date.fromisoformat(meta["date"])
        if date > TODAY:
            continue
        articles.append({"slug": path.stem, "date": date, "meta": meta, "body": body})
    articles.sort(key=lambda a: a["date"], reverse=True)

    notice = (
        '<p class="notice">Cet article contient des liens d\'affiliation. '
        "Nous touchons une commission si tu achètes via ces liens, "
        "sans surcoût pour toi.</p>"
    )
    for a in articles:
        content = (
            f"<article><h1>{html.escape(a['meta']['title'])}</h1>"
            f'<p class="meta">Publié le {a["date"].strftime("%d/%m/%Y")}</p>'
            f"{notice}{render_article_body(a['body'])}</article>"
        )
        (OUT / "guides" / f"{a['slug']}.html").write_text(
            page(
                a["meta"]["title"],
                a["meta"]["description"],
                content,
                root="../",
                path=f"guides/{a['slug']}.html",
            ),
            encoding="utf-8",
        )

    cards = "".join(
        f'<a class="card" href="guides/{a["slug"]}.html">'
        f"<h2>{html.escape(a['meta']['title'])}</h2>"
        f"<p>{html.escape(a['meta']['description'])}</p></a>"
        for a in articles
    )
    index_content = f"<h1>Derniers guides</h1>{cards or '<p>Les premiers guides arrivent bientôt.</p>'}"
    (OUT / "index.html").write_text(
        page(CFG["site_name"], CFG["tagline"], index_content, path=""),
        encoding="utf-8",
    )

    about = (
        "<h1>À propos</h1>"
        f"<p>{html.escape(CFG['site_name'])} propose des guides d'achat pour aider à choisir "
        "le matériel de bureau et de télétravail : souris, claviers, casques, supports et accessoires.</p>"
        "<h2>Transparence sur l'affiliation</h2>"
        "<p>Ce site participe à des programmes d'affiliation, notamment le Programme Partenaires d'Amazon. "
        "Lorsque tu cliques sur un lien d'achat puis que tu commandes, nous recevons une commission. "
        "Elle n'augmente pas le prix que tu paies, et elle ne change pas le contenu de nos conseils.</p>"
    )
    (OUT / "a-propos.html").write_text(
        page("À propos", "À propos du site et transparence sur l'affiliation", about, path="a-propos.html"),
        encoding="utf-8",
    )

    (OUT / "404.html").write_text(
        page("Page introuvable", "Page introuvable", "<h1>Page introuvable</h1><p><a href=\"index.html\">Retour à l'accueil</a></p>"),
        encoding="utf-8",
    )

    base = CFG.get("site_url", "").rstrip("/")
    if base:
        urls = [f"{base}/", f"{base}/a-propos.html"] + [
            f"{base}/guides/{a['slug']}.html" for a in articles
        ]
        sitemap = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls)
            + "</urlset>\n"
        )
        (OUT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
        (OUT / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8"
        )
    else:
        (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")

    print(f"{len(articles)} article(s) publié(s) au {TODAY.isoformat()}")


if __name__ == "__main__":
    main()
