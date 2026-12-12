#!/usr/bin/env python3
"""Pobiera ścieżki rowerowe wokół Karlina z OpenStreetMap (Overpass) i zapisuje sciezki.json."""
import json, sys, time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BBOX = "53.98,15.74,54.11,16.0"
QUERY = ('[out:json][timeout:60];relation["route"="bicycle"](%s)->.r;'
         '(way["highway"="cycleway"](%s);way["highway"~"^(path|track|footway)$"]["bicycle"="designated"](%s);way(r.r)(%s););out geom;') % ((BBOX,) * 4)
MIRRORS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
           "https://overpass.openstreetmap.fr/api/interpreter"]

def fetch(url):
    data = urlencode({"data": QUERY}).encode()
    req = Request(url, data=data, headers={"User-Agent": "KarlinoApp/1.0 (resident app)"})
    return json.loads(urlopen(req, timeout=120).read().decode("utf-8"))

def main():
    for url in MIRRORS:
        try:
            j = fetch(url)
            lines = [[[round(p["lat"], 5), round(p["lon"], 5)] for p in e["geometry"]]
                     for e in j.get("elements", []) if e.get("geometry")]
            if lines:
                with open("sciezki.json", "w", encoding="utf-8") as f:
                    json.dump({"t": int(time.time()), "d": lines}, f, separators=(",", ":"))
                print("Zapisano", len(lines), "odcinków z", url)
                return
        except Exception as e:
            print("błąd", url, e, file=sys.stderr)
    print("Nie udało się pobrać ścieżek. Plik bez zmian.", file=sys.stderr)
    sys.exit(1)

if __name__ == "__main__":
    main()
