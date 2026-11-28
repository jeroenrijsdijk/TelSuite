# Telonline Verkeerstellingen

Losse HTML-tools voor Nederlandse verkeers- en parkeertellingen, online op
**telonline.org**. Elk hulpmiddel is één HTML-bestand: geen framework, geen
buildstap, geen account. Op de server alleen de teller (`teller/index.php`, v3.37); planningen gaan sinds v3.15 als link.
Veldwerk op de telefoon (iPhone/Safari), verwerking op de desktop.

Dit bestand is de plattegrond. Wat er nu speelt, welke afspraken vastliggen en
wat er op de backlog staat, staat in **`docs/OVERDRACHT_STAND_VAN_ZAKEN.md`** —
begin daar bij een nieuwe sessie.

## Werkwijze

```
  telplanning ──opdracht──▶ veld-app ──ZIP──▶ telreconstructie ──_recon.zip──▶ telrapport
  (vooraf)                  (telefoon)         (optioneel, desktop)             (kaart + analyse)
       ▲                                                                              │
       └──────────────────────────── dekking terug ───────────────────────────────────┘
```

Tellen levert per sessie een ZIP met semikolon-CSV's. Reconstrueren is
optioneel: het legt de route opnieuw op het wegennet, bepaalt de looprichting en
zet parkeertikken aan de juiste kant van de weg. Telrapport leest ruwe en
gereconstrueerde ZIP's door elkaar. QGIS is een alternatief eindpunt (zie
Scripts); de ZIP's gaan verder een KNIME-pijplijn in.

## Bestanden

### Veld (telefoon)

| Bestand | Rol |
|---|---|
| `traffic_counter.html` | Static — tellen vanaf een vast punt |
| `parkeertelling.html` | autoparkeren, lopend langs een traject |
| `fietsparkeren.html` | fietsparkeren, idem |
| `capaciteitstelling.html` | parkeercapaciteit per vak en per terrein |
| `pocket_count.html` | Pocket — telefoon in de zak; vier sub-modi: simpel, transect, winkelstraat, parkeren. `pocket_count.html#parkeren` start meteen in parkeren |

### Desktop

| Bestand | Rol |
|---|---|
| `telplanning.html` | planning maken en dekking beoordelen |
| `telreconstructie.html` | nabewerking: hersnappen, richting, handmatige correctie |
| `telrapport.html` | kaartvisualisatie en analyse, ook van verzamel-ZIP's. Bewaren als verzamel-ZIP, GeoPackage (sql.js) en, voor parkeertellingen, *lijst naar Excel* (v3.67–v3.69): rekenblok `LIJST`, een eigen .xlsx-schrijver `XLSX_LIJST` op JSZip en een kaartplaatje `lijstKaart` op PDOK grijs |
| `telarchief.html` | Archief (v3.33; tot dan Ordenen, v3.31): de verkenner over alle tellingen. *Overzicht*: kaart (Leaflet, clusterbol van telrapport), filters, tabel en `catalogus.csv` in de moedermap. *Ordenen*: ZIP's in een map per soort telling, originelen met een reconstructie in een submap. File System Access API (Chrome, Edge); elders alleen bekijken en de CSV als download |
| `passanten.html` | Passanten per uur (v3.34): winkelstraat-ZIP's in, dag en uur kiezen, per stuk straat het aantal passanten per uur op de kaart, met labels. Rekenkern: gedeeld blok `passanten` (ook in `winkelstraat_rekenrig.html`); marge: gedeeld blok `poisson` (uit telrapport). PapaParse, JSZip, Leaflet |
| `simulatieronde.html` | De passantensimulatie, één ronde tot op de voetganger (v3.46; daarvoor als simkijker in `_archief/passantensim/`): tijd-wegdiagram, vakkentabel met de rekensom, en 200 tot 10.000 rondes als spreidingsdiagram, per drukteklasse. Draagt een kopie van `_archief/passantensim/sim_kern.js` en van het blok `PASSANTEN`; `functest_simulatieronde.js` bewaakt die kopieën en de ijkfactor, `kijkercheck.js --bijwerken` werkt ze bij. Geen bibliotheken |

### Publiek en documentatie

