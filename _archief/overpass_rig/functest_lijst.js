// v3.67 — Telrapport: lijst naar Excel, het rekenblok (LIJST) zonder DOM.
// Jay: "na selectie van een gebied, maak daarvan een lijst: straatnaam, wegvak
// tussen straat1 en straat2, en daarvan de getelde vrije en bezette plaatsen, per
// meting naast elkaar." Ontwerp: docs/superpowers/specs/2026-11-28-lijst-naar-excel-design.md
// v3.68: met een gebied (de polygoon of het kaartbeeld).
// Draaien vanuit de repo-root: node _archief/overpass_rig/functest_lijst.js
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync('telrapport.html', 'utf8');
const A = html.indexOf('/* ── Lijst naar Excel (v3.67)'), Z = html.indexOf('/* ── einde lijst naar Excel ── */');
if (A < 0 || Z < 0) { console.log('FOUT: blok niet gevonden'); process.exit(1); }
const ctx = {}; vm.createContext(ctx);
vm.runInContext(html.slice(A, Z) + '\nthis.LIJST = LIJST;', ctx);
const L = ctx.LIJST;
let ok = 0, fout = 0;
const eis = (naam, v, x) => { if (v) { ok++; console.log('  OK   ' + naam); } else { fout++; console.log('  FOUT ' + naam + (x === undefined ? '' : ' -> ' + JSON.stringify(x).slice(0, 400))); } };

// ── een gemaakt wegennet, in meters rond (LAT, LON) ──
const LAT = 51.85, LON = 4.33, KX = 111320 * Math.cos(LAT * Math.PI / 180), KY = 110574;
const P = (x, y) => [+(LAT + y / KY).toFixed(7), +(LON + x / KX).toFixed(7)];
// Hoofdstraat (1) oost van x=0 tot 600, vervolg Hoofdstraat (5) tot 800.
// Dwarsstraten: Eerste (2) bij x=200, Tweede (3) bij x=400. Een pad (4) raakt x=300.
// Een weg zonder bekende naam (6) bij x=100? Nee: (6) is een toegangsweg zonder naam
// (service) die bij x=500 naar het zuiden gaat, met twee parkeervlakken eraan.
const wegen = {
  '1': { g: [P(0, 0), P(100, 0), P(200, 0), P(300, 0), P(400, 0), P(500, 0), P(600, 0)], hw: 'residential' },
  '5': { g: [P(600, 0), P(700, 0), P(800, 0)], hw: 'residential' },
  '2': { g: [P(200, -100), P(200, 0), P(200, 100)], hw: 'residential' },
  '3': { g: [P(400, 0), P(400, 120)], hw: 'tertiary' },
  '4': { g: [P(300, 0), P(300, 80)], hw: 'footway' },
  '6': { g: [P(500, 0), P(500, -60)], hw: 'service' }
};
const namen = { '1': 'Hoofdstraat', '5': 'Hoofdstraat', '2': 'Eerste', '3': 'Tweede', '4': 'Pad' };

console.log('== Blokken ==');
const B = L.blokken(wegen, namen);
const bl = B.blokken.map(b => [b.straat, b.tussen, b.en, b.lengte]).sort();
eis('Hoofdstraat: drie blokken (het pad knipt niet, het vervolg met dezelfde naam plakt aan)',
  JSON.stringify(bl.filter(b => b[0] === 'Hoofdstraat')) === JSON.stringify([
    ['Hoofdstraat', 'Eerste', 'Tweede', 200], ['Hoofdstraat', 'Eerste', 'eind', 200], ['Hoofdstraat', 'Tweede', 'eind', 400]]), bl);
eis('Eerste: twee blokken (Hoofdstraat knipt hem)',
  bl.filter(b => b[0] === 'Eerste').length === 2 && bl.filter(b => b[0] === 'Eerste').every(b => b[1] === 'Hoofdstraat' && b[2] === 'eind'), bl);
eis('het pad en de toegangsweg zijn geen blok', !bl.some(b => b[0] === 'Pad'), bl);
eis('het blok van een plek langs de weg: 250 m op weg 1 → Eerste–Tweede',
  B.blokken.find(b => b.id === B.blokVan('1', 250)).tussen === 'Eerste' && B.blokken.find(b => b.id === B.blokVan('1', 250)).en === 'Tweede');
eis('50 m op weg 5 → Tweede–eind (het vervolg)', B.blokken.find(b => b.id === B.blokVan('5', 50)).tussen === 'Tweede');
const zonderNaam = L.blokken(wegen, { '1': 'Hoofdstraat', '5': 'Hoofdstraat', '3': 'Tweede' });
eis('een dwarsstraat zonder bekende naam: "?"', zonderNaam.blokken.some(b => b.straat === 'Hoofdstraat' && (b.tussen === '?' || b.en === '?')),
  zonderNaam.blokken.map(b => [b.straat, b.tussen, b.en]));

