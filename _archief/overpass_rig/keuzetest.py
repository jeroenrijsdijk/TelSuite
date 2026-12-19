#!/usr/bin/env python3
"""v3.76 keuzetest — de keuzehulp "Welke telling kies ik?" op de voorpagina.

Jay: "Welke telmethode kies ik? Het blijkt lastig uit elkaar te houden." en
"Begin dan bij: wat wil ik tellen? Alles dat beweegt, alles wat stilstaat, en
dan verder."

  A. Elke weg door de boom eindigt bij de goede kaart: die krijgt .gekozen,
     de link "Open deze telling" wijst naar dezelfde pagina, en er is precies
     één kaart gekozen. Acht uitkomsten, in het Nederlands en het Engels.
  B. Het pad bovenaan noemt de gekozen stappen.
  C. Terug en opnieuw: terug gaat één stap terug en haalt de markering weg;
     opnieuw begint bij de eerste vraag.
  D. Van taal wisselen midden in de boom houdt de stap vast en vertaalt hem.
  E. Toetsenbord: na een keuze staat de focus in de keuzehulp.
  F. Geen fouten in de console.

Hulp (server, CDN-omleiding, lettertypen) komt uit laadtest.py ernaast.
Draaien vanuit de suite-root:  python3 _archief/overpass_rig/keuzetest.py
"""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HIER, 'laadtest.py'), encoding='utf-8').read()
exec(_src.split('ok = fout = 0')[0])             # ROOT, NM, route, srv, BASIS
from playwright.sync_api import sync_playwright

ok = fout = 0
def eis(naam, v, x=None):
    global ok, fout
    if v: ok += 1; print('  OK   ' + naam)
    else: fout += 1; print('  FOUT ' + naam + ('' if x is None else ' -> ' + str(x)[:300]))

# Pad (knopnummers per vraag) -> verwachte href van de kaart
WEGEN = [
    ([0, 0],    'traffic_counter.html',       None),
    ([0, 1, 0], 'pocket_count.html',          'Simpel'),
    ([0, 1, 1], 'pocket_count.html',          'Transect'),
    ([0, 1, 2], 'pocket_count.html',          'Winkelstraat'),
    ([1, 0],    'fietsparkeren.html',         None),
    ([1, 1, 0], 'pocket_count.html#parkeren', None),
    ([1, 1, 1], 'parkeertelling.html',        None),
    ([1, 1, 2], 'capaciteitstelling.html',    None),
]
STAND = """(()=>({
  gekozen: [...document.querySelectorAll('a.mode-card.gekozen')].map(a=>a.getAttribute('href')),
  open: (document.querySelector('#keuze-stap a.keuze-open')||{getAttribute:()=>null}).getAttribute('href'),
  titel: (document.querySelector('.keuze-uitkomst b')||{}).textContent||null,
  uitleg: (document.querySelector('.keuze-uitkomst p')||{}).textContent||null,
  vraag: (document.querySelector('.keuze-vraag')||{}).textContent||null,
  knoppen: document.querySelectorAll('#keuze-stap .keuze-opties button').length,
  pad: document.getElementById('keuze-pad').textContent,
  focus: !!document.activeElement.closest('#keuze')
}))()"""

def kies(pg, i):
    pg.locator('#keuze-stap .keuze-opties button').nth(i).click()

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    fouten = []
    for taal in ('nl', 'en'):
        ctx = b.new_context(viewport={'width': 390, 'height': 844})
        ctx.route('**/*', route)
        ctx.add_init_script("localStorage.setItem('tc_lang', %r)" % taal)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: fouten.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and fouten.append(m.text))
        pg.goto(BASIS + 'index.html')
        print('\n[%s]' % taal)
        s = pg.evaluate(STAND)
        eis('A0 eerste vraag met twee knoppen', s['knoppen'] == 2 and s['vraag'], s)
        eis('A0 nog niets gekozen', s['gekozen'] == [] and s['pad'] == '', s)
        for pad, href, modus in WEGEN:
            pg.reload()
            for i in pad: kies(pg, i)
            s = pg.evaluate(STAND)
            naam = '%s -> %s' % (pad, href)
            eis('A ' + naam + ': één kaart gekozen', s['gekozen'] == [href], s['gekozen'])
            eis('A ' + naam + ': open-link', s['open'] == href, s['open'])
            eis('A ' + naam + ': titel en uitleg', bool(s['titel']) and len(s['uitleg'] or '') > 40, s)
            if modus and taal == 'nl':
                eis('A ' + naam + ': uitleg noemt de modus ' + modus, modus in s['uitleg'], s['uitleg'])
            eis('B ' + naam + ': pad heeft %d stappen' % len(pad), s['pad'].count('\u203a') == len(pad) - 1 and s['pad'], s['pad'])
            eis('E ' + naam + ': focus in de keuzehulp', s['focus'])
        # C. terug en opnieuw
        pg.reload(); kies(pg, 1); kies(pg, 1); kies(pg, 2)
        pg.locator('#keuze-stap button[data-keuze="terug"]').click()
        s = pg.evaluate(STAND)
        eis('C terug: weer de autovraag, drie knoppen', s['knoppen'] == 3 and not s['titel'], s)
        eis('C terug: geen kaart meer gekozen', s['gekozen'] == [], s['gekozen'])
        pg.locator('#keuze-stap button[data-keuze="opnieuw"]').click()
        s = pg.evaluate(STAND)
        eis('C opnieuw: eerste vraag', s['knoppen'] == 2 and s['pad'] == '', s)
        # D. taal wisselen midden in de boom
        kies(pg, 0); kies(pg, 1)
        voor = pg.evaluate(STAND)
        ander = 'en' if taal == 'nl' else 'nl'
        pg.click('.lang-btn[data-lang="%s"]' % ander)
        na = pg.evaluate(STAND)
        eis("D taalwissel houdt de stap (drie knoppen)", na["knoppen"] == 3, (voor, na))
        eis('D taalwissel vertaalt de vraag', na['vraag'] and na['vraag'] != voor['vraag'], (voor['vraag'], na['vraag']))
        eis('D taalwissel vertaalt het kopje',
            pg.inner_text('#keuze-kop').lower() == ('which count do i need?' if ander == 'en' else 'welke telling kies ik?'),
            pg.inner_text('#keuze-kop'))
        ctx.close()
    eis('F geen consolefouten', not fouten, fouten)
    b.close()

srv.shutdown()
print('\n%d OK, %d FOUT' % (ok, fout))
sys.exit(1 if fout else 0)
