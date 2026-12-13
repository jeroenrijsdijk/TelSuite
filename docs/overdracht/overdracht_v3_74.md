# Overdracht v3.74 — Vier Engelse pagina's (vindbaarheid) en llms.txt

Jay: "engelstalige gebruikers maar ook vindbaarheid"; "google en chatgpt zijn
mijn belangrijkste bronnen"; "doe deze 4 pagina's, dan kijken we een paar weken
hoe ze het online doen". Ontwerp:
`docs/superpowers/specs/2026-12-13-engelse-paginas-design.md`.

## 1. Nieuw

| pagina | over |
|---|---|
| `parking-survey.html` | parkeerbezetting (Parkeertelling, pocket parkeren), capaciteit, bezettingsgraad, de Excel-lijst |
| `traffic-counting.html` | verkeer tellen: Static (vast punt) en pocket (Transect, Simpel) |
| `footfall-counting.html` | passanten in een winkelstraat: pocket Winkelstraat en Passanten (moving observer, ijking, nauwkeurigheid, dagcurve) |
| `bike-parking-survey.html` | fietsparkeren |
| `llms.txt` | een Engelse samenvatting voor AI-zoekers (llmstxt.org), met links naar de gidsen, de referentie en de apps |

Elke pagina: wat je meet, hoe het werkt, wat je krijgt, *The words on the
buttons* (de Nederlandse knoppen vertaald), *Questions* (FAQ), *More guides*.
JSON-LD: `WebPage` over de `WebApplication` `#app` (gratis) en een `FAQPage` met
dezelfde vragen als op de pagina. Kale stijl; in `KAAL` van valideer.py.

De vragen over gratis, telefoon, offline, gegevens en de Nederlandse schermen
zijn op alle vier gelijk (`GEMEEN` in het maakscript, buiten de repo); de
antwoorden volgen privacy.html (alleen een vingerafdruk voor de teller).

## 2. Gewijzigd

- `index.html`: onder Help en Privacy een regel *Guides in English* met de
  vier links (`guidesLabel` in beide talen, CSS `.help-link span`); versie v3.74.
- `about.html`: *Guides per kind of count* boven *In short*.
- `sitemap.xml`: de vier pagina's.

## 3. Wat niet verandert

De tools, het ZIP-schema, de handleiding.

## 4. Na de merge

Jay kijkt een paar weken hoe ze het doen. Handig daarbij:
- Google Search Console: de sitemap opnieuw indienen, en de vier adressen laten
  indexeren;
- Bing Webmaster Tools (ChatGPT zoekt via Bing): de sitemap toevoegen;
- in ChatGPT vragen als "free app for a parking occupancy survey".

## 5. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `parking-survey.html`, `traffic-counting.html`, `footfall-counting.html`, `bike-parking-survey.html`, `llms.txt` | nieuw |
| `index.html`, `about.html`, `sitemap.xml` | zie §2 |
| `docs/superpowers/specs/2026-12-13-engelse-paginas-design.md` | nieuw |
| `_archief/overpass_rig/valideer.py`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt (`KAAL`, `VERWACHT_GEWIJZIGD`) |

## 6. Validatie

```
valideer.py           ALLES OK — de 6 verwachte bestanden; vier nieuwe pagina's kaal, metadata OK
volledige ronde: zie de PR
```
