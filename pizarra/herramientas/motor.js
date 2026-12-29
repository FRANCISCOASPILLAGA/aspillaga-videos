// motor.js — Motor 3D de «La Pizarra del Hincha» (three.js r160).
// Render determinista: seek(t) deja la escena exacta del segundo t (sin estado), para capturar cuadro a cuadro.
// Coordenadas: x a lo largo de la cancha (-52.5..52.5), z a lo ancho (-34..34), y hacia arriba.
// Regla de dirección (29-dic-2026): cada equipo ataca siempre hacia el arco rival; se declara en ESCENA.ataque.
(function () {
'use strict';
const W = 1080, H = 1920;
const M = window.MOTOR = {};
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
const easeIO = u => { u = clamp(u, 0, 1); return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const easeOut = u => { u = clamp(u, 0, 1); return 1 - Math.pow(1 - u, 3); };
const easeIn = u => { u = clamp(u, 0, 1); return u * u * u; };
const EASE = { io: easeIO, lin: u => clamp(u, 0, 1), out: easeOut, in: easeIn, s: ease };
M.u = { clamp, lerp, ease, easeIO, easeOut, easeIn };

let renderer, scene, camera, sun, hemi;
const PL = {};              // jugadores por id
const FXM = [];             // efectos 3D (mallas)
let BALL, BALLSH;
let E;                      // ESCENA

// ------------------------------------------------------------------ texturas
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(c, rep) {
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  if (rep) { t.wrapS = THREE.RepeatWrapping; t.repeat.set(rep, 1); }
  return t;
}
function rnd(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

function texCancha() {
  const PX = 34.1333, PZ = 2048 / 82.5, cw = 4096, ch = 2048;
  const c = canvas(cw, ch), g = c.getContext('2d');
  const X = x => (x + 60) * PX, Z = z => (z + 41.25) * PZ;
  for (let k = -3; k <= 23; k++) {
    const x0 = -52.5 + k * 5.25;
    g.fillStyle = (k & 1) ? '#3d8b37' : '#46983f';
    g.fillRect(X(x0), 0, 5.25 * PX + 1, ch);
  }
  // fuera de la cancha, un poco más oscuro
  g.fillStyle = 'rgba(10,40,10,0.18)';
  g.fillRect(0, 0, cw, Z(-34)); g.fillRect(0, Z(34), cw, ch - Z(34));
  g.fillRect(0, 0, X(-52.5), ch); g.fillRect(X(52.5), 0, cw - X(52.5), ch);
  // textura de pasto
  const r = rnd(11);
  for (let i = 0; i < 90000; i++) {
    const x = r() * cw, y = r() * ch, l = r();
    g.fillStyle = l < .5 ? 'rgba(230,255,200,0.045)' : 'rgba(0,30,0,0.06)';
    g.fillRect(x, y, 2 + r() * 3, 1 + r() * 2);
  }
  g.save(); g.setTransform(PX, 0, 0, PZ, 60 * PX, 41.25 * PZ);   // ahora se dibuja en metros
  g.strokeStyle = '#f2f4ec'; g.fillStyle = '#f2f4ec'; g.lineWidth = 0.13;
  g.strokeRect(-52.5, -34, 105, 68);
  g.beginPath(); g.moveTo(0, -34); g.lineTo(0, 34); g.stroke();
  g.beginPath(); g.arc(0, 0, 9.15, 0, 2 * Math.PI); g.stroke();
  g.beginPath(); g.arc(0, 0, 0.22, 0, 2 * Math.PI); g.fill();
  for (const s of [-1, 1]) {
    const gl = s * 52.5;
    g.strokeRect(Math.min(gl, s * 36), -20.16, 16.5, 40.32);
    g.strokeRect(Math.min(gl, s * 47), -9.16, 5.5, 18.32);
    g.beginPath(); g.arc(s * 41.5, 0, 0.22, 0, 2 * Math.PI); g.fill();
    g.beginPath();
    if (s > 0) g.arc(41.5, 0, 9.15, Math.PI - 0.9273, Math.PI + 0.9273);
    else g.arc(-41.5, 0, 9.15, -0.9273, 0.9273);
    g.stroke();
    for (const t of [-1, 1]) {
      const a0 = s > 0 ? (t > 0 ? Math.PI : Math.PI / 2) : (t > 0 ? 3 * Math.PI / 2 : 0);
      g.beginPath(); g.arc(gl, t * 34, 1, a0, a0 + Math.PI / 2); g.stroke();
    }
  }
  g.restore();
  return tex(c);
}
function texPublicidad() {
  const c = canvas(2048, 96), g = c.getContext('2d');
  g.fillStyle = '#0d1d13'; g.fillRect(0, 0, 2048, 96);
  g.fillStyle = '#f2c94c'; g.fillRect(0, 0, 2048, 5); g.fillRect(0, 91, 2048, 5);
  g.font = '60px Anton'; g.textBaseline = 'middle';
  let x = 30; let k = 0;
  while (x < 2048) {
    const s = k % 2 ? 'DEL HINCHA' : 'LA PIZARRA';
    g.fillStyle = k % 2 ? '#ffffff' : '#f2c94c';
    g.fillText(s, x, 50); x += g.measureText(s).width + 40; k++;
  }
  return c;
}
function texNumero(n, col) {
  const c = canvas(128, 128), g = c.getContext('2d');
  g.font = '104px Anton'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = col; g.fillText(String(n), 64, 70);
  return tex(c);
}
function texRed() {
  const c = canvas(256, 256), g = c.getContext('2d');
  g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 3;
  for (let i = 0; i <= 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); }
  const t = tex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function texCielo() {
  const c = canvas(16, 512), g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#6fa9de'); gr.addColorStop(0.55, '#a9cdec'); gr.addColorStop(1, '#e4eef4');
  g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
  return tex(c);
}
function texBrillo() {
  const c = canvas(64, 8), g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 64, 0);
  gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 8);
  return tex(c);
}

// ------------------------------------------------------------------ estadio
const std = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.85, metalness: 0 }, o || {}));
function malla(geo, mat, sombra) { const m = new THREE.Mesh(geo, mat); m.castShadow = !!sombra; m.receiveShadow = false; return m; }

