// v3.72 — Telreconstructie: weging naar tijd (test, ?weging=tijd).
// Jay bij hto: "Hier gaat de telreconstructie de fout in". Nagebouwd: een voetpad
// (oost-west) dat bij een knoop overgaat in een passage, en een schuine straat door
// diezelfde knoop. De GPS loopt 8 m ten noorden van het voetpad (bij hto 6 m), en kruist
// daar de schuine straat. Vier tikken binnen twee seconden precies op die straat.
// Draaien vanuit de repo-root: node _archief/overpass_rig/functest_weging.js
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync('telreconstructie.html', 'utf8');
const knip = (a, z) => { const i = html.indexOf(a), j = html.indexOf(z, i); if (i < 0 || j < 0) throw 'blok niet gevonden: ' + a; return html.slice(i, j + z.length); };
const ctx = { location: { search: '' } }; vm.createContext(ctx);
vm.runInContext(knip('var MATCHER = (function', '})();') + '\n' +
  knip('var WEGING_TIJD =', '/* ── einde weging naar tijd ── */') + '\nthis.M = MATCHER; this.weeg = wegNaarTijd; this.TAU = WEGING_TAU_S; this.MIN = WEGING_MIN; this.AAN = WEGING_TIJD;', ctx);
let ok = 0, fout = 0;
const eis = (naam, v, x) => { if (v) { ok++; console.log('  OK   ' + naam); } else { fout++; console.log('  FOUT ' + naam + (x === undefined ? '' : ' -> ' + JSON.stringify(x).slice(0, 400))); } };

const LAT = 51.85, LON = 4.33, KX = 111320 * Math.cos(LAT * Math.PI / 180), KY = 111320;
const P = (x, y) => ({ lat: LAT + y / KY, lon: LON + x / KX });
// knoop K in (0,0). Voetpad 'pad' van (-60,0) naar K; passage 'pas' van K naar (80,10);
// de schuine straat 'schuin' van (-25,40) door K naar (25,-40); een straat 'zuid' naar het pad.
const net = {
  pad: { geometry: [P(-120, 0), P(-60, 0), P(0, 0)] },
  pas: { geometry: [P(0, 0), P(40, 4), P(80, 10)] },
  schuin: { geometry: [P(-25, 40), P(0, 0), P(25, -40)] },
  zuid: { geometry: [P(-120, -80), P(-120, 0)] }
};
const adj = { pad: { pas: 1, schuin: 1, zuid: 1 }, pas: { pad: 1, schuin: 1 }, schuin: { pad: 1, pas: 1 }, zuid: { pad: 1 } };
const seg = () => 1;
// GPS om de 3-4 s, 8 m ten noorden van het pad; de schuine straat snijdt y=8 bij x=-5
const gps = [[-100, 8, 0], [-86, 8, 4], [-72, 8, 8], [-58, 8, 12], [-44, 8, 16], [-30, 8, 20], [-16, 8, 24], [-5, 8, 27],
             [8, 7, 30], [20, 8, 33], [32, 9, 36], [44, 10, 39], [56, 11, 42], [68, 12, 45]]
  .map(([x, y, t]) => Object.assign(P(x, y), { kind: 'gps', t, acc: 4 }));
const tik = [[-5.2, 8.1, 27.5], [-4.9, 8.0, 28.0], [-4.6, 8.1, 28.6], [-4.3, 8.2, 29.2]]
  .map(([x, y, t], i) => Object.assign(P(x, y), { kind: 'tap', nr: 44 + i, t, acc: 5 }));
const kopie = () => gps.concat(tik).map(e => Object.assign({}, e)).sort((a, b) => a.t - b.t || (a.kind === 'gps' ? -1 : 1));
const tikWegen = (ev, m) => ev.map((e, i) => e.kind === 'tap' ? m[i] && m[i].wayId : null).filter(x => x !== null);

console.log('== Zonder weging (de standaard) ==');
const ev0 = kopie(), m0 = ctx.M.matchTrajectory(net, adj, ev0, seg);
eis('zonder ?weging=tijd staat de test uit', ctx.AAN === false);
eis('de fout van hto nagebouwd: de vier tikken op de schuine straat', tikWegen(ev0, m0).every(w => w === 'schuin'), tikWegen(ev0, m0));
eis('alleen GPS gaat wel goed: pad, dan passage, nooit de schuine straat',
  !ctx.M.matchTrajectory(net, adj, gps.map(e => Object.assign({}, e)), seg).some(m => m && m.wayId === 'schuin'));

console.log('\n== Met weging naar tijd ==');
const ev1 = ctx.weeg(kopie(), ctx.M.CONST.SIG_MIN), m1 = ctx.M.matchTrajectory(net, adj, ev1, seg);
eis('de tikken op het pad of de passage, niet op de schuine straat', tikWegen(ev1, m1).every(w => w === 'pad' || w === 'pas'), tikWegen(ev1, m1));
eis('de hele route zonder de schuine straat', !m1.some(m => m && m.wayId === 'schuin'), m1.map(m => m && m.wayId));

console.log('\n== De gewichten ==');
const g = ctx.weeg([{ t: 0, acc: 4 }, { t: 4, acc: 4 }, { t: 8, acc: 3 }, { t: 8.5, acc: 5 }, { t: 9, acc: 5 }, { t: 12, acc: 4 }], 5);
eis('GPS om de 4 s telt vol (w = 1, sigma = de gewone)', g[1].w === 1 && g[1].acc === 5, g[1]);
eis('een tik tussen twee tikken een halve seconde uit elkaar: het minimum ' + ctx.MIN, g[3].w === ctx.MIN && Math.abs(g[3].acc - 5 / Math.sqrt(ctx.MIN)) < 1e-9, g[3]);
eis('daartussen naar verhouding: (0,5 + 3) / 2 / ' + ctx.TAU + ' s', Math.abs(g[4].w - 1.75 / ctx.TAU) < 1e-9, g[4]);
eis('het eerste en laatste punt nemen de afstand tot hun ene buur', g[0].w === 1 && g[5].w === 1, [g[0].w, g[5].w]);
eis('vier tikken binnen 2 s wegen samen ongeveer één punt', (() => { const s = ev1.filter(e => e.kind === 'tap').reduce((a, e) => a + e.w, 0); return s > 0.7 && s < 1.6; })(), ev1.filter(e => e.kind === 'tap').map(e => e.w));

const ctx2 = { location: { search: '?handoff=1&weging=tijd' } }; vm.createContext(ctx2);
vm.runInContext(knip('var WEGING_TIJD =', 'var WEGING_TAU_S') + '\nthis.AAN = WEGING_TIJD;', ctx2);
const ctx3 = { location: { search: '?weging=tijdelijk' } }; vm.createContext(ctx3);
vm.runInContext(knip('var WEGING_TIJD =', 'var WEGING_TAU_S') + '\nthis.AAN = WEGING_TIJD;', ctx3);
eis('aan met ?weging=tijd, ook naast andere parameters; niet met iets anders', ctx2.AAN === true && ctx3.AAN === false);

console.log('\n' + (fout ? ok + ' ok, ' + fout + ' FOUT' : 'ALLE ' + ok + ' TESTS OK'));
process.exit(fout ? 1 : 0);
