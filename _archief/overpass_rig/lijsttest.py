#!/usr/bin/env python3
"""v3.67 — Telrapport: lijst naar Excel, de knop in de browser.

Jay: "na selectie van een gebied, maak daarvan een lijst: straatnaam, wegvak
tussen straat1 en straat2, en daarvan de getelde vrije en bezette plaatsen, per
meting naast elkaar." Het rekenwerk staat in functest_lijst.js; hier de knop:
wat hij uit telrapport haalt (tellingen die aan staan, tikken in het kaartbeeld,
gelopen stukken, namen) en het bestand dat eruit komt.

Een gemaakt wegennet in meters rond (LAT, LON):
  Hoofdstraat (2001) oost van x=0 tot 600, in drie stukken van 200 m;
  Eerste (2002) bij x=200, Tweede (2003) bij x=400 (Tweede alleen in Overpass);
  parkeervlak 2901 ten zuiden van x=505..540.
Drie pocket-tellingen (parkeren):
  A  1 okt 21:30–21:45  Hoofdstraat stuk 1: 6 tikken (1 leeg), een tweede
     doorgang over dezelfde plek, 2 tikken in het vlak, 1 tik ver buiten beeld;
     bezocht ook stuk 2 (Tweede–eind) zonder tik.
  B  1 okt 21:48–21:55  Eerste: 3 bezet. Drie minuten na A: dezelfde meting.
  C  2 okt 11:00–11:10  Hoofdstraat stuk 1: 2 leeg, 1 bezet.
En een parkeertelling (auto):
  D  3 okt 09:00–09:10  Hoofdstraat: goed, fout, spec, leeg, leeg; één tik
     niet gesnapt.

  A. De lijst: kop, rijen, vakjes, ontdubbeld, terrein, buiten beeld niet mee;
     het bestand (naam, BOM, puntkomma, CRLF); één Overpass-vraag.
  B. Een telling uitgezet: die meting valt weg.
  C. Overpass faalt: toch een bestand, met een melding; Tweede onbekend, dus
     Hoofdstraat Eerste–eind; geen terreinregel.
  D. Geen parkeertelling in beeld: een melding, geen bestand.
  E. Met de parkeertelling erbij: een derde meting; vrij = leeg, bezet = goed,
     fout en spec.
  F. (v3.68) De knop laat zien dat hij bezig is: meteen na de klik een tekst,
     tijdens een trage Overpass een klok die doortelt en een pulserend bolletje;
     een tweede klik doet niets; daarna de knop terug.
  G. (v3.68) Een getekende polygoon is het gebied: alleen de blokken met hun
     midden erin, heel (ook de tikken buiten de polygoon); geen terrein buiten;
     een meting zonder iets in de polygoon valt weg.

Hulp (server, CDN-omleiding) komt uit hersteltest.py ernaast.
Draaien vanuit de suite-root:  python3 _archief/overpass_rig/lijsttest.py
"""
import json, math, os, re, sys, tempfile, urllib.parse, zipfile
HIER = os.path.dirname(os.path.abspath(__file__))
_hsrc = open(os.path.join(HIER, 'hersteltest.py'), encoding='utf-8').read()
exec(_hsrc.split('\nok = fout = 0\n')[0].replace(
    "HIER = os.path.dirname(os.path.abspath(__file__))", "HIER = %r" % HIER))
exec(_hsrc[_hsrc.index('LAT, LON = 51.8500'):_hsrc.index('def bevries(pg):')])

ok = fout = 0
def eis(naam, v, x=None):
    global ok, fout
    if v: ok += 1; print('  OK   ' + naam)
    else: fout += 1; print('  FOUT ' + naam + ('' if x is None else ' -> ' + str(x)[:400]))

TMP = tempfile.mkdtemp(prefix='lijsttest_')
KX, KY = 111320 * math.cos(LAT * math.pi / 180), 110574
P = lambda x, y: (round(LAT + y / KY, 6), round(LON + x / KX, 6))
wkt = lambda pts: ', '.join('%.6f %.6f' % (o, a) for a, o in pts)