function estadio() {
  scene.background = texCielo();
  scene.fog = new THREE.Fog(0xd7e7f0, 95, 260);
  hemi = new THREE.HemisphereLight(0xe8f3ff, 0x3f6b33, 1.35); scene.add(hemi);
  sun = new THREE.DirectionalLight(0xfff3df, 2.6);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -32; sc.right = 32; sc.top = 32; sc.bottom = -32; sc.near = 1; sc.far = 160;
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 3;
  scene.add(sun); scene.add(sun.target);
  // cancha
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(120, 82.5), new THREE.MeshStandardMaterial({ map: texCancha(), roughness: 0.95 }));
  piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; scene.add(piso);
  const anillo = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), std('#355f2e'));
  anillo.rotation.x = -Math.PI / 2; anillo.position.y = -0.02; scene.add(anillo);
  // arcos
  const blanco = std('#f6f6f2', { roughness: 0.4 });
  const red = new THREE.MeshStandardMaterial({ map: texRed(), transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false, roughness: 1 });
  for (const s of [-1, 1]) {
    const gx = s * 52.5, g = new THREE.Group();
    const poste = new THREE.CylinderGeometry(0.07, 0.07, 2.44, 12);
    for (const z of [-3.66, 3.66]) { const p = malla(poste, blanco, true); p.position.set(gx, 1.22, z); g.add(p); }
    const trav = malla(new THREE.CylinderGeometry(0.07, 0.07, 7.46, 12), blanco, true); trav.rotation.x = Math.PI / 2; trav.position.set(gx, 2.44, 0); g.add(trav);
    const d = 2.0, bx = gx + s * d;
    const rb = new THREE.Mesh(new THREE.PlaneGeometry(7.32, 2.0), red); rb.material.map.repeat.set(7, 2); rb.position.set(bx, 1.0, 0); rb.rotation.y = Math.PI / 2; g.add(rb);
    const rt = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 7.32), red); rt.position.set(gx + s * 1.0, 2.24, 0); rt.rotation.x = -Math.PI / 2; rt.rotation.z = s * 0.2; g.add(rt);
    for (const z of [-3.66, 3.66]) { const rs = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.44), red); rs.position.set(gx + s * 1.0, 1.22, z); g.add(rs); }
    scene.add(g);
  }
  // banderines
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const p = malla(new THREE.CylinderGeometry(0.025, 0.025, 1.5, 6), blanco); p.position.set(sx * 52.5, 0.75, sz * 34); scene.add(p);
    const f = malla(new THREE.PlaneGeometry(0.35, 0.25), std('#f2c94c', { side: THREE.DoubleSide })); f.position.set(sx * 52.5 + 0.18, 1.35, sz * 34); scene.add(f);
  }
  // publicidad
  const pub = texPublicidad();
  const tabla = (len, x, z, ry) => {
    const t = tex(pub, len / 19.2);
    const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.9, 0.12), [std('#0d1d13'), std('#0d1d13'), std('#0d1d13'), std('#0d1d13'), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 }), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 })]);
    m.position.set(x, 0.45, z); m.rotation.y = ry; m.castShadow = true; scene.add(m);
  };
  tabla(112, 0, -37.5, 0); tabla(112, 0, 37.5, Math.PI);
  tabla(66, -57.5, 0, Math.PI / 2); tabla(66, 57.5, 0, -Math.PI / 2);
  // tribunas con público
  const concreto = std('#4a5058');
  const r = rnd(5);
  const pubGeo = new THREE.BoxGeometry(0.42, 0.55, 0.35);
  const pubMat = new THREE.MeshLambertMaterial();
  const cols = ['#5d6573', '#727a88', '#7d6b5e', '#4e5b6c', '#8b909a', '#3f4753', '#6b5b71', '#5f6c5b', '#9a8f80', '#4a4a53', '#a3503f', '#3e5f8f'];
  const gradas = [];
  const grada = (x0, x1, zA, dir, filas, rot) => gradas.push({ x0, x1, zA, dir, filas, rot });
  grada(-58, 58, -40, -1, 12, false); grada(-58, 58, 40, 1, 9, false);
  grada(-34, 34, -61, -1, 10, true); grada(-34, 34, 61, 1, 10, true);
  let total = 0; for (const g of gradas) total += Math.floor((g.x1 - g.x0) / 0.62) * g.filas;
  const inst = new THREE.InstancedMesh(pubGeo, pubMat, total); let n = 0;
  const m4 = new THREE.Matrix4(), col = new THREE.Color();
  for (const g of gradas) {
    for (let f = 0; f < g.filas; f++) {
      const d = g.zA + g.dir * (f * 0.85 + 0.4), y = 0.9 + f * 0.55;
      const len = g.x1 - g.x0;
      const step = new THREE.Mesh(new THREE.BoxGeometry(len + 2, 0.55, 0.85), concreto);
      if (g.rot) { step.rotation.y = Math.PI / 2; step.position.set(d, y - 0.28, (g.x0 + g.x1) / 2); }
      else step.position.set((g.x0 + g.x1) / 2, y - 0.28, d);
      scene.add(step);
      for (let x = g.x0; x < g.x1 - 0.3; x += 0.62) {
        if (r() < 0.12) { continue; }
        const xx = x + r() * 0.12, h = 0.85 + r() * 0.25;
        m4.makeScale(1, h, 1);
        if (g.rot) m4.setPosition(d, y + 0.3 * h, xx); else m4.setPosition(xx, y + 0.3 * h, d);
        inst.setMatrixAt(n, m4); col.set(cols[Math.floor(r() * cols.length)]); inst.setColorAt(n, col); n++;
      }
    }
  }
  inst.count = n; scene.add(inst);
  // árboles y torres de luz
  const tronco = std('#5a3d26'), copa = new THREE.MeshLambertMaterial({ color: '#2f5b2a', flatShading: true });
  for (let i = 0; i < 46; i++) {
    const a = i / 46 * 2 * Math.PI + r() * 0.05, rr = 92 + r() * 18;
    const x = Math.cos(a) * rr * 1.15, z = Math.sin(a) * rr * 0.85;
    const s = 5 + r() * 4;
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.6, s * 0.6, 6), tronco); t.position.set(x, s * 0.3, z); scene.add(t);
    const c = new THREE.Mesh(new THREE.IcosahedronGeometry(s * 0.75, 0), copa); c.position.set(x, s * 0.9, z); scene.add(c);
  }
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.8, 34, 8), std('#7a838e')); t.position.set(sx * 66, 17, sz * 50); scene.add(t);
    const p = new THREE.Mesh(new THREE.BoxGeometry(7, 3.5, 0.6), std('#dfe6ee', { emissive: '#ffffff', emissiveIntensity: 0.25 })); p.position.set(sx * 66, 35, sz * 50); p.lookAt(0, 20, 0); scene.add(p);
  }
}

