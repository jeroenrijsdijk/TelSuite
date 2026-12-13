# Overdracht v3.73 — Telreconstructie: weging naar tijd standaard

Jay, na het testen van v3.72 (`?weging=tijd`): "Een hele mooie aanpassing, die
verbetering hebben we lang laten zitten." En: "prima, maak de testversie maar
default. Het origineel hoef je niet te bewaren, dat blijft de oude versie op
github".

## 1. Wat verandert

- Elke reconstructie weegt naar tijd (zie `overdracht_v3_72.md` §0–1): een
  meting telt naar de tijd die hij beslaat, w = (halve afstand tot de buren in
  tijd) / 3 s, tussen 0,2 en 1, als onzekerheid σ / √w.
- Weg: de parameter `WEGING_TIJD`, de oranje regel `#weging-test`, "(test)" in de
  stappen en "test: weging naar tijd" onder het kaartplaatje. Een oude link met
  `?weging=tijd` werkt nog; de parameter doet niets meer.
- `_reconstructie_log.csv`, sleutel `matcher`: altijd
  `Viterbi SR=40 HOP1=4 HOP2=12 GAMMA=0.02 BETA=2 WEGING=tijd TAU=3 MIN=0.2`.
  Daaraan zie je of een recon-ZIP met de weging is gemaakt (sinds v3.73, of in
  v3.72 met de parameter).
- `RECON_VERSIE` v3.73.
- De oude matcher zonder weging is niet bewaard; hij staat in de geschiedenis
  op GitHub (v3.71 en eerder).

## 2. Handleiding

*Telreconstructie in het kort*: een regel *Snel achter elkaar tikken*.

## 3. Tests

- **`functest_weging.js` 10** (was 11): de pagina weegt altijd (geen parameter
  meer); de fout van hto zonder weging, en opgelost met; de gewichten.
- **`wegingtest.py` 8** (was 10): de gewichten, de log, v3.73, geen
  testmelding; een oude link met `?weging=tijd` geeft hetzelfde.
- **`functest_bezocht.js`**: de versiestempel v3.73.
- Lokaal ook groen: deeltest, gebiedtest, laadtest, onderhoudtest,
  reconkaarttest, statictest, functest_hwvoorkeur, functest_legezip.

## 4. Gewijzigde bestanden

| bestand | wat |
|---|---|
| `telreconstructie.html` | weging altijd; `WEGING_TIJD` en de testregel weg; `RECON_VERSIE` v3.73 |
| `traffic_counter_help.html` | *Snel achter elkaar tikken* |
| `index.html` | versie v3.73 |
| `_archief/overpass_rig/functest_weging.js`, `wegingtest.py`, `functest_bezocht.js` | zie §3 |
| `_archief/overpass_rig/valideer.py`, `README.md`, `docs/OVERDRACHT_STAND_VAN_ZAKEN.md` | bijgewerkt |

## 5. Validatie

```
valideer.py           ALLES OK — de 3 verwachte bestanden
functest_weging.js    10/10
wegingtest.py         8/8
volledige ronde: zie de PR
```
