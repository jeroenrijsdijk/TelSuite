#!/usr/bin/env python3
"""v3.72 wegingtest — telreconstructie, de testversie "weging naar tijd".

Jay: "zou je keuze 1 kunnen bouwen in een aparte versie, zodat ik eerst kan
testen? Als het goed is, promoveren we de nieuwe versie tot standaard". De
testversie staat aan met ?weging=tijd achter de link; het rekenwerk zelf test
functest_weging.js.

  A. Een parkeertelling maken (nagebootste GPS, nep-wegennet).
  B. telreconstructie.html?weging=tijd: de melding "Testversie" met een link naar
     de gewone versie; in de stappen "weging naar tijd (test)"; de gewichten op
     de metingen; in _reconstructie_log.csv de matcher met WEGING=tijd.
  C. telreconstructie.html zonder: geen melding, geen gewichten, de matcher
     zoals in v3.45; de reconstructieversie v3.72.

Hulp (server, CDN-omleiding, nep-Overpass) komt uit hersteltest.py ernaast.
Draaien vanuit de suite-root:  python3 _archief/overpass_rig/wegingtest.py
"""
import base64, io, os, sys, zipfile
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

LOG = """async () => {
  const zip = await JSZip.loadAsync(await bouwZipBlob());
  const f = zip.file(S.sid + '_reconstructie_log.csv');
  return f ? await f.async('string') : '';
}"""

def reconstrueer(b, veld, achter):
    ctx = b.new_context(viewport={'width': 1400, 'height': 900})
    ctx.route('**/*', lambda r: r.fulfill(status=404, body='') if any(t in r.request.url for t in
              ('basemaps.cartocdn.com', 'service.pdok.nl', 'tile.openstreetmap.org')) else route_met_osm(r))
    pg = ctx.new_page(); fouten = []
    pg.on('pageerror', lambda e: fouten.append(e.message[:160])); pg.on('dialog', lambda d: d.accept())
    pg.goto(BASIS + 'telreconstructie.html' + achter, wait_until='load'); pg.wait_for_timeout(600)
    pg.set_input_files('#file', veld)
    pg.wait_for_function("S.taps && S.taps.length === 12 && S.taps.every(t => t.status)", timeout=30000)
    pg.wait_for_timeout(500)
    uit = pg.evaluate("""() => ({
      melding: !document.getElementById('weging-test').classList.contains('hide'),
      link: (document.querySelector('#weging-test a') || {}).getAttribute ? document.querySelector('#weging-test a').getAttribute('href') : null,
      stappen: document.getElementById('stapblok').innerText,
      gewichten: S.reconEvents.filter(e => e.w !== undefined).map(e => e.w),
      versie: RECON_VERSIE })""")
    uit['log'] = pg.evaluate(LOG)
    uit['fouten'] = fouten
    ctx.close()
    return uit

with sync_playwright() as p:
    b = p.chromium.launch()

    print('== A. Een parkeertelling ==')
    ctx = nieuwe_context(b); pg = ctx.new_page()
    pg.on('dialog', lambda d: d.accept())
    pg.goto(BASIS + 'parkeertelling.html', wait_until='load'); pg.wait_for_timeout(600)
    ctx.set_geolocation({'latitude': LAT + 0.0003, 'longitude': LON + 0.00003, 'accuracy': 5})
    pg.evaluate('startSession()'); pg.wait_for_timeout(1200)
    for i in range(12):
        ctx.set_geolocation({'latitude': LAT + 0.0003 + i * 0.00012, 'longitude': LON + 0.00003, 'accuracy': 5})
        pg.wait_for_timeout(300 if i % 3 else 1200)        # soms snel achter elkaar, soms niet
        pg.evaluate("addEntry('%s','%s')" % (['goed', 'fout', 'leeg', 'spec'][i % 4], 'LR'[i % 2]))
    with pg.expect_download(timeout=20000) as d:
        pg.evaluate('exportZip()')
    veld = os.path.join('/tmp', 'wegingtest_' + d.value.suggested_filename); d.value.save_as(veld)
    ctx.close()
    eis('parkeertelling gemaakt', veld.endswith('.zip'))

    print('\n== B. ?weging=tijd ==')
    t = reconstrueer(b, veld, '?weging=tijd')
    eis('de melding "Testversie: weging naar tijd", met een link naar de gewone versie',
        t['melding'] and t['link'] == 'telreconstructie.html', (t['melding'], t['link']))
    eis('in de stappen: "weging naar tijd (test)"', 'weging naar tijd (test)' in t['stappen'], t['stappen'][-300:])
    eis('elke meting een gewicht tussen 0,2 en 1', t['gewichten'] and all(0.2 <= w <= 1 for w in t['gewichten']), t['gewichten'][:20])
    eis('de log: matcher met WEGING=tijd TAU=3 MIN=0.2', 'WEGING=tijd TAU=3 MIN=0.2' in t['log'], t['log'])
    eis('geen fout', not t['fouten'], t['fouten'])

    print('\n== C. De gewone versie ==')
    g = reconstrueer(b, veld, '')
    eis('geen melding, geen gewichten', not g['melding'] and not g['gewichten'], (g['melding'], len(g['gewichten'])))
    eis('de log: de matcher zoals in v3.45, zonder WEGING',
        'matcher;Viterbi SR=40 HOP1=4 HOP2=12 GAMMA=0.02 BETA=2\n' in g['log'] and 'WEGING' not in g['log'], g['log'])
    eis('reconstructieversie v3.72, in de log en in de pagina', g['versie'] == 'v3.72' and 'reconstructie_versie;v3.72' in g['log'], g['versie'])
    eis('geen fout', not g['fouten'], g['fouten'])
    b.close()

print('\n' + ('ALLE %d TESTS OK' % ok if fout == 0 else '%d ok, %d FOUT' % (ok, fout)))
sys.exit(1 if fout else 0)