// ------------------------------------------------------------------ jugadores
const KITS = {
  nar: { shirt: '#f26a21', shorts: '#161616', socks: '#f26a21', boots: '#22c4dc', num: '#ffffff' },
  ama: { shirt: '#f3dc3e', shorts: '#e9cf2c', socks: '#f3dc3e', boots: '#e8343a', num: '#4a3f05' },
  arq_ama: { shirt: '#7b52d9', shorts: '#2a1d55', socks: '#7b52d9', boots: '#151515', num: '#ffffff', gloves: '#eef4ff' },
  arq_nar: { shirt: '#2b8cff', shorts: '#0f2a55', socks: '#2b8cff', boots: '#151515', num: '#ffffff', gloves: '#eef4ff' },
  arb: { shirt: '#1d1d1f', shorts: '#111113', socks: '#111113', boots: '#0c0c0c', num: '#ffffff' },
};
const PIELES = ['#8a5534', '#6a4026', '#b9835c', '#a06a44', '#5a3520', '#c79470'];

function jugador(id, kit, num, piel, pelo) {
  const K = KITS[kit];
  const mt = {
    skin: std(piel), hair: std(pelo || '#18120e', { roughness: 0.95 }), shirt: std(K.shirt, { roughness: 0.75 }),
    shorts: std(K.shorts), socks: std(K.socks, { roughness: 0.8 }), boots: std(K.boots, { roughness: 0.5 }),
    gloves: std(K.gloves || piel),
  };
  mt.skinH = mt.skin.clone(); mt.skinA = mt.skin.clone(); mt.shirtA = mt.shirt.clone(); mt.glovesA = mt.gloves.clone();
  const B = (w, h, d, m) => malla(new THREE.BoxGeometry(w, h, d), m, true);
  const root = new THREE.Group(); root.scale.setScalar(0.9);
  const body = new THREE.Group(); root.add(body);
  const pelvis = new THREE.Group(); pelvis.position.y = 0.92; body.add(pelvis);
  const shorts = B(0.45, 0.27, 0.29, mt.shorts); shorts.position.y = -0.03; pelvis.add(shorts);
  const legs = [];
  for (const s of [1, -1]) {
    const hip = new THREE.Group(); hip.position.set(s * 0.115, -0.06, 0); pelvis.add(hip);
    const thigh = B(0.17, 0.42, 0.19, mt.skin); thigh.position.y = -0.2; hip.add(thigh);
    const knee = new THREE.Group(); knee.position.y = -0.40; hip.add(knee);
    const shin = B(0.16, 0.40, 0.17, mt.socks); shin.position.y = -0.2; knee.add(shin);
    const boot = B(0.17, 0.1, 0.31, mt.boots); boot.position.set(0, -0.41, 0.055); knee.add(boot);
    legs.push({ hip, knee, thigh, shin, boot, s });
  }
  const torso = new THREE.Group(); pelvis.add(torso);
  const chest = B(0.5, 0.6, 0.3, mt.shirt); chest.position.y = 0.36; torso.add(chest);
  const pads = [];
  for (const s of [-1, 1]) { const p = B(0.2, 0.19, 0.26, mt.shirt); p.position.set(s * 0.31, 0.585, 0); torso.add(p); pads.push(p); }
  const nt = texNumero(num, K.num);
  const nm = new THREE.MeshStandardMaterial({ map: nt, transparent: true, roughness: 0.8, depthWrite: false });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.34), nm); back.position.set(0, 0.38, -0.153); back.rotation.y = Math.PI; torso.add(back);
  const front = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.15), nm); front.position.set(-0.12, 0.52, 0.153); torso.add(front);
  const arms = [];
  for (const s of [1, -1]) {
    const sh = new THREE.Group(); sh.position.set(s * 0.335, 0.6, 0); torso.add(sh);
    const up = B(0.13, 0.3, 0.14, mt.shirtA); up.position.y = -0.13; sh.add(up);
    const el = new THREE.Group(); el.position.y = -0.28; sh.add(el);
    const fo = B(0.11, 0.27, 0.12, mt.skinA); fo.position.y = -0.13; el.add(fo);
    const hand = B(0.105, 0.11, 0.115, kit.startsWith('arq') ? mt.glovesA : mt.skinA); hand.position.y = -0.3; el.add(hand);
    arms.push({ sh, el, up, fo, hand, s });
  }
  const head = new THREE.Group(); head.position.y = 0.70; torso.add(head);
  const neck = B(0.14, 0.12, 0.14, mt.skinH); neck.position.y = 0.02; head.add(neck);
  const skull = B(0.32, 0.34, 0.32, mt.skinH); skull.position.y = 0.22; head.add(skull);
  const hair = B(0.345, 0.1, 0.345, mt.hair); hair.position.y = 0.4; head.add(hair);
  const hairB = B(0.345, 0.22, 0.07, mt.hair); hairB.position.set(0, 0.29, -0.15); head.add(hairB);
  const ojoM = new THREE.MeshBasicMaterial({ color: 0x141414 });
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.065, 0.012), ojoM); o.position.set(s * 0.075, 0.25, 0.163); head.add(o); }
  scene.add(root);
  const P = { id, kit, root, body, pelvis, torso, legs, arms, head, mt, parts: { head: [skull, neck], torso: [chest, ...pads, shorts], feet: legs.map(l => l.boot).concat(legs.map(l => l.shin)), arms: arms.flatMap(a => [a.up, a.fo, a.hand]) } };
  PL[id] = P;
  return P;
}

