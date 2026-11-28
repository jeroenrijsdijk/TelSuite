# Overdracht v3.67 — Telrapport: lijst naar Excel

Jay, over de professional die meerdere tellingen doet en zelf analyseert: "Laten
we eens verkennen of we een telling naar tekst kunnen omzetten. Dat wil zeggen:
na selectie van een gebied, maak daarvan een lijst: straatnaam, wegvak tussen
straat1 en straat2, en daarvan de getelde vrije en bezette plaatsen, per meting
naast elkaar." En: "Die lijst moet naar excel." Na een proeflijst op vier echte
pocket-tellingen (buiten de repo): "rapporteer wel dat ik de straat bezocht heb,
maar zet er dan 'bezocht, niet geteld' bij. de tabel is accoord. ga".

Ontwerp: `docs/superpowers/specs/2026-11-28-lijst-naar-excel-design.md`.

## 1. Wat je ziet

Onder *Kaart*, onder de GeoPackage-knop: **lijst naar Excel (CSV)**. Het bestand
`telrapport_lijst_<jjjjmmdd_uumm>.csv`:

```
straat;tussen;en;lengte_m;01-10 21:30 vrij;01-10 21:30 bezet;02-10 11:00 vrij;02-10 11:00 bezet
Lindelaan;Beukenstraat;Eikenweg;80;2;31;7;26
Lindelaan;Eikenweg;eind;140;bezocht, niet geteld;;3;12
Parkeerterrein (3 vlakken) bij Eikenweg;;;;14;40;—;—
```

- **Het gebied** is het kaartbeeld. Mee doen de parkeertellingen die aan staan
  (pocket in de modus parkeren, of met alleen leeg/bezet; de parkeertelling),
  met hun tikken binnen het beeld.
- **Een regel per straatblok**: de OSM-naam tussen twee kruisingen met een
  autoweg met een andere naam; paden en inritten knippen niet; "eind" waar de
  straat ophoudt. Daarna de terreinen, dan "(niet ingedeeld: …)".
- **Een meting**: een telling, of tellingen op dezelfde dag binnen 30 min na
  elkaar. Kop `dd-mm uu:mm` van het begin.
- **Vrij** = `leeg`; **bezet** = de rest (`bezet`; `goed`, `fout`, `spec`).
- **Een vakje**: de aantallen; `bezocht, niet geteld` (en bezet leeg) als het
  midden van een gelopen stuk zonder tik in het blok ligt; `—` niet gelopen. Een
  blok zonder tik en zonder bezoek staat er niet in.
- Tijdens het werk zegt de knop wat hij doet ("lijst: straatnamen ophalen…",
  de voortgang van Overpass, "lijst: rekenen…").
- **Overpass faalt**: de lijst toch, met een melding. Een dwarsstraat die alleen
  Overpass kende valt weg (het blok wordt langer), een zonder naam wordt "?";
  geen terreinregels.
- Geen parkeertelling met tikken in beeld: een melding, geen bestand.

## 2. Code (`telrapport.html`)

- **Rekenblok `LIJST`** (zonder DOM, tussen `/* ── Lijst naar Excel (v3.67)` en
  `/* ── einde lijst naar Excel ── */`, vóór *origineel versus reconstructie*):
  - `blokken(wegen, namen)`: knooppunten op 6 decimalen; een kruising is een
    gedeeld punt met een autoweg (`AUTO`) met een andere naam; stukken van
    dezelfde straat aan elkaar via union-find over eindpunten die geen kruising
    zijn. Geeft de blokken, `blokVan(w, s)` en `lijn(b)`;
  - `metingen(tellingen)`: `MAX_GAT_S` 1800;
  - `ontdubbel(tikken)`: doorgangen (zelfde telling, ≤ `DOOR_S` 60 s,
    ≤ `DOOR_M` 25 m); paren uit verschillende doorgangen ≤ `DUBBEL_M` 5 m, één
    op één, kortste eerst; de latere valt weg;
  - `terreinen(vlakken, wegen, namen, B)`: groepen per dichtstbijzijnd wegvak
    (`WEGVAK` = `AUTO` + service, ≤ `GRENS_M` 25 m), naam "Parkeerterrein
    (OSM id)" of "(n vlakken)" + " bij <straat>";
  - `plaats(tik, …)`: in een vlak → terrein, behalve `street_side` langs een
    straat met naam; op een weg zonder naam ≤ `BIJ_VLAK_M` 5 m van een vlak →
    terrein; een straat met naam → blok (projectie); anders niet ingedeeld;
  - `tabel({metingen, tikken, gelopen, wegen, namen, vlakken})` en `csv(T)`
    (BOM, `;`, CRLF, aanhalingstekens bij `;"\r\n`).
