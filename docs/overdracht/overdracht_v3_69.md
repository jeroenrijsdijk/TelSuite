# Overdracht v3.69 — Lijst naar Excel: een echt Excel-bestand met een kaart

Jay: "De tijdstippen in de csv zijn nu geschreven als 14-11 15:51 - zonder
jaartal. Die moet er uiteraard wel bij.. En verder: zou je alle regels in de csv
kunnen nummeren vanaf 1 en de nummertjes van het wegvak op de juiste plek op een
kaart zetten? Kun je een excel schrijven met dat plaatje erin?" Op het voorstel
(eigen .xlsx-schrijver op JSZip, twee tabbladen): "csv vervalt. ondergrond grijs.
alle wegvakken 1 kleur maar wel herkenbaar als los wegvak, dus met een stip
ertussen".

## 1. Wat je ziet

- De knop heet **lijst naar Excel** en geeft `telrapport_lijst_<jjjjmmdd_uumm>.xlsx`.
  De CSV is vervallen.
- **Tabblad lijst**:
  - kolom `nr` vooraan (1, 2, 3, …);
  - de kop van een meting met het jaar: `14-11-2026 15:51 vrij`;
  - de koprij vet, vast bij scrollen, met een filter;
  - aantallen als getal, tekst als tekst, de kolommen op breedte.
- **Tabblad kaart**: in A1 de uitleg en de bronnen, daaronder het plaatje:
  - PDOK BRT-A grijs, iets lichter gemaakt;
  - de polygoon gestippeld (als die er is);
  - de straatblokken in één kleur (blauw, met een witte rand), met een stip op
    elk blokeinde. Een naad tussen twee OSM-wegen binnen één blok krijgt geen stip;
  - de terreinen als vlak;
  - per regel een wit rondje met het nummer, op het midden van het blok. Botst
    het met een eerder nummer, dan op 35%, 65%, 20% of 80% van het blok;
  - een schaalstok en de bron (*© Kadaster · wegen: © OpenStreetMap-bijdragers*).
- Komen de tegels niet (of maar voor een deel, buiten Nederland), dan toch het
  bestand, de kaart op wit, met een melding.
- De knop meldt de nieuwe stappen: *kaart tekenen*, *Excel-bestand maken*.

## 2. Code (`telrapport.html`)

- **`LIJST`**:
  - `metingen`: kop `dd-mm-jjjj uu:mm`;
  - `tabel`: kolom `nr`, en `T.plekken` naast `T.rijen`: `{soort:'blok', lijnen,
    midden}`, `{soort:'terrein', ringen, midden}` of `null`;
  - `csv` is weg.
- **`XLSX_LIJST`** (nieuw blok zonder DOM, tussen `/* ── Excel-bestand (v3.69)` en
  `/* ── einde Excel-bestand ── */`): `maak(JSZip, lijst, kaart)` geeft een
  JSZip-object:
  - de delen zijn `[Content_Types].xml`, de rels, `workbook.xml` (met
    `_xlnm._FilterDatabase`), `styles.xml` (normaal en vet) en
    `sheet1.xml`/`sheet2.xml`;
  - het plaatje: `drawings/drawing1.xml` (een `oneCellAnchor` vanaf rij 3,
    9525 EMU per beeldpunt) en `media/image1.png`;
  - tekst als `inlineStr` (geen sharedStrings); tekens die XML niet toestaat
    vallen weg.
- **`lijstKaart(T, gebied, ring)`** met `LIJST_KAART` (tegel-URL, maten, kleur,
  bron) en `lijstTegel(url)`:
  - een canvas in Web Mercator op het hoogste zoomniveau (≤ 19) waarop alles
    past in 1600 × 1200, minstens 900 × 650;
  - tegels met `crossOrigin='anonymous'` en 15 s time-out;
  - geeft `{png, w, h, zonderOndergrond, deels}`.
- **`lijstGebied()`** geeft ook de `ring` van de polygoon.
- **`lijstNaarExcel`**: na het rekenen `lijstKaart` en `XLSX_LIJST.maak`, dan
  `generateAsync` (DEFLATE, xlsx-mimetype).

## 3. Wat niet verandert

- Het rekenwerk per blok en vakje, het gebied (v3.68), `overpassFetch`.
- Geen ZIP-schema: de lijst is een export voor mensen.
- Geen nieuwe bibliotheek: JSZip 3.10.1 stond er al.

## 4. Privacy

Nieuw netwerkverkeer: alleen kaarttegels van PDOK voor het gebied. Dat staat
al in de privacyverklaring (kaarttegels: "het gebied dat je bekijkt"). Het
bestand wordt in de browser gemaakt.

## 5. Handleiding

*Lijst naar Excel*: twee tabbladen, het voorbeeld als tabel met `nr` en jaar,
de kop `dd-mm-jjjj uu:mm`, de kaart, en wat er gebeurt zonder ondergrond.

## 6. Tests

- **`functest_lijst.js` 37** (was 26):
  - de kop met jaar, de kolom `nr`, de plekken van een blok (midden) en een terrein;
  - het bestand (met jszip via `NODE_PATH`): alle delen, vet/vast/filter,
    getal/tekst, ontsnapte tekens, de tabbladen met het filterbereik, de maat
    van het plaatje in EMU, het plaatje zelf, en zonder kaart geen tekening.
- **`lijsttest.py` 38** (was 32):
  - het bestand wordt gelezen met `zipfile` en ElementTree (geen openpyxl op
    GitHub);
  - nieuw in A: `.xlsx`, `nr` 1…n, het tabblad kaart met het plaatje en de
    uitleg, tegels van PDOK grijs, en op het plaatje blauwe blokken en witte
    rondjes;
  - nieuw H: geen ondergrond, wel het bestand en een melding.
- **Lokaal, niet in de rig**:
  - op Jays vier tellingen: dezelfde regels als de proeflijst, met nummers en jaar;
  - het bestand opent in openpyxl en LibreOffice (beide tabbladen, het plaatje).
  - Echte PDOK-tegels konden hier niet: het netwerk van de bouwomgeving laat
    PDOK niet toe. **Na de merge controleren**: een lijst maken en kijken of de
    kaart een grijze ondergrond heeft (dan geeft PDOK de CORS-koppen die het
    canvas nodig heeft). Zo niet, dan de terugval: een witte kaart met een melding.

## 7. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `telrapport.html` | `LIJST` (jaar, `nr`, `plekken`, geen `csv`); `XLSX_LIJST`; `lijstKaart`, `lijstTegel`, `LIJST_KAART`; de knop |
| `traffic_counter_help.html` | *Lijst naar Excel*: het Excel-bestand en de kaart |
| `index.html` | versie v3.69 |
| `docs/superpowers/specs/2026-11-28-lijst-naar-excel-design.md` | de keuze voor .xlsx |
| `_archief/overpass_rig/functest_lijst.js`, `lijsttest.py` | zie §6 |
| `_archief/overpass_rig/valideer.py`, `README.md`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 8. Validatie

```
valideer.py           ALLES OK — de 3 verwachte bestanden
functest_lijst.js     37/37
lijsttest.py          38/38
volledige ronde lokaal: zie de PR
```