// pose del jugador: k = intensidad de carrera (0..1), ph = fase, act = acción especial
function pose(P, k, ph, act, au) {
  const { body, pelvis, torso, legs, arms, head } = P;
  body.position.set(0, 0, 0); body.rotation.set(0, 0, 0); torso.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0);
  pelvis.position.y = 0.92;
  const kk = clamp(k, 0, 1);
  for (const L of legs) {
    const phi = ph + (L.s > 0 ? 0 : Math.PI), sw = Math.sin(phi);
    L.hip.rotation.set(-0.85 * kk * sw - 0.04 * (1 - kk), 0, 0);
    L.knee.rotation.set(kk * (0.15 + 1.15 * Math.max(0, -Math.cos(phi - 0.4))) + 0.08 * (1 - kk), 0, 0);
  }
  for (const A of arms) {
    const phi = ph + (A.s > 0 ? 0 : Math.PI);
    A.sh.rotation.set(0.7 * kk * Math.sin(phi) + 0.05, 0, A.s * (0.09 + 0.05 * (1 - kk)));
    A.el.rotation.set(-(0.35 + 1.0 * kk), 0, 0);
  }
  body.position.y = 0.045 * kk * Math.abs(Math.sin(ph));
  torso.rotation.x = 0.14 * kk;
  if (!act) return;
  const u = clamp(au, 0, 1);
  const bump = Math.sin(Math.PI * u);
  if (act === 'kick' || act === 'pass' || act === 'shot') {
    const L = legs[0], O = legs[1];
    const f = act === 'shot' ? 1.25 : act === 'kick' ? 1.1 : 0.85;
    let hipA, kneeA;
    if (u < 0.45) { const v = u / 0.45; hipA = lerp(0, 0.75 * f, ease(v)); kneeA = lerp(0.2, 1.3, ease(v)); }
    else if (u < 0.62) { const v = (u - 0.45) / 0.17; hipA = lerp(0.75 * f, -1.0 * f, easeIn(v)); kneeA = lerp(1.3, 0.1, v); }
    else { const v = (u - 0.62) / 0.38; hipA = lerp(-1.0 * f, -0.05, ease(v)); kneeA = lerp(0.1, 0.15, v); }
    L.hip.rotation.x = hipA; L.knee.rotation.x = kneeA;
    O.hip.rotation.x = 0.05; O.knee.rotation.x = 0.25;
    for (const A of arms) { A.sh.rotation.set(-0.15 * bump, 0, A.s * (0.2 + 0.7 * bump)); A.el.rotation.x = -0.5; }
    torso.rotation.x = -0.12 * bump; torso.rotation.y = 0.25 * bump;
  } else if (act === 'throw') {               // saque de banda: brazos atrás de la cabeza → adelante
    const a = u < 0.55 ? -3.45 : lerp(-3.45, -2.15, easeOut((u - 0.55) / 0.45));
    for (const A of arms) { A.sh.rotation.set(a, 0, A.s * 0.12); A.el.rotation.x = u < 0.55 ? -0.9 : lerp(-0.9, -0.1, (u - 0.55) / 0.45); }
    torso.rotation.x = u < 0.55 ? -0.18 : lerp(-0.18, 0.2, (u - 0.55) / 0.45);
    for (const L of legs) { L.hip.rotation.x = 0; L.knee.rotation.x = 0.1; }
  } else if (act === 'point') {               // brazo estirado hacia adelante (pide el balón)
    const A = arms[1]; A.sh.rotation.set(-1.45 * ease(u * 3), 0, -0.05); A.el.rotation.x = -0.05;
  } else if (act === 'head') {                // cabezazo
    body.position.y = 0.42 * bump; torso.rotation.x = 0.1 - 0.5 * Math.sin(Math.PI * clamp(u * 1.4, 0, 1));
    for (const A of arms) { A.sh.rotation.set(-0.6 * bump, 0, A.s * (0.3 + 0.5 * bump)); }
    for (const L of legs) { L.knee.rotation.x = 0.4 + 0.5 * bump; }
  } else if (act === 'dive') {                // arquero: estirada lateral (lado = signo de au>0)
    const v = ease(u * 1.6);
    body.rotation.z = -1.15 * v; body.position.y = 0.55 * Math.sin(Math.PI * clamp(u * 1.3, 0, 1));
    for (const A of arms) { A.sh.rotation.set(-2.9 * v, 0, A.s * 0.15); A.el.rotation.x = -0.1; }
    for (const L of legs) { L.hip.rotation.x = 0.1; L.knee.rotation.x = 0.3; }
  } else if (act === 'ready') {               // arquero o defensa en guardia
    for (const L of legs) { L.knee.rotation.x = 0.55; L.hip.rotation.x = -0.32; }
    pelvis.position.y = 0.82; torso.rotation.x = 0.3;
    for (const A of arms) { A.sh.rotation.set(-0.5, 0, A.s * 0.55); A.el.rotation.x = -0.7; }
  } else if (act === 'hold') {                // balón en las manos (arquero)
    for (const A of arms) { A.sh.rotation.set(-0.9, 0, A.s * 0.1); A.el.rotation.x = -0.9; }
  } else if (act === 'flag') {                // brazo arriba
    const A = arms[0]; A.sh.rotation.set(-3.0 * ease(u * 3), 0, 0.1); A.el.rotation.x = 0;
  }
}

