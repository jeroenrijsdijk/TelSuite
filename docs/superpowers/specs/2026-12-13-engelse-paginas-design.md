# Ontwerp — Engelse pagina's voor de vindbaarheid (13 dec 2026)

Kort ontwerp, samen met Jay. Stap 1 van een groter plan om telonline.org voor
Engelstaligen bruikbaar en vindbaar te maken.

## Waarom

Jay: er zijn "nog heel wat pagina's die alleen in het nederlands zijn". Doel:
"engelstalige gebruikers maar ook vindbaarheid"; "google en chatgpt zijn mijn
belangrijkste bronnen". Besluit: "doe deze 4 pagina's, dan kijken we een paar
weken hoe ze het online doen".

- **Doelen:** gewone Engelse pagina's met een eigen adres en alle tekst in de
  HTML, zodat Google én ChatGPT (via Bing, leest vooral de vaste HTML) ze vinden
  en kunnen citeren.
- **Geen doelen (nu):** de tools zelf vertalen; een Engelse handleiding.
- **Anti-doel:** beloften die de tools niet waarmaken. De pagina's zeggen eerlijk
  dat de schermen Nederlands zijn, met de woorden op de knoppen in een tabel.

## Aanpak (gekozen)

| | aanpak | keuze |
|---|---|---|
| 1 | taalknop in elke tool (sleutels, één gedeeld blok) | later, voor de gebruiker |
| 2 | Engelse kopieën van de tools | nee: dubbele bestanden van duizenden regels |
| 3 | Engelse pagina's per soort telling, voor de vindbaarheid | **nu** |

## De pagina's

`parking-survey.html`, `traffic-counting.html`, `footfall-counting.html`,
`bike-parking-survey.html`. Elk:
- wat je meet, hoe het werkt in drie stappen, wat je krijgt;
- *The words on the buttons*: Nederlands → Engels;
- *Questions*: een FAQ, ook als `FAQPage` in JSON-LD (gelijk aan de zichtbare tekst);
- `WebPage` over de `WebApplication` (`#app`, gratis);
- de metadata van het pakket (titel ≤ 65, description 70–160, canonical, Open
  Graph, geen Twitter);
- de kale stijl van de documentatiepagina's (in `KAAL` van valideer.py);
- links naar de andere gidsen en about.html.

Erbij: links op de voorpagina (*Guides in English*) en in about.html, de
sitemap, en `llms.txt` in de root (een jonge afspraak; kost weinig).

## Later

Na een paar weken kijken (Search Console, Bing Webmaster Tools, vragen aan
ChatGPT): daarna eventueel de taalknop in de veldapps, en een beknopte Engelse
handleiding.
