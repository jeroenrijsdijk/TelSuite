# Overdracht v3.71 — Teksten na de handmatige aanpassingen

Jay paste `over.html` (29 november) en `privacy.html` (13 december) zelf aan, op
GitHub. Wat daarbij opviel: "Herstel alles dat je aangeeft maar in 3.71".

## 1. `over.html`

- **Een niet gesloten `<p>`.** De alinea "Elke telling wordt met GPS … werkt met
  de ingepakte .zip." kreeg zijn `</p>`. Daardoor was *valideer en functests* bij
  de commit van 29 november rood (tagbalans).
- **Stap 3 stond er twee keer.** Jays nieuwe "Stap 3 — Presentatie in Telrapport
  en Passanten" blijft, met de alinea over de lijst naar Excel uit de oude erin;
  de oude "Stap 3 — Presentatie in Telrapport" is weg. De verzamel-ZIP-alinea is
  die van Jay (zonder "Bewaar je eigen tel-ZIP's er wel gewoon naast …").
- "Geopackage" → "GeoPackage", zoals elders.

## 2. `privacy.html`

- Nederlands, drie verbeteringen in Jays tekst:
  - "Een gebied dat 90 dagen niet opnieuw is opgehaald, **wordt** door de apps
    opgeruimd" (was *worden*);
  - "**Teller.**" met een punt, zoals de andere punten;
  - "maar **de cache** laat wel zien in welke gebieden je hebt geteld" (was *de
    opvraging*: dit punt gaat over wat op je toestel staat; het ophalen staat bij
    *Naar andere diensten*).
- Engels, gelijk met Jays Nederlandse tekst:
  - Archief: twee bestanden in de map, "with place and time"; zonder "The ZIPs
    and their contents are not sent anywhere";
  - Sharing a ZIP: "the location of your home", "at a random distance from
    home", zonder de zin over de regel onder de bewaarknop;
  - Other services: zonder de zin over de lettertypen;
  - On the telonline.org server: alleen de serverlogs (volgens het beleid van de
    hostingprovider) en de teller; de planningen zijn eruit, zoals in het
    Nederlands.
- Laatst bijgewerkt: 13 december 2026.

## 3. `about.html`

Gelijk met Jays `over.html` van 29 november:
- zonder "The tools are just as suitable for regular, structured counts";
- "in government and at consultancies";
- "The GPS … <i>snaps</i>";
- View: "save it as a collection ZIP or a GeoPackage, or make a PDF of the count";
- QGIS "with a Python script";
- in stap 1 een eigen alinea voor het archief, en "the whole package works with
  the zipped file";
- de twee kopjes van de veldapps als `<h4>`;
- in stap 2 "most likely walked" en "a better map";
- stap 3 "and Passanten", met de zin over Passanten, en zonder de zin over de
  eigen ZIP's naast de verzameling.

## 4. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `over.html` | zie §1 |
| `privacy.html` | zie §2 |
| `about.html` | zie §3 |
| `index.html` | versie v3.71 |
| `_archief/overpass_rig/valideer.py`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 5. Validatie

```
valideer.py           ALLES OK — de 4 verwachte bestanden; tagbalans over.html hersteld
volledige ronde lokaal: zie de PR
```