console.log('\n== Metingen ==');
const M = L.metingen([
  { sid: 'a', datum: '2026-09-07', start: '21:49:43', eind: '22:27:55' },
  { sid: 'c', datum: '2026-09-10', start: '11:04:10', eind: '11:23:48' },
  { sid: 'b', datum: '2026-09-07', start: '22:31:00', eind: '22:32:40' },
  { sid: 'd', datum: '2026-09-07', start: '23:30:00', eind: '23:40:00' }]);
eis('dezelfde dag binnen 30 min samen; een uur later apart; op datum (met jaar, v3.69) en tijd',
  JSON.stringify(M.map(m => [m.sids, m.kop])) === JSON.stringify([[['a', 'b'], '07-09-2026 21:49'], [['d'], '07-09-2026 23:30'], [['c'], '10-09-2026 11:04']]), M);

console.log('\n== Ontdubbelen binnen een meting ==');
const tk = (sid, t, x, y, type) => { const p = P(x, y); return { sid, t: '2026-09-07T' + t, lat: p[0], lon: p[1], type, wid: '1' }; };
const tik = [
  tk('a', '21:50:00', 250, 4, 'bezet'), tk('a', '21:50:03', 256, 4, 'bezet'), tk('a', '21:50:06', 262, 4, 'leeg'),   // doorgang 1
  tk('a', '21:58:00', 251, 5, 'bezet'), tk('a', '21:58:03', 257, 5, 'leeg'),                                         // doorgang 2, 8 min later, dezelfde plekken
  tk('a', '21:58:06', 280, 5, 'bezet')];                                                                              // een nieuwe plek
const O = L.ontdubbel(tik);
eis('zes tikken, twee dubbel: vier plekken', O.length === 4, O.length);
eis('de eerste waarneming blijft (21:50:03 bezet, niet 21:58:03 leeg)', O.some(r => r.t.endsWith('21:50:03') && r.type === 'bezet') && !O.some(r => r.t.endsWith('21:58:03')));
eis('in één doorgang worden buren (6 m) niet samengenomen', O.filter(r => r.t.startsWith('2026-09-07T21:50')).length === 3);

console.log('\n== Plaatsen en terreinen ==');
const ring = (pts) => pts.concat([pts[0]]).map(p => [p[1], p[0]]);     // [[lon,lat]] zoals GeoJSON
const vlakken = [
  { id: '901', naam: '', parking: 'surface', ring: ring([P(505, -10), P(540, -10), P(540, -30), P(505, -30)]) },
  { id: '902', naam: '', parking: 'surface', ring: ring([P(505, -32), P(540, -32), P(540, -55), P(505, -55)]) },
  { id: '903', naam: '', parking: 'street_side', ring: ring([P(320, 3), P(380, 3), P(380, 7), P(320, 7)]) }];
const V = L.terreinen(vlakken, wegen, namen, B);
eis('twee vlakken aan dezelfde toegangsweg: één groep', V.groepen.length === 2 && V.groepen.some(g => g.vlakken.length === 2), V.groepen.map(g => g.vlakken.map(v => v.id)));
const g2 = V.groepen.find(g => g.vlakken.length === 2);
eis('de groep heet naar de dichtstbijzijnde straat: "Parkeerterrein (2 vlakken) bij Hoofdstraat"', g2 && g2.naam === 'Parkeerterrein (2 vlakken) bij Hoofdstraat', g2 && g2.naam);
const plek = (x, y, wid) => { const p = P(x, y); return L.plaats({ lat: p[0], lon: p[1], glat: p[0], glon: p[1], wid }, wegen, namen, B, V); };
eis('een plek in een terrein: die groep', plek(520, -20, '6') === 'T:' + g2.sleutel, plek(520, -20, '6'));
eis('4 m buiten een terrein op een weg zonder naam: toch het terrein', plek(520, -6, '6') === 'T:' + g2.sleutel, plek(520, -6, '6'));
eis('in een strook langs een straat met naam: bij het blok van de straat', plek(350, 5, '1') === 'B:' + B.blokVan('1', 350), plek(350, 5, '1'));
eis('op de straat: het blok', plek(150, 4, '1') === 'B:' + B.blokVan('1', 150));
eis('ver van alles, zonder naam: niet ingedeeld', plek(500, -200, '6').startsWith('Z:'), plek(500, -200, '6'));

