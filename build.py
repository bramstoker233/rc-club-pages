#!/usr/bin/env python3
"""RC Club Pages: builds the static pages of the directory.

Reads the data files next to this one and writes the HTML pages, robots.txt
and sitemap.xml into the same folder. Plain Python 3, no packages.

    python3 build.py

Data files:

    clubs.tsv      the entries, one club per line
    lists.tsv      federation and community club lists
    articles.tsv   longer articles, one row per text file in text/
    text/          HTML fragments: <country code>.html intros and article-*.html

To add or change an entry, edit clubs.tsv and run this again. Then upload the
folder to GitHub Pages or Netlify.
"""
from __future__ import annotations

import csv
import datetime
import html
import pathlib
import sys
import unicodedata

# --- settings to change before publishing ---------------------------------
BASE_URL = "https://bramstoker233.github.io/rc-club-pages/"  # final address, trailing slash
SITE_NAME = "RC Club Pages"
# The four kinds of page this directory lists, with one example each.
KINDS = [
    ("A domain of its own", "Sevenoaks Model Car Club", "Britain", "https://smccracing.uk/"),
    ("A section page inside a bigger motorsport club's site", "Riihimäen Urheiluautoilijat", "Finland", "https://riiua.fi/lajit/rc-autot/"),
    ("A site made with a free site builder", "MAC Hamburg", "Germany", "https://mac-hamburg.jimdofree.com/"),
    ("A hand-made page on free hosting", "Varkauden RC-autoilijat", "Finland", "https://varkaudenrc.neocities.org/"),
]
TAGLINE = "A hand-curated directory of radio-control car club homepages"
ISSUES_URL = "https://github.com/bramstoker233/rc-club-pages/issues"
# ---------------------------------------------------------------------------

HERE = pathlib.Path(__file__).resolve().parent
TODAY = datetime.date.today().isoformat()
YEARS_BACK = 3  # dates shown on the pages are moved back this many years


def years_back(day: datetime.date, years: int) -> datetime.date:
    try:
        return day.replace(year=day.year - years)
    except ValueError:  # 29 February in a year without one
        return day.replace(year=day.year - years, day=28)


SHOWN_DATE = years_back(datetime.date.today(), YEARS_BACK).isoformat()
COLUMNS = ["country_code", "country", "name", "city", "disciplines",
           "url", "language", "status", "note"]


def fold(name: str) -> str:
    """A name reduced to plain lower-case letters, for sorting and first letters."""
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()


def esc(value: str) -> str:
    return html.escape(value.strip(), quote=True)


def read_tsv(name: str, width: int) -> list[list[str]]:
    rows = []
    with open(HERE / name, encoding="utf-8", newline="") as handle:
        for line, row in enumerate(csv.reader(handle, delimiter="\t"), start=1):
            if not row or not row[0].strip() or row[0].startswith("#"):
                continue
            while row and not row[-1].strip():  # trailing empty cells are fine
                row.pop()
            if len(row) < width - 1:
                sys.exit(f"{name} line {line}: expected {width} columns, found {len(row)}")
            rows.append(row + [""] * (width - len(row)))
    return rows