// ------------------------------------------------------------------ trayectorias (Hermite en el tiempo)
function trayecto(kf) {
  const n = kf.length;
  const m = kf.map((k, i) => {
    if (i === 0 || i === n - 1 || k[3] === 's') return [0, 0];
    const a = kf[i - 1], b = kf[i + 1];
    if ((a[1] === k[1] && a[2] === k[2]) || (b[1] === k[1] && b[2] === k[2])) return [0, 0];
    const dt = b[0] - a[0];
    return [(b[1] - a[1]) / dt, (b[2] - a[2]) / dt];
  });
  function seg(t) {
    if (t <= kf[0][0]) return -1;
    if (t >= kf[n - 1][0]) return n;
    let i = 0; while (i < n - 2 && t > kf[i + 1][0]) i++; return i;
  }
  function ev(t) {
    const i = seg(t);
    if (i < 0) return [kf[0][1], kf[0][2], 0, 0];
    if (i >= n) return [kf[n - 1][1], kf[n - 1][2], 0, 0];
    const a = kf[i], b = kf[i + 1], d = b[0] - a[0], u = (t - a[0]) / d;
    const h00 = 2 * u * u * u - 3 * u * u + 1, h10 = u * u * u - 2 * u * u + u, h01 = -2 * u * u * u + 3 * u * u, h11 = u * u * u - u * u;
    const g00 = 6 * u * u - 6 * u, g10 = 3 * u * u - 4 * u + 1, g01 = -6 * u * u + 6 * u, g11 = 3 * u * u - 2 * u;
    const out = [0, 0, 0, 0];
    for (let c = 0; c < 2; c++) {
      const p0 = a[1 + c], p1 = b[1 + c], m0 = m[i][c] * d, m1 = m[i + 1][c] * d;
      out[c] = h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1;
      out[2 + c] = (g00 * p0 + g10 * m0 + g01 * p1 + g11 * m1) / d;
    }
    return out;
  }
  // tabla de distancia recorrida para la fase de carrera
  const t0 = kf[0][0], t1 = kf[n - 1][0], dt = 1 / 120;
  const S = [0]; let s = 0;
  for (let t = t0 + dt; t <= t1 + dt; t += dt) { const v = ev(t); s += Math.hypot(v[2], v[3]) * dt; S.push(s); }
  function dist(t) { if (t <= t0) return 0; const j = Math.min(S.length - 1, Math.floor((t - t0) / dt)); return S[j]; }
  return { ev, dist };
}

// ------------------------------------------------------------------ balón
function balon() {
  const c = canvas(256, 128), g = c.getContext('2d');
  g.fillStyle = '#fbfbf8'; g.fillRect(0, 0, 256, 128);
  g.fillStyle = '#2b2b2b';
  for (const [x, y] of [[40, 30], [120, 64], [200, 30], [80, 100], [168, 100], [240, 70], [10, 80]]) {
    g.beginPath(); for (let i = 0; i < 5; i++) { const a = i / 5 * 2 * Math.PI; g.lineTo(x + 11 * Math.cos(a), y + 11 * Math.sin(a)); } g.fill();
  }
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 16), new THREE.MeshStandardMaterial({ map: tex(c), roughness: 0.45 }));
  b.castShadow = true; scene.add(b);
  return b;
}

// ------------------------------------------------------------------ efectos 3D
function texAnillo() {
  const c = canvas(128, 128), g = c.getContext('2d');
  g.strokeStyle = '#fff'; g.lineWidth = 12; g.beginPath(); g.arc(64, 64, 50, 0, 2 * Math.PI); g.stroke();
  return tex(c);
}
let TXANILLO, TXBRILLO;
function fxMalla(f) {
  const col = new THREE.Color(f.col || '#ff3b3b');
  if (f.k === 'line') {
    const g = new THREE.Group();
    const core = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 68), new THREE.MeshBasicMaterial({ color: col, transparent: true, depthWrite: false }));
    core.rotation.x = -Math.PI / 2; core.position.y = 0.03; g.add(core);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 68), new THREE.MeshBasicMaterial({ color: col, map: TXBRILLO, transparent: true, depthWrite: false, opacity: 0.6, blending: THREE.AdditiveBlending }));
    glow.rotation.x = -Math.PI / 2; glow.position.y = 0.025; g.add(glow);
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(68, 2.6), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false }));
    wall.rotation.y = Math.PI / 2; wall.position.y = 1.3; g.add(wall);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(68, 0.06), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.8, side: THREE.DoubleSide, depthWrite: false }));
    top.rotation.y = Math.PI / 2; top.position.y = 2.6; g.add(top);
    g.userData = { core, glow, wall, top };
    scene.add(g); return g;
  }
  if (f.k === 'ring') {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), new THREE.MeshBasicMaterial({ color: col, map: TXANILLO, transparent: true, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.y = 0.04; scene.add(m); return m;
  }
  if (f.k === 'arrow') {
    const g = new THREE.Group();
    const pts = f.pts.map(p => new THREE.Vector2(p[0], p[1]));
    const curve = new THREE.SplineCurve(pts);
    const L = curve.getLength(), n = Math.max(2, Math.floor(L / 0.9));
    const mat = new THREE.MeshBasicMaterial({ color: col, transparent: true, depthWrite: false });
    const dashes = [];
    for (let i = 0; i < n; i++) {
      const u0 = i / n, u1 = (i + 0.55) / n;
      const a = curve.getPointAt(u0), b = curve.getPointAt(Math.min(1, u1));
      const len = a.distanceTo(b);
      const d = new THREE.Mesh(new THREE.PlaneGeometry(len, f.w || 0.28), mat);
      d.rotation.x = -Math.PI / 2; d.rotation.z = -Math.atan2(b.y - a.y, b.x - a.x);
      d.position.set((a.x + b.x) / 2, 0.035, (a.y + b.y) / 2);
      g.add(d); dashes.push({ d, u: u1 });
    }
    const sh = new THREE.Shape(); sh.moveTo(0.9, 0); sh.lineTo(-0.5, 0.6); sh.lineTo(-0.5, -0.6); sh.lineTo(0.9, 0);
    const head = new THREE.Mesh(new THREE.ShapeGeometry(sh), mat);
    head.rotation.x = -Math.PI / 2; g.add(head);
    g.userData = { curve, dashes, head };
    scene.add(g); return g;
  }
  return null;
}

