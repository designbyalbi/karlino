KARLINO – APLIKACJA WEB

Zawartość:
  index.html          aplikacja (mapa OpenStreetMap, wiadomości, gazeta z czytnikiem PDF)
  wiadomosci.json     lista wiadomości (tytul, data, tekst, link)
  gazeta/lista.json   lista numerów gazety (tytul, data, opis, plik, zrodlo)
  gazeta/*.pdf        pliki PDF numerów

HOSTING: wgraj cały folder na GitHub Pages, Netlify (przeciągnij folder) lub zwykły serwer.
Aplikacja musi działać z adresu http(s), nie z pliku otwieranego z dysku.

DODANIE NUMERU: wrzuć PDF do gazeta/ i dopisz wpis w gazeta/lista.json.
PIERWSZY KROK: pobierz numer z czerwca 2020 z adresu w polu zrodlo i zapisz jako gazeta/wiesci-2020-06.pdf.
PUNKTY NA MAPIE: tablica P w index.html. Współrzędne są przybliżone, popraw je.
Czytnik PDF używa biblioteki pdf.js z cdnjs, mapa używa Leaflet i kafelków OpenStreetMap.

AUTOMATYCZNE WIADOMOŚCI (bez ingerencji)
1. Załóż repozytorium na GitHub i wgraj cały folder (razem z ukrytym folderem .github).
2. Włącz GitHub Pages (Settings > Pages > branch main).
3. Zakładka Actions > "Aktualizuj wiadomości" > Run workflow (pierwszy test). Potem robi się to samo co godzinę.
Skrypt scripts/pobierz_wiadomosci.py pobiera listę z https://karlino.pl/wiadomosci i zapisuje wiadomosci.json.
Jeśli gmina zmieni stronę i skrypt nic nie znajdzie, plik zostaje bez zmian, a Actions pokaże błąd.
GitHub może wyłączyć harmonogram po 60 dniach bez aktywności w repozytorium. Włącz go wtedy ręcznie.

MIEJSCA NA MAPIE
Tablica P w index.html zawiera wszystkie punkty: nazwa (n), kategoria (c), współrzędne (ll), adres (a), telefon (t), godziny (h), strona (w), opis (d).
Punkty bez ll, ale z polem q, są ustawiane na mapie z adresu przy otwarciu (geokoder Nominatim).
Współrzędne, telefony i godziny sklepów i firm pochodzą z Map Google (stan 4.12.2026) – sprawdź je przed publikacją i zaktualizuj w razie zmian.
Schrony, miejsce przejścia króla, Kanał Młyński i Stary Kolejowy Szlak mają pozycje przykładowe lub orientacyjne.
Zsuwanie kart w dół (gest) zamyka kartę miejsca i panele.