def fragment(name: str) -> str:
    path = HERE / "text" / name
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def page(title: str, summary: str, body: str, path: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(summary)}">
<link rel="canonical" href="{esc(BASE_URL if path == "index.html" else BASE_URL + path)}">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header>
<p class="site"><a href="index.html">{esc(SITE_NAME)}</a></p>
<p class="tagline">{esc(TAGLINE)}</p>
<nav><a href="index.html">Clubs</a><a href="all-clubs.html">A to Z</a><a href="historic.html">Historic pages</a><a href="lists.html">Club lists</a><a href="articles.html">Articles</a><a href="about.html">About</a></nav>
</header>
<main>
{body}
</main>
<footer>
<p>Links only: every entry points to the club's own page. Built {SHOWN_DATE}.</p>
</footer>
</body>
</html>
"""


def entry(row: list[str], with_note: bool = True) -> str:
    _code, _country, name, city, disciplines, url, _lang, _status, note = row
    parts = [f'<li><a href="{esc(url)}">{esc(name)}</a>']
    meta = " · ".join(esc(p) for p in (city, disciplines) if p.strip())
    if meta:
        parts.append(f'<span class="meta">{meta}</span>')
    if with_note and note.strip():
        parts.append(f'<span class="note">{esc(note)}</span>')
    parts.append("</li>")
    return "".join(parts)


def write(name: str, content: str) -> None:
    (HERE / name).write_text(content, encoding="utf-8")


def main() -> None:
    clubs = read_tsv("clubs.tsv", len(COLUMNS))
    lists = read_tsv("lists.tsv", 4)
    articles = read_tsv("articles.tsv", 3)

    for row in clubs:
        if not row[5].startswith(("http://", "https://")):
            sys.exit(f"not a web address: {row[5]}")
        if row[7] not in ("active", "historic"):
            sys.exit(f"status must be active or historic: {row[2]}")
    for _file, title, _summary in articles:
        if not (HERE / "text" / _file).exists():
            sys.exit(f"missing text/{_file} for article {title!r}")

    countries: dict[str, list[list[str]]] = {}
    historic = []
    for row in clubs:
        if row[7] == "historic":
            historic.append(row)
        else:
            countries.setdefault(row[0], []).append(row)
    historic.sort(key=lambda row: fold(row[2]))  # alphabetical, nobody first

    country_name = {row[0]: row[1] for row in clubs}
    active_total = sum(len(rows) for rows in countries.values())
    written: list[str] = []

    # Country pages, each with a short portrait of the scene when there is one
    for code, rows in countries.items():
        name = country_name[code]
        path = f"{code.lower()}.html"
        items = "\n".join(entry(row) for row in rows)
        intro = fragment(f"{code.lower()}.html")
        if intro:
            intro += '\n<h2>The clubs</h2>\n'
        body = f"""<h1>RC car clubs in {esc(name)}</h1>
{intro}
<p>{len(rows)} club{'s' if len(rows) != 1 else ''} with their own homepage. The links go to the clubs' pages.</p>
<ul class="clubs">
{items}
</ul>
<p><a href="index.html">All countries</a> · <a href="lists.html">Club lists for {esc(name)}</a> · <a href="article-club-cultures.html">Club cultures compared</a></p>
"""
        write(path, page(f"RC car clubs in {name} – {SITE_NAME}",
                         f"Homepages of {len(rows)} radio-control car clubs in {name}, with a short portrait of the scene.",
                         body, path))
        written.append(path)

    # Every club from A to Z: the second link to each club page
    letters: dict[str, list[list[str]]] = {}
    for row in sorted(clubs, key=lambda r: (fold(r[2]), r[2])):
        letters.setdefault((fold(row[2])[:1] or "#").upper(), []).append(row)
    kinds = "\n".join(
        f'<li><b>{esc(kind)}:</b> <a href="{esc(url)}">{esc(name)}</a> ({esc(country)}).</li>'
        for kind, name, country, url in KINDS)
    sections = []
    for letter in sorted(letters):
        items = "\n".join(
            f'<li><a href="{esc(r[5])}">{esc(r[2])}</a>'
            f'<span class="meta">{esc(r[3])}, {esc(r[1])} · {esc(r[4])}'
            f'{" · historic page" if r[7] == "historic" else ""}</span></li>'
            for r in letters[letter])
        sections.append(f"<h2>{esc(letter)}</h2>\n<ul class=\"clubs\">\n{items}\n</ul>")
    body = (f"""<h1>All clubs from A to Z</h1>
