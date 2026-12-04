#!/usr/bin/env python3
"""Pobiera listę numerów „Wieści z Karlina” z https://karlino.pl/WIESCI_z_Karlina,
ściąga najnowsze PDF-y do folderu gazeta/ i zapisuje gazeta/lista.json."""
import html, json, os, re, sys
from urllib.parse import urljoin
from urllib.request import Request, urlopen

PAGE = "https://karlino.pl/WIESCI_z_Karlina"
DIR = "gazeta"
LISTA = os.path.join(DIR, "lista.json")
MAX_DOWNLOAD = int(os.environ.get("MAX_DOWNLOAD", "6"))  # ile najnowszych numerów ściągać
MAX_BYTES = 95 * 1024 * 1024  # limit GitHuba to 100 MB na plik

def req(url):
    return Request(url, headers={"User-Agent": "KarlinoApp/1.0 (resident app)", "Accept-Language": "pl"})

def get(url):
    return urlopen(req(url), timeout=30).read().decode("utf-8", "replace")

def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def parse(page):
    items, seen = [], set()
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+\.pdf)["\'][^>]*>(.*?)</a>', page, re.S | re.I):
        url = urljoin(PAGE, html.unescape(m.group(1)))
        n = re.search(r"Nr\s*([\d_]+)\s*/\s*(\d{4})", clean(m.group(2)))
        if not n or url in seen:
            continue
        seen.add(url)
        items.append({"rok": int(n.group(2)), "nr": n.group(1).replace("_", "-"), "zrodlo": url})
    items.sort(key=lambda i: (i["rok"], int(re.match(r"\d+", i["nr"]).group(0))), reverse=True)
    return items

def download(url, path):
    data = b""
    with urlopen(req(url), timeout=120) as r:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            data += chunk
            if len(data) > MAX_BYTES:
                raise ValueError("plik większy niż 95 MB")
    if not data.startswith(b"%PDF"):
        raise ValueError("to nie jest PDF")
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)

def main():
    items = parse(get(PAGE))
    if not items:
        print("Nie znaleziono numerów gazety (zmieniła się strona?). Plik bez zmian.", file=sys.stderr)
        sys.exit(1)
    os.makedirs(DIR, exist_ok=True)
    keep = []
    if os.path.exists(LISTA):
        try:
            keep = [e for e in json.load(open(LISTA, encoding="utf-8")) if e.get("reczny")]
        except Exception:
            pass
    out = []
    for i, it in enumerate(items):
        path = os.path.join(DIR, "wiesci-%d-%s.pdf" % (it["rok"], it["nr"].zfill(2)))
        if not os.path.exists(path) and i < MAX_DOWNLOAD:
            try:
                download(it["zrodlo"], path)
                print("pobrano", path)
            except Exception as e:
                print("nie pobrano", it["zrodlo"], e, file=sys.stderr)
        out.append({"tytul": "Wieści z Karlina – nr %s/%d" % (it["nr"], it["rok"]), "data": str(it["rok"]),
                    "opis": "Numer %s z %d r." % (it["nr"], it["rok"]),
                    "plik": path.replace(os.sep, "/") if os.path.exists(path) else "", "zrodlo": it["zrodlo"]})
    with open(LISTA, "w", encoding="utf-8") as f:
        json.dump(out + keep, f, ensure_ascii=False, indent=2)
    print("Zapisano", len(out), "numerów")

if __name__ == "__main__":
    main()
