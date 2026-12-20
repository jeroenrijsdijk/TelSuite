# Overpass-rig (v2.49)

Regressietests voor het gedeelde Overpass-blok en de tegel-cache. Ze knippen de
blokken rechtstreeks uit de HTML op hun ankercommentaren, dus ze testen de echte
code en niet een kopie. Draai ze opnieuw na elke wijziging aan:

  - het OVP-blok (`ovpKeur` / `ovpStatusUitHttp` / `ovpBackoffMs`)
  - `leesTegels` / `cacheWaysInTiles`
  - de fetch-discipline in de parkeer-apps of in pocket
  - `overpassFetch` / `haalWayGeometrie` in telrapport en telreconstructie
  - een CSV-kopregel in een van de apps (draai dan test_zipref.py)
  - het verzamel-ZIP-formaat of de weergavestaat in telrapport

Draaien vanuit de suite-map:

    node _archief/overpass_rig/functest.js          # parkeertelling.html, 37 tests
    node _archief/overpass_rig/functest_pocket.js   # pocket_count.html, 18 tests
    node _archief/overpass_rig/functest_telrapport.js  # telrapport.html, 16 tests
    node _archief/overpass_rig/functest_tikpositie.js   # tikPositie + clusters, 9 tests
    python3 _archief/overpass_rig/valideer.py       # JS-syntax, tagbalans, byte-identiteit
    python3 _archief/overpass_rig/test_zipref.py   # ZIP-referentie tegen de exportcode
    python3 _archief/overpass_rig/check_encoding.py # geldige UTF-8 in alle tekstbestanden
    node _archief/overpass_rig/functest_verzameling.js  # verzamel-ZIP, 26 tests (npm install jszip)
    node _archief/overpass_rig/functest_legezip.js  # lege telling, 16 tests (npm install jszip papaparse)
    node _archief/overpass_rig/functest_reconpaar.js   # origineel vs _recon, 22 tests
    node _archief/overpass_rig/functest_weekknop.js    # weekprofiel-knop bovenaan, 11 tests
    node _archief/overpass_rig/functest_zijkolom.js    # ruimteverdeling zijkolom, 20 tests
    node _archief/overpass_rig/functest_coordinaten.js # welk coordinaat op de kaart, 28 tests
    node _archief/overpass_rig/functest_taartbol.js    # clusterbol als taart, 23 tests
    node _archief/overpass_rig/functest_ordenen.js     # v3.31: de indeling van Ordenen (soort, originelen, dubbel, conflict), de naam van het logboek (v3.32) en de catalogus (v3.33), 50 tests
    node _archief/overpass_rig/functest_passanten.js   # v3.34: de rekenkern van Passanten per uur (formule, poolen, richting, stilstaanders); v3.40: gaatjes tussen passages gedeeld, 26 tests
    node _archief/overpass_rig/functest_teller.js      # v3.37: het blok teller in de vijf veld-apps (vingerafdruk, wachtrij, GPC, niet meetellen), 25 tests
    node _archief/overpass_rig/functest_bezocht.js     # v3.41: _bezocht.csv na een reconstructie (herbouwBezocht): korte stukjes met een doorgang; v3.45: erdoorheen (minstens de helft gezien), nooit duur 0, 24 tests
    node _archief/overpass_rig/functest_kort.js        # v3.42: telrapport, te kort gemeten (lengte × aanwezigheid < 300 m·s: geen kleur), 12 tests
    node _archief/overpass_rig/functest_simulatieronde.js  # v3.46: simulatieronde.html: de kopieën van sim_kern.js en PASSANTEN, de ijkfactor, een week aan drukte, 12 tests
    node _archief/overpass_rig/functest_dagcurve.js    # v3.43: Passanten, de dagcurve (model, wat te scheiden is, trekkingen, CSV's); v3.44: de dagcurve van gekozen stukken, hele straat; v3.51: gelijk aan de oude union-find op tekst; v3.52: de stippen per telling (zonder ruis op de curve, gewogen gemiddeld de index); v3.53: wanneer tellen per stuk en uur (de spreiding tussen tellingen in de marge, een stuk met een eigen ritme), 63 tests
    node _archief/overpass_rig/functest_shiftsolo.js   # shift-klik isoleert telling, 27 tests
    node _archief/overpass_rig/functest_hwvoorkeur.js  # highway-voorkeur in de matcher + versiestempel, 22 tests
    node _archief/overpass_rig/functest_gpxtijd.js     # GPX-tijden in echte UTC, drie parkeer-apps, 31 tests
    node _archief/overpass_rig/functest_segmenttabel.js  # weekprofiel: tabel, 95%-marge, koppeling met het diagram, 23 tests
    python3 _archief/overpass_rig/laadtest.py          # elke pagina echt laden in Chromium, 45 tests (v3.15: deel D vervallen)
    python3 _archief/overpass_rig/hersteltest.py       # harde crash + doortellen, alle veld-apps, het wegennet van pocket (v3.27), 157 tests
    python3 _archief/overpass_rig/statictest.py        # Static door de keten: export, telrapport, verzameling, reconstructor, 24 tests
    python3 _archief/overpass_rig/opruimtest.py        # noodopslag weg na bevestigde download, en alleen dan; twee vensters (v3.8), 139 tests
    node _archief/overpass_rig/functest_kwaliteit.js   # v3.10: kwaliteitsrapport in telrapport, 33 tests (papaparse)
    python3 _archief/overpass_rig/logicatest.py        # v3.10: pocket-id bij Start, kwaliteitsrapport in Chromium, sessierij compact (v3.11/v3.12), 30 tests
    python3 _archief/overpass_rig/robuusttest.py       # v3.9: volle opslag, persist, schermslot pocket, voorpagina, telplanning ophalen (v3.65: eerst zelf opnieuw), 90 tests
    node _archief/overpass_rig/functest_planlink.js    # v3.14: planning als link, inpakken en uitpakken, 29 tests (Node 18+)
    python3 _archief/overpass_rig/planlinktest.py      # v3.14: link maken in telplanning, openen in parkeertelling/fiets/pocket; v3.15: zonder server; v3.16: capaciteitscontouren standaard uit, 51 tests
    node _archief/overpass_rig/functest_bbox.js        # v3.17: bbox-filter van telrapport, ook voor verzamelingen, 11 tests (jszip papaparse)
    python3 _archief/overpass_rig/onderhoudtest.py     # v3.17: pocket zonder _netwerk.csv, zoekTerreinen met geheugen; v3.27: tegels opruimen; v3.30: _trn geweigerd; 34 tests
    python3 _archief/overpass_rig/opslaantest.py       # v3.18: ZIP opslaan in de parkeer-apps per platform (Android, ingebouwde browser, desktop, iPhone), 48 tests
    node _archief/overpass_rig/functest_gebied.js      # v3.19: gebied vooraf ophalen: tegelset, zoekvraag, regel, 22 tests
    python3 _archief/overpass_rig/gebiedtest.py        # v3.19: gebied vooraf in de cache, lopen zonder verzoek, verversafstand, planning uit een link in telplanning; v3.20: tegelschema 3 (deel F), 51 tests
    node _archief/overpass_rig/functest_tegelcache.js  # v3.20: tegels schrijven: hele cellen, per segment, knooppunten, 13 tests
    python3 _archief/overpass_rig/stukkentest.py       # v3.21: telrapport per stuk voor fiets en auto: origineel, _recon, auto, correctietool, 21 tests
    python3 _archief/overpass_rig/herstelmeldingtest.py  # v3.22: één herstelmelding in de vijf veld-apps; Static Nederlands en in het palet van telrapport, 103 tests
    python3 _archief/overpass_rig/gpsmiddeltest.py     # v3.23: Static middelt de GPS: schatter met nagebootste ruis, app met versnelde klok, adres, 39 tests
    python3 _archief/overpass_rig/lettertypetest.py    # v3.25: lettertypen van de eigen server (fonts/), geen verzoek aan Google, 46 tests
    python3 _archief/overpass_rig/gpkgtest.py          # GeoPackage uit telrapport: van veld-app tot QGIS, met het QGIS-project, de capaciteit en de samengevatte legenda, 101 tests
                                                       # (ook sql.js@1.14.2 in node_modules; het QGIS-deel draait als
                                                       #  PyQGIS er is, via gpkg_qgis.py, anders overgeslagen)
    python3 _archief/overpass_rig/reconkaarttest.py    # v3.28: de kaart-PNG in de _recon.zip, 16 tests
    python3 _archief/overpass_rig/wegingtest.py        # v3.72/v3.73: telreconstructie weegt naar tijd: gewichten, log, versie, geen testmelding; een oude link met ?weging=tijd werkt nog, 8 tests
    python3 _archief/overpass_rig/noodtest.py          # v3.75: veld-apps, terugval op oude tegels als Overpass niet lukt: overbelast, kapot, te oud, half gedekt, vers, weer vers, pocket, 18 tests
    python3 _archief/overpass_rig/keuzetest.py         # v3.76: voorpagina, keuzehulp "Welke telling kies ik?": acht uitkomsten in NL en EN, pad, terug en opnieuw, taalwissel, focus; v3.77: tegels, kolommen, Uitgebreid tellen; v3.78: voor je begint; 194 tests
    python3 _archief/overpass_rig/deeltest.py          # v3.29: de waarschuwing bij het delen van een ZIP, 25 tests
    python3 _archief/overpass_rig/vingerafdruktest.py  # v3.30: de SHA-256 van de ZIP na het opslaan, 24 tests
    python3 _archief/overpass_rig/ordenentest.py       # v3.31: Ordenen op echte bestanden (OPFS), met en zonder move(), en alleen bekijken; v3.32: de voortgang en een logboek per ronde, 58 tests
    python3 _archief/overpass_rig/archieftest.py       # v3.33: het Overzicht van Archief: catalogus.csv, tellers, kaart, filters, route, na Uitvoeren, alleen bekijken, 42 tests
    python3 _archief/overpass_rig/passantentest.py     # v3.34: Passanten per uur: inlezen, dag en uur, kaart en labels, popup, poolen, 390 px; v3.35: het weekoverzicht; v3.36: één richting opgehoogd (verhouding uit de straat, anders × 2); v3.39: ijkfactor en een bredere marge (× 1,4); v3.40: ijkfactor × 1,05, gaatjes gedeeld; v3.42: te kort gemeten (venster < 30 s); v3.43: tabblad Dagcurve, los nagerekend; v3.44: stukken kiezen (knop, Ctrl+klik, hele straat) en de dagcurve van de keuze; v3.52: de stippen in de grafiek; v3.53: Wanneer tellen? onder het weekoverzicht; v3.54: de voortgang bij het inlezen en het origineel naast zijn reconstructie niet openen; v3.55: gemiddelden in het weekoverzicht aangevuld met de dagcurve, inzoomen op de laatste tellingen; v3.56: het dagtotaal 9–21; v3.57: Laad dagkrommen (met een zelfgemaakte kromme; v3.58: uren 0–23); v3.59: het etmaal op de kaart, 117 tests
    python3 _archief/overpass_rig/tellertest.py        # v3.37: teller/index.php in php -S (begin 409, één keer, rem, tegelijk, opslag buiten de webmap) en de voorpagina, niet meetellen, offline, 33 tests (zonder php: overgeslagen)
    python3 _archief/overpass_rig/tijdfiltertest.py    # v3.47: telrapport, de stippen na het tijdfilter, de typeknopjes en de sessielijst, en de GeoPackage; v3.48: route en rij in het tijdfilter, een eigen soort in de tabel van een clusterbol, dimmen bij een bol, clusterDekking = bollen; v3.60: het A4 van een pocket-parkeertelling; v3.61: van een bol naar zijn wegvak; v3.62: ook voor een bol zonder eigen wegvak, 43 tests
    python3 _archief/overpass_rig/capaciteittest.py    # v3.63: telrapport, de straten van een capaciteitstelling als lijn uit _netwerk.csv, het getal op het midden van de eigen tikken; uit de app, gemaakt en oud, 26 tests
    python3 _archief/overpass_rig/knipplantest.py      # v3.64: telplanning, een deel van een weg plannen (knippen op gedeelde knopen, stukken in de planning, de link heen en terug), 40 tests
    python3 _archief/overpass_rig/ophaaltest.py        # v3.65: Overpass vaker laten slagen: rechthoek met maxsize, out of memory, zelf opnieuw met aftelling, Nu proberen/Stoppen; maxsize in de telapps, 30 tests
    python3 _archief/overpass_rig/cachetest.py         # v3.66: telplanning, de cache als terugval (eigen antwoorden en de tegels van de telapps, alleen bij volledige dekking), Vernieuwen, opruimen, 29 tests
    node _archief/overpass_rig/functest_lijst.js       # v3.67: lijst naar Excel, het rekenblok LIJST: straatblokken, metingen, ontdubbelen, terreinen, vakjes; v3.68: een gebied; v3.69: jaartal, nr, plekken en het .xlsx-bestand (jszip), 37 tests
    node _archief/overpass_rig/functest_weging.js      # v3.72: telreconstructie, weging naar tijd (sinds v3.73 standaard): de fout van hto nagebouwd zonder weging, opgelost met, de gewichten, 10 tests
    python3 _archief/overpass_rig/lijsttest.py         # v3.67: telrapport, de knop lijst naar Excel: kaartbeeld, tellingen aan/uit, pocket en parkeertelling, Overpass faalt; v3.68: bezig-melding met klok, de polygoon als gebied; v3.69: .xlsx met nr en het tabblad kaart, zonder ondergrond, 38 tests
    python3 _archief/overpass_rig/snelheidtest.py      # v3.49: telrapport met 150 gemaakte tellingen: laden met voortgang, de opzoeklijsten tegen alles langs lopen, bollen/tellers/kwaliteit, hover, de acties binnen ruime tijdgrenzen; v3.50: het kale net als één laag, 27 tests
                                                       # (playwright + leaflet/jszip/papaparse/fontsource in node_modules)
    python3 _archief/overpass_rig/tekstgelijk.py oud.html nieuw.html  # zelfde tekst, woord voor woord (bij opmaakwijzigingen)

