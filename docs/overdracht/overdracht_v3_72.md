# Overdracht v3.72 — Telreconstructie: weging naar tijd (testversie)

Jay, met een schermafdruk en hto (13 december): "Hier gaat de telreconstructie de
fout in". Op het voorstel: "zou je keuze 1 kunnen bouwen in een aparte versie,
zodat ik eerst kan testen? Als het goed is, promoveren we de nieuwe versie tot
standaard".

## 0. Wat er misging

De reconstructie zet GPS-punten én tikken samen in één Viterbi-pad; elke tik is
een meting met dezelfde weging als een GPS-punt. Bij hto tikte Jay vier keer binnen
twee seconden (tik 44–47). Zijn GPS lag daar 6 m ten noorden van het voetpad, en
precies (0,3 m) op een kruisende schuine straat. Vier metingen "schuine straat"
woog zwaarder dan twee keer van weg wisselen (voetpad → schuine straat →
Zuidpassage). Met alleen de GPS-punten kiest de matcher het voetpad. Nagerekend
met de matcher van de pagina op de ZIP van hto.

De oorzaak: de matcher neemt aan dat metingen onafhankelijk zijn, maar een
GPS-fout duurt een paar seconden. Snel tikken telt dezelfde fout dan meer keer.

## 1. De testversie

`telreconstructie.html?weging=tijd`. Zonder die parameter verandert er niets.

- **Weging naar tijd**: een meting (GPS-punt of tik) telt naar de tijd die hij
  beslaat: w = (halve afstand tot de buren in tijd) / `WEGING_TAU_S` (3 s), tussen
  `WEGING_MIN` (0,2) en 1. Een GPS-punt om de 3 à 4 s telt vol; vier tikken binnen
  twee seconden samen ongeveer als één.
- Uitgevoerd als een grotere onzekerheid, `acc = max(SIG_MIN, acc) / √w`, want de
  emissie is ½(d/σ)². De matcher zelf (`MATCHER`) is ongewijzigd. Een voorkeur
  voor een wegtype (auto, fiets) weegt dus niet mee met w; bij pocket is die
  neutraal.
- Te zien aan: een oranje regel onder de kop ("Testversie: weging naar tijd
  (v3.72) …", met een link naar de gewone versie), "weging naar tijd (test)" in de
  stappen, `WEGING=tijd TAU=3 MIN=0.2` achter de matcher in
  `_reconstructie_log.csv`, en "test: weging naar tijd" onder het kaartplaatje.
- **Geen schemawijziging**: alleen de waarde van de bestaande sleutel `matcher`
  in de log verandert.
- `RECON_VERSIE` is `v3.72` (valideer.py eist het, omdat het bestand veranderde),
  ook voor de gewone versie, die verder hetzelfde rekent als v3.45.

## 2. Uitkomst op 15 gereconstrueerde tellingen (1823 tikken)

Buiten de repo, met de code van de pagina. 12 tikken anders:
- **hto 44–47**: van de schuine straat naar het voetpad (44, 45) en de Zuidpassage
  (46, 47). Dat was de fout.
- **hto 11, yxn 86**: een tik op een hoek, nu op de andere straat van die hoek.
- **ank 87–90**: tikken voorbij het eind van een straat, nu op die straat in
  plaats van een kort verbindingsstukje.
- **ank 39**: een tik bij een GPS-sprong (40 m van het spoor); betekenisloos.
- **fwb 54**: midden op een rotonde, naar een kort verbindingsstuk ernaast:
  minder logisch.

Bekeken en afgewezen: de tikken helemaal niet als meting gebruiken (27 tikken
anders, ook waar de tik beter was dan het GPS-spoor, zoals ank 14).

## 3. Promoveren

Als Jay tevreden is: `WEGING_TIJD = true` (of de parameter weg), de oranje regel
weg, `RECON_VERSIE` naar die release, en de handleiding bij Telreconstructie. De
tests: `functest_weging.js` verwacht dan de weging als standaard.

## 4. Tests

- **Nieuw: `functest_weging.js`, 11.** Een nagebouwde kruising zoals bij hto:
  zonder weging staan de vier tikken op de schuine straat (de fout); met weging op
  het pad en de passage; alleen GPS gaat goed. De gewichten (vol, minimum,
  naar verhouding, de randen, vier tikken ≈ één punt) en de parameter.
- **Nieuw: `wegingtest.py`, 10.** In de browser: met `?weging=tijd` de melding,
  de stappen, de gewichten en de log; zonder: niets daarvan, de matcher als in
  v3.45, versie v3.72.
- **`functest_bezocht.js`**: de versiestempel is nu v3.72.

## 5. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `telreconstructie.html` | `WEGING_TIJD`, `WEGING_TAU_S`, `WEGING_MIN`, `wegNaarTijd`, `matcherTekst`; de regel onder de kop; `RECON_VERSIE` v3.72 |
| `index.html` | versie v3.72 |
| `_archief/overpass_rig/functest_weging.js`, `wegingtest.py` | nieuw |
| `_archief/overpass_rig/functest_bezocht.js` | versiestempel |
| `_archief/overpass_rig/valideer.py`, `README.md`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 6. Validatie

```
valideer.py           ALLES OK — de 2 verwachte bestanden
functest_weging.js    11/11
wegingtest.py         10/10
volledige ronde: zie de PR
```