| Bestand | Rol |
|---|---|
| `index.html` | startscherm (NL/EN) |
| `over.html` | introductie voor nieuwe bezoekers |
| `about.html` | dezelfde introductie in het Engels (sinds v3.24); `hreflang` over en weer |
| `traffic_counter_help.html` | handleiding — de functies per tool staan hier |
| `zip_format_reference.html` | technische specificatie van alle ZIP's en CSV's (EN) |
| `privacy.html` | privacyverklaring (NL/EN); `valideer.py` controleert dat elk extern domein erin staat |
| `verantwoording.html` | toelichting voor juristen en adviseurs: wat een telling vastlegt, wat er daarna mee gebeurt, sterke en zwakke plekken (sinds v3.4). Bij een wijziging in wat de apps vastleggen, deze pagina meenemen |
| `sitemap.xml`, `robots.txt` | de openbare pagina's voor zoekmachines; `valideer.py` controleert dat elk adres op telonline.org staat en bestaat, en meldt een pagina die ontbreekt. Een nieuwe openbare pagina hoort erin; een interne in `NIET_IN_SITEMAP` in `valideer.py` |
| `fonts/` | de lettertypen van de tools (sinds v3.25): `fonts.css`, drie `.woff2` en de licenties. Een tool linkt `fonts/fonts.css`; zonder de map valt hij terug op zijn reserveletter |

### Intern — bewust niet gelinkt

| Bestand | Rol |
|---|---|
| `snap_methodology.html` | uitleg van de snap-methodiek (EN) |
| `snaptrace.html` | rig: GPS-spoor tegen OSM bekijken |
| `winkelstraat_rekenrig.html` | rig: rekenmodel winkelstraat |

### Server

Alleen de teller (sinds v3.37): `teller/index.php`, PHP 8, geen database.
- `GET /teller/` geeft `{"tellingen": N}` (mag een minuut in de cache);
  `POST /teller/` met `h=<64 hex>` telt een vingerafdruk één keer.
- De vingerafdruk komt uit het gedeelde blok `teller` in de vijf veld-apps:
  SHA-256 van `telonline.org teller <ZIP-naam zonder .zip>`, bij het opslaan
  (`bewaarZip`; in pocket bij het tonen van de ZIP). Geen verbinding, of 429/5xx:
  hij wacht in `localStorage` (`telsuite_teller_wacht`, hooguit 50) en gaat mee
  bij het volgende openen van een app. Met `telsuite_niet_tellen` (knop in de
  privacyverklaring) gaat er niets. Global Privacy Control doet bewust niets
  (Jay: "GPC eruit, de knop blijft").
- Opslag: `gezien.txt` (één regel van 64 tekens per telling, dus
  N = 409 + grootte / 65) en `recent.txt` (tijden van de laatste nieuwe, voor de
  rem: `TELLER_MAX_PER_UUR`, standaard 60). Geen IP-adressen.
- Waar: `TELLER_MAP`, anders twee mappen boven het script. In Plesk is dat
  `/var/www/vhosts/telonline.org/teller-data`, naast `httpdocs`: buiten de
  webmap, en een nieuwe release raakt hem niet. Ligt de opslag toch in de
  webmap, dan weigert het script (503).
- PHP moet voor het domein aan staan (Plesk, *PHP-instellingen*). Staat het uit,
  dan geeft `/teller/` de broncode, een 403 of een 404, en laat de voorpagina de
  regel weg.
- Het beginaantal (409, Jay op 25 oktober 2026) staat als `BEGIN` in het script.

Tot v3.15 bewaarde `planningen/` (drie PHP-scripts en een `.htaccess`) de
planningen van telplanning; sinds v3.15 gaat een planning als link (`#plan=…`,
blok `planlink`) en is die map uit de repo.

### Scripts

| Script | Waar | Doel |
|---|---|---|
| `build_bezocht.py` | hier | upgradet oude pocket-ZIP's (v2.2) naar het segmentformaat; alleen voor oud materiaal |
| `telonline_qgis_loader.py` | telonline.org | laadt een map met ZIP's in QGIS, één laag per teltype |
| `relabel_modus.py`, `voeg_modusletter_toe.py` | buiten de suite | omzetting van het archief — klaar, bewaard voor een verdwaalde oude ZIP |

### Overige mappen