`tekstgelijk.py` is voor een opmaakwijziging zonder tekstwijziging, zoals de kale
documentatiepagina's in v3.3. Het vergelijkt alle tekst in `<title>` en `<body>`,
ook verborgen tekst, en slaat script, stijl en witruimte over. De scheidingstekens
`· — ( )` tellen niet mee; geef met `--negeer` een andere set.

`valideer.py` vergelijkt met een vorige release; pas OUD_DIR/NIEUW_DIR en de
verwachte sets (gewijzigd/verwijderd) aan. De mappen mogen ook uit de omgeving
komen (`VALIDEER_OUD`, `VALIDEER_NIEUW`). Met `VALIDEER_ZONDER_RELEASE=1` slaan
de release-controles over (welke bestanden veranderden, het nummer, de
overdracht): voor een PR zonder nieuw versienummer.

**Op GitHub** draait `.github/workflows/tests.yml` dit alles bij elke PR, zie
`docs/ONTWIKKELEN.md`. Hij vindt de tests op hun naam:
- `functest*.js`: Node, in één job, met jszip, papaparse en sql.js via `NODE_PATH`;
- `<naam>test.py` (kleine letters, eindigt op `test.py`): een browsertest met een
  eigen job; `test_zipref.py` valt daar buiten en draait in de eerste job.