HOOFD = [[P(0, 0), P(100, 0), P(200, 0)], [P(200, 0), P(300, 0), P(400, 0)], [P(400, 0), P(500, 0), P(600, 0)]]
EERSTE = [P(200, -100), P(200, 0), P(200, 100)]
TWEEDE = [P(400, 0), P(400, 120)]
VLAK = [P(505, -10), P(540, -10), P(540, -30), P(505, -30), P(505, -10)]

def pocket_zip(sid, datum, start, eind, tikken, netwerk, bezocht=()):
    """tikken: (tijd, type, x, y, way, seg, straat); netwerk: (way, seg, n, pts); bezocht: (way, seg, van, tot, n_tel)."""
    pad = os.path.join(TMP, sid + '.zip')
    with zipfile.ZipFile(pad, 'w') as z:
        z.writestr(sid + '_sessie.csv', 'sessie_id;datum;start_tijd;eind_tijd;app_type;type;n_waarnemingen;modus;richting_a;richting_b\n'
                   '%s;%s;%s %s;%s %s;pocket;parkeren;%d;parkeren;;\n' % (sid, datum, datum, start, datum, eind, len(tikken)))
        z.writestr(sid + '_telregels.csv', 'sessie_id;nr;tijdstip;type;lat;lon;osm_way_id;segment_index;straat;conf;conf_level;'
                   'gps_stab;gps_level;richting;snelheid\n' + ''.join(
                       '%s;%d;%s %s;%s;%.6f;%.6f;%s;%d;%s;0.9;green;0.9;green;rechts;1.2\n'
                       % ((sid, i + 1, datum, t[0], t[1]) + P(t[2], t[3]) + (t[4], t[5], t[6])) for i, t in enumerate(tikken)))
        z.writestr(sid + '_netwerk.csv', 'osm_way_id;segment_index;segment_count;highway;geometrie_wkt\n' + ''.join(
            '%s;%d;%d;residential;LINESTRING (%s)\n' % (w, s, n, wkt(pts)) for w, s, n, pts in netwerk))
        if bezocht:
            z.writestr(sid + '_bezocht.csv', 'sessie_id;datum;osm_way_id;segment_index;segment_count;straat;start_tijd;eind_tijd;duur_sec;n_gps;n_tellingen\n'
                       + ''.join('%s;%s;%s;%d;3;Hoofdstraat;%s;%s;60;12;%d\n' % (sid, datum, w, s, a, b, n) for w, s, a, b, n in bezocht))
    return pad

NET_HOOFD = [('2001', i, 3, HOOFD[i]) for i in range(3)]
A = pocket_zip('20261001_213000_avd_pkt_p', '2026-10-01', '21:30:00', '21:45:00', [
    ('21:31:00', 'bezet', 220, 4, '2001', 1, 'Hoofdstraat'), ('21:31:05', 'bezet', 240, 4, '2001', 1, 'Hoofdstraat'),
    ('21:31:10', 'leeg', 260, 4, '2001', 1, 'Hoofdstraat'), ('21:31:15', 'bezet', 280, 4, '2001', 1, 'Hoofdstraat'),
    ('21:31:25', 'bezet', 320, 4, '2001', 1, 'Hoofdstraat'), ('21:31:30', 'bezet', 340, 4, '2001', 1, 'Hoofdstraat'),
    ('21:40:00', 'leeg', 241, 5, '2001', 1, 'Hoofdstraat'),                                   # tweede doorgang, dezelfde plek
    ('21:42:00', 'bezet', 520, -20, '2001', 2, 'Hoofdstraat'), ('21:42:05', 'bezet', 525, -20, '2001', 2, 'Hoofdstraat'),
    ('21:44:00', 'bezet', 5000, 4, '2001', 2, 'Hoofdstraat')],                                # ver buiten beeld
    NET_HOOFD, [('2001', 1, '21:31:00', '21:32:00', 6), ('2001', 2, '21:41:00', '21:43:00', 0)])
