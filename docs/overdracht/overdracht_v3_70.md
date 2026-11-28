# Overdracht v3.70 — Documentatie bij lijst naar Excel

Jay, na v3.69: "perfect zo. Alle tellingen doen nu mee, of ze nou compleet buurt
tellen of alleen een stukje. Werk je de documentatie ook even bij, de
handleiding bijvoorbeeld?"

Alleen documentatie; de code verandert niet.

## 1. Handleiding (`traffic_counter_help.html`)

- **Wat doet het telrapport?**: wat je meeneemt, onder *Kaart*: verzamel-ZIP,
  GeoPackage en lijst naar Excel, en het A4 van een pocket-telling.
- **Lijst naar Excel**:
  - nieuw punt *Volledige en gedeeltelijke tellingen door elkaar*: elke
    parkeertelling die aan staat doet mee; een meting heeft alleen getallen
    waar ze telde, anders `—`; pocket en parkeertelling mogen door elkaar;
  - nieuw *Zo werk je*: de stappen van ZIP's laden tot de bezetting in Excel.
- **Kaartopties**: wat er nu in *Weergave* (polygoon, ook het gebied voor de
  lijst) en *Kaart* (de knoppen om te bewaren) staat. Er stond nog "de
  capaciteitscontouren-toggle en vier basemap-keuzes".

## 2. Over telonline (`over.html`, `about.html`)

- *In het kort*, Bekijken: ook de lijst per straatblok naar Excel.
- *Stap 3*: een alinea over de lijst naar Excel, met hele en halve rondes door
  elkaar.

## 3. Ontwikkelaars (`docs/ONTWIKKELEN.md`, `README.md`)

- **`ONTWIKKELEN.md`**:
  - telrapport in de bestandstabel: de drie manieren om te bewaren, met
    `LIJST`, `XLSX_LIJST` en `lijstKaart`;
  - kaarttegels: PDOK grijs ook op een canvas (`crossOrigin`, terugval op wit);
  - conventies: *Exports voor mensen* (GeoPackage, lijst naar Excel) vallen
    buiten het schema voor KNIME.
- **`README.md`**: de lijst naar Excel in de beschrijving van telrapport.

## 4. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `traffic_counter_help.html` | zie §1 |
| `over.html`, `about.html` | zie §2 |
| `README.md`, `docs/ONTWIKKELEN.md` | zie §3 |
| `index.html` | versie v3.70 |
| `_archief/overpass_rig/valideer.py`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 5. Validatie

```
valideer.py           ALLES OK — de 4 verwachte bestanden; kaal stijlblok gelijk
volledige ronde lokaal: zie de PR
```
