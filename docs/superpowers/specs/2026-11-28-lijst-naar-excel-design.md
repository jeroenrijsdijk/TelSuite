# Ontwerp — Telrapport: lijst naar Excel (28 nov 2026)

Kort ontwerp, opgesteld samen met Jay. Proef op vier echte pocket-tellingen
(7 en 10 september), buiten de suite: Jay vond de tabel akkoord ("de tabel is
accoord. ga").

## Waarom

Jay: "Laten we eens verkennen of we een telling naar tekst kunnen omzetten. Dat
wil zeggen: na selectie van een gebied, maak daarvan een lijst: straatnaam, wegvak
tussen straat1 en straat2, en daarvan de getelde vrije en bezette plaatsen, per
meting naast elkaar." En: "Die lijst moet naar excel."

De lijst is voor de professional die meerdere tellingen in een wijk doet,
bijvoorbeeld dag en avond, en zelf de analyse doet: telrapport begeleidt, de mens
concludeert. De lijst is geen eindkaart, maar tekst die je in Excel leest,
sorteert en uitrekent.

- **Doelen:** per straatblok en per terrein, per meting, vrij en bezet, als CSV die
  een Nederlandse Excel met een dubbelklik goed opent.
- **Geen doelen:** geen kaartkleuring, geen .xlsx, geen bezettingsgraad of oordeel
  (Excel rekent die zelf), geen capaciteits- of fietstellingen.
- **Anti-doel:** een getal dat iets anders zegt dan het veld: gelopen zonder tik is
  geen 0.

## Aanpak (gekozen)

| | aanpak | keuze |
|---|---|---|
| A | CSV, knop in telrapport, conventies van het pakket | **gekozen** |
| B | kopiëren naar het klembord | later eventueel ernaast |
| C | echt .xlsx (SheetJS) | nee: nieuwe bibliotheek |

*v3.69:* Jay wilde de regels genummerd, de nummers op een kaart, en "een excel
[...] met dat plaatje erin"; "csv vervalt. ondergrond grijs. alle wegvakken 1
kleur maar wel herkenbaar als los wegvak, dus met een stip ertussen". Gekozen:
een eigen .xlsx-schrijver op JSZip (die telrapport al laadt), geen SheetJS of
ExcelJS. Twee tabbladen: *lijst* (kolom `nr`, vette vaste kop, filter) en
*kaart* (een canvas op PDOK BRT-A grijs met de blokken in één kleur, een stip op
elk blokeinde, de terreinen als vlak en de nummers). De kop van een meting krijgt
het jaar: `dd-mm-jjjj uu:mm`.

## De lijst (besloten)

```
straat;tussen;en;lengte_m;01-10 21:30 vrij;01-10 21:30 bezet;02-10 11:00 vrij;02-10 11:00 bezet
Lindelaan;Beukenstraat;Eikenweg;80;2;31;7;26
Lindelaan;Eikenweg;eind;140;bezocht, niet geteld;;3;12
Parkeerterrein (3 vlakken) bij Eikenweg;;;;14;40;—;—
```

- **Een regel per straatblok**: de straat (OSM-naam) tussen twee kruisingen met
  andere straten (autowegen met een andere naam). Paden en inritten knippen niet.
  "eind" als de straat daar doodloopt of ophoudt. Een blok kan uit meerdere
  OSM-wegen bestaan, en één weg uit meerdere blokken.
- **Terreinen**: plekken binnen een OSM-vlak `amenity=parking` (de regels van
  20 nov):
  - een vlak `parking=street_side` langs een straat met naam hoort bij de straat;
  - een plek op een weg zonder naam binnen 5 m van een vlak hoort bij dat vlak;
  - vlakken die aan hetzelfde wegvak grenzen (straat of toegangsweg, geen pad,
    binnen 25 m) zijn één regel (Jay: "Vlakken die aan dezelfde wegvak grenzen
    mag je inderdaad samennemen");
  - de regel heet naar de dichtstbijzijnde straat; grenst hij direct aan een
    straatblok, dan staan "tussen" en "en" ingevuld.
- **Een meting** is één telling, of tellingen op dezelfde dag die binnen 30 min op
  elkaar volgen (één ronde in meerdere ZIP's). Een reconstructie gaat voor het
  origineel, zoals al in telrapport. De kop van de meting: `dd-mm uu:mm` (begin).
- **Binnen een meting telt een plek één keer**: doorgangen (één telling, gat
  ≤ 60 s, sprong ≤ 25 m); tikken uit verschillende doorgangen binnen 5 m zijn één
  plek (één op één, kortste afstand eerst); de eerste waarneming blijft.
- **Vrij** = `leeg`. **Bezet** = alle andere soorten (pocket `bezet`;
  parkeertelling `goed`, `fout`, `spec`).
- **Een vakje:**
  - getikt: de aantallen;
  - gelopen zonder tik (een bezocht stukje met zijn midden in het blok):
    `bezocht, niet geteld` in de kolom vrij, bezet leeg (Jay: "rapporteer wel dat
    ik de straat bezocht heb, maar zet er dan 'bezocht, niet geteld' bij");
  - niet gelopen: `—`.
- **Het gebied**: wat je op de kaart ziet, met de tellingen die aan staan
  (parkeertellingen: pocket parkeren en parkeertelling).
  *v3.68:* is er een polygoon getekend, dan die (Jay: "je hoeft ook alleen maar de
  wegvakken binnen het polygon in de csv te rapporteren"). Een blok doet mee als
  zijn midden in het gebied ligt, en dan heel; een terrein als het midden van zijn
  vlakken erin ligt.
- **Volgorde**: straatblokken op straat, tussen en en; dan de terreinen; dan
  "(niet ingedeeld)" voor de rest.

## Bronnen

- Wegen en geometrie: `_netwerk.csv` van de tellingen (in `wayData`).
- Namen: de telregels; dan één Overpass-vraag voor het kaartbeeld:
  `(way["highway"]["name"](bbox);way["amenity"="parking"](bbox););out tags geom;`,
  met `maxsize` en het gedeelde transport (`overpassFetch`, servers en herhaling).
- Lukt Overpass niet: de lijst toch, met een melding. Een dwarsstraat zonder naam
  in de tellingen wordt "?", en een dwarsstraat die alleen Overpass kende valt
  weg (het blok wordt langer). Zonder parkeervlakken geen terreinregels: die
  plekken tellen bij de straat waaraan ze gesnapt zijn, of onder
  "(niet ingedeeld)".
- *Bouwkeuze:* de wegencache van de telapps (`telsuite_osm`) als tussenstap is
  niet gebouwd. Telrapport staat op een pc, de cache meestal op de telefoon; de
  winst is klein. Kan later.

## Bestand

*Sinds v3.69 `telrapport_lijst_<jjjjmmdd_uumm>.xlsx`; de CSV hieronder is vervallen.*

`telrapport_lijst_<jjjjmmdd_uumm>.csv`: puntkomma, UTF-8 **met BOM**. Een
Nederlandse Excel heeft de BOM nodig voor "—" en letters met accent. Dit is een
nieuwe export voor mensen, geen ZIP en geen invoer voor KNIME: het ZIP-schema
verandert niet.

## Aan de bouwer

- De knop: bij Kaart, naast "bewaar kaart als GeoPackage".
- Het rekenwerk in één blok zonder DOM, zodat een node-test het kan draaien.
- `telData` krijgt het tijdstip van een tik erbij (additief), voor de doorgangen.
- Tests: het rekenblok in node (blokken, labels, metingen, ontdubbelen, vakjes,
  terreinen) en één browsertest voor de knop en het bestand.