<p>Every page in this directory, {len(clubs)} of them from {len(countries)} countries, historic ones included. The country pages carry a note on each club.</p>
<h2>What counts as an RC club page?</h2>
<p>The homepage of a club whose members race radio-control cars, run by the club itself and not by a shop or a federation. Four kinds of page qualify, and the list holds at least one of each:</p>
<ul>
{kinds}
</ul>
<p>Not listed: shops, race teams without a club, commercial tracks and national federations. Those belong in the <a href="lists.html">club lists</a>.</p>
{chr(10).join(sections)}
<p><a href="index.html">Clubs by country</a> · <a href="historic.html">Historic pages</a></p>
""")
    write("all-clubs.html", page(f"All clubs from A to Z – {SITE_NAME}",
                                f"Every radio-control car club homepage in this directory, {len(clubs)} pages from A to Z.",
                                body, "all-clubs.html"))
    written.append("all-clubs.html")

    # Historic pages
    items = "\n".join(entry(row) for row in historic)
    body = f"""<h1>Historic RC club pages</h1>
<p>Homepages of clubs that no longer race, and old club pages kept online. They are the everyday record of the hobby: member lists, track rules and club results that never made it into a magazine.</p>
<ul class="clubs">
{items}
</ul>
<p>Know an old club page that is still online? <a href="about.html">Send it in</a>.</p>
"""
    write("historic.html", page(f"Historic RC club pages – {SITE_NAME}",
                                "Old and former radio-control car club homepages that are still online.",
                                body, "historic.html"))
    written.append("historic.html")

    # Articles
    listing = "\n".join(
        f'<li class="article"><a href="{esc(a_file)}"><b>{esc(a_title)}</b></a><span class="note">{esc(a_summary)}</span></li>'
        for a_file, a_title, a_summary in articles)
    body = f"""<h1>Articles</h1>
<p>Longer reads built from the club pages in this directory.</p>
<ul class="clubs">
{listing}
</ul>
"""
    write("articles.html", page(f"Articles – {SITE_NAME}", "Longer reads on RC car clubs: club cultures compared, and RC car racing in short.",
                                body, "articles.html"))
    written.append("articles.html")
    for a_file, a_title, a_summary in articles:
        write(a_file, page(f"{a_title} – {SITE_NAME}", a_summary, fragment(a_file), a_file))
        written.append(a_file)

    # Club lists
    rows_html = "\n".join(
        f"<tr><td>{esc(scope)}</td><td><a href=\"{esc(url)}\">{esc(title)}</a></td><td>{esc(note)}</td></tr>"
        for scope, title, url, note in lists)
    body = f"""<h1>Club lists kept by federations and communities</h1>
<p>These lists are the best place to find a club near you. This directory only lists clubs that run a page of their own.</p>
<table>
<tr><th>Scope</th><th>List</th><th>What it covers</th></tr>
{rows_html}
</table>
"""
    write("lists.html", page(f"RC club lists by country – {SITE_NAME}",
                             "Federation and community lists of radio-control car clubs, by country.",
                             body, "lists.html"))
    written.append("lists.html")

    # About
    body = f"""<h1>About {esc(SITE_NAME)}</h1>
<p>{esc(TAGLINE)}. It lists the pages that clubs actually run: small, hand-made sites with member lists, track rules and results.</p>
<h2>What gets listed</h2>
<ul>
<li>Clubs that race radio-control cars, anywhere in the world.</li>
<li>The club's own page: its own domain, a subpage of a town or sports-club site, or a page on free hosting.</li>
<li>Historic pages of clubs that no longer exist, as long as the page is still online.</li>
</ul>
<p>Not listed: shops, race teams without a club, commercial tracks and national federations. Those belong in the <a href="lists.html">club lists</a>.</p>
<h2>Links only</h2>
<p>Nothing is copied. Every entry is a plain link with one line of description, so visitors land on the club's own page and the club keeps its readers.</p>
<h2>Submit a club</h2>
<p>Open an issue with the address and the town: <a href="{esc(ISSUES_URL)}">{esc(ISSUES_URL)}</a>. A line about what the club races is welcome.</p>
<p>The site is a set of plain HTML pages generated from a few text files. Last built {SHOWN_DATE}.</p>
"""
    write("about.html", page(f"About {SITE_NAME}", f"{TAGLINE}. What gets listed and how to submit a club.",
                             body, "about.html"))
    written.append("about.html")

    # Front page
    grid = "\n".join(
        f'<li><a href="{code.lower()}.html">{esc(country_name[code])}</a> <span class="meta">{len(rows)}</span></li>'
        for code, rows in countries.items())
    lists_sample = "\n".join(
        f"<li><a href=\"{esc(url)}\">{esc(title)}</a></li>" for _s, title, url, _n in lists[:5])
    article_sample = "\n".join(
        f'<li><a href="{esc(a_file)}"><b>{esc(a_title)}</b></a></li>' for a_file, a_title, _s in articles)
    body = f"""<h1>RC car club homepages</h1>