// ------------------------------------------------------------------ cámara
function vec(v, ctx) {
  if (Array.isArray(v)) return new THREE.Vector3(v[0], v[1], v[2]);
  if (v && v.pl) { const p = ctx.pos[v.pl]; return new THREE.Vector3(p[0] + (v.d ? v.d[0] : 0), (v.d ? v.d[1] : 1), p[1] + (v.d ? v.d[2] : 0)); }
  if (v && v.ball) { const b = ctx.ball; return new THREE.Vector3(b[0] + (v.d ? v.d[0] : 0), (v.g ? 0 : b[1]) + (v.d ? v.d[1] : 0), b[2] + (v.d ? v.d[2] : 0)); }
  return new THREE.Vector3();
}
function camara(sh, t, ctx) {
  const fin = Math.min(sh.t1, ctx.sc.t1 - ctx.sc.t0);
  const u = (EASE[sh.e || 'io'])((t - sh.t0) / Math.max(0.3, fin - sh.t0));
  let fov = lerp(sh.fov0 || sh.fov || 40, sh.fov1 || sh.fov || sh.fov0 || 40, u);
  if (sh.k === 'orbit') {
    const c = vec(sh.c, ctx);
    const a = lerp(sh.a0, sh.a1, u), r = lerp(sh.r0, sh.r1 === undefined ? sh.r0 : sh.r1, u), h = lerp(sh.h0, sh.h1 === undefined ? sh.h0 : sh.h1, u);
    camera.position.set(c.x + r * Math.cos(a), h, c.z + r * Math.sin(a));
    const l = sh.l ? vec(sh.l, ctx) : c;
    camera.up.set(0, 1, 0); camera.lookAt(l);
  } else if (sh.k === 'top') {                // vista cenital con el arco rival arriba
    const c0 = vec(sh.c0, ctx), c1 = vec(sh.c1 || sh.c0, ctx);
    const h = lerp(sh.h0, sh.h1 === undefined ? sh.h0 : sh.h1, u);
    const c = c0.lerp(c1, u);
    camera.position.set(c.x - 0.001, h, c.z);
    camera.up.set(1, 0, 0); camera.lookAt(c.x, 0, c.z);
  } else {                                    // move / track
    const p0 = vec(sh.p0, ctx), p1 = vec(sh.p1 || sh.p0, ctx);
    const l0 = vec(sh.l0, ctx), l1 = vec(sh.l1 || sh.l0, ctx);
    camera.position.copy(p0.lerp(p1, u));
    camera.up.set(0, 1, 0); camera.lookAt(l0.lerp(l1, u));
  }
  if (sh.shake) { camera.position.y += sh.shake * Math.sin(t * 37) * 0.03; }
  camera.fov = fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
}

// ------------------------------------------------------------------ superposiciones HTML
let OV = [], LB = [], SUBEL, CHIPS = [];
function crearOverlays() {
  const ov = document.getElementById('ov');
  for (const o of E.ov) {
    const d = document.createElement('div'); d.className = 'o ' + (o.cls || ''); d.innerHTML = o.html; d.style.cssText = o.css || '';
    d.style.position = 'absolute'; d.style.zIndex = o.z || 10; ov.appendChild(d); OV.push({ o, d });
  }
  const lb = document.getElementById('lb');
  for (const o of E.lb) {
    const d = document.createElement('div'); d.className = 'lbl ' + (o.cls || ''); d.innerHTML = o.html;
    lb.appendChild(d); LB.push({ o, d });
  }
  SUBEL = document.getElementById('sub');
  const ch = document.getElementById('chips');
  if (E.chips) for (const c of E.chips) { const d = document.createElement('span'); d.className = 'chip'; d.textContent = c.txt; ch.appendChild(d); CHIPS.push({ c, d }); }
}
function anim(d, o, t) {
  const tin = o.tin, tout = o.tout;
  if (t < tin || t >= tout) { d.style.display = 'none'; return false; }
  d.style.display = '';
  const di = o.din || 0.3, dout = o.dout || 0.25;
  const ui = (o.ain === 'none') ? 1 : clamp((t - tin) / di, 0, 1);
  const uo = (o.aout === 'none' || tout >= 999) ? 1 : clamp((tout - t) / dout, 0, 1);
  const a = Math.min(ui, uo);
  let tr = o.base || '';
  const ai = o.ain || 'fade';
  if (ui < 1) {
    const e = easeOut(ui);
    if (ai === 'pop') { const s = ui < 0.7 ? lerp(0.4, 1.12, easeOut(ui / 0.7)) : lerp(1.12, 1, (ui - 0.7) / 0.3); tr += ` scale(${s})`; }
    else if (ai === 'up') tr += ` translateY(${(1 - e) * 60}px)`;
    else if (ai === 'down') tr += ` translateY(${-(1 - e) * 60}px)`;
    else if (ai === 'left') tr += ` translateX(${-(1 - e) * 120}px)`;
    else if (ai === 'right') tr += ` translateX(${(1 - e) * 120}px)`;
    else if (ai === 'zoom') tr += ` scale(${lerp(1.6, 1, e)})`;
  }
  if (o.pulse) tr += ` scale(${1 + o.pulse * Math.sin((t - tin) * 6)})`;
  if (o.kb) { const v = clamp((t - tin) / (tout - tin), 0, 1); tr += ` scale(${lerp(o.kb[0], o.kb[1], v)})`; }
  d.style.transform = tr;
  d.style.opacity = (ai === 'none' && (o.aout === 'none' || uo >= 1)) ? 1 : (ai === 'pop' ? Math.min(1, ui * 3, uo) : a);
  return true;
}
function subtitulos(t) {
  let cur = null;
  for (const s of E.subs) if (t >= s.t0 && t < s.t1) { cur = s; break; }
  if (!cur) { SUBEL.style.display = 'none'; return; }
  SUBEL.style.display = '';
  if (SUBEL.dataset.k !== String(cur.t0)) {
    SUBEL.dataset.k = String(cur.t0);
    SUBEL.innerHTML = cur.w.map((w, i) => `<span class="${cur.k[i] ? 'oro' : ''}">${w}</span>`).join(' ');
  }
  const u = clamp((t - cur.t0) / 0.12, 0, 1);
  SUBEL.style.transform = `translateX(-50%) scale(${lerp(0.92, 1, easeOut(u))})`;
  SUBEL.style.opacity = u;
}