B = pocket_zip('20261001_214800_avb_pkt_p', '2026-10-01', '21:48:00', '21:55:00', [
    ('21:49:00', 'bezet', 204, 30, '2002', 0, 'Eerste'), ('21:49:05', 'bezet', 204, 45, '2002', 0, 'Eerste'),
    ('21:49:10', 'bezet', 204, 60, '2002', 0, 'Eerste')], [('2002', 0, 1, EERSTE)])
C = pocket_zip('20261002_110000_dag_pkt_p', '2026-10-02', '11:00:00', '11:10:00', [
    ('11:01:00', 'leeg', 230, 4, '2001', 1, 'Hoofdstraat'), ('11:01:05', 'leeg', 250, 4, '2001', 1, 'Hoofdstraat'),
    ('11:01:10', 'bezet', 270, 4, '2001', 1, 'Hoofdstraat')], NET_HOOFD, [('2001', 1, '11:01:00', '11:02:00', 3)])

TEL_KOP = 'sessie_id;nr;tijdstip;type;zijde;straat;lat_marker;lon_marker;lat_gps;lon_gps;snapped;osm_way_id;hdg_kompas;hdg_gps;hdg_osm;hdg_gebruikt'
SD = '20261003_090000_par'
D = os.path.join(TMP, SD + '_car.zip')
with zipfile.ZipFile(D, 'w') as z:
    z.writestr(SD + '_sessie.csv', 'sessie_id;teller;datum;start_tijd;eind_tijd;app_type;n_waarnemingen\n'
               '%s;Jay;2026-10-03;2026-10-03 09:00:00;2026-10-03 09:10:00;auto;6\n' % SD)
    z.writestr(SD + '_telregels.csv', TEL_KOP + '\n' + ''.join(
        '%s;%d;2026-10-03 09:0%d:00;%s;R;Hoofdstraat;%.6f;%.6f;%.6f;%.6f;%s;2001;0;0;0;0\n'
        % ((SD, i + 1, i, typ) + P(x, 4) + P(x, 6) + (s,))
        for i, (typ, x, s) in enumerate([('goed', 230, '1'), ('fout', 250, '1'), ('spec', 270, '1'), ('leeg', 290, '1'),
                                         ('leeg', 310, '1'), ('goed', 330, '0')])))
    z.writestr(SD + '_straten.csv', 'sessie_id;naam;osm_way_ids;goed;fout;leeg;spec;totaal;bezet;vrij;bezettingsgraad_pct;eerste_waarneming;laatste_waarneming\n'
               '%s;Hoofdstraat;2001;1;1;2;1;5;3;2;60;;\n' % SD)
    z.writestr(SD + '_netwerk.csv', 'osm_way_id;highway;geometrie_wkt\n2001;residential;LINESTRING (%s)\n'
               % wkt(HOOFD[0] + HOOFD[1][1:] + HOOFD[2][1:]))

def ovp_way(wid, pts, tags):
    return {'type': 'way', 'id': wid, 'geometry': [{'lat': a, 'lon': o} for a, o in pts], 'tags': tags}
OSM_LIJST = json.dumps({'version': 0.6, 'elements': [
    ovp_way(2001, HOOFD[0] + HOOFD[1][1:] + HOOFD[2][1:], {'highway': 'residential', 'name': 'Hoofdstraat'}),
    ovp_way(2002, EERSTE, {'highway': 'residential', 'name': 'Eerste'}),
    ovp_way(2003, TWEEDE, {'highway': 'tertiary', 'name': 'Tweede'}),
    ovp_way(2901, VLAK, {'amenity': 'parking', 'parking': 'surface'})]})

