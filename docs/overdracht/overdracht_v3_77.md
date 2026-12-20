# Overdracht v3.77 — Voorpagina: knoppen voor de vaste gebruiker

Jay: "laten we, nu er een keuze menu is, eens kijken naar het design van de
openingspagina." Op de bevindingen (alles stond er twee keer, 2500 px op de
telefoon, één smalle kolom op desktop): "Het keuze menu is voor de beginners, de
knoppen zijn voor de frequente gebruiker. Ik wil de losse knoppen dus ook niet
kwijt. De groep frequente gebruikers is het belangrijkste." Over de naam van de
parkeertelling: "tellen doe je altijd per vak. Het gaat erom dat je intensiever
telt met meer detail." Daarna: "maak indeling A. De keuzehulp hoeft niet in te
klappen".

## 1. Nu

```
VERKEER TELLEN                 │ ACHTER JE BUREAU
[Stilstaand]  [In beweging]    │ Plannen · Reconstrueren · Rapport
PARKEREN TELLEN                │ Passanten · Archief
[Snel tellen] [Uitgebreid]     │
[Fietsen]     [Alleen plekken] │ WELKE TELLING KIES IK? (altijd open)
```

- **Tegels**: label (de app), titel, één korte regel. De lange beschrijvingen
  zijn weg; die uitleg doet de keuzehulp. Geen pijltje meer.
- **Telefoon**: tegels, dan het bureau, dan de keuzehulp. 390 px: 1570 in plaats
  van 2510 px hoog; de zes tegels binnen 1,25 scherm.
- **Vanaf 900 px**: twee kolommen (veld links; bureau en keuzehulp rechts), kop
  en intro 560 px breed in het midden. 1280 × 900: alles op één scherm.
- **Namen**: *Per vak, op de kaart* → **Uitgebreid tellen** (*Detailed count*);
  *Snel tellen: bezet of leeg* → **Snel tellen** (*Quick count*), de rest staat in
  de korte regel. Keuzehulp en handleiding mee.
- De keuzehulp markeert nog steeds de tegel; op de telefoon staat die nu erboven.

Ongemoeid: kop, ondertitel, intro, teller, *Nog niet opgeslagen*, voetlinks, de
Engelse gidsen (die noemen de kaartnamen niet).

## 2. Code (index.html)

- CSS: `.mode-card` padding 14/12/14/20, balk 6 px; `.mode-title` 1,05rem,
  `.mode-desc` 0,74rem; `.mode-arrow` weg. Nieuw `.tegels`, `.kolommen`,
  `.kolom`, `@media (min-width: 900px)`.
- HTML: de kaarten per groep in `<div class="tegels">`; `.kolom` 1 = verkeer +
  parkeren, `.kolom` 2 = bureau + keuzehulp.
- i18n: `*Title` zonder `<br>`, `*Desc` kort; `kzUitSnel`, `kzUitPerVak`
  hernoemd en de uitleg van Uitgebreid tellen herschreven.

## 3. Tests

`keuzetest.py` 142 (was 100), nieuw blok G per taal op 360, 390 en 1280 px:
zes tegels twee naast elkaar, niets breder dan het scherm, keuzehulp onder het
bureau, op de telefoon bureau en keuzehulp onder de tegels en de tegels binnen
1,25 scherm, op desktop veld en bureau naast elkaar en alles op één scherm, de
titel Uitgebreid tellen / Detailed count.

## 4. Na de merge

Op de telefoon kijken of de tegels lekker tikken, en op een iPad (900 px grens:
staand één kolom, liggend twee).