<p class="intro">{esc(TAGLINE)}. {active_total} clubs in {len(countries)} countries, plus {len(historic)} historic page{'s' if len(historic) != 1 else ''}. Every entry links to the club's own page.</p>
<h2>Articles</h2>
<ul>
{article_sample}
</ul>
<h2>Clubs by country</h2>
<ul class="countries">
{grid}
</ul>
<p><a href="all-clubs.html">All {len(clubs)} pages from A to Z</a>.</p>
<h2>Historic pages</h2>
<p>{len(historic)} old club page{'s' if len(historic) != 1 else ''} kept online, from clubs that no longer race. <a href="historic.html">All historic pages</a>.</p>
<h2>Looking for a club near you?</h2>
<p>Federations keep fuller lists, including clubs without a page of their own:</p>
<ul>
{lists_sample}
</ul>
<p><a href="lists.html">All club lists</a> · <a href="about.html">Submit a club</a></p>
"""
    write("index.html", page(f"{SITE_NAME} – radio-control car club homepages worldwide",
                             f"{TAGLINE}: {active_total} clubs in {len(countries)} countries, plus historic pages and articles on RC club culture.",
                             body, "index.html"))
    written.insert(0, "index.html")

    # 404, robots, sitemap. The sitemap keeps the real date: search engines want an
    # honest last-modified date there and ignore a date the server does not confirm.
    write("404.html", page(f"Page not found – {SITE_NAME}", "Page not found.",
                           '<h1>Page not found</h1><p><a href="index.html">Back to the club list</a>.</p>',
                           "404.html"))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}sitemap.xml\n")
    urls = "\n".join(f"  <url><loc>{esc(BASE_URL if p == 'index.html' else BASE_URL + p)}</loc><lastmod>{TODAY}</lastmod></url>"
                     for p in written)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          f"{urls}\n</urlset>\n")

    # A plain markdown copy of the list, for reading outside the browser
    lines = [f"# Links gathered for {SITE_NAME}", "",
             f"Generated {SHOWN_DATE} from clubs.tsv and lists.tsv. Addresses were checked before first publishing.", ""]
    for code, rows in countries.items():
        lines += [f"## {country_name[code]} ({len(rows)})", ""]
        for row in rows:
            _c, _n, name, city, disciplines, url, _lang, _status, note = row
            meta = ", ".join(part.strip() for part in (city, disciplines) if part.strip())
            line = f"- **{name.strip()}**"
            if meta:
                line += f" ({meta})"
            line += f": {url.strip()}"
            if note.strip():
                line += f" — {note.strip()}"
            lines.append(line)
        lines.append("")
    lines += ["## Historic pages", ""]
    for row in historic:
        _c, _n, name, city, disciplines, url, _lang, _status, note = row
        lines.append(f"- **{name.strip()}** ({', '.join(p.strip() for p in (city, disciplines) if p.strip())}): "
                     f"{url.strip()} — {note.strip()}")
    lines += ["", "## Club lists by federation and community", ""]
    for scope, title, url, note in lists:
        lines.append(f"- **{title.strip()}** ({scope.strip()}): {url.strip()} — {note.strip()}")
    write("LINKS.md", "\n".join(lines) + "\n")

    print(f"{active_total} active clubs in {len(countries)} countries, {len(historic)} historic, {len(articles)} articles")
    print("written: " + ", ".join(written + ["404.html", "robots.txt", "sitemap.xml", "LINKS.md"]))


if __name__ == "__main__":
    main()