def open_rapport(b, osm_ok=True, zips=(A, B, C)):
    vragen = []
    def r_(r):
        u = r.request.url
        if 'overpass' in u:
            vragen.append(urllib.parse.unquote_plus(u))
            if not osm_ok: return r.fulfill(status=500, body='')                # een fout, geen limiet: korte pauzes
            return r.fulfill(body=OSM_LIJST, content_type='application/json')
        if u.split('?')[0].endswith(('leaflet.css', 'leaflet.min.css')):
            return r.fulfill(body=open(os.path.join(NM, 'leaflet/dist/leaflet.css'), 'rb').read(), content_type='text/css')
        return route(r)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True); ctx.route('**/*', r_)
    pg = ctx.new_page(); fouten, meldingen = [], []
    pg.on('pageerror', lambda e: fouten.append(e.message[:160]))
    pg.on('dialog', lambda d: (meldingen.append(d.message), d.accept()))
    pg.goto(BASIS + 'telrapport.html', wait_until='load'); pg.wait_for_timeout(600)
    pg.set_input_files('#file-input', list(zips)); pg.wait_for_timeout(2500)
    zw, nw = P(-50, -150), P(650, 150)
    pg.evaluate('map.fitBounds([[%f,%f],[%f,%f]], {animate:false})' % (zw + nw)); pg.wait_for_timeout(300)
    return ctx, pg, fouten, meldingen, vragen

def lijst(pg, verwacht=True):
    if not verwacht:
        pg.evaluate("document.getElementById('export-lijst-btn').click()"); pg.wait_for_timeout(1500)
        return None, None
    with pg.expect_download(timeout=20000) as d:
        pg.evaluate("document.getElementById('export-lijst-btn').click()")
    pad = os.path.join(TMP, d.value.suggested_filename); d.value.save_as(pad)
    return d.value.suggested_filename, open(pad, 'rb').read().decode('utf-8')

def rijen(tekst): return [r.split(';') for r in tekst.lstrip('﻿').split('\r\n') if r]