console.log('\n== De tabel ==');
const T = L.tabel({
  metingen: [{ sids: ['a'], kop: '07-09 21:49' }, { sids: ['c'], kop: '10-09 11:04' }],
  tikken: {
    a: [tk('a', '21:50:00', 250, 4, 'bezet'), tk('a', '21:50:03', 256, 4, 'leeg'), tk('a', '21:51:00', 520, -20, 'bezet')].map(r => Object.assign(r, { wid: r.lon > LON + 450 / KX ? '6' : '1', glat: r.lat, glon: r.lon })),
    c: [Object.assign(tk('c', '11:05:00', 250, 4, 'leeg'), { glat: 0, glon: 0 })]
  },
  gelopen: { a: [{ wid: '1', s: 450 }], c: [] },          // a liep ook Tweede–eind, zonder tik
  wegen, namen, vlakken
});
eis('de kop: nr vooraan (v3.69)', T.kop.join(';') === 'nr;straat;tussen;en;lengte_m;07-09 21:49 vrij;07-09 21:49 bezet;10-09 11:04 vrij;10-09 11:04 bezet', T.kop);
const rij = (s, t, e) => T.rijen.find(r => r[1] === s && r[2] === t && r[3] === e);
eis('Eerste–Tweede: 1 vrij 1 bezet, en 1 vrij 0 bezet', JSON.stringify(rij('Hoofdstraat', 'Eerste', 'Tweede').slice(1)) === JSON.stringify(['Hoofdstraat', 'Eerste', 'Tweede', 200, 1, 1, 1, 0]), rij('Hoofdstraat', 'Eerste', 'Tweede'));
eis('Tweede–eind: in a bezocht, niet geteld; in c niet gelopen', JSON.stringify(rij('Hoofdstraat', 'Tweede', 'eind').slice(1)) === JSON.stringify(['Hoofdstraat', 'Tweede', 'eind', 400, 'bezocht, niet geteld', '', '—', '—']), rij('Hoofdstraat', 'Tweede', 'eind'));
eis('een blok zonder tik en zonder bezoek staat er niet in', !rij('Hoofdstraat', 'Eerste', 'eind'));
const tr = T.rijen.find(r => String(r[1]).startsWith('Parkeerterrein'));
eis('het terrein na de straten, met 0 vrij 1 bezet en "—" in c', tr && JSON.stringify(tr.slice(5)) === JSON.stringify([0, 1, '—', '—']) && T.rijen.indexOf(tr) > T.rijen.indexOf(rij('Hoofdstraat', 'Eerste', 'Tweede')), tr);
eis('de regels genummerd vanaf 1 (v3.69)', T.rijen.map(r => r[0]).join(',') === T.rijen.map((r, i) => i + 1).join(','), T.rijen.map(r => r[0]));
const pb = T.plekken[T.rijen.indexOf(rij('Hoofdstraat', 'Eerste', 'Tweede'))], pt = T.plekken[T.rijen.indexOf(tr)];
eis('de plek van een blok: zijn lijnen en zijn midden (x=300)', pb && pb.soort === 'blok' && Math.abs((pb.midden[1] - LON) * KX - 300) < 1 && Math.abs((pb.midden[0] - LAT) * KY) < 1, pb && pb.midden);
eis('de plek van een terrein: de ringen van zijn vlakken en hun midden', pt && pt.soort === 'terrein' && pt.ringen.length === 2 && Math.abs((pt.midden[1] - LON) * KX - 522.5) < 2, pt && pt.midden);
eis('evenveel plekken als regels', T.plekken.length === T.rijen.length);

console.log('\n== Een gebied (v3.68) ==');
const metGebied = (x0, x1) => L.tabel({ metingen: [{ sids: ['a'], kop: '07-09 21:49' }, { sids: ['c'], kop: '10-09 11:04' }],
  tikken: {
    a: [tk('a', '21:50:00', 250, 4, 'bezet'), tk('a', '21:50:03', 256, 4, 'leeg'), tk('a', '21:51:00', 520, -20, 'bezet')].map(r => Object.assign(r, { wid: r.lon > LON + 450 / KX ? '6' : '1', glat: r.lat, glon: r.lon })),
    c: [Object.assign(tk('c', '11:05:00', 250, 4, 'leeg'), { glat: 0, glon: 0 })] },
  gelopen: { a: [{ wid: '1', s: 450 }], c: [] }, wegen, namen, vlakken,
  gebied: (la, lo) => lo >= LON + x0 / KX && lo <= LON + x1 / KX });
const G1 = metGebied(280, 320);
eis('alleen het blok met zijn midden in het gebied (x=300), heel: beide tikken bij x=250 en 256 tellen',
  JSON.stringify(G1.rijen) === JSON.stringify([[1, 'Hoofdstraat', 'Eerste', 'Tweede', 200, 1, 1, 1, 0]]), G1.rijen);