Een nieuwe test met zo'n naam doet dus vanzelf mee. Een hulpscript mag niet op
`test.py` eindigen. Elke test moet bij een fout met een andere code dan 0
eindigen (`sys.exit(1)`, `process.exit(1)`); anders ziet GitHub hem als groen.

**Geen vaste tijdzone.** De runner van GitHub draait in UTC, de Claude-omgeving
in Europe/Amsterdam. Een test die een kloktijd verwacht, rekent die uit in de
tijdzone van de browser (zie `logicatest.py` A5). Faalt een test alleen op
GitHub, probeer hem dan lokaal met `TZ=UTC`.

De tests van `gpx_snap.html` zijn sinds v2.65 mee verhuisd naar de aparte gpx-tak.
IndexedDB en Overpass worden nagebouwd, dus er gaat geen verkeer de deur uit.

## Encoding

Schrijf documenten met Python of een editor, niet met een shell-heredoc
(`cat > bestand <<'EOF'`). In deze omgeving sneuvelt daarbij af en toe de eerste
byte van een multibyte-teken: "Eén" werd `E\xa9n`, ongeldige UTF-8. Het viel
niet op omdat de rest van het bestand gewoon leesbaar bleef.

Controleren kan met:

    python3 _archief/overpass_rig/check_encoding.py
