// pz09 — «Regla 01: el fuera de juego» · La Pizarra del Hincha (martes 29 de diciembre de 2026)
// Fuente: Reglas de Juego 2026/27 de la IFAB, Regla 11 (fuera de juego) y Regla 13 (señal del indirecto).
// DIRECCIÓN: naranja ataca SIEMPRE hacia +x (arco amarillo en x = +52,5); amarillo ataca hacia −x.
// Versión 2: correcciones del tribunal reducido (jurados 1, 5, 9, 10 y 12) y del contraauditor.
(function () {
const T = window.T, TE = window.TE, WT = window.WT;
const PI = Math.PI;
const S = [], OVL = [], LBL = [], SFX = [];
window.ESCENA = { cover: 0.4, ataque: { nar: +1, ama: -1 }, scenes: S, ov: OVL, lb: LBL, subs: window.SUBS, sfx: SFX, chips: [] };

// ---------------------------------------------------------------- utilidades
function wt(id, pref, n) {               // tiempo global de la palabra (n-ésima que empieza con pref)
  n = n || 1; let c = 0;
  for (const [w, t] of WT[id]) { if (w.toLowerCase().replace(/[¿?¡!.,:;]/g, '').startsWith(pref)) { c++; if (c === n) return t; } }
  console.error('palabra no hallada', id, pref); return T[id];
}
const Pl = (id, kit, num, path, x) => Object.assign({ id, kit, num, path }, x || {});
const quieto = (x, z) => [[0, x, z], [999, x, z]];
function escena(o) { o.pl = o.pl || []; o.fx = o.fx || []; o.cam = o.cam || []; o.ball = o.ball || []; S.push(o); return o; }
function lb(sc, t0, t1, html, cls, o) { LBL.push(Object.assign({ sc: sc.id, t0, t1, html, cls, ain: 'pop', din: 0.32, aout: 'fade', dout: 0.2 }, o || {})); }
function ov(t0, t1, html, css, o) { OVL.push(Object.assign({ tin: t0, tout: t1, html, css }, o || {})); }
function fx(t, k, g) { SFX.push({ t: +t.toFixed(3), k, g: g || 1 }); }
function tAt(sc, tau) {                  // primer segundo global en que la escena llega a ese tiempo de acción
  const M = sc.tau;
  for (let i = 0; i < M.length - 1; i++) { const a = M[i], b = M[i + 1]; if (tau >= Math.min(a[1], b[1]) && tau <= Math.max(a[1], b[1]) && b[1] !== a[1]) return sc.t0 + a[0] + (tau - a[1]) / (b[1] - a[1]) * (b[0] - a[0]); }
  return sc.t0;
}
const flag = () => window.ICO.bandera;
const card = (n, sub) => `<div class="card"><div class="dots">${[1, 2, 3, 4].map(i => `<i class="${i <= n ? 'on' : ''}"></i>`).join('')}</div>CLAVE ${n}<span class="s">${sub}</span></div>`;

// ---------------------------------------------------------------- jugada del gancho (portada, gancho, repaso y repetición)
// Pase de n10 en τ = 1,125: n9 está en x = 35,3 y el penúltimo amarillo (a4) en x = 34,2 → posición de fuera de juego;
// la infracción se cobra cuando n9 juega el balón (τ = 2,45).
function repartoGancho() {
  return [
    Pl('n10', 'nar', 10, [[0, 17, -5], [1.0, 21.5, -4], [1.4, 22.4, -3.8], [3.6, 24, -3]], { act: [[0.85, 1.4, 'pass']] }),
    Pl('n9', 'nar', 9, [[0, 30.8, 5], [1.125, 35.3, 3.6], [2.45, 42.6, 1.3], [3.6, 46.5, 0.6]]),
    Pl('a4', 'ama', 4, [[0, 35.4, 6.5], [1.125, 34.2, 6], [2.45, 37, 4], [3.6, 40, 3]]),
    Pl('a3', 'ama', 3, [[0, 35.0, -5.5], [1.125, 34.0, -5.2], [2.45, 36.5, -3], [3.6, 39, -2]]),
    Pl('a2', 'ama', 2, [[0, 34.5, -17], [1.125, 33.6, -16.5], [3.6, 36, -14]]),
    Pl('a5', 'ama', 5, [[0, 34.8, 16.5], [1.125, 33.8, 16], [3.6, 36, 13]]),
    Pl('agk', 'arq_ama', 1, [[0, 50.5, 0.5], [1.125, 50.2, 0.4], [2.45, 48.6, 1.6], [3.6, 48.4, 2.6]], { act: [[0, 99, 'ready']] }),
    Pl('n7', 'nar', 7, [[0, 27, -19], [3.6, 36, -17]]),
    Pl('n11', 'nar', 11, [[0, 26, 18], [3.6, 34, 15]]),
    Pl('a6', 'ama', 6, [[0, 23, -9], [3.6, 28, -6]]),
    Pl('a8', 'ama', 8, [[0, 24, 9], [3.6, 29, 6]]),
  ];
}
const balonGancho = () => [
  { t0: 0, t1: 1.125, k: 'drib', pl: 'n10' },
  { t0: 1.125, t1: 2.45, k: 'pass', a: { pl: 'n10' }, b: { pl: 'n9' } },
  { t0: 2.45, t1: 99, k: 'drib', pl: 'n9' },
];
const CAMPORT = { p: [26.5, 4.6, 13.5], l: [35.2, 1.4, 3.0] };

// ================================================================ PORTADA (primer fotograma, < 0,5 s)
const cov = escena({ id: 'cov', t0: 0, t1: 0.4, pl: repartoGancho(), ball: balonGancho(), tau: [[0, 1.125], [1, 1.125]],
  fx: [{ k: 'line', t0: -1, t1: 9, x: 34.2, col: '#ff3b3b', wall: true }, { k: 'ring', t0: -1, t1: 9, pl: 'n9', col: '#ff3b3b' }],
  cam: [{ t0: 0, t1: 1, k: 'move', p0: CAMPORT.p, l0: CAMPORT.l, fov: 38 }], lbMinY: 760 });
lb(cov, -1, 9, '¿OFFSIDE?', 'amar', { ain: 'none', pl: 'n9', y: 2.5 });
ov(0, 0.4, '<div class="cov" style="height:720px"></div>', 'left:0;top:0;width:1080px;height:720px', { ain: 'none', aout: 'none', z: 1 });
ov(0, 0.4, '<span class="pillR">GUARDA ESTE VIDEO</span>', 'left:0;top:150px;width:1080px;text-align:center', { ain: 'none', aout: 'none' });
ov(0, 0.4, '<div class="tit">¿FUERA DE JUEGO<br><span class="y">O NO?</span></div>', 'left:0;top:250px;width:1080px;text-align:center', { ain: 'none', aout: 'none' });
ov(0, 0.4, '<span class="pillY">4 claves + 3 jugadas sin offside</span>', 'left:0;top:560px;width:1080px;text-align:center', { ain: 'none', aout: 'none' });
ov(0, 0.4, window.LOGO(150), 'left:65px;top:1290px;width:150px;height:150px', { ain: 'none', aout: 'none' });

// degradado oscuro detrás de los títulos (para que se lean sobre la publicidad amarilla)
const tFin = TE.L12 + 0.25;
ov(0.4, tFin, '<div class="grad"></div>', 'left:0;top:150px;width:1080px;height:640px', { ain: 'none', aout: 'fade', z: 1 });

// ================================================================ A · GANCHO (L01)
const A = escena({ id: 'A', t0: 0.4, t1: T.L02 - 0.15, pl: repartoGancho(), ball: balonGancho(), lbMinY: 760,
  tau: [[0, 1.125], [3.4, 1.125], [4.6, 2.45], [T.L02 - 0.15 - 0.4, 2.45 + (T.L02 - 0.55 - 4.6) * 0.75]],
  fx: [
    { k: 'ring', t0: -1, t1: 3.4, pl: 'a4', col: '#f7d64a' },
    { k: 'line', t0: -1, t1: 9, x: 34.2, col: '#ff3b3b', wall: true },
    { k: 'ring', t0: -1, t1: 9, pl: 'n9', col: '#ff3b3b' },
  ],
  cam: [
    { t0: 0, t1: 1.3, k: 'move', p0: CAMPORT.p, p1: [27.6, 4.0, 12.6], l0: CAMPORT.l, l1: [35.4, 1.2, 3.0], fov: 38 },
    { t0: 1.3, t1: 3.4, k: 'orbit', c: [34.7, 1.2, 3], r0: 13, r1: 12.5, h0: 4.8, h1: 3.8, a0: 2.35, a1: 1.62, fov: 40 },
    { t0: 3.4, t1: 9, k: 'move', p0: { pl: 'n9', d: [-10, 7.5, 10] }, p1: { pl: 'n9', d: [-9, 7, 9] }, l0: { pl: 'n9', d: [2.5, 0, -0.5] }, fov: 40, e: 'lin' },
  ] });
lb(A, -1, 2.0, '¿OFFSIDE?', 'amar', { pl: 'n9', y: 2.5, ain: 'none' });
lb(A, 0.8, 2.0, 'PENÚLTIMO', 'amar peq', { pl: 'a4', y: 0.01, dy: 70 });
lb(A, 2.0, 4.6, 'ADELANTADO AL PASE', 'rojo peq', { pl: 'n9', y: 2.5 });
lb(A, 4.6, 9, flag() + '¡OFFSIDE! JUEGA EL BALÓN', 'rojo', { pl: 'n9', y: 2.5 });
ov(0.4, A.t1, '<span class="pillR">GUARDA ESTE VIDEO</span>', 'left:0;top:200px;width:1080px;text-align:center', { ain: 'none', aout: 'fade' });
ov(0.4, A.t1, '<div class="tit" style="font-size:122px">ASÍ SE COBRA<br><span class="y">EL FUERA DE JUEGO</span></div>', 'left:0;top:318px;width:1080px;text-align:center', { ain: 'none', aout: 'fade' });
ov(0.4, A.t1, '<span class="pillY">Quédate: al final, 3 jugadas sin offside</span>', 'left:0;top:590px;width:1080px;text-align:center', { ain: 'none', aout: 'fade' });
fx(A.t0 + 0.05, 'whoosh', 0.6); fx(A.t0 + 0.8, 'pop'); fx(A.t0 + 2.0, 'pop'); fx(A.t0 + 4.6, 'silbato'); fx(A.t0 + 4.6, 'patada', 0.5);

// ================================================================ B · DIRECCIÓN DE ATAQUE (L02) — cámara baja detrás del 9 mirando el arco rival
const B = escena({ id: 'B', t0: A.t1, t1: T.L03 - 0.2,
  pl: [
    Pl('n9', 'nar', 9, [[0, 26.5, 2], [5, 30, 2]]), Pl('n7', 'nar', 7, [[0, 23, -15], [5, 26, -15]]), Pl('n11', 'nar', 11, [[0, 22, 15], [5, 25, 15]]),
    Pl('n10', 'nar', 10, [[0, 20, -2], [5, 23.5, -2]]),
    Pl('agk', 'arq_ama', 1, quieto(50.5, 0), { act: [[0, 99, 'ready']] }),
    Pl('a2', 'ama', 2, [[0, 35, -18], [5, 36.5, -18]]), Pl('a3', 'ama', 3, [[0, 35.5, -6], [5, 37, -6]]),
    Pl('a4', 'ama', 4, [[0, 35.5, 3.5], [5, 37, 3.5]]), Pl('a5', 'ama', 5, [[0, 35, 18], [5, 36.5, 18]]),
  ],
  ball: [{ t0: 0, t1: 99, k: 'drib', pl: 'n9' }],
  fx: [{ k: 'arrow', t0: 0.4, t1: 9, pts: [[24, 1], [34, 1.2], [47, 0.2]], col: '#ff7a2e', w: 1.0, draw: 1.3 }],
  cam: [{ t0: 0, t1: 5, k: 'move', p0: [11, 6.2, 2.8], p1: [14, 5.8, 2.4], l0: [40, 0, 0.5], l1: [41, 0, 0.3], fov: 46 }] });
lb(B, 0.3, 9, 'NARANJA ATACA ↑', 'nar', { pl: 'n9', y: 2.5, dx: -190 });
lb(B, wt('L02', 'amarillo') - B.t0, 9, 'AMARILLO DEFIENDE', 'amar peq', { pl: 'a4', y: 2.45 });
lb(B, wt('L02', 'arco') - B.t0, 9, 'ESTE ARCO', 'osc', { p: [52.5, 3.4, 0] });
fx(B.t0, 'whoosh', 0.7); fx(B.t0 + 0.3, 'pop'); fx(wt('L02', 'arco'), 'pop'); fx(wt('L02', 'amarillo'), 'pop');

// ================================================================ C · CLAVE 1: EL PENÚLTIMO RIVAL (L03)
const C = escena({ id: 'C', t0: B.t1, t1: T.L04 - 0.2, lbMinY: 540 });
{
  const tb = wt('L03', 'balón') - C.t0;           // «o el balón si está más adelante»
  const ta = wt('L03', 'con') - C.t0;             // «Con el arquero en su arco…»
  C.pl = [
    Pl('agk', 'arq_ama', 1, quieto(51, 0.3), { act: [[0, 99, 'ready']] }),
    Pl('a4', 'ama', 4, quieto(33.6, 6)), Pl('a2', 'ama', 2, quieto(31.8, -19)), Pl('a5', 'ama', 5, quieto(32.2, 18)),
    Pl('a3', 'ama', 3, [[0, 32.6, -6], [tb - 0.2, 32.6, -6], [tb + 1.9, 33.3, -4.6], [99, 33.3, -4.6]]),
    Pl('n9', 'nar', 9, [[0, 32.0, 2.6], [2, 32.8, 2.2], [99, 32.8, 2.2]]),
    Pl('n10', 'nar', 10, [[0, 22, -2], [tb - 0.3, 22.4, -2], [tb + 1.9, 36.6, -3.4], [ta + 0.3, 37.2, -3.6], [99, 37.4, -3.6]], { act: [[ta - 0.15, ta + 0.35, 'pass']] }),
    Pl('n8', 'nar', 8, [[0, 24, -10], [ta, 27, -10], [99, 27.3, -10]]),
    Pl('n7', 'nar', 7, quieto(29, -22)), Pl('n11', 'nar', 11, quieto(29, 20)),
  ];
  C.ball = [{ t0: 0, t1: ta + 0.1, k: 'drib', pl: 'n10' }, { t0: ta + 0.1, t1: ta + 1.0, k: 'pass', a: { pl: 'n10' }, b: { pl: 'n8' } }, { t0: ta + 1.0, t1: 99, k: 'drib', pl: 'n8' }];
  const tl = wt('L03', 'línea') - C.t0, tp = wt('L03', 'penúltimo') - C.t0;
  C.fx = [
    { k: 'ring', t0: tp, t1: 99, pl: 'a4', col: '#f7d64a' },
    { k: 'line', t0: tl, t1: 99, x: { max: ['a4', 'a3', 'ball'] }, col: '#36d6ff', wall: true, draw: 0.7 },
    { k: 'ring', t0: ta + 0.3, t1: 99, pl: 'agk', col: '#ffffff' },
  ];
  C.cam = [
    { t0: 0, t1: tb - 0.2, k: 'move', p0: [26, 15, 36], p1: [30, 13, 33], l0: [33, 0, -1], l1: [34, 0, 0], fov: 38 },
    { t0: tb - 0.2, t1: ta, k: 'move', p0: { ball: 1, g: 1, d: [-3, 14, 26] }, l0: { ball: 1, g: 1, d: [2, 0, 4] }, fov: 46, e: 'lin' },
    { t0: ta, t1: 99, k: 'move', p0: [18, 9, 6], p1: [21, 8, 5.5], l0: [39, 0.3, 4], l1: [40, 0.3, 4], fov: 48 },
  ];
  lb(C, tp, ta, 'PENÚLTIMO', 'amar', { pl: 'a4', y: 1.2, dx: 200 });
  lb(C, tb + 1.35, ta, 'LÍNEA = BALÓN', 'osc', { ball: 1, y: 2.4 });
  lb(C, ta + 0.3, 99, 'ÚLTIMO: EL ARQUERO', 'osc peq', { pl: 'agk', y: 2.45 });
  lb(C, wt('L03', 'penúltimo', 2) - C.t0, 99, 'PENÚLTIMO = ÚLTIMO DEFENSA', 'amar peq', { pl: 'a4', y: 2.45 });
  fx(C.t0, 'whoosh', 0.7); fx(wt('L03', 'penúltimo'), 'pop'); fx(C.t0 + tb + 1.35, 'pop'); fx(C.t0 + ta + 0.2, 'patada', 0.6); fx(wt('L03', 'arquero'), 'pop');
}
ov(C.t0, C.t1, card(1, 'EL PENÚLTIMO RIVAL'), 'left:0;top:236px;width:1080px', { ain: 'pop' });

// ================================================================ D · CLAVE 2: EL MOMENTO DEL PASE (L04)
const Dd = escena({ id: 'D', t0: C.t1, t1: T.L05 - 0.2, lbMinY: 540 });
{
  const sc = Dd;
  const tP = wt('L04', 'vale') - sc.t0 - 0.25;        // congela en el pase
  const tR = wt('L04', 'no') - sc.t0;                 // «no cuando recibes»
  const tS = wt('L04', 'si') - sc.t0;                 // «Si estabas en línea…» (rebobina)
  const tC = wt('L04', 'puedes') - sc.t0;             // «puedes correr…»
  sc.tau = [[0, 0], [tP, 1.2], [tR - 0.15, 1.2], [tR + 0.75, 2.9], [tS - 0.35, 2.9], [tS + 0.15, 1.2, 'e'], [tC, 1.2], [sc.t1 - sc.t0, 3.85]];
  sc.pl = [
    Pl('n10', 'nar', 10, [[0, 21, 4], [1.2, 24, 3.5], [2.4, 24.8, 3.3], [4, 25.5, 3]], { act: [[0.95, 1.45, 'pass']] }),
    Pl('n9', 'nar', 9, [[0, 32.4, -3.5], [1.2, 33.0, -3.6], [2.9, 43.5, -1.2], [3.85, 47.5, -0.6]]),
    Pl('a3', 'ama', 3, [[0, 33.4, -6], [1.2, 33.0, -6], [2.9, 37, -4.5], [3.85, 40, -3]]),
    Pl('a4', 'ama', 4, [[0, 33.2, 6], [1.2, 32.8, 6], [3.85, 38, 3]]),
    Pl('a2', 'ama', 2, [[0, 32.6, -17], [1.2, 32.4, -17], [3.85, 36, -14]]),
    Pl('a5', 'ama', 5, [[0, 32.5, 17], [1.2, 32.3, 17], [3.85, 36, 14]]),
    Pl('agk', 'arq_ama', 1, [[0, 50.5, 0], [2.9, 49, 0.8], [3.85, 48.4, 1.8]], { act: [[0, 99, 'ready']] }),
    Pl('n7', 'nar', 7, [[0, 28, -20], [3.85, 36, -16]]), Pl('n11', 'nar', 11, [[0, 27, 19], [3.85, 35, 15]]),
  ];
  sc.ball = [{ t0: 0, t1: 1.2, k: 'drib', pl: 'n10' }, { t0: 1.2, t1: 2.9, k: 'pass', a: { pl: 'n10' }, b: { pl: 'n9' } }, { t0: 2.9, t1: 99, k: 'drib', pl: 'n9' }];
  sc.fx = [
    { k: 'line', t0: tP + 0.1, t1: tR + 0.1, x: 33.0, col: '#5bd68e', wall: true, draw: 0.5 },
    { k: 'ring', t0: tP + 0.15, t1: tR - 0.1, pl: 'n9', col: '#5bd68e' },
    { k: 'line', t0: tS + 0.1, t1: tC + 0.9, x: 33.0, col: '#5bd68e', wall: true, draw: 0.4 },
    { k: 'ring', t0: tS + 0.2, t1: tC, pl: 'n9', col: '#5bd68e' },
    { k: 'arrow', t0: tC, t1: 99, pts: [[33.4, -3.6], [38, -2.6], [43.5, -1.2], [47, -0.7]], col: '#ffffff', w: 0.5, draw: 1.4 },
  ];
  sc.cam = [
    { t0: 0, t1: tP, k: 'move', p0: [15, 9, 13], p1: [18, 8, 11], l0: [30, 0, -1], l1: [31, 0, -1.5], fov: 40 },
    { t0: tP, t1: tR - 0.15, k: 'orbit', c: [33, 0.9, -3.6], r0: 14, r1: 12.5, h0: 5.5, h1: 4.5, a0: 2.3, a1: 1.62, fov: 40 },
    { t0: tR - 0.15, t1: tS - 0.35, k: 'move', p0: { pl: 'n9', d: [-6, 4.5, 8.5] }, l0: { pl: 'n9', d: [3, 0.6, -1.5] }, fov: 42, e: 'lin' },
    { t0: tS - 0.35, t1: tC, k: 'move', p0: [33, 9.5, 12], p1: [33.4, 9, 11], l0: [33, 0.5, -3.6], fov: 40 },
    { t0: tC, t1: 99, k: 'move', p0: { pl: 'n9', d: [-8, 6, 7] }, p1: { pl: 'n9', d: [-7, 5.5, 6] }, l0: { pl: 'n9', d: [3, 0.5, -1] }, fov: 42, e: 'lin' },
  ];
  lb(sc, tP + 0.05, tR - 0.15, '¡PASE! ESTE MOMENTO', 'amar', { ball: 1, y: 1.5 });
  lb(sc, tR + 0.75, tS - 0.35, 'AL RECIBIR: NO CUENTA', 'osc', { pl: 'n9', y: 2.5 });
  lb(sc, tS + 0.15, tC, 'EN LÍNEA ✓', 'verde', { pl: 'n9', y: 2.5 });
  lb(sc, tC + 1.2, 99, 'LE GANÓ LA ESPALDA', 'verde', { pl: 'n9', y: 2.5 });
  fx(sc.t0, 'whoosh', 0.7); fx(sc.t0 + tP - 0.05, 'patada'); fx(sc.t0 + tP + 0.1, 'pop'); fx(sc.t0 + tR + 0.75, 'pop');
  fx(sc.t0 + tS - 0.35, 'rebobina'); fx(sc.t0 + tS + 0.15, 'ding'); fx(sc.t0 + tC + 1.2, 'ding', 0.8);
}
ov(Dd.t0, Dd.t1, card(2, 'EL MOMENTO DEL PASE'), 'left:0;top:236px;width:1080px', { ain: 'pop' });

// ================================================================ E · CLAVE 3: CABEZA, CUERPO Y PIES (L05)
const Ee = escena({ id: 'E', t0: Dd.t1, t1: T.L06 - 0.2, lbMinY: 600 });
{
  const sc = Ee, r = id => wt('L05', id) - sc.t0;
  const tH = r('habilitado') + 0.45;
  sc.pl = [
    Pl('n9', 'nar', 9, quieto(34.0, 1.5), { look: 'fijo', yaw0: PI / 2, act: [[0, 0.4, 'point', 'stay']] }),
    Pl('a4', 'ama', 4, quieto(34.0, -1.5), { look: 'fijo', yaw0: -PI / 2, act: [[0, 99, 'ready']] }),
    Pl('agk', 'arq_ama', 1, quieto(50.5, 0), { act: [[0, 99, 'ready']] }),
    Pl('n10', 'nar', 10, quieto(24, -3)), Pl('a3', 'ama', 3, quieto(33.6, -11)), Pl('n7', 'nar', 7, quieto(30, -16)),
  ];
  sc.ball = [{ t0: 0, t1: 99, k: 'hold', p: [24.6, -3] }];
  sc.tint = [
    { pl: 'n9', parts: ['head'], col: '#4dff8a', t0: r('cabeza'), t1: r('cabeza') + 1.5 },
    { pl: 'n9', parts: ['torso'], col: '#4dff8a', t0: r('cuerpo'), t1: r('cuerpo') + 1.4 },
    { pl: 'n9', parts: ['feet'], col: '#4dff8a', t0: r('pies'), t1: r('pies') + 1.4 },
    { pl: 'n9', parts: ['arms'], col: '#ff3030', t0: r('brazos'), t1: r('brazos') + 1.9 },
    { pl: 'n9', parts: ['feet'], col: '#4dff8a', t0: tH, t1: 99 },
    { pl: 'a4', parts: ['feet'], col: '#4dff8a', t0: tH, t1: 99 },
  ];
  sc.fx = [
    { k: 'line', t0: 0.3, t1: r('misma'), x: 34.0, col: '#36d6ff', wall: true, draw: 0.6 },
    { k: 'line', t0: r('misma'), t1: 99, x: 34.0, col: '#5bd68e', wall: true },
  ];
  sc.cam = [
    { t0: 0, t1: r('misma') - 0.3, k: 'move', p0: [33.2, 3.0, 12.5], p1: [33.3, 2.2, 7.4], l0: [34.1, 1.25, 0], l1: [34.2, 1.2, 0.2], fov0: 36, fov1: 34 },
    { t0: r('misma') - 0.3, t1: tH, k: 'orbit', c: [34.1, 1.15, 0], r0: 7.6, r1: 9.8, h0: 2.3, h1: 4.3, a0: 1.72, a1: 1.15, fov: 36 },
    { t0: tH, t1: 99, k: 'move', p0: [38.1, 4.3, 8.95], p1: [35.6, 0.9, 4.2], l0: [34.1, 1.15, 0], l1: [34.0, 0.3, 0], fov0: 36, fov1: 42 },
  ];
  lb(sc, r('cabeza'), r('cabeza') + 1.5, 'CABEZA ✓', 'verde peq', { pl: 'n9', y: 2.25, dx: -150 });
  lb(sc, r('cuerpo'), r('cuerpo') + 1.4, 'CUERPO ✓', 'verde peq', { pl: 'n9', y: 1.45, dx: -190 });
  lb(sc, r('pies'), r('pies') + 1.4, 'PIES ✓', 'verde peq', { pl: 'n9', y: 0.35, dx: -170 });
  lb(sc, r('brazos'), r('brazos') + 1.9, 'BRAZO Y MANO ✗', 'rojo peq', { p: [34.7, 1.95, 1.8], dx: -60 });
  for (const w of ['cabeza', 'cuerpo', 'pies']) fx(wt('L05', w), 'ding', 0.55);
  fx(sc.t0, 'whoosh', 0.7); fx(wt('L05', 'brazos'), 'error'); fx(wt('L05', 'misma'), 'ding'); fx(sc.t0 + tH, 'whoosh', 0.4);
  ov(wt('L05', 'misma'), wt('L05', 'esto') - 0.15, '<span class="pillG">EN LÍNEA = HABILITADO ✓</span>', 'left:0;top:515px;width:1080px;text-align:center', { ain: 'pop', dout: 0.15 });
  ov(wt('L05', 'esto') - 0.15, sc.t1, `<div style="display:flex;align-items:center;gap:18px">${window.ICO.guardar}<span class="pillY" style="font-size:44px;font-weight:800">ESTO, GUÁRDALO</span></div>`, 'left:250px;top:505px', { ain: 'pop' });
  fx(wt('L05', 'esto') - 0.1, 'pop');
}
ov(Ee.t0, Ee.t1, card(3, 'CABEZA, CUERPO Y PIES'), 'left:0;top:236px;width:1080px', { ain: 'pop' });

// ================================================================ F · CLAVE 4: ¿PARTICIPA? (L06)
const F = escena({ id: 'F', t0: Ee.t1, t1: T.L09 - 0.2, lbMinY: 600 });
{
  const sc = F, r = (w, n) => wt('L06', w, n) - sc.t0;
  const tAd = r('adelantado'), tSe = r('se', 2), tReb = r('sacas');
  // τ: pase 1,1 · recibe 2,2 · remate 3,2 · rebote al 7 en 4,45
  sc.tau = [[0, 0], [1.15, 1.1], [tSe - 0.3, 1.1], [tSe + 1.6, 2.5], [tReb - 0.9, 3.2], [tReb - 0.2, 3.2], [tReb + 1.0, 4.45], [sc.t1 - sc.t0 - 0.6, 4.45], [sc.t1 - sc.t0, 4.95]];
  sc.pl = [
    Pl('n10', 'nar', 10, [[0, 22, 2], [1.1, 24.5, 2.5], [2.5, 26.5, 2.5], [5, 30, 1]], { act: [[0.85, 1.35, 'pass']] }),
    Pl('n9', 'nar', 9, [[0, 32.5, 5], [1.1, 33.8, 4.5], [2.2, 37.8, 3.2], [3.0, 40.2, 2.6], [3.2, 40.5, 2.5], [4.45, 42, 2.0], [5, 42.8, 1.6]], { act: [[2.95, 3.45, 'shot']] }),
    Pl('n7', 'nar', 7, [[0, 39.5, -24], [1.1, 40.2, -21.5], [2.2, 42.5, -15], [3.2, 44.2, -9], [4.45, 45.6, -5.4], [5, 46.4, -5.0]], { act: [[4.2, 4.7, 'shot']] }),
    Pl('a3', 'ama', 3, [[0, 35.2, -4], [1.1, 35.2, -4], [3.2, 40.0, -3], [5, 42, -2]]),
    Pl('a4', 'ama', 4, [[0, 35, 6], [1.1, 34.8, 6], [3.2, 39.6, 4.5], [5, 41.5, 3.5]]),
    Pl('a2', 'ama', 2, [[0, 35, -14], [1.1, 34.9, -14], [3.2, 39.0, -11], [5, 41, -9]]),
    Pl('a5', 'ama', 5, [[0, 34.8, 16], [1.1, 34.7, 16], [3.2, 38.8, 12], [5, 40, 10]]),
    Pl('agk', 'arq_ama', 1, [[0, 50.5, 0], [3.2, 50.3, -0.4], [3.75, 50.4, -1.0], [5, 50.2, -1.4]], { act: [[0, 3.45, 'ready'], [3.45, 4.3, 'dive']] }),
    Pl('a6', 'ama', 6, [[0, 26, -5], [5, 33, -3]]), Pl('a8', 'ama', 8, [[0, 26, 8], [5, 33, 6]]), Pl('n11', 'nar', 11, [[0, 30, 20], [5, 38, 14]]),
  ];
  sc.ball = [
    { t0: 0, t1: 1.1, k: 'drib', pl: 'n10' },
    { t0: 1.1, t1: 2.2, k: 'pass', a: { pl: 'n10' }, b: { pl: 'n9' } },
    { t0: 2.2, t1: 3.2, k: 'drib', pl: 'n9' },
    { t0: 3.2, t1: 3.75, k: 'air', a: { pl: 'n9' }, b: [50.1, -1.3], y0: 0, y1: 0.95, h: 0.35 },
    { t0: 3.75, t1: 4.45, k: 'air', a: [50.1, -1.3], b: { pl: 'n7' }, y0: 0.95, y1: 0, h: 1.0 },
    { t0: 4.45, t1: 4.95, k: 'pass', a: { pl: 'n7' }, b: [53.3, -2.2] },
    { t0: 4.95, t1: 99, k: 'hold', p: [53.3, -2.2] },
  ];
  // la línea del remate queda FIJA donde estaba el balón al rematar (x ≈ 41,1; el penúltimo amarillo estaba en 40,0)
  sc.fx = [
    { k: 'line', t0: 1.2, t1: tSe - 0.3, x: { max: ['a2', 'a3', 'a4', 'a5'] }, col: '#36d6ff', wall: true, draw: 0.5 },
    { k: 'ring', t0: 1.3, t1: tSe + 0.3, pl: 'n7', col: '#ff3b3b' },
    { k: 'line', t0: tReb - 0.9, t1: 99, x: 41.1, col: '#ff3b3b', wall: true, draw: 0.4 },
    { k: 'ring', t0: tReb - 0.85, t1: 99, pl: 'n7', col: '#ff3b3b' },
    { k: 'arrow', t0: tReb + 0.1, t1: 99, pts: [[50.1, -1.3], [47.8, -3.4], [46.1, -5.2]], col: '#ff3b3b', w: 0.4, draw: 0.8 },
  ];
  sc.cam = [
    { t0: 0, t1: tSe + 0.3, k: 'move', p0: [22, 26, 20], p1: [24, 24, 18], l0: [35, 0, -8], l1: [36, 0, -8], fov: 58 },
    { t0: tSe + 0.3, t1: tReb - 0.9, k: 'move', p0: { ball: 1, g: 1, d: [-10, 6.5, 7] }, l0: { ball: 1, g: 1, d: [4, 0.5, -2] }, fov: 44, e: 'lin' },
    { t0: tReb - 0.9, t1: 99, k: 'move', p0: [44.5, 14, 26], p1: [45.5, 12.5, 24], l0: [45, 0.5, -3], l1: [45.5, 0.5, -3.5], fov: 56 },
  ];
  lb(sc, 1.3, 2.6, 'ADELANTADO', 'rojo', { pl: 'n7', y: 2.5 });
  lb(sc, 2.6, tSe + 0.6, 'NO PARTICIPA: SIGUE ✓', 'verde', { pl: 'n7', y: 2.5 });
  lb(sc, tReb - 0.85, tReb + 1.0, 'ADELANTADO AL REMATE', 'rojo peq', { pl: 'n7', y: 2.5 });
  lb(sc, tReb + 1.0, 99, flag() + '¡REBOTE! = OFFSIDE', 'rojo', { pl: 'n7', y: 2.5 });
  fx(sc.t0, 'whoosh', 0.7); fx(tAt(sc, 1.1), 'patada'); fx(sc.t0 + 1.3, 'pop'); fx(sc.t0 + 2.6, 'ding', 0.7);
  fx(tAt(sc, 3.2) - 0.02, 'patada'); fx(tAt(sc, 3.75), 'patada', 0.5); fx(sc.t0 + tReb + 1.0, 'silbato'); fx(sc.t0 + tReb + 1.1, 'error', 0.5);
  // las 3 formas de participar: una píldora que cambia con la voz (no tapa a los jugadores)
  const pasos = [['juegas', '1/3 · JUEGA EL BALÓN'], ['estorbas', '2/3 · ESTORBA AL RIVAL'], ['sacas', '3/3 · SACA VENTAJA DE UN REBOTE']];
  pasos.forEach(([w, txt], k) => {
    const t1 = k < 2 ? wt('L06', pasos[k + 1][0]) - 0.05 : sc.t1;
    ov(wt('L06', w) - 0.05, t1, `<span class="pillY" style="font-size:38px;font-weight:800">${txt}</span>`, 'left:0;top:515px;width:1080px;text-align:center', { ain: 'pop', aout: k < 2 ? 'none' : 'fade' });
    fx(wt('L06', w), 'pop');
  });
}
ov(F.t0, F.t1, card(4, '¿PARTICIPA EN LA JUGADA?'), 'left:0;top:236px;width:1080px', { ain: 'pop' });

// ================================================================ I · SANCIÓN: TIRO LIBRE INDIRECTO (L09), justo después del rebote
const I = escena({ id: 'I', t0: F.t1, t1: T.L07 - 0.2, lbMinY: 640 });
{
  const sc = I, tk = wt('L09', 'indirecto') - sc.t0 + 0.3;   // el amarillo saca hacia −x (su ataque)
  sc.pl = [
    Pl('arb', 'arb', '', quieto(44.8, -10.8), { act: [[0.4, 1.0, 'flag', 'stay']] }),
    Pl('a3', 'ama', 3, [[0, 47.6, -6.9], [tk - 0.6, 47.6, -6.9], [tk, 46.5, -6.5], [tk + 1.2, 46.2, -6.5]], { act: [[tk - 0.25, tk + 0.25, 'pass']], look: [30, -12] }),
    Pl('a2', 'ama', 2, [[0, 34, -13], [5, 33, -12.5]]),
    Pl('n7', 'nar', 7, [[0, 35.2, -3.5], [5, 31.5, -3]]), Pl('n9', 'nar', 9, [[0, 35, 4.5], [5, 31.5, 4]]),
    Pl('agk', 'arq_ama', 1, quieto(50.5, -0.5)), Pl('a4', 'ama', 4, [[0, 42, 3], [5, 40, 3]]),
  ];
  sc.ball = [{ t0: 0, t1: tk, k: 'hold', p: [45.9, -6.4] }, { t0: tk, t1: tk + 1.3, k: 'pass', a: [45.9, -6.4], b: { pl: 'a2' } }, { t0: tk + 1.3, t1: 99, k: 'drib', pl: 'a2' }];
  sc.fx = [{ k: 'ring', t0: 0.2, t1: tk, p: [45.9, -6.4], col: '#f7d64a' }, { k: 'arrow', t0: tk, t1: 99, pts: [[45.5, -6.6], [40, -9], [34.5, -12.4]], col: '#f7d64a', w: 0.4, draw: 1.0 }];
  sc.cam = [{ t0: 0, t1: 9, k: 'move', p0: [38, 6, 6], p1: [39, 5.5, 4.5], l0: [45.2, 0.8, -7.6], l1: [43, 0.8, -8.5], fov: 50 }];
  lb(sc, 0.7, 99, 'BRAZO ARRIBA = INDIRECTO', 'osc peq', { pl: 'arb', y: 0.01, dy: 80 });
  fx(sc.t0, 'whoosh', 0.7); fx(sc.t0 - 0.09, 'silbato', 0.7); fx(sc.t0 + tk, 'patada');
  ov(wt('L09', 'se') - 0.1, sc.t1, '<div class="card" style="font-size:108px;color:#fff">TIRO LIBRE<br>INDIRECTO<span class="s" style="color:#f7d64a">PARA EL RIVAL</span><span class="fuente" style="display:inline-block;margin-top:14px;-webkit-text-stroke:0;font-size:26px;text-transform:none">Señal del árbitro: Regla 13 de la IFAB</span></div>', 'left:0;top:236px;width:1080px', { ain: 'pop' });
}

// ================================================================ G · PROPIA MITAD AL MOMENTO DEL PASE (L07)
const G = escena({ id: 'G', t0: I.t1, t1: T.L08 - 0.2 });
{
  const sc = G, tp = wt('L07', 'pase') - sc.t0;
  sc.tau = [[0, 0], [tp, 0.7], [tp + 1.4, 0.7], [sc.t1 - sc.t0, 2.95]];
  sc.pl = [
    Pl('a2', 'ama', 2, [[0, -4.5, -18], [3, -2, -17]]), Pl('a3', 'ama', 3, [[0, -5.5, -6], [3, -3, -5]]),
    Pl('a4', 'ama', 4, [[0, -5, 6], [3, -2.5, 7]]), Pl('a5', 'ama', 5, [[0, -4.5, 18], [3, -2, 17]]),
    Pl('agk', 'arq_ama', 1, [[0, 30, 0], [3, 33, 0]]),
    Pl('n5', 'nar', 5, [[0, -21, -2], [0.7, -19.6, -2], [3, -17, -2]], { act: [[0.45, 0.95, 'kick']] }),
    Pl('n11', 'nar', 11, [[0, -2.5, 9], [0.7, -1.0, 9.2], [2.95, 16, 10.5], [3.6, 19, 10.6]]),
    Pl('n9', 'nar', 9, [[0, -8, -3], [3, 0, -4]]), Pl('a6', 'ama', 6, [[0, -14, 2], [3, -12, 1]]),
  ];
  sc.ball = [{ t0: 0, t1: 0.7, k: 'drib', pl: 'n5' }, { t0: 0.7, t1: 2.95, k: 'air', a: { pl: 'n5' }, b: { pl: 'n11' }, h: 9 }, { t0: 2.95, t1: 99, k: 'drib', pl: 'n11' }];
  sc.fx = [
    { k: 'line', t0: 0.3, t1: 99, x: 0, col: '#f7d64a', wall: true, draw: 0.5 },
    { k: 'ring', t0: tp, t1: 99, pl: 'n11', col: '#5bd68e' },
  ];
  sc.cam = [{ t0: 0, t1: 9, k: 'move', p0: [-30, 20, 6], p1: [-26, 18, 7], l0: [2, 0, 6], l1: [5, 0, 7], fov: 48 }];
  lb(sc, 0.35, 99, 'MITAD DE CANCHA', 'amar peq', { p: [0, 0.3, 1] });
  lb(sc, tp + 0.1, 99, 'EN SU MITAD AL PASE ✓', 'verde', { pl: 'n11', y: 2.5 });
  fx(sc.t0, 'whoosh', 0.7); fx(tAt(sc, 0.7) - 0.02, 'patada'); fx(sc.t0 + tp + 0.1, 'ding', 0.7);
}

// ================================================================ H · LO QUE TE PROMETÍ: 3 JUGADAS SIN OFFSIDE (L08, L08B, L08C)
const H1 = escena({ id: 'H1', t0: G.t1, t1: T.L08B - 0.2 });
{
  const sc = H1, tb = wt('L08', 'no') - sc.t0 - 0.1;   // el saque arranca con «no hay offside…»
  sc.tau = [[0, 0], [tb, 0], [sc.t1 - sc.t0, sc.t1 - sc.t0 - tb]];
  const yawT = Math.atan2(41 - 30, 22 - 34.3);
  sc.pl = [
    Pl('n3', 'nar', 3, quieto(30, 34.3), { look: 'fijo', yaw0: yawT, act: [[0, 0.9, 'throw']] }),
    Pl('n9', 'nar', 9, [[0, 40.5, 22.5], [0.5, 40.6, 22.3], [1.7, 41.2, 21.6], [2.8, 44.5, 19.8], [3.6, 47, 18.6]]),
    Pl('a5', 'ama', 5, [[0, 38, 24.5], [1.7, 38.8, 24], [3.6, 42, 22]]), Pl('a4', 'ama', 4, [[0, 37.6, 12], [3.6, 40.5, 13]]),
    Pl('a3', 'ama', 3, [[0, 37.2, 0], [3.6, 39.5, 2]]), Pl('agk', 'arq_ama', 1, [[0, 50, 3], [3.6, 49, 5]], { act: [[0, 99, 'ready']] }),
    Pl('n11', 'nar', 11, [[0, 35, 10], [3.6, 38.5, 10]]),
  ];
  sc.ball = [{ t0: 0, t1: 0.5, k: 'hands', pl: 'n3', y: 2.28, f: -0.05 }, { t0: 0.5, t1: 1.7, k: 'air', a: { pl: 'n3', off: 0.3 }, b: { pl: 'n9' }, y0: 2.0, y1: 0, h: 1.2 }, { t0: 1.7, t1: 99, k: 'drib', pl: 'n9' }];
  sc.fx = [{ k: 'line', t0: tb + 0.2, t1: 99, x: { pl: 'a5' }, col: '#36d6ff', wall: true, draw: 0.5 }, { k: 'ring', t0: tb + 1.2, t1: 99, pl: 'n9', col: '#5bd68e' }];
  sc.cam = [{ t0: 0, t1: 9, k: 'move', p0: [8, 8, 37], p1: [9.5, 8.4, 37], l0: [34, 0.5, 30.5], l1: [36, 0.5, 28.5], fov: 50 }];
  lb(sc, 0.2, tb + 0.6, 'SAQUE DE BANDA', 'osc peq', { pl: 'n3', y: 2.75 });
  lb(sc, tb + 1.75, 99, 'DIRECTO: SIN OFFSIDE ✓', 'verde', { pl: 'n9', y: 2.5 });
  fx(sc.t0, 'whoosh', 0.7); fx(sc.t0 + tb + 0.45, 'whoosh', 0.4); fx(sc.t0 + tb + 1.75, 'ding');
  ov(sc.t0, wt('L08', 'no') + 0.2, '<div class="card" style="font-size:104px">LO QUE TE PROMETÍ<span class="s">3 JUGADAS SIN OFFSIDE</span></div>', 'left:0;top:250px;width:1080px', { ain: 'pop' });
  ov(wt('L08', 'no') + 0.2, sc.t1, '<div class="cnt">1<small>/3</small></div>', 'left:820px;top:250px', { ain: 'pop' });
  ov(wt('L08', 'no') + 0.2, sc.t1, '<span class="pillG">SAQUE DE BANDA</span>', 'left:65px;top:300px', { ain: 'left' });
}
const H2 = escena({ id: 'H2', t0: H1.t1, t1: T.L08C - 0.2 });
{
  const sc = H2, K = 1.5;
  sc.tau = [[0, 0], [sc.t1 - sc.t0, (sc.t1 - sc.t0) * K]];
  sc.pl = [
    Pl('ngk', 'arq_nar', 1, [[0, -49.4, 1.3], [0.3, -48.7, 1.7], [1.4, -48.3, 1.9]], { look: 'fijo', yaw0: PI / 2, act: [[0.05, 0.55, 'kick']] }),
    Pl('n9', 'nar', 9, [[0, 10.5, -5.5], [2.6, 12.3, -6], [4.2, 17.5, -6]]),
    Pl('a3', 'ama', 3, [[0, 8, -3], [4.2, 10, -3]]), Pl('a4', 'ama', 4, [[0, 8.2, 7], [4.2, 10, 7]]), Pl('a2', 'ama', 2, [[0, 7.6, -15], [4.2, 9.5, -15]]),
    Pl('agk', 'arq_ama', 1, quieto(40, 0)), Pl('n6', 'nar', 6, [[0, -20, 8], [4.2, -14, 8]]),
  ];
  sc.ball = [{ t0: 0, t1: 0.3, k: 'hold', p: [-48.0, 2.0] }, { t0: 0.3, t1: 2.6, k: 'air', a: [-48.0, 2.0], b: { pl: 'n9' }, h: 14 }, { t0: 2.6, t1: 99, k: 'drib', pl: 'n9' }];
  sc.fx = [{ k: 'line', t0: 0.8, t1: 99, x: { pl: 'a4' }, col: '#36d6ff', wall: true, draw: 0.5 }, { k: 'ring', t0: 1.2, t1: 99, pl: 'n9', col: '#5bd68e' }];
  sc.cam = [{ t0: 0, t1: sc.t1 - sc.t0, k: 'move', p0: { ball: 1, g: 1, d: [-12, 16, 14] }, p1: { pl: 'n9', d: [-15, 12, 13] }, l0: { ball: 1, g: 1, d: [2, 1, -4] }, l1: { pl: 'n9', d: [1, 0.8, -1] }, fov: 50, e: 'io' }];
  lb(sc, 0.05, 1.0, 'SAQUE DE META', 'osc peq', { pl: 'ngk', y: 2.6 });
  lb(sc, 2.6 / K + 0.05, 99, 'DIRECTO: SIN OFFSIDE ✓', 'verde', { pl: 'n9', y: 2.5 });
  fx(sc.t0, 'whoosh', 0.7); fx(tAt(sc, 0.3), 'patada'); fx(tAt(sc, 2.6) + 0.05, 'ding');
  ov(sc.t0, sc.t1, '<div class="cnt">2<small>/3</small></div>', 'left:820px;top:250px', { ain: 'pop' });
  ov(sc.t0, sc.t1, '<span class="pillG">SAQUE DE META</span>', 'left:65px;top:300px', { ain: 'left' });
}
const H3 = escena({ id: 'H3', t0: H2.t1, t1: T.L10 - 0.2 });
{
  const sc = H3;
  sc.pl = [
    Pl('n7', 'nar', 7, [[0, 51.6, 33.2], [0.57, 52.0, 33.6], [1.4, 51.5, 33.0]], { look: 'fijo', yaw0: Math.atan2(48.6 - 52, 1.5 - 33.6), act: [[0.3, 0.8, 'kick']] }),
    Pl('n9', 'nar', 9, [[0, 46.6, 4], [1.5, 48.6, 1.6], [2.4, 48.6, 1.4]], { act: [[1.45, 1.95, 'head']], yawf: [[1.3, 2.2, PI / 2]] }),
    Pl('a3', 'ama', 3, [[0, 46.3, 3], [2.4, 46.6, 2.4]]), Pl('a4', 'ama', 4, [[0, 45.8, -2.5], [2.4, 46, -2]]), Pl('a5', 'ama', 5, [[0, 45.5, 8], [2.4, 45.8, 7]]),
    Pl('agk', 'arq_ama', 1, [[0, 51.6, 0.2], [1.7, 51.4, -0.3], [2.4, 51.2, -0.6]], { act: [[0, 99, 'ready']] }),
    Pl('n10', 'nar', 10, [[0, 44, -6], [2.4, 45, -4]]), Pl('a6', 'ama', 6, [[0, 43.5, -7], [2.4, 44.5, -5]]),
  ];
  sc.ball = [{ t0: 0, t1: 0.57, k: 'hold', p: [52.0, 33.25] }, { t0: 0.57, t1: 1.7, k: 'air', a: [52.0, 33.25], b: [48.75, 1.55], y1: 1.72, h: 5 }, { t0: 1.7, t1: 2.1, k: 'air', a: [48.75, 1.55], b: [52.9, -1.7], y0: 1.72, y1: 0.75 }, { t0: 2.1, t1: 99, k: 'hold', p: [53.3, -1.8], y: 0.3 }];
  sc.fx = [{ k: 'ring', t0: 1.2, t1: 99, pl: 'n9', col: '#5bd68e' }];
  sc.cam = [{ t0: 0, t1: 2.2, k: 'move', p0: [58.5, 8.5, 41], p1: [57.5, 7.4, 38], l0: [51.5, 0.8, 31.5], l1: [48.6, 1, 4], fov: 40, e: 'io' }, { t0: 2.2, t1: 9, k: 'move', p0: [57.5, 7.4, 38], p1: [57.2, 7.0, 37], l0: [48.6, 1, 4], l1: [49, 1, 3], fov: 40 }];
  lb(sc, 1.85, 99, 'DIRECTO: SIN OFFSIDE ✓', 'verde', { pl: 'n9', y: 2.6 });
  fx(sc.t0, 'whoosh', 0.7); fx(sc.t0 + 0.57, 'patada'); fx(sc.t0 + 1.7, 'patada', 0.5); fx(sc.t0 + 2.1, 'red'); fx(sc.t0 + 1.85, 'ding');
  ov(sc.t0, sc.t1, '<div class="cnt">3<small>/3</small></div>', 'left:820px;top:250px', { ain: 'pop' });
  ov(sc.t0, sc.t1, '<span class="pillG">SAQUE DE ESQUINA</span>', 'left:65px;top:300px', { ain: 'left' });
}

// ================================================================ J · REPASO (L10)
const J = escena({ id: 'J', t0: H3.t1, t1: T.L11 - 0.2, pl: repartoGancho(), ball: balonGancho(), tau: [[0, 1.125], [1, 1.125]],
  fx: [{ k: 'line', t0: -1, t1: 99, x: 34.2, col: '#ff3b3b', wall: true }, { k: 'ring', t0: -1, t1: 99, pl: 'n9', col: '#ff3b3b' }],
  cam: [{ t0: 0, t1: 9, k: 'orbit', c: [33.5, 0, 1], r0: 26, r1: 24, h0: 14, h1: 12, a0: 2.5, a1: 1.35, fov: 42 }] });
{
  const fila = (w, n, txt, y) => { ov(wt('L10', w) - 0.05, J.t1, `<div class="row"><b>${n}</b>${txt}</div>`, `left:70px;top:${y}px`, { ain: 'left' }); fx(wt('L10', w), 'pop'); };
  fila('penúltimo', 1, 'PENÚLTIMO RIVAL', 250); fila('momento', 2, 'MOMENTO DEL PASE', 360); fila('cabeza', 3, 'CABEZA, CUERPO Y PIES', 470); fila('participar', 4, '¿PARTICIPA?', 580);
  fx(J.t0, 'whoosh', 0.7);
}

// ================================================================ K · PREGUNTA + ENVÍASELO (L11) — repetición del gancho en cámara lenta, desde atrás del ataque
const K = escena({ id: 'K', t0: J.t1, t1: T.L12 - 0.2, pl: repartoGancho(), ball: balonGancho(), tau: [[0, 0], [7.4, 3.4]], lbMinY: 700,
  fx: [{ k: 'line', t0: 2.45, t1: 99, x: 34.2, col: '#ff3b3b', wall: true, draw: 0.4 }],
  cam: [{ t0: 0, t1: 9, k: 'move', p0: [12, 4.5, 0.4], p1: [16, 4, 0.4], l0: [40, 0.8, 0.4], l1: [42, 0.8, 0.4], fov: 60 }] });
ov(K.t0, K.t1, '<div class="frame"></div>', 'left:0;top:0;width:1080px;height:1920px', { ain: 'fade' });
ov(K.t0, K.t1, '<span class="pillR">REPETICIÓN</span>', 'left:65px;top:262px', { ain: 'pop' });
ov(K.t0 + 0.15, wt('L11', 'envíaselo') - 0.1, '<div class="card" style="font-size:88px;color:#fff">¿CUÁL ES EL OFFSIDE<br><span class="y">MÁS POLÉMICO</span><br>QUE HAS VISTO?</div>', 'left:0;top:380px;width:1080px', { ain: 'pop' });
ov(wt('L11', 'envíaselo') - 0.1, K.t1, `<div style="display:flex;align-items:center;justify-content:center;gap:20px">${window.ICO.enviar}<div class="card" style="font-size:92px;color:#fff;text-align:left">ENVÍASELO<span class="s" style="color:#f7d64a;font-size:60px">A TU PATA QUE GRITA OFFSIDE</span></div></div>`, 'left:0;top:380px;width:1080px', { ain: 'pop' });
fx(K.t0, 'whoosh', 0.7); fx(wt('L11', 'envíaselo'), 'pop'); fx(K.t0 + 2.45 / (3.4 / 7.4), 'silbato', 0.6);

// ================================================================ L · SÍGUENOS + PLACA FINAL (L12)
const Lf = escena({ id: 'L', t0: K.t1, t1: 90.01,
  pl: [
    Pl('n9', 'nar', 9, quieto(-1.2, 0.9)), Pl('n10', 'nar', 10, quieto(-0.9, -2.2)), Pl('n7', 'nar', 7, quieto(-14, -20)), Pl('n11', 'nar', 11, quieto(-13, 19)),
    Pl('a3', 'ama', 3, quieto(11, -5)), Pl('a4', 'ama', 4, quieto(11, 6)), Pl('a2', 'ama', 2, quieto(14, -19)), Pl('a5', 'ama', 5, quieto(14, 19)),
    Pl('agk', 'arq_ama', 1, quieto(50, 0)), Pl('ngk', 'arq_nar', 1, quieto(-50, 0), { look: 'fijo', yaw0: PI / 2 }),
  ],
  ball: [{ t0: 0, t1: 99, k: 'hold', p: [0, 0] }],
  cam: [{ t0: 0, t1: 9.6, k: 'move', p0: [-7, 2.6, 15], p1: [-34, 52, 66], l0: [0, 1, 0], l1: [0, 0, 0], fov0: 40, fov1: 48 }] });
ov(wt('L12', 'síguenos') - 0.1, tFin, '<span class="pillG" style="font-size:52px">SÍGUENOS</span>', 'left:0;top:300px;width:1080px;text-align:center', { ain: 'pop', pulse: 0.03 });
ov(wt('L12', 'fútbol') - 0.2, tFin, window.LOGO(420), 'left:330px;top:480px;width:420px;height:420px', { ain: 'pop' });
fx(Lf.t0, 'whoosh', 0.7); fx(wt('L12', 'síguenos'), 'pop'); fx(wt('L12', 'fútbol') - 0.2, 'pop');
ov(tFin, 999, '<div class="end"></div>', 'left:0;top:0;width:1080px;height:1920px', { ain: 'fade', din: 0.4, z: 40 });
ov(tFin + 0.15, 999, window.LOGO(560), 'left:260px;top:430px;width:560px;height:560px', { ain: 'pop', din: 0.45, z: 41, kb: [1, 1.05] });
ov(tFin + 0.6, 999, '<div class="big">SÍGUENOS</div>', 'left:0;top:1060px;width:1080px', { ain: 'pop', z: 41, pulse: 0.025 });
ov(tFin + 1.2, 999, '<span class="pillY" style="font-size:38px">Fútbol explicado en la pizarra</span>', 'left:0;top:1250px;width:1080px;text-align:center', { ain: 'up', z: 41 });
ov(tFin + 1.8, 999, '<span class="fuente">Fuente: Reglas de Juego 2026/27 de la IFAB · Reglas 11 y 13</span>', 'left:0;top:1350px;width:1080px;text-align:center', { ain: 'fade', z: 41 });
fx(tFin + 0.15, 'whoosh', 0.5); fx(tFin + 0.6, 'ding', 0.6);

document.getElementById('m2').textContent = 'Regla 11 · IFAB';
ESCENA.hideBar = tFin;
})();