const G2 = metGebied(480, 620);   // Tweede–eind loopt van 400 tot 800: midden 600
eis('van 480 tot 620: Tweede–eind en het terrein; meting c heeft daar niets en valt weg',
  G2.kop.length === 7 && G2.rijen.length === 2 && G2.rijen[0][2] === 'Tweede' && String(G2.rijen[1][1]).startsWith('Parkeerterrein'), [G2.kop, G2.rijen]);

console.log('\n== Het Excel-bestand (v3.69) ==');
let JSZip = null; try { JSZip = require('jszip'); } catch (e) {}
const XA = html.indexOf('/* ── Excel-bestand (v3.69)'), XZ = html.indexOf('/* ── einde Excel-bestand ── */');
const xctx = {}; vm.createContext(xctx); vm.runInContext(html.slice(XA, XZ) + '\nthis.X = XLSX_LIJST;', xctx);
eis('kolomletters: A, Z, AA, AZ, BA', ['A', 'Z', 'AA', 'AZ', 'BA'].join() === [0, 25, 26, 51, 52].map(xctx.X.kol).join());
(async () => {
  if (!JSZip) { console.log('  (jszip ontbreekt: het bestand niet getest; zet NODE_PATH)'); fout++; return; }
  const png = Uint8Array.from([137, 80, 78, 71, 13, 10, 26, 10, 1, 2, 3]);
  const z = xctx.X.maak(JSZip, { naam: 'lijst', kop: T.kop, rijen: T.rijen.concat([[99, 'a & <b> "c"\u0001', '', '', '', 'x']]) },
                        { naam: 'kaart', tekst: 'De nummers', png, w: 400, h: 300 });
  const terug = await JSZip.loadAsync(await z.generateAsync({ type: 'nodebuffer' }));
  const lees = n => terug.file(n) ? terug.file(n).async('string') : Promise.resolve(null);
  const delen = ['[Content_Types].xml', '_rels/.rels', 'xl/workbook.xml', 'xl/_rels/workbook.xml.rels', 'xl/styles.xml',
                 'xl/worksheets/sheet1.xml', 'xl/worksheets/sheet2.xml', 'xl/worksheets/_rels/sheet2.xml.rels',
                 'xl/drawings/drawing1.xml', 'xl/drawings/_rels/drawing1.xml.rels', 'xl/media/image1.png'];
  eis('alle delen van een .xlsx met een plaatje', delen.every(n => terug.file(n)), delen.filter(n => !terug.file(n)));
  const s1 = await lees('xl/worksheets/sheet1.xml'), wb = await lees('xl/workbook.xml'), d1 = await lees('xl/drawings/drawing1.xml');
  eis('de kop vet, de koprij vast, een filter erop', /<c r="A1" s="1" t="inlineStr"><is><t xml:space="preserve">nr<\/t>/.test(s1) && /state="frozen"/.test(s1) && /<autoFilter ref="A1:I\d+"\/>/.test(s1), s1.slice(0, 400));
  eis('getallen als getal, tekst als tekst', /<c r="F2"><v>1<\/v><\/c>/.test(s1) && /<c r="A2"><v>1<\/v><\/c>/.test(s1) && s1.includes('<t xml:space="preserve">bezocht, niet geteld</t>'), s1.slice(0, 900));
  eis('XML-tekens ontsnapt, een stuurteken weg', s1.includes('a &amp; &lt;b&gt; &quot;c&quot;</t>'), s1.slice(-400));
  eis('de tabbladen lijst en kaart, met het filterbereik', /<sheet name="lijst" sheetId="1"/.test(wb) && /<sheet name="kaart" sheetId="2"/.test(wb) && /'lijst'!\$A\$1:\$I\$\d+</.test(wb), wb);
  eis('het plaatje op 400 × 300 beeldpunten (EMU)', d1.includes('cx="3810000" cy="2857500"') && d1.includes('r:embed="rId1"'), d1);
  eis('het plaatje zelf', Buffer.from(await terug.file('xl/media/image1.png').async('uint8array')).equals(Buffer.from(png)));
  const zonder = await JSZip.loadAsync(await xctx.X.maak(JSZip, { naam: 'lijst', kop: ['a'], rijen: [[1]] }, null).generateAsync({ type: 'nodebuffer' }));
  eis('zonder kaart: één tabblad, geen tekening', !zonder.file('xl/worksheets/sheet2.xml') && !zonder.file('xl/drawings/drawing1.xml') && !(await zonder.file('[Content_Types].xml').async('string')).includes('png'));
})().catch(e => { fout++; console.log('  FOUT ' + e); }).then(() => {
console.log('\n' + (fout ? ok + ' ok, ' + fout + ' FOUT' : 'ALLE ' + ok + ' TESTS OK'));
process.exit(fout ? 1 : 0);
});
