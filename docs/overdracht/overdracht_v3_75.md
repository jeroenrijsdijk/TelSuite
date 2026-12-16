# Overdracht v3.75 — Veld-apps: terugval op oude tegels

Jay: "als ik tijdens een fietsparkeertelling geen netwerk kan ophalen, omdat
overpass bezet is, kun je dan terugvallen op het netwerk dat al in de cache
staat?" Op het voorstel (alleen bij volledige dekking, meteen na één mislukte
ronde, in alle vier de veld-apps): "Akkoord".

## 0. Hoe het was

De veld-apps lezen eerst de tegelcache, maar alleen tegels jonger dan 14 dagen
(`TEGEL_TTL_MS`) die de cirkel helemaal dekken. Anders Overpass. Lukte dat niet,
dan bleven ze het proberen; tot dan snapten tikken op een nieuw stuk niet. Tegels
van 14 tot 90 dagen stonden wel in de cache (pas na 90 dagen opgeruimd), maar
werden niet gebruikt.

## 1. Nu

- **Lukt Overpass niet**, dan leest de app de tegels tot `TEGEL_NOOD_MS` (90
  dagen, gelijk aan het opruimen) oud, en alleen als ze de cirkel helemaal dekken
  (dezelfde alles-of-niets-regel). Dan:
  - een server die vol zit (`OVP_LIMIET`): meteen, na dat ene verzoek;
  - beide servers een fout of geen antwoord: na één ronde (twee verzoeken), vóór
    de wachtrondes;
  - alle servers verouderd (`OVP_OUD`): ook.
  Eén keer per aanvraag; vindt hij niets, dan gaat het verder zoals het ging.
- **De statusregel** (parkeer-apps): *wegen uit cache, N dagen oud* (oranje; *van
  vandaag*, *1 dag oud*). Pocket heeft geen statusregel; de trace zegt
  `tegelcache_oud` en de bron `tegel_oud`.
- **Weer vers**: bij de volgende aanvraag (220 m verder, pocket 170 m) gewoon
  eerst de verse cache en Overpass; lukt dat, dan is de regel weer *wegen
  geladen*.

## 2. Code

- **Gedeeld blok `leesTegels`** (parkeertelling, fietsparkeren,
  capaciteitstelling, pocket): `TEGEL_NOOD_MS`, `leesNoodTegels(lat, lon, r)`,
  en `leesTegels(lat, lon, r, maxLeeftijdMs)` met `.oudste` op het resultaat (de
  oudste gebruikte tegel).
- **Gedeeld blok `fetch-discipline`** (de drie parkeer-apps):
  `roadFetchNood(lat, lon, anders)` met `_roadFetchNoodGeprobeerd` (teruggezet in
  `startRoadFetch`); in `fetchRoads` na de eerste ronde, bij `OVP_LIMIET` en bij
  `OVP_OUD`. `snap.netwerkUitCache` (de leeftijd), leeg gemaakt in
  `roadFetchGelukt`.
- **`setSnapBadge`** (de drie parkeer-apps, gelijk): de regel met de leeftijd.
- **Pocket**: `snapNoodTegels(lat, lon, fid, anders)` met `snap.noodFid`; in de
  catch van `snapFetchNetwork` na de eerste ronde, bij `OVP_LIMIET` en `OVP_OUD`.

## 3. Wat niet verandert

- De gewone houdbaarheid (14 dagen) en de volgorde: eerst verse cache, dan
  Overpass, pas dan oude tegels.
- Het gebied vooraf (planning-link), het opruimen (90 dagen), telreconstructie
  (eigen cache, 60 dagen), telplanning (v3.66).
- Geen schema: de ZIP is gelijk.

## 4. Handleiding

Bij het ophalen onderweg: *Als Overpass niet lukt (sinds v3.75)*. Bij *Gebied
klaarzetten*: wat er gebeurt als het niet lukte.

## 5. Tests

**Nieuw: `noodtest.py`, 18.** Tegels gezaaid met een gekozen leeftijd:
- **A.** Fietsparkeren, overbelast, 30 dagen: uit de cache na één verzoek; de
  regel; een tik snapt.
- **E.** Weer vers na verder lopen.
- **B.** Beide servers kapot: na één ronde.
- **C.** Geen terugval bij 100 dagen, bij een ontbrekende tegel, bij een lege cache.
- **D.** Verse tegels: geen verzoek, *wegen geladen*.
- **F.** Parkeertelling en capaciteitstelling: hetzelfde.
- **G.** Pocket: `tegelcache_oud`, `bron:tegel_oud`.

Ongewijzigd groen: functest_tegelcache 13, functest_gebied 22, functest 40,
gebiedtest 51, onderhoudtest 34, robuusttest 90, opruimtest 139.

## 6. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `parkeertelling.html`, `fietsparkeren.html`, `capaciteitstelling.html` | `leesTegels`, `fetch-discipline`, `setSnapBadge` |
| `pocket_count.html` | `leesTegels`, `snapNoodTegels`, `snapStartFetch`, `snapFetchNetwork` |
| `traffic_counter_help.html` | zie §4 |
| `index.html` | versie v3.75 |
| `_archief/overpass_rig/noodtest.py` | nieuw |
| `_archief/overpass_rig/valideer.py`, `README.md`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 7. Validatie

```
valideer.py           ALLES OK — de 6 verwachte bestanden; leesTegels en fetch-discipline byte-gelijk
noodtest.py           18/18
volledige ronde: zie de PR
```