- `docs/overdracht/overdracht_vX_Y.md` — per release een overdracht, alle versies.
- `docs/VELDTEST_3.0.md` — draaiboek voor de veldtest vóór versie 3.0 (groen op 7 oktober 2026); voorbeeld voor een volgende.
- `_archief/overpass_rig/` — regressietests en `valideer.py`; zie de README daar.
- `_archief/passantensim/` — de passantensimulatie (`sim_kern.js`, `batch.js`) en `kijkercheck.js`; zie de README daar.
- `_archief/` verder — eerdere rigs en prototypes, alleen ter naslag.

## Plaatsen

**Op telonline.org gaat dit vanzelf** (sinds 10 oktober 2026). Na elke push naar
`main` zet `.github/workflows/site.yml` de inhoud van de release-ZIP (dus zonder
wat in `.gitattributes` op `export-ignore` staat) op de branch `site`. Plesk
volgt die branch ("Deploy using Git", automatisch via een webhook) en zet hem in
`httpdocs`. Een push met alleen documentatie of tests verandert `site` niet.
Bestanden die alleen op de server horen (een `.htaccess` of `.htpasswd`; tot
v3.15 ook de opgeslagen planningen) staan nooit in `site`; de workflow
stopt als er toch een `.htaccess` of `.htpasswd` in de inhoud komt.

Elders: zet alles in één map op een webserver en klaar, met de map `fonts/` erbij
(sinds v3.25). De tools linken relatief naar elkaar, en de knop "Direct reconstrueren" geeft de ZIP via IndexedDB door —
daarvoor moeten veld-app en reconstructor op dezelfde origin staan.

Wat er van buiten wordt opgehaald:

- **Bibliotheken** via CDN (cdnjs, unpkg): Leaflet 1.9.4, JSZip 3.10.1,
  PapaParse 5.4.1, Leaflet.draw 1.0.4 (alleen telplanning), sql.js 1.14.2 (alleen
  telrapport, en pas bij de eerste GeoPackage-export).
- **Lettertypen**: sinds v3.25 op de eigen server, in `fonts/` (Oswald variabel,
  Latijn en uitgebreid Latijn; Share Tech Mono), met `fonts/fonts.css` en de
  licenties (SIL OFL 1.1). Tot v3.25 kwamen ze van Google Fonts. De
  documentatiepagina's gebruiken sinds v3.3 de systeemletter.
- **Kaarttegels**: OpenStreetMap, CARTO, PDOK. De CARTO-sleutel staat in drie
  bestanden: `telrapport.html`, `telplanning.html`, `telreconstructie.html`.
  Sinds v3.69 tekent telrapport tegels van PDOK BRT-A grijs ook op een canvas,
  voor het tabblad kaart van *lijst naar Excel*. Daarvoor laadt hij ze met
  `crossOrigin='anonymous'`; zonder CORS-kop wordt het een witte kaart, met een
  melding.
- **Wegennet**: Overpass API, twee endpoints (overpass-api.de en
  private.coffee), met een gedeelde tegel-cache in IndexedDB.
- **Straatnaam**: Nominatim, in de veld-apps.
- **Weer**: Open-Meteo, in telrapport.

Tellingen zelf verlaten de browser niet: ze gaan alleen als ZIP naar de
gebruiker. Wat wel naar buiten gaat zijn de verzoeken hierboven, en die
verraden het gebied of de positie waar je telt.

## Conventies

- **CSV**: puntkomma als scheidingsteken, punt als decimaalteken, UTF-8.
- **ZIP-namen**: `_car` auto · `_fts` fiets · `_cap` capaciteit ·
  `_pkt_<s|t|w|p>` pocket per sub-modus · `_sta` Static (sinds v2.73). Na reconstructie `<sessie_id>_recon.zip`
  (de `sessie_id` zelf verandert niet). Een bewaarde kaart:
  `TelVerzameling_<jjjjmmdd>.zip`. Het oude `_trn`-formaat leest telrapport
  sinds v3.30 niet meer (een melding in plaats van de kaart).
- **Schema**: elke wijziging aan kolommen of sleutels eerst langs KNIME. De
  specificatie in `zip_format_reference.html` wordt door een test tegen de
  exportcode bewaakt.