with sync_playwright() as p:
    b = p.chromium.launch()

    print('== A. De lijst ==')
    ctx, pg, fouten, meldingen, vragen = open_rapport(b)
    eis('drie tellingen geladen', len(pg.evaluate('Object.keys(sessions)')) == 3, pg.evaluate('Object.keys(sessions)'))
    vragen.clear()
    naam, tekst = lijst(pg)
    R = rijen(tekst)
    eis('de bestandsnaam: telrapport_lijst_<jjjjmmdd_uumm>.csv', re.fullmatch(r'telrapport_lijst_\d{8}_\d{4}\.csv', naam), naam)
    eis('UTF-8 met BOM, puntkomma, CRLF', tekst.startswith('﻿') and '\r\n' in tekst and ';' in tekst)
    eis('de kop: twee metingen (A en B samen), op hun begin',
        R[0] == ['straat', 'tussen', 'en', 'lengte_m', '01-10 21:30 vrij', '01-10 21:30 bezet', '02-10 11:00 vrij', '02-10 11:00 bezet'], R[0])
    rij = lambda *k: next((r for r in R[1:] if r[:len(k)] == list(k)), None)
    eis('Hoofdstraat Eerste–Tweede: 1 vrij 5 bezet (de tweede doorgang telt niet), en 2 vrij 1 bezet',
        rij('Hoofdstraat', 'Eerste', 'Tweede') == ['Hoofdstraat', 'Eerste', 'Tweede', '200', '1', '5', '2', '1'], rij('Hoofdstraat', 'Eerste', 'Tweede'))
    eis('Hoofdstraat Tweede–eind: bezocht, niet geteld; in de dagmeting niet gelopen',
        rij('Hoofdstraat', 'Tweede', 'eind') == ['Hoofdstraat', 'Tweede', 'eind', '200', 'bezocht, niet geteld', '', '—', '—'], rij('Hoofdstraat', 'Tweede', 'eind'))
    eis('Eerste (uit telling B, in de avondmeting): 0 vrij 3 bezet',
        rij('Eerste', 'Hoofdstraat', 'eind') == ['Eerste', 'Hoofdstraat', 'eind', '100', '0', '3', '—', '—'], rij('Eerste', 'Hoofdstraat', 'eind'))
    eis('een blok zonder tik en zonder bezoek staat er niet in', not rij('Hoofdstraat', 'Eerste', 'eind'), R)
    ter = [r for r in R[1:] if r[0].startswith('Parkeerterrein')]
    eis('het terrein: één regel na de straten, 0 vrij 2 bezet',
        len(ter) == 1 and ter[0][0] == 'Parkeerterrein (OSM 2901) bij Hoofdstraat' and ter[0][4:] == ['0', '2', '—', '—']
        and R.index(ter[0]) == len(R) - 1, R)
    eis('de tik ver buiten beeld telt niet mee (geen "niet ingedeeld")', not any(r[0].startswith('(niet ingedeeld') for r in R), R)
    eis('één Overpass-vraag: straten met naam en parkeervlakken, in het kaartbeeld',
        len(vragen) == 1 and '["highway"]["name"]' in vragen[0] and '["amenity"="parking"]' in vragen[0] and 'maxsize' in vragen[0], vragen)
    eis('geen melding, geen fout', not meldingen and not fouten, (meldingen, fouten))
    eis('de knop heeft daarna zijn tekst terug', pg.evaluate("document.getElementById('export-lijst-btn').textContent.trim()") == 'lijst naar Excel (CSV)')

    print('\n== B. Een telling uit ==')
    pg.evaluate("sessions['20261002_110000_dag_pkt_p'].visible = false")
    _, tekst = lijst(pg); R = rijen(tekst)
    eis('alleen de avondmeting', R[0][4:] == ['01-10 21:30 vrij', '01-10 21:30 bezet'], R[0])
    ctx.close()

    print('\n== C. Overpass faalt ==')
    ctx, pg, fouten, meldingen, vragen = open_rapport(b, osm_ok=False)
    _, tekst = lijst(pg); pg.wait_for_timeout(300); R = rijen(tekst)
    rij = lambda *k: next((r for r in R[1:] if r[:len(k)] == list(k)), None)
    eis('toch een bestand, met een melding over OpenStreetMap', len(meldingen) == 1 and 'OpenStreetMap gaf geen antwoord' in meldingen[0], meldingen)
    h = rij('Hoofdstraat', 'Eerste', 'eind')
    eis('Tweede onbekend: Hoofdstraat Eerste–eind, de plekken van het vlak tellen bij de straat (1 vrij 7 bezet)',
        h == ['Hoofdstraat', 'Eerste', 'eind', '400', '1', '7', '2', '1'], h)
    eis('geen terreinregel', not any(r[0].startswith('Parkeerterrein') for r in R), R)
    eis('geen fout', not fouten, fouten)
    ctx.close()

    print('\n== D. Geen parkeertelling in beeld ==')
    ctx, pg, fouten, meldingen, vragen = open_rapport(b)
    pg.evaluate('map.setView([%f,%f], 16, {animate:false})' % P(20000, 20000)); pg.wait_for_timeout(300)
    vragen.clear()
    lijst(pg, verwacht=False)
    eis('een melding, geen Overpass-vraag', len(meldingen) == 1 and 'geen parkeertelling' in meldingen[0] and not vragen, (meldingen, vragen))
    ctx.close()

    print('\n== E. Met een parkeertelling ==')
    ctx, pg, fouten, meldingen, vragen = open_rapport(b, zips=(A, B, C, D))
    _, tekst = lijst(pg); R = rijen(tekst)
    rij = lambda *k: next((r for r in R[1:] if r[:len(k)] == list(k)), None)
    eis('drie metingen; de parkeertelling als derde', R[0][8:] == ['03-10 09:00 vrij', '03-10 09:00 bezet'], R[0])
    eis('Hoofdstraat Eerste–Tweede: 2 vrij, 3 bezet (goed, fout, spec); de niet gesnapte tik niet',
        rij('Hoofdstraat', 'Eerste', 'Tweede') == ['Hoofdstraat', 'Eerste', 'Tweede', '200', '1', '5', '2', '1', '2', '3'], rij('Hoofdstraat', 'Eerste', 'Tweede'))
    eis('geen melding, geen fout', not meldingen and not fouten, (meldingen, fouten))
    ctx.close()

    print('\n== F. Bezig (v3.68) ==')
    ctx, pg, fouten, meldingen, vragen = open_rapport(b)
    vragen.clear()
    pg.evaluate("""() => { const echt = overpassFetch;
        overpassFetch = function (q, ok, fail, prog) { if (prog) prog('verbinden met overpass-api.de');
                                                       setTimeout(function () { echt(q, ok, fail, prog); }, 2600); }; }""")
    with pg.expect_download(timeout=20000) as d:
        direct = pg.evaluate("""() => { const k = document.getElementById('export-lijst-btn'); k.click();
            return { tekst: k.textContent.trim(), uit: k.disabled, puls: k.classList.contains('bezig') }; }""")
        pg.wait_for_timeout(1700)
        later = pg.evaluate("""() => { const k = document.getElementById('export-lijst-btn');
            return { tekst: k.textContent.trim(), uit: k.disabled,
                     anim: getComputedStyle(k.querySelector('.dot')).animationName }; }""")
        pg.evaluate("document.getElementById('export-lijst-btn').click()")
    eis('meteen na de klik: "⏳ lijst: tellingen verzamelen…", de knop uit, het bolletje pulseert',
        direct == {'tekst': '\u23f3 lijst: tellingen verzamelen\u2026', 'uit': True, 'puls': True}, direct)
    eis('tijdens het wachten op Overpass: wat hij doet, en een klok in seconden',
        re.fullmatch('\u23f3 lijst: straatnamen: verbinden met overpass-api\\.de\u2026 [12] s', later['tekst'])
        and later['uit'] and later['anim'] == 'dotPuls', later)
    pg.wait_for_timeout(400)
    eis('een tweede klik tijdens het werk: geen tweede lijst, geen tweede vraag', len(vragen) == 1, vragen)
    na = pg.evaluate("""() => { const k = document.getElementById('export-lijst-btn');
        return { tekst: k.textContent.trim(), uit: k.disabled, puls: k.classList.contains('bezig'), cursor: k.style.cursor }; }""")
    eis('daarna de knop terug', na == {'tekst': 'lijst naar Excel (CSV)', 'uit': False, 'puls': False, 'cursor': ''}, na)
    eis('geen melding, geen fout', not meldingen and not fouten, (meldingen, fouten))
    ctx.close()

    print('\n== G. De polygoon (v3.68) ==')
    ctx, pg, fouten, meldingen, vragen = open_rapport(b)
    def polygoon(x0, x1, y0, y1):
        pts = [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
        pg.evaluate('(p) => { clearPolygonShape(); polyShape = L.polygon(p).addTo(map); }', [list(q) for q in pts])
    polygoon(250, 450, -40, 150)     # het midden van Eerste–Tweede (x=300) erin; Eerste (x=200) en Tweede–eind (x=500) niet
    _, tekst = lijst(pg); R = rijen(tekst)
    eis('alleen Hoofdstraat Eerste–Tweede, heel: ook de tikken bij x=220 en 240 buiten de polygoon tellen mee',
        R[1:] == [['Hoofdstraat', 'Eerste', 'Tweede', '200', '1', '5', '2', '1']], R)
    polygoon(150, 450, -40, 150)
    _, tekst = lijst(pg); R = rijen(tekst)
    eis('met Eerste-noord erbij: twee regels; Tweede–eind en het terrein (midden x=500 en 522) niet',
        [r[:3] for r in R[1:]] == [['Eerste', 'Hoofdstraat', 'eind'], ['Hoofdstraat', 'Eerste', 'Tweede']], R)
    polygoon(150, 250, 10, 150)
    _, tekst = lijst(pg); R = rijen(tekst)
    eis('alleen Eerste-noord: de dagmeting heeft daar niets en valt weg',
        R[0][4:] == ['01-10 21:30 vrij', '01-10 21:30 bezet'] and R[1:] == [['Eerste', 'Hoofdstraat', 'eind', '100', '0', '3']], R)
    polygoon(1000, 1200, 500, 700)
    lijst(pg, verwacht=False)
    eis('een polygoon zonder tellingen: een melding over de polygoon, geen bestand',
        len(meldingen) == 1 and 'de polygoon' in meldingen[0], meldingen)
    eis('geen fout', not fouten, fouten)
    ctx.close()
    b.close()

print('\n' + (('%d ok, %d FOUT' % (ok, fout)) if fout else 'ALLE %d TESTS OK' % ok))
sys.exit(1 if fout else 0)
