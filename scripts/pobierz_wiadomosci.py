#!/usr/bin/env python3
"""Pobiera najnowsze wiadomości z https://karlino.pl/wiadomosci i zapisuje wiadomosci.json."""
import html, json, re, sys
from urllib.parse import urljoin
from urllib.request import Request, urlopen

BASE = "https://karlino.pl"
LIMIT = 16
OUT = "wiadomosci.json"
BAD = {"", "Gmina Karlino", "Lista wiadomości", "Wiadomości"}
DATE = r"\b\d{1,2}\.\d{1,2}\.\d{4}\b"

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

def pick_title(page, fallback):
    cands = [meta(page, "og:title")]
    m = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
    if m:
        cands.append(clean(m.group(1)).split(" | ")[0].strip())
    for tag in ("h1", "h2"):
        cands += [clean(x) for x in re.findall(r"<%s[^>]*>(.*?)</%s>" % (tag, tag), page, re.S | re.I)]
    for c in cands:
        if c and c not in BAD:
            return c
    return fallback

def main():
    idx = get(BASE + "/wiadomosci")
    link_re = r'<a[^>]+href=["\'](?:https?://(?:www\.)?karlino\.pl)?(/wiadomosci/(\d+)/[^"\'#?\s]*)["\'][^>]*>(.*?)</a>'
    found = {}
    for m in re.finditer(link_re, idx, re.S | re.I):
        path, nid, txt = m.group(1), m.group(2), clean(m.group(3))
        f = found.setdefault(path, {"id": nid, "txt": "", "date": "", "kat": ""})
        if len(txt) > len(f["txt"]):
            f["txt"] = txt
        tail = idx[m.end():m.end() + 800]
        if not f["date"]:
            d = re.search(DATE, clean(tail))
            f["date"] = d.group(0) if d else ""
        if not f["kat"]:
            k = re.search(r'kategoria/\d+/[^"\']*["\'][^>]*>([^<]+)<', tail)
            f["kat"] = clean(k.group(1)) if k else ""
    items = []
    for path, f in list(found.items())[:LIMIT]:
        try:
            page = get(BASE + path)
        except Exception as e:
            print("pominięto", path, e, file=sys.stderr)
            continue
        title = pick_title(page, f["txt"])
        img = re.search(r'https://cms-v2-files\.idcom-jst\.pl/sites/\d+/wiadomosci/%s/fotos/[^"\'\s)<>]+' % f["id"], idx + page)
        desc = meta(page, "og:description")
        if desc in BAD or desc == title:
            desc = ""
        if not desc:
            for p in re.findall(r"<p[^>]*>(.*?)</p>", page, re.S | re.I):
                c = clean(p)
                if len(c) > 40:
                    desc = c
                    break
        k = re.search(r"Kategoria:\s*(\w+)", clean(page))
        items.append({"tytul": title, "data": f["date"], "kategoria": f["kat"] or (k.group(1) if k else ""),
                      "tekst": desc[:300], "link": BASE + path, "obraz": img.group(0) if img else ""})
    items = [i for i in items if i["tytul"]]
    if not items:
        print("Nie znaleziono wiadomości (zmieniła się strona?). Plik bez zmian.", file=sys.stderr)
        sys.exit(1)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print("Zapisano", len(items), "wiadomości")

if __name__ == "__main__":
    main()
