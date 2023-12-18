# RC Club Pages

A directory of radio-control car club homepages: one page per country with a
short portrait of the scene, a page for historic club pages, two articles, and a
page of club lists kept by federations.

Every entry is a link to the club's own page. Nothing is copied.

Companion directory of the Varkauden RC-autoilijat club page (project canary-two).

## What is in this folder

| File | Purpose |
| --- | --- |
| `clubs.tsv` | The entries. One club per line, tab separated. |
| `lists.tsv` | Federation and community club lists. |
| `articles.tsv` | The articles: file, title, summary. |
| `text/` | HTML fragments: a short portrait per country (`fi.html` and so on) and the article texts (`article-*.html`). |
| `build.py` | Turns the files above into the site. |
| `style.css` | The one stylesheet. |
| `*.html`, `robots.txt`, `sitemap.xml` | Generated. Do not edit by hand. |

## Add a club

1. Open `clubs.tsv` and add a line at the end of the country's block.
2. Run `python3 build.py`.
3. Upload the folder again.

The columns are:

```
country code   country   club name   city   what they race   address   language   active or historic   note
```

Leave a column empty when you do not know it. The note is optional: one line
on what the club has done.

Rules of thumb: clubs only (no shops, no national federations), the club's own
page, one line about what they race. Historic pages go in with status `historic`.

## Change a country portrait or an article

Edit the fragment in `text/` and run `python3 build.py`. A new article needs a
row in `articles.tsv` and a text file in `text/`.

## Publish

### GitHub Pages (recommended)

The repository is `rc-club-pages` and the site is published from its main
branch. Two ways to update it:

- Run `../publish-to-github.sh` with a GitHub token in the environment. It
  creates the repository if needed, uploads the folder and switches Pages on.
- Or upload the folder by hand on github.com.

Why GitHub Pages: the repository page on github.com is the first public link to
the site, and github.io is crawled often. Netlify has no public parent page, so a
Netlify-only site waits longer for its first visit.

### Netlify (as a second copy)

Go to Netlify Drop and drag the folder onto the page. The copy gets its own
`*.netlify.app` address. Leave `BASE_URL` pointing at the GitHub Pages address so
the canonical links of both copies agree.

## Find the site's first links

A new directory is found the same way as any new page: through links.

- The repository page and the GitHub profile.
- The "Other websites" board on RCGroups and the club board on rc10.fi.
- The clubs in the list. A club that is listed will often link back.
- A "Show HN" post once the list has grown.

## Check the links

Addresses in `clubs.tsv` were checked before first publishing. Clubs move and disband, so
re-check them now and then:

```
cut -f6 clubs.tsv | grep -v '^#' | xargs -n1 -I{} sh -c 'printf "%s  %s\n" "$(curl -s -o /dev/null -m 15 -L -w "%{http_code}" {})" "{}"'
```
