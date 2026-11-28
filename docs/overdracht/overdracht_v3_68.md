# Overdracht v3.68 — Lijst naar Excel: de polygoon, en laten zien dat hij bezig is

Twee wensen van Jay na v3.67:
- "tussen het klikken op de knop maak excel en het ophalen van het netwerk blijft
  het te lang stil. Enige feedback van activiteit is fijn."
- "je hoeft ook alleen maar de wegvakken binnen het polygon in de csv te
  rapporteren."

## 1. Wat je ziet

- **Bezig.** Meteen na de klik: *⏳ lijst: tellingen verzamelen…*, daarna
  *straatnamen ophalen*, de stappen van Overpass (*straatnamen: verbinden met
  overpass-api.de*, *server zit vol, wachten (30s)*) en *rekenen*. Vanaf de eerste
  seconde loopt er een klok achter (*… 4 s*). Het bolletje van de knop pulseert
  (niet bij *verminder beweging*). De knop staat uit tot hij klaar is, dus een
  tweede klik doet niets.
- **Het gebied** is de getekende polygoon (knop *polygoon*), anders het
  kaartbeeld, zoals in v3.67:
  - een straatblok doet mee als zijn **midden** in het gebied ligt, en dan heel,
    met al zijn tikken, ook die buiten de rand. Zo hangen de aantallen niet af
    van waar je de rand precies trekt;
  - een terrein als het midden van zijn vlakken erin ligt;
  - "(niet ingedeeld)" alleen de tikken in het gebied;
  - een meting zonder iets in het gebied krijgt geen kolommen.
- Terug naar het kaartbeeld: *polygoon* aanklikken en Esc (dat wist de
  polygoon; zo werkte het al).

## 2. Code (`telrapport.html`)

- **`LIJST.tabel`**: optioneel `invoer.gebied(lat, lon)`, met nieuw `midden(lijnen)`
  (het punt halverwege de lijnen van een blok). Daarna de rijen in `mee`, en de
  metingen met iets in `mee` (`houd`); de kop volgt `houd`. Zonder `gebied` alles
  zoals v3.67.
- **`lijstGebied()`**: `polyShape` (als hij op de kaart staat, via
  `pointInPolygon`) of `map.getBounds()`.
- **Ruimer ophalen**, met `lijstRuimer(bounds, meter)`, zodat een blok met zijn
  midden in het gebied heel meedoet, met zijn dwarsstraten:
  - tikken `LIJST_RUIM_TIK_M` = 300 m;
  - wegen `LIJST_RUIM_WEG_M` = 800 m (was `pad(0.5)`);
  - Overpass `LIJST_RUIM_OSM_M` = 500 m (was `pad(0.2)`).
- **Bezig**: `lijstBezig(knop)` (`zet(wat)`, `klaar()`, een klok met
  `setInterval`, `disabled`, cursor `progress`, klasse `bezig`) en `lijstAdem()`
  (een frame tekenen voor het rekenwerk). CSS `.dot-btn.bezig .dot` met
  `@keyframes dotPuls`, en `prefers-reduced-motion`.

## 3. Wat niet verandert

Het bestand, de kolommen, de regels per blok en vakje, `overpassFetch` en de
polygoon-samenvatting.

## 4. Handleiding

*Lijst naar Excel*: het gebied (polygoon, anders kaartbeeld; heel blok op zijn
midden; terug met Esc) en de bezig-melding.

## 5. Tests

- **`functest_lijst.js` 26** (was 24): met een gebied alleen het blok met zijn
  midden erin, heel; een meting zonder iets erin valt weg.
- **`lijsttest.py` 32** (was 22):
  - **F.** Bezig: meteen de tekst, de knop uit en het bolletje aan; tijdens een
    trage Overpass de stap en de klok; een tweede klik geeft geen tweede vraag;
    daarna de knop terug;
  - **G.** De polygoon: één blok heel (ook tikken buiten de rand), twee blokken
    zonder Tweede–eind en terrein, een meting die wegvalt, een lege polygoon met
    een melding.
- Op Jays vier tellingen (buiten de repo), in het kaartbeeld: dezelfde lijst als
  in v3.67.

## 6. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `telrapport.html` | `LIJST.tabel` met `gebied` en `midden`; `lijstGebied`, `lijstRuimer`, `lijstBezig`, `lijstAdem`; CSS `bezig` |
| `traffic_counter_help.html` | het gebied en de bezig-melding |
| `index.html` | versie v3.68 |
| `docs/superpowers/specs/2026-11-28-lijst-naar-excel-design.md` | het gebied |
| `_archief/overpass_rig/functest_lijst.js`, `lijsttest.py` | zie §5 |
| `_archief/overpass_rig/valideer.py`, `README.md`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 7. Validatie

```
valideer.py           ALLES OK — de 3 verwachte bestanden
functest_lijst.js     26/26
lijsttest.py          32/32
volledige ronde lokaal: zie de PR
```