- **Exports voor mensen** vallen daarbuiten: de GeoPackage en de lijst naar
  Excel (`telrapport_lijst_<jjjjmmdd_uumm>.xlsx`) zijn om te lezen, niet om in
  KNIME te laden. Hun kolommen mogen veranderen zonder schemaronde.
- **Gedeelde code**: blokken die in meer bestanden voorkomen (o.a.
  `HIGHWAY_RE`, de Overpass-afhandeling, de tegel-cache, de segmentatie) moeten
  byte-identiek blijven. `valideer.py` controleert dat.
- **Taal**: interfaces en handleiding Nederlands; technische referentie Engels.
- **Metadata**: Open Graph wel, Twitter/X-kaarten niet. Sinds v3.6 heeft elke
  publieke pagina (alles behalve `NIET_IN_SITEMAP` in `valideer.py`):
  - een `<title>` van hooguit 65 tekens, in de vorm "Onderwerp | telonline.org";
  - een meta description van 70 tot en met 160 tekens;
  - een canonical op `https://telonline.org/<bestand>` (`index.html`: `https://telonline.org/`);
  - als er een og:title is: de titel zonder " | telonline.org".

  `valideer.py` controleert alle vier. Een nieuwe publieke pagina krijgt ze meteen.
- **Huisstijl**: Oswald, met Share Tech Mono als monospace, in de tools.
- **Documentatiepagina's** (`traffic_counter_help.html`, `over.html`,
  `privacy.html` sinds v3.3, `verantwoording.html` sinds v3.4): kale HTML. Koppen, alinea's, lijsten en tabellen,
  met één gedeeld stijlblok (`/* ── kale stijl (v3.3)` … `einde kale stijl ── */`)
  dat in alle vier byte-identiek is. Kleur alleen waar die iets uitlegt: de
  kleurstalen (`class="kleur"`, rond met `rond`) met hun kleur in `style`. Geen
  andere classes, behalve wat een functie heeft (`domein`, `invullen` en `tabel` in
  privacy.html). `valideer.py` bewaakt dat.

## Ontwikkelen

Wijzigingen zo additief mogelijk; alles wat niet bedoeld is te veranderen blijft
byte-identiek aan de vorige release. Per release: `valideer.py` (JS-syntax,
tagbalans, byte-identiteit, gedeelde blokken), de functionele tests uit
`_archief/overpass_rig/`, en een nieuwe `docs/overdracht/overdracht_vX_Y.md`. Het versienummer
onderaan `index.html` gaat elke release omhoog; `valideer.py` controleert dat.

**Op GitHub** (sinds 19 oktober 2026). Bij elke PR naar `main`, en na elke merge,
draait `.github/workflows/tests.yml` dezelfde tests:
- `valideer.py`, tegen de stand van `main` vóór de wijziging. Houdt `index.html`
  hetzelfde versienummer, dan is het geen release en slaan de release-controles
  over (`VALIDEER_ZONDER_RELEASE=1`).
- Alle `functest*.js`, `test_zipref.py` en `check_encoding.py`.
- Elke browsertest (`<naam>test.py`) in een eigen job, naast elkaar, in Chromium.

De controle **alles groen** vat het samen. Een nieuwe test vindt de workflow
vanzelf, zolang hij die naam draagt. De bibliotheken voor de tests installeert
`.github/actions/testopzet` op de runner, buiten de repo, in de versies van de
CDN-links hierboven. Gaat een app over op een nieuwe versie, dan daar mee.

## Release-ZIP

Sinds v3.0 maakt GitHub per versie zelf een release. Na elke push naar `main`
leest `.github/workflows/release.yml` het versienummer onderaan `index.html`.
Is dat nummer nog niet getagd, dan komt er een release met die tag,
`telsuite-<versie>.zip` en de overdracht als tekst. Te vinden onder *Releases*
op GitHub. Zonder nieuw nummer gebeurt er niets.

De ZIP is `git archive` van de commit: precies wat op de server hoort. Wat er
niet in gaat, staat in `.gitattributes` (`export-ignore`): ontwikkelspul
(`_archief/`, `docs/`, `.github/`, `CLAUDE.md`, …). Tot v3.15 stond daar ook
`planningen/.htaccess`, zodat een upload het echte wachtwoordpad op de server
niet overschreef. Komt er een bestand bij dat niet op de server hoort, zet het
dan in `.gitattributes`.