- **De knop**: `lijstIsParkeren`, `lijstInvoer(bounds)`, `lijstOsm(bounds,
  voortgang)`, `lijstNaarExcel()`; hulpjes `lijstTijd`, `lijstLengte`,
  `lijstMidden`.
  - Wegen: `heleWeg(wid)` voor elke weg in `wayData` binnen het beeld plus de
    helft (pocket heeft geen `wegGeometrie`; zijn stukken worden aan elkaar
    geplakt).
  - Gelopen: `visitData` (pocket, `_bezocht.csv`) en `nulStukken` (fiets en
    auto). Het midden van een stuk langs de hele weg: de lengtes van de stukken
    ervoor plus de helft (`lijstMidden`), anders gelijke stukken.
  - Namen: `osmName` en de straat uit de telregels, dan Overpass:
    `(way["highway"]["name"](bbox);way["amenity"="parking"](bbox););out tags geom;`
    met `maxsize` 64 MiB over het beeld plus 20%, via het gedeelde
    `overpassFetch` (ongewijzigd).
- **`telData` van pocket** krijgt `t`, `glat`, `glon` (het tijdstip en de
  gps-plek van de tik), additief, voor de doorgangen en de terreinen.

## 3. Wat niet verandert

- Geen ZIP, geen schema: de lijst is een export voor mensen, geen KNIME-invoer.
- `overpassFetch` en de andere gedeelde blokken: byte-gelijk.
- De wegencache van de telapps wordt niet gelezen (staat in het ontwerp als
  bouwkeuze; kan later).

## 4. Handleiding

Telrapport: *Lijst naar Excel (sinds v3.67)*, met een voorbeeld met verzonnen
straten, de regels per kolom en vakje, en wat er gebeurt als Overpass faalt.
In de inhoud.

## 5. Tests

- **Nieuw: `functest_lijst.js`, 24.** Het rekenblok in node op een gemaakt net:
  blokken (een pad knipt niet, het vervolg met dezelfde naam plakt aan, "?"),
  metingen, ontdubbelen, terreinen en plaatsen, de vakjes en het bestand.
- **Nieuw: `lijsttest.py`, 22.** Drie pocket-tellingen en een parkeertelling op
  een gemaakt net, met een nep-Overpass:
  - **A.** De lijst: kop, rijen, ontdubbeld, terrein, buiten beeld niet mee,
    één Overpass-vraag, de knop terug;
  - **B.** een telling uit: die meting weg;
  - **C.** Overpass faalt: bestand plus melding, het blok tot het eind;
  - **D.** niets in beeld: melding, geen vraag;
  - **E.** met de parkeertelling: een derde meting, de niet gesnapte tik niet.
- Op Jays vier tellingen (buiten de repo) geeft de knop dezelfde straatregels
  als de goedgekeurde proeflijst.

## 6. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `telrapport.html` | het blok `LIJST`, de knop en `lijstNaarExcel`; `t`, `glat`, `glon` in `telData` van pocket |
| `traffic_counter_help.html` | *Lijst naar Excel (sinds v3.67)* |
| `index.html` | versie v3.67 |
| `docs/superpowers/specs/2026-11-28-lijst-naar-excel-design.md` | nieuw: het ontwerp |
| `_archief/overpass_rig/functest_lijst.js`, `lijsttest.py` | nieuw |
| `_archief/overpass_rig/valideer.py`, `README.md`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 7. Validatie

```
valideer.py           ALLES OK — de 3 verwachte bestanden
functest_lijst.js     24/24
lijsttest.py          22/22
volledige ronde lokaal: zie de PR
```
