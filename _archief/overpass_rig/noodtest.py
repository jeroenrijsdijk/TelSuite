#!/usr/bin/env python3
"""v3.75 noodtest — de veld-apps vallen terug op oude tegels als Overpass niet lukt. In Chromium.

Jay: "als ik tijdens een fietsparkeertelling geen netwerk kan ophalen, omdat
overpass bezet is, kun je dan terugvallen op het netwerk dat al in de cache
staat?" Op het voorstel (alleen bij volledige dekking, meteen na één mislukte
ronde): "Akkoord".

De tegelcache wordt gezaaid met tegels van een gekozen leeftijd die de cirkel
rond het startpunt dekken (of op één na). Dan Start, met een Overpass die
overbelast is (429), kapot (500) of werkt.

  A. Fietsparkeren, Overpass overbelast, tegels van 30 dagen: de wegen komen uit
     de cache, na één verzoek; de statusregel zegt "wegen uit cache, 30 dagen oud";
     een tik snapt op een straat.
  B. Fietsparkeren, beide servers kapot: na één ronde (twee verzoeken) uit de cache.
  C. Geen terugval: tegels van 100 dagen, of een tegel ontbreekt: geen wegen,
     "wegen niet beschikbaar" of nog laden.
  D. Verse tegels (5 dagen): geen verzoek, "wegen geladen" (zoals altijd).
  E. Daarna werkt Overpass weer: verder lopen haalt vers op, en de regel zegt
     weer "wegen geladen".
  F. Parkeertelling en capaciteitstelling: hetzelfde als A (gedeeld blok).
  G. Pocket parkeren, Overpass overbelast: de wegen uit de cache, de trace zegt
     "tegelcache_oud".

Hulp (server, CDN-omleiding, nep-Overpass-raster) komt uit opruimtest.py en hersteltest.py.
Draaien vanuit de suite-root:  python3 _archief/overpass_rig/noodtest.py
"""
import os, sys, json
HIER = os.path.dirname(os.path.abspath(__file__))
_osrc = open(os.path.join(HIER, 'opruimtest.py'), encoding='utf-8').read()
exec(_osrc[:_osrc.index('\nwith sync_playwright() as p:')]
     .replace("HIER = os.path.dirname(os.path.abspath(__file__))", "HIER = %r" % HIER))

ok = fout = 0
def eis(naam, v, x=None):
    global ok, fout
    if v: ok += 1; print('  OK   ' + naam)
    else: fout += 1; print('  FOUT ' + naam + ('' if x is None else ' -> ' + str(x)[:300]))

RASTER = json.loads(OSM)['elements']
M = 1 / 111320
REQ = []
SCEN = {'1': 'ok', '2': 'ok'}
def route_nood(r, *_):
    u = r.request.url
    if 'overpass' not in u:
        return route(r)
    server = '1' if 'overpass-api.de' in u else '2'
    REQ.append(server)
    sc = SCEN[server]
    if sc == '429':
        return r.fulfill(status=429, body='rate limited', content_type='text/plain')
    if sc == '500':
        return r.fulfill(status=500, body='kapot', content_type='text/plain')
    return r.fulfill(body=json.dumps({'version': 0.6, 'elements': RASTER}), content_type='application/json')

def context(b):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True, permissions=['geolocation'],
                        geolocation={'latitude': LAT, 'longitude': LON, 'accuracy': 5})
    ctx.route('**/*', route_nood)
    return ctx

# De tegels die de cirkel (r m) rond (lat, lon) raakt, zoals leesTegels ze zoekt, met
# alle wegen van het raster, schema 3, 'dagen' oud. Met mis=True ontbreekt er één.
ZAAI = """([lat, lon, r, dagen, mis]) => _tileDb().then(db => new Promise(res => {
  var mPerLat = 111320, mPerLon = 111320 * Math.cos(lat * Math.PI / 180);
  var dLat = r / mPerLat, dLon = r / mPerLon, keys = [];
  for (var ty = Math.floor((lat - dLat) / TILE_DEG_SHARED); ty <= Math.floor((lat + dLat) / TILE_DEG_SHARED); ty++)
    for (var tx = Math.floor((lon - dLon) / TILE_DEG_SHARED); tx <= Math.floor((lon + dLon) / TILE_DEG_SHARED); tx++)
      keys.push('t_' + ty + '_' + tx);
  if (mis) keys = keys.slice(1);
  var tx_ = db.transaction('tiles', 'readwrite'), st = tx_.objectStore('tiles');
  keys.forEach(k => st.put({key: k, ts: Date.now() - dagen * 86400000, v: 3, ways: %s}));
  tx_.oncomplete = () => res(keys.length);
}))""" % json.dumps(RASTER)
BADGE = "document.getElementById('snapStatus').textContent"

def veldapp(b, app, dagen, s1, s2, mis=False, wacht=2500):
    REQ.clear(); SCEN['1'], SCEN['2'] = s1, s2
    ctx = context(b); pg = ctx.new_page(); f = []
    pg.on('pageerror', lambda e: f.append(e.message[:160])); pg.on('dialog', lambda dl: dl.accept())
    pg.goto(BASIS + app, wait_until='load'); pg.wait_for_timeout(500)
    n = pg.evaluate(ZAAI, [LAT, LON, pg.evaluate('ROAD_FETCH_RADIUS'), dagen, mis]) if dagen is not None else 0
    pg.evaluate('startSession()'); pg.wait_for_timeout(wacht)
    uit = pg.evaluate("({n: snap.networkElements.length, status: snap.status, cache: snap.netwerkUitCache || null})")
    uit['badge'] = pg.evaluate(BADGE); uit['req'] = list(REQ); uit['tegels'] = n
    return ctx, pg, f, uit

