# Overdracht v3.78 — Keuzehulp: voor je begint

Jay: "Aan de nieuwe gebruiker wordt locatie toegang gevraagd. Dat moet de exacte
locatie zijn. verder basics, zoals na afloop de zip bewaren, kunnen we toevoegen
aan de keuzehulp." Op het voorstel: "internet bij start is vanzelfsprekend" (eruit)
en "Bij Apple heet het "Exacte locatie"".

## 1. Nu

Elke uitkomst van de keuzehulp heeft tussen de uitleg en *Open deze telling* een
lijst **Voor je begint**:

- **Locatie:** sta het toe, met exacte locatie. iPhone met Safari: Instellingen ›
  Privacy en beveiliging › Locatievoorzieningen › Safari-websites › *Exacte
  locatie* aan. Android: kies *Nauwkeurig*. (EN: Settings › Privacy & Security ›
  Location Services › Safari Websites › *Precise Location*; *Precise*.)
- **Tel je met kantelen** (alleen Uitgebreid tellen en Geparkeerde fietsen): zet
  eerst de schermrotatie vast.
- **Na afloop:** Stop en bewaar de ZIP (iPhone: *Bewaar in Bestanden*); tot dan
  staat de telling alleen in de noodopslag.

Dezelfde lijst in de handleiding, onder *Welke telling kies ik?*, met een zin
waarom exacte locatie nodig is en een link naar *Hints bij het eerste gebruik*.

Het menupad op de iPhone is door Claude opgeschreven; Jay bevestigde de naam
*Exacte locatie*. Klopt een tussenstap niet, dan zit hij in `kzLocatie` (index,
twee talen) en in de handleiding.

## 2. Code (index.html)

- `KEUZE_BASIS = ['kzLocatie', 'kzZip']`; een uitkomst in `KEUZE_UIT` kan
  `extra` hebben (`['kzKantel']` bij `fiets` en `pervak`), die komt tussen de
  twee in.
- i18n: `kzBasis`, `kzLocatie`, `kzZip`, `kzKantel` (NL en EN).
- CSS: `.keuze-basis` (lijst met vinkjes).

## 3. Tests

`keuzetest.py` 194 (was 142), blok H: per uitkomst en taal de kop, het aantal
punten, eerst de exacte locatie, als laatste de ZIP, en de schermrotatie bij
parkeertelling en fietsparkeren.