// ------------------------------------------------------------------ escenas
function prep() {
  TXANILLO = texAnillo(); TXBRILLO = texBrillo();
  const r = rnd(3);
  for (const sc of E.scenes) {
    sc.P = {};
    for (const p of sc.pl) {
      if (!PL[p.id]) jugador(p.id, p.kit, p.num, p.piel || PIELES[Math.floor(r() * PIELES.length)], p.pelo);
      sc.P[p.id] = Object.assign({}, p, { tr: trayecto(p.path) });
    }
    sc.fxm = (sc.fx || []).map(f => ({ f, m: fxMalla(f) }));
    sc.tau = sc.tau || [[0, 0], [sc.t1 - sc.t0, sc.t1 - sc.t0]];
  }
  BALL = balon();
  BALLSH = new THREE.Mesh(new THREE.CircleGeometry(0.2, 20), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.25, depthWrite: false }));
  BALLSH.rotation.x = -Math.PI / 2; scene.add(BALLSH);
}
function tauDe(sc, tl) {
  const T = sc.tau;
  if (tl <= T[0][0]) return T[0][1];
  for (let i = 0; i < T.length - 1; i++) {
    const a = T[i], b = T[i + 1];
    if (tl <= b[0]) { const u = (tl - a[0]) / (b[0] - a[0]); return lerp(a[1], b[1], b[2] === 'e' ? ease(u) : u); }
  }
  const l = T[T.length - 1]; return l[1];
}
function posBalon(sc, tau, pos, yaw) {
  for (const s of sc.ball) {
    if (tau < s.t0 || tau > s.t1) continue;
    const u = clamp((tau - s.t0) / Math.max(1e-6, s.t1 - s.t0), 0, 1);
    const pt = (q, tt) => {
      if (Array.isArray(q)) return [q[0], q[1]];
      const P = sc.P[q.pl], v = P.tr.ev(tt === undefined ? tau : tt), a = (q.yaw !== undefined) ? q.yaw : yaw[q.pl];
      const off = q.off === undefined ? 0.55 : q.off;
      return [v[0] + Math.sin(a) * off, v[1] + Math.cos(a) * off];
    };
    if (s.k === 'hold') { const p = pt(s.p, s.t0); return [p[0], 0.17 + (s.y || 0), p[1]]; }
    if (s.k === 'drib') {
      const P = sc.P[s.pl], v = P.tr.ev(tau), a = yaw[s.pl];
      const touch = 0.55 + 0.35 * Math.abs(Math.sin((P.tr.dist(tau)) / 2.2 * Math.PI));
      return [v[0] + Math.sin(a) * touch, 0.17, v[1] + Math.cos(a) * touch];
    }
    if (s.k === 'hands') { const P = sc.P[s.pl], v = P.tr.ev(tau), a = yaw[s.pl]; return [v[0] + Math.sin(a) * (s.f || 0.1), s.y || 2.15, v[1] + Math.cos(a) * (s.f || 0.1)]; }
    if (s.k === 'pass' || s.k === 'air') {
      const a = pt(s.a, s.t0), b = pt(s.b, s.t1);
      const uu = s.k === 'pass' ? 1 - Math.pow(1 - u, 1.7) : u;
      const y0 = s.y0 || 0, y1 = s.y1 || 0;
      const y = 0.17 + lerp(y0, y1, uu) + (s.h ? 4 * s.h * uu * (1 - uu) : 0);
      return [lerp(a[0], b[0], uu), y, lerp(a[1], b[1], uu)];
    }
  }
  return null;
}
function angDif(a, b) { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }

function actualizar(t) {
  let sc = null;
  for (const s of E.scenes) if (t >= s.t0 && t < s.t1) { sc = s; break; }
  if (!sc) sc = E.scenes[E.scenes.length - 1];
  const tl = t - sc.t0, tau = tauDe(sc, tl);
  for (const id in PL) PL[id].root.visible = false;
  // posiciones y orientación
  const pos = {}, vel = {}, yaw = {};
  for (const id in sc.P) { const v = sc.P[id].tr.ev(tau); pos[id] = [v[0], v[1]]; vel[id] = [v[2], v[3]]; }
  // primero orientación hacia el balón aproximado (pase 1), luego balón con esa orientación
  const ballGuess = (() => { const tmp = {}; for (const id in sc.P) { const v = vel[id]; tmp[id] = Math.hypot(v[0], v[1]) > 0.4 ? Math.atan2(v[0], v[1]) : (sc.P[id].yaw0 || 0); } return posBalon(sc, tau, pos, tmp); })();
  for (const id in sc.P) {
    const P = sc.P[id], v = vel[id], sp = Math.hypot(v[0], v[1]);
    const ay = Math.atan2(v[0], v[1]);
    let look;
    if (P.look === 'fijo') look = P.yaw0 || 0;
    else if (P.look && P.look.length) look = Math.atan2(P.look[0] - pos[id][0], P.look[1] - pos[id][1]);
    else if (ballGuess) look = Math.atan2(ballGuess[0] - pos[id][0], ballGuess[2] - pos[id][1]);
    else look = P.yaw0 || 0;
    const w = clamp((sp - 0.3) / 1.2, 0, 1);
    yaw[id] = look + angDif(look, ay) * w;
    if (P.yawf) { const f = P.yawf.find(q => tau >= q[0] && tau < q[1]); if (f) yaw[id] = f[2]; }
  }
  const b = posBalon(sc, tau, pos, yaw);
  const ctx = { pos, ball: b || [0, -5, 0], tau, tl, sc };
  for (const id in sc.P) {
    const P = sc.P[id], J = PL[id];
    J.root.visible = !(P.hide && P.hide(tau));
    J.root.position.set(pos[id][0], 0, pos[id][1]);
    J.root.rotation.set(0, yaw[id], 0);
    const v = vel[id], sp = Math.hypot(v[0], v[1]);
    const k = clamp(sp / 6.5, 0, 1) * (sp > 0.25 ? 1 : 0);
    const ph = P.tr.dist(tau) / 2.5 * 2 * Math.PI;
    let act = null, au = 0;
    if (P.act) for (const a of P.act) { if (tau >= a[0] && tau < a[1]) { act = a[2]; au = (tau - a[0]) / (a[1] - a[0]); } }
    pose(J, k, ph, act, au);
    if (P.act) { const st = P.act.find(a => a[3] === 'stay' && tau >= a[1]); if (st && !act) pose(J, k, ph, st[2], 1); }
    // resaltado
    for (const part in J.parts) for (const m of J.parts[part]) { m.material.emissive && m.material.emissive.setRGB(0, 0, 0); }
  }
  for (const f of (sc.tint || [])) {
    if (tl < f.t0 || tl >= f.t1) continue;
    const J = PL[f.pl]; if (!J) continue;
    const a = Math.min(clamp((tl - f.t0) / 0.25, 0, 1), clamp((f.t1 - tl) / 0.25, 0, 1)) * (0.75 + 0.25 * Math.sin((tl - f.t0) * 9));
    const c = new THREE.Color(f.col);
    for (const part of f.parts) for (const m of J.parts[part]) m.material.emissive.setRGB(c.r * a * 0.9, c.g * a * 0.9, c.b * a * 0.9);
  }
  BALL.visible = !!b; BALLSH.visible = !!b;
  if (b) {
    BALL.position.set(b[0], b[1], b[2]);
    BALL.rotation.set(tau * 7.3, tau * 3.1, 0);
    BALLSH.position.set(b[0], 0.03, b[2]); const sh = clamp(1 - (b[1] - 0.17) / 6, 0.2, 1); BALLSH.scale.setScalar(1.2 - 0.4 * sh); BALLSH.material.opacity = 0.28 * sh;
  }
  // efectos 3D
  for (const s of E.scenes) for (const q of s.fxm) if (q.m) q.m.visible = false;
  for (const q of sc.fxm) {
    const f = q.f, m = q.m; if (!m) continue;
    if (tl < f.t0 || tl >= f.t1) continue;
    m.visible = true;
    const a = Math.min(clamp((tl - f.t0) / 0.25, 0, 1), clamp((f.t1 - tl) / 0.2, 0, 1));
    if (f.k === 'line') {
      let x = typeof f.x === 'number' ? f.x : 0;
      if (f.x && f.x.pl) x = pos[f.x.pl][0] + (f.x.d || 0);
      if (f.x && f.x.max) x = Math.max(...f.x.max.map(q2 => q2 === 'ball' ? ctx.ball[0] : pos[q2][0]));
      if (f.x && f.x.min) x = Math.min(...f.x.min.map(q2 => q2 === 'ball' ? ctx.ball[0] : pos[q2][0]));
      m.position.x = x;
      const dr = f.draw ? easeOut((tl - f.t0) / f.draw) : 1;
      const U = m.userData;
      U.core.scale.y = dr; U.glow.scale.y = dr; U.core.position.z = U.glow.position.z = -34 * (1 - dr);
      U.core.material.opacity = a; U.glow.material.opacity = 0.55 * a;
      U.wall.visible = U.top.visible = !!f.wall;
      U.wall.material.opacity = 0.17 * a * dr; U.top.material.opacity = 0.8 * a * dr;
      U.wall.scale.x = U.top.scale.x = dr; U.wall.position.z = U.top.position.z = -34 * (1 - dr);
    } else if (f.k === 'ring') {
      const p = f.pl ? pos[f.pl] : f.p;
      m.position.set(p[0], 0.04, p[1]);
      m.scale.setScalar((f.s || 1) * (1 + 0.08 * Math.sin(tl * 7)));
      m.material.opacity = a;
    } else if (f.k === 'arrow') {
      const U = m.userData, dr = f.draw ? easeOut((tl - f.t0) / f.draw) : 1;
      for (const d of U.dashes) { d.d.visible = d.u <= dr + 1e-6; d.d.material.opacity = a; }
      const pa = U.curve.getPointAt(clamp(dr, 0.001, 1)), pb = U.curve.getPointAt(clamp(dr - 0.02, 0, 1));
      U.head.position.set(pa.x, 0.04, pa.y); U.head.rotation.z = -Math.atan2(pa.y - pb.y, pa.x - pb.x) + 0;
      U.head.rotation.set(-Math.PI / 2, 0, Math.atan2(-(pa.y - pb.y), pa.x - pb.x));
    }
  }
  // cámara
  const shots = sc.cam; let sh = shots[0];
  for (const s of shots) if (tl >= s.t0) sh = s;
  camara(sh, tl, ctx);
  const foc = sh.foco ? vec(sh.foco, ctx) : (b ? new THREE.Vector3(b[0], 0, b[2]) : new THREE.Vector3());
  sun.target.position.set(foc.x, 0, foc.z); sun.position.set(foc.x - 28, 55, foc.z + 30);
  // etiquetas ancladas
  const v3 = new THREE.Vector3();
  for (const L of LB) {
    const o = L.o;
    const vis = o.sc === sc.id && anim(L.d, Object.assign({}, o, { tin: o.t0, tout: o.t1, base: '' }), tl);
    if (!vis) { L.d.style.display = 'none'; continue; }
    if (o.pl) { const p = pos[o.pl]; v3.set(p[0], (o.y ?? 2.45), p[1]); }
    else if (o.ball) { v3.set(ctx.ball[0], ctx.ball[1] + (o.y || 0.6), ctx.ball[2]); }
    else v3.set(o.p[0], o.p[1], o.p[2]);
    v3.project(camera);
    if (v3.z > 1 || Math.abs(v3.x) > 1.06 || v3.y < -1.04 || v3.y > 1.06) { L.d.style.display = 'none'; continue; }
    let x = (v3.x + 1) / 2 * W + (o.dx || 0), y = (1 - v3.y) / 2 * H + (o.dy || 0);
    const lw = L.d.offsetWidth || 300, lh = L.d.offsetHeight || 60;
    x = clamp(x, lw / 2 + 65, W - lw / 2 - 130); y = clamp(y, Math.max(lh + 140, sc.lbMinY || 0), 1235);
    L.d.style.left = x + 'px'; L.d.style.top = y + 'px';
    L.d.style.transform = 'translate(-50%,-100%) ' + L.d.style.transform;
  }
  return sc;
}

M.seek = function (t) {
  for (const x of OV) anim(x.d, x.o, t);
  for (const c of CHIPS) { c.d.classList.toggle('on', t >= c.c.on); c.d.classList.toggle('vivo', t >= c.c.on && t < (c.c.off || 999)); }
  subtitulos(t);
  const sc = actualizar(t);
  document.getElementById('cov').style.display = t < (E.cover || 0) ? '' : 'none';
  document.getElementById('barra').style.display = (E.hideBar && t >= E.hideBar) ? 'none' : '';
  renderer.render(scene, camera);
  return sc.id;
};
window.seek = M.seek;

M.start = async function () {
  E = window.ESCENA;
  await document.fonts.load('60px Anton'); await document.fonts.load('700 40px Poppins'); await document.fonts.load('800 40px Poppins');
  const cv = document.getElementById('c');
  renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 700);
  estadio(); prep(); crearOverlays();
  M.seek(0);
  window.LISTO = true;
};
})();
