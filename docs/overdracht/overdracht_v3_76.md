# Overdracht v3.76 — Keuzehulp: welke telling kies ik?

Jay: "Welke telmethode kies ik? Het blijkt lastig uit elkaar te houden. Kunnen we
iets korts schrijven waar de gebruiker wordt geholpen een goede keuze te maken?"
Op de eerste schets (een tabel *wat wil je weten → welke telling*): "Begin dan
bij: wat wil ik tellen? Alles dat beweegt, alles wat stilstaat, en dan verder".
Op de boom en de klikbare vorm: "Ja, ga".

## 1. Nu

Op de voorpagina, boven *Verkeer tellen*, een blok **Welke telling kies ik?**
(EN: *Which count do I need?*). Twee of drie vragen met knoppen:

```
Wat wil je tellen?
├─ Wat beweegt
│   ├─ Op één vaste plek ───────────────── Stilstaand tellen
│   └─ Onderweg
│       ├─ Eén soort, alleen het totaal ── Tellen in beweging: Simpel
│       ├─ Voertuigen per soort en richting  … : Transect
│       └─ Voetgangers in een winkelstraat   … : Winkelstraat (daarna Passanten)
└─ Wat stilstaat
    ├─ Fietsen ─────────────────────────── Geparkeerde fietsen
    └─ Auto's
        ├─ Hoe vol het is ──────────────── Snel tellen: bezet of leeg
        ├─ Hoe vol, en hoe er geparkeerd wordt ── Per vak, op de kaart
        └─ Hoeveel plekken er zijn ─────── Alleen de plekken
```

- De uitkomst: de naam, één of twee zinnen wat je doet, en **Open deze telling ›**.
  De kaart eronder krijgt een rand in zijn eigen kleur (`.gekozen`).
- Pocket kent alleen `#parkeren` als directe ingang; bij Simpel, Transect en
  Winkelstraat zegt de uitleg welke knop je in de app kiest.
- Boven de vraag staat het pad (*Wat stilstaat › Auto's*); **‹ terug** en
  **opnieuw** eronder.
- Van taal wisselen houdt de stap vast.
- De pagina scrolt niet vanzelf naar de kaart: dan zou de uitleg uit beeld
  schuiven. De link opent de telling direct.

Handleiding: bovenaan (en eerste in de inhoud) **Welke telling kies ik?**
(`#welke-telling`), dezelfde boom als lijst met links, plus twee vuistregels
(stilstaan of lopen; bezettingsgraad).

## 2. Code (index.html)

- `KEUZE_BOOM`: knopen met `vraag` (i18n-sleutel) en `opties`
  `[tekstsleutel, doel]`; een doel met `=` ervoor is een uitkomst.
- `KEUZE_UIT`: uitkomst → `tekst` en `href`. De kaart wordt gevonden op
  `a.mode-card[href="…"]`; een nieuwe kaart of een andere href = hier bijwerken.
- `KEUZE_PAD`, `toonKeuze(lang)`: aangeroepen vanuit `setLanguage`. Eén
  klik-handler op `#keuze-stap` (`data-keuze` = optienummer, `terug`, `opnieuw`).
- Teksten `kz*` in beide talen, als `'titel|uitleg'`.
- CSS: `.keuze`, `.keuze-*`, `.mode-card.gekozen`.

Geen schema, geen gedeelde blokken.

## 3. Tests

**Nieuw: `keuzetest.py`, 100.** Per taal: de acht uitkomsten (één kaart gekozen,
de link, titel en uitleg, de pocketmodus in de uitleg, het pad, de focus), terug
en opnieuw, taalwissel midden in de boom; geen consolefouten.

Tijdens het bouwen ving de taalwissel-test een fout: het blok stond eerst binnen
`setLanguage`, zodat elke taalwissel de keuze wiste en een extra klik-handler
aanhing.

## 4. Na de merge

Even op de telefoon door de boom klikken.
