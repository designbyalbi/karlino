#!/usr/bin/env python3
"""Pobiera najnowsze wiadomości z https://karlino.pl/wiadomosci i zapisuje wiadomosci.json."""
import html, json, re, sys
from urllib.parse import urljoin
from urllib.request import Request, urlopen

BASE = "https://karlino.pl"
LIMIT = 12
OUT = "wiadomosci.json"

def get(url):
    req = Request(url, headers={"User-Agent": "KarlinoApp/1.0 (resident app)", "Accept-Language": "pl"})
    return urlopen(req, timeout=30).read().decode("utf-8", "replace")

def clean(s):
    s = re.sub(r"<(script|style).*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def meta(h, prop):
    p = re.escape(prop)
    m = (re.search(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']*)' % p, h, re.I)
         or re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']%s["\']' % p, h, re.I))
    return html.unescape(m.group(1)).strip() if m else ""

def parse_article(url, page):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
    title = clean(m.group(1)) if m else meta(page, "og:title")
    text = clean(page)
    d = re.search(r"\b\d{1,2}\.\d{2}\.\d{2,4}\b", text)
    k = re.search(r"Kategoria:\s*(\w+)", text)
    desc = meta(page, "og:description")
    if not desc:
        for p in re.findall(r"<p[^>]*>(.*?)</p>", page, re.S | re.I):
            c = clean(p)
            if len(c) > 40:
                desc = c
                break
    img = meta(page, "og:image")
    return {"tytul": title, "data": d.group(0) if d else "", "kategoria": k.group(1) if k else "",
            "tekst": desc[:300], "link": url, "obraz": urljoin(BASE, img) if img else ""}

def main():
    idx = get(BASE + "/wiadomosci")
    paths = []
    for m in re.finditer(r'href=["\'](?:https?://(?:www\.)?karlino\.pl)?(/wiadomosci/\d+/[^"\'#?\s]*)', idx):
        if m.group(1) not in paths:
            paths.append(m.group(1))
    items = []
    for p in paths[:LIMIT]:
        try:
            a = parse_article(BASE + p, get(BASE + p))
            if a["tytul"]:
                items.append(a)
        except Exception as e:
            print("pominięto", p, e, file=sys.stderr)
    if not items:
        print("Nie znaleziono wiadomości (zmieniła się strona?). Plik bez zmian.", file=sys.stderr)
        sys.exit(1)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print("Zapisano", len(items), "wiadomości")

if __name__ == "__main__":
    main()
