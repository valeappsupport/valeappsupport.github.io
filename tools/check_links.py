#!/usr/bin/env python3
"""Controllo dei link del sito (solo libreria standard).

Uso:
  python3 tools/check_links.py              # link interni (file e ancore #id)
  python3 tools/check_links.py --external   # anche i link esterni http(s)

Esce con codice 1 se trova errori.
"""
import argparse
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urlparse

ROOT = Path(__file__).resolve().parent.parent
SKIP_SCHEMES = ("mailto:", "tel:", "data:", "javascript:")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value is not None:
                self.links.append(value.strip())
            elif name in ("id", "name") and value:
                self.ids.add(value)


def parse(path, cache={}):
    if path not in cache:
        p = Page()
        p.feed(path.read_text(encoding="utf-8"))
        cache[path] = p
    return cache[path]


def check_internal(source, link, errors):
    target, frag = urldefrag(link)
    dest = source if not target else (source.parent / unquote(target)).resolve()
    if dest.is_dir():
        dest = dest / "index.html"
    if not dest.is_file():
        errors.append(f"{source.relative_to(ROOT)}: file mancante -> {link}")
    elif frag and dest.suffix == ".html" and frag not in parse(dest).ids:
        errors.append(f"{source.relative_to(ROOT)}: ancora mancante -> {link}")


def check_external(url):
    """Ritorna None se il link risponde < 400, altrimenti la descrizione del problema."""
    problem = None
    for method in ("HEAD", "GET"):  # alcuni server rifiutano HEAD: si riprova con GET
        req = urllib.request.Request(url, method=method, headers={"User-Agent": "link-check"})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status < 400:
                    return None
                problem = f"HTTP {resp.status}"
        except urllib.error.HTTPError as e:
            problem = f"HTTP {e.code}"
        except Exception as e:  # timeout, DNS, TLS...
            problem = f"errore: {e}"
    return problem


def main():
    global ROOT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    BASE_PATH = "/vale-app/"  # prefisso di GitHub Pages (valeappsupport.github.io/vale-app/)
    ap.add_argument("--external", action="store_true", help="controlla anche i link http(s) esterni")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args()
    ROOT = args.root.resolve()

    errors, external = [], {}
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    for page in pages:
        for link in parse(page).links:
            if not link or link.startswith(SKIP_SCHEMES):
                continue
            if urlparse(link).scheme in ("http", "https"):
                external.setdefault(link, page.relative_to(ROOT))
            elif link.startswith("//") or urlparse(link).scheme:
                errors.append(f"{page.relative_to(ROOT)}: schema non gestito -> {link}")
            elif link.startswith(BASE_PATH):
                # percorso assoluto del sito pubblicato (usato da 404.html): si risolve dalla radice
                check_internal(ROOT / "index.html", link[len(BASE_PATH):], errors)
            else:
                check_internal(page, link, errors)
    # url(...) nei CSS (font)
    for css in ROOT.rglob("*.css"):
        for link in re.findall(r'url\(["\']?([^"\')]+)', css.read_text(encoding="utf-8")):
            if not (css.parent / link).is_file():
                errors.append(f"{css.relative_to(ROOT)}: file mancante -> {link}")

    print(f"Pagine: {len(pages)}, link esterni distinti: {len(external)}")
    for e in errors:
        print("ERRORE", e)
    print("Link interni:", "OK" if not errors else f"{len(errors)} errori")

    failed = 0
    if args.external:
        for url, page in sorted(external.items()):
            problem = check_external(url)
            if problem:
                failed += 1
                print(f"ESTERNO {problem}: {url} (in {page})")
        print("Link esterni:", "OK" if not failed else f"{failed} non raggiungibili")

    sys.exit(1 if errors or failed else 0)


if __name__ == "__main__":
    main()