with sync_playwright() as p:
    b = p.chromium.launch()

    print('== A. Fietsparkeren: Overpass overbelast, tegels van 30 dagen ==')
    ctx, pg, f, u = veldapp(b, 'fietsparkeren.html', 30, '429', '429')
    eis('de wegen komen uit de cache (%d tegels gezaaid)' % u['tegels'], u['n'] > 0 and u['cache'], u)
    eis('na één verzoek (een volle server: niet ook de tweede, niet opnieuw)', u['req'] == ['1'], u['req'])
    eis('de statusregel: "wegen uit cache, 30 dagen oud"', u['badge'] == '• wegen uit cache, 30 dagen oud', u['badge'])
    pg.evaluate("addEntry('fiets','L')"); pg.wait_for_timeout(300)
    tik = pg.evaluate("entries[entries.length-1]")
    eis('een tik snapt op een straat', tik and tik.get('osmWayId'), tik)
    eis('geen JS-fouten', not f, f)

    print('\n== E. Daarna werkt Overpass weer ==')
    SCEN['1'] = SCEN['2'] = 'ok'; REQ.clear()
    for i in range(1, 6):
        ctx.set_geolocation({'latitude': LAT + i * 60 * M, 'longitude': LON, 'accuracy': 5}); pg.wait_for_timeout(600)
    pg.wait_for_timeout(1200)
    u2 = pg.evaluate("({cache: snap.netwerkUitCache || null})"); bd = pg.evaluate(BADGE)
    eis('verder lopen haalt vers op, en de regel zegt weer "wegen geladen"',
        REQ and not u2['cache'] and bd in ('• wegen geladen', '• gesnapped – wacht even'), (REQ, u2, bd))
    ctx.close()

    print('\n== B. Fietsparkeren: beide servers kapot ==')
    ctx, pg, f, u = veldapp(b, 'fietsparkeren.html', 30, '500', '500', wacht=3000)
    eis('na één ronde (beide servers één keer) uit de cache', u['n'] > 0 and u['cache'] and sorted(u['req']) == ['1', '2'], u)
    eis('geen JS-fouten', not f, f)
    ctx.close()

    print('\n== C. Geen terugval ==')
    ctx, pg, f, u = veldapp(b, 'fietsparkeren.html', 100, '429', '429')
    eis('tegels van 100 dagen: geen wegen, "wegen niet beschikbaar"',
        u['n'] == 0 and not u['cache'] and u['badge'] == '• wegen niet beschikbaar', u)
    ctx.close()
    ctx, pg, f, u = veldapp(b, 'fietsparkeren.html', 30, '429', '429', mis=True)
    eis('een tegel ontbreekt: geen wegen (alleen bij volledige dekking)', u['n'] == 0 and not u['cache'], u)
    ctx.close()
    ctx, pg, f, u = veldapp(b, 'fietsparkeren.html', None, '429', '429')
    eis('lege cache: geen wegen, zoals vroeger', u['n'] == 0 and u['badge'] == '• wegen niet beschikbaar', u)
    ctx.close()

    print('\n== D. Verse tegels ==')
    ctx, pg, f, u = veldapp(b, 'fietsparkeren.html', 5, '429', '429')
    eis('tegels van 5 dagen: geen verzoek, "wegen geladen" (zoals altijd)',
        u['n'] > 0 and u['req'] == [] and not u['cache'] and u['badge'] in ('• wegen geladen', '• gesnapped – wacht even'), u)
    ctx.close()

    print('\n== F. Parkeertelling en capaciteitstelling ==')
    for app in ('parkeertelling.html', 'capaciteitstelling.html'):
        ctx, pg, f, u = veldapp(b, app, 45, '429', '429')
        eis('%s: uit de cache, "45 dagen oud"' % app, u['n'] > 0 and u['badge'] == '• wegen uit cache, 45 dagen oud' and u['req'] == ['1'], u)
        eis('%s: geen JS-fouten' % app, not f, f)
        ctx.close()

    print('\n== G. Pocket parkeren ==')
    REQ.clear(); SCEN['1'] = SCEN['2'] = '429'
    ctx = context(b); pg = ctx.new_page(); f = []
    pg.on('pageerror', lambda e: f.append(e.message[:160])); pg.on('dialog', lambda dl: dl.accept())
    pg.goto(BASIS + 'pocket_count.html#parkeren', wait_until='load'); pg.wait_for_timeout(500)
    pg.evaluate(ZAAI, [LAT, LON, pg.evaluate('SNAP_ROAD_FETCH_RADIUS'), 30, False])
    for i in range(4):
        ctx.set_geolocation({'latitude': LAT + i * 10 * M, 'longitude': LON, 'accuracy': 5}); pg.wait_for_timeout(700)
    pg.wait_for_timeout(1500)
    pk = pg.evaluate("({el: Object.keys(snap.elements).length, trace: snap.trace.map(t => t.event + ' ' + (t.snap_path || '')).filter(e => /fetch|tegel/.test(e))})")
    eis('de wegen uit de cache, de trace zegt "tegelcache_oud" en de bron "tegel_oud"',
        pk['el'] > 0 and any(t.startswith('tegelcache_oud') for t in pk['trace']) and any('bron:tegel_oud' in t for t in pk['trace']), (pk, REQ))
    eis('geen JS-fouten', not f, f)
    ctx.close()
    b.close()

print('\n' + ('ALLE %d TESTS OK' % ok if fout == 0 else '%d ok, %d FOUT' % (ok, fout)))
sys.exit(1 if fout else 0)
