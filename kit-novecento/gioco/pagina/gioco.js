// Motore delle scene del kit Novecento: sfondo dipinto con profondità, persone 3D in tempo reale, dialoghi con promesse.
// Tutto ciò che è di una scena sta nei dati (scena.json, quote.png, z.webp, dialoghi.json). Metodo dello sfondo: 3D Map Builder.
import * as T from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
const A = window.RISORSE, S = A.scena, G = A.dialoghi, $ = i => document.getElementById(i), V3 = (x, y, z) => new T.Vector3(x, y, z), q = new URLSearchParams(location.search);
const calmo = matchMedia('(prefers-reduced-motion:reduce)').matches, LIM = (x, a, b) => Math.min(b, Math.max(a, x));
const LUCE = { sole: 1.15, cielo: 1.5, fuoco: 13, controluce: .5 };                 // da regolare a occhio, scena per scena

// ---------- vista: la stessa camera del calcolo in Blender
const a = S.camera.az * Math.PI / 180, e = S.camera.el * Math.PI / 180, D = V3(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)), R = V3(-Math.sin(a), Math.cos(a), 0), U = D.clone().cross(R), C = V3(...S.camera.c), LA = S.camera.largo, AL = S.camera.alto;
const ren = new T.WebGLRenderer({ canvas: $('c'), antialias: true, stencil: true, powerPreference: 'high-performance' }), sc = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 150, 400), vista = { x: 0, y: 0, h: 8, mira: 7.4 };
cam.matrixAutoUpdate = false; ren.setClearColor(0x17181d);
const suSchermo = p => { const d = p.clone().sub(C); return [d.dot(R), d.dot(U)]; };
const carica = (f, spazio) => new Promise((ok, no) => new T.TextureLoader().load(f, t => { t.colorSpace = spazio; ok(t); }, 0, no));
const gz = async f => (await new Response((await fetch(f)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());

// ---------- terreno: quote e camminata
let N, H, chiuso; const Q = S.quote;
async function terreno() {
  const i = new Image(); i.src = A.quote; await i.decode(); const c = document.createElement('canvas'); c.width = c.height = N = Q.n; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, N, N).data;
  H = new Float32Array(N * N); for (let k = 0; k < N * N; k++) H[k] = (d[k * 4] * 256 + d[k * 4 + 1]) / 65535 * (Q.z[1] - Q.z[0]) + Q.z[0];
  chiuso = new Uint8Array(N * N); const blocca = (x, y, r) => { const n = Math.ceil(r / Q.passo), cx = Math.round((x - Q.x0) / Q.passo), cy = Math.round((y - Q.y0) / Q.passo); for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) if (i * i + j * j <= n * n && cx + i >= 0 && cy + j >= 0 && cx + i < N && cy + j < N) chiuso[(cy + j) * N + cx + i] = 1; };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const p = mondo(i, j), [u, v] = suSchermo(V3(p[0], p[1], 0)); if (H[j * N + i] > .35) blocca(p[0], p[1], .26); if (Math.abs(u) > LA / 2 - .5 || v < -AL / 2 + .3 || v > AL / 2 - 1.7) chiuso[j * N + i] = 1; }
  for (const p of G.persone) blocca(p.pos[0], p.pos[1], .38);
  blocca(S.fuoco[0], S.fuoco[1], .85);                                         // al fuoco ci si scalda, non ci si appoggia
}
const mondo = (i, j) => [Q.x0 + i * Q.passo, Q.y0 + j * Q.passo], cella = (x, y) => [LIM(Math.round((x - Q.x0) / Q.passo), 0, N - 1), LIM(Math.round((y - Q.y0) / Q.passo), 0, N - 1)], libero = (x, y) => { const [i, j] = cella(x, y); return !chiuso[j * N + i]; };
const quota = (x, y) => { const [i, j] = cella(x, y), h = H[j * N + i]; return h < .35 ? h : 0; };
function vicino(x, y) { if (libero(x, y)) return [x, y]; for (let r = .1; r < 3; r += .1) for (let k = 0; k < 24; k++) { const p = [x + r * Math.cos(k / 24 * 6.283), y + r * Math.sin(k / 24 * 6.283)]; if (libero(...p)) return p; } return null; }
const dritto = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l / .06); for (let i = 1; i <= n; i++) if (!libero(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) return false; return true; };
function strada(da, a) {
  a = vicino(...a); da = vicino(...da); if (!a || !da) return []; if (dritto(da, a)) return [a];
  const [si, sj] = cella(...da), [ti, tj] = cella(...a), s = sj * N + si, t = tj * N + ti, g = new Float32Array(N * N).fill(1e9), p = new Int32Array(N * N).fill(-1), h = [[0, s]], fatto = new Uint8Array(N * N); g[s] = 0;
  const su = x => { h.push(x); let i = h.length - 1; while (i) { const k = i - 1 >> 1; if (h[k][0] <= h[i][0]) break; [h[k], h[i]] = [h[i], h[k]]; i = k; } }, giu = () => { const o = h[0], l = h.pop(); if (h.length) { h[0] = l; let i = 0; for (;;) { let k = 2 * i + 1; if (k >= h.length) break; if (k + 1 < h.length && h[k + 1][0] < h[k][0]) k++; if (h[i][0] <= h[k][0]) break; [h[k], h[i]] = [h[i], h[k]]; i = k; } } return o; };
  while (h.length) { const c = giu()[1]; if (c === t) break; if (fatto[c]) continue; fatto[c] = 1; const ci = c % N, cj = c / N | 0; for (let dj = -1; dj < 2; dj++) for (let di = -1; di < 2; di++) { const i = ci + di, j = cj + dj, k = j * N + i; if (!di && !dj || i < 0 || j < 0 || i >= N || j >= N || chiuso[k]) continue; const w = g[c] + Math.hypot(di, dj); if (w < g[k]) { g[k] = w; p[k] = c; su([w + Math.hypot(i - ti, j - tj), k]); } } }
  if (p[t] < 0) return []; let v = []; for (let c = t; c >= 0; c = p[c]) v.push(mondo(c % N, c / N | 0)); v.reverse(); const o = []; let i = 0; while (i < v.length - 1) { let k = v.length - 1; while (k > i + 1 && !dritto(v[i], v[k])) k--; o.push(v[k]); i = k; } o[o.length - 1] = a; return o;
}

// ---------- sfondo: due luci e profondità
const F = V3(...S.fuoco), uF = { value: 1 }; let sfondo;
async function dipinto() {
  const [m, n, z] = await Promise.all([carica(A.spento, T.NoColorSpace), carica(A.acceso, T.NoColorSpace), carica(A.z, T.NoColorSpace)]); z.minFilter = z.magFilter = T.NearestFilter; z.generateMipmaps = false; for (const t of [m, n]) t.anisotropy = 4;
  sfondo = new T.Mesh(new T.PlaneGeometry(LA, AL), new T.ShaderMaterial({ depthFunc: T.AlwaysDepth, uniforms: { m: { value: m }, n: { value: n }, z: { value: z }, f: uF }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D m,n,z;uniform float f;void main(){vec4 d=texture2D(z,v);float t=(floor(d.r*255.+.5)*256.+floor(d.g*255.+.5))/65535.;gl_FragColor=vec4(max(mix(texture2D(m,v).rgb,texture2D(n,v).rgb,f),0.),1.);gl_FragDepth=(mix(${S.camera.z.map(x => x.toFixed(1)).join(',')},t)-150.)/250.;}` }));
  sfondo.matrixAutoUpdate = false; sfondo.matrix.makeBasis(R, U, D).setPosition(C); sfondo.frustumCulled = false; sfondo.renderOrder = 0; sc.add(sfondo);
}

// ---------- persone
const sole = V3(Math.cos(S.sole.az * Math.PI / 180) * Math.cos(S.sole.el * Math.PI / 180), Math.sin(S.sole.az * Math.PI / 180) * Math.cos(S.sole.el * Math.PI / 180), Math.sin(S.sole.el * Math.PI / 180));
sc.add(new T.HemisphereLight(0x8fa3cc, 0x4a4048, LUCE.cielo)); const ls = new T.DirectionalLight(S.sole.colore, LUCE.sole * S.sole.forza); ls.position.copy(sole).multiplyScalar(50); sc.add(ls); const lc = new T.DirectionalLight(0x9db4e8, LUCE.controluce); lc.position.set(-30, 40, 30); sc.add(lc);
const lf = new T.PointLight(0xff8a44, LUCE.fuoco, 9, 1.7); lf.position.copy(F).add(V3(0, 0, .55)); sc.add(lf);
const stoffa = new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide });
stoffa.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{vec3 W=vec3(.299,.587,.114);float L=dot(outgoingLight,W)/max(dot(diffuseColor.rgb,W),.01),k=sqrt(L)*4.,p=(floor(k)+smoothstep(.3,.7,fract(k)))/4.;outgoingLight*=mix(1.,p*p/max(L,.004),.62);}
#include <opaque_fragment>`).replace('#include <dithering_fragment>', `{vec3 c=clamp(gl_FragColor.rgb,0.,1.);float g=dot(c,vec3(.333));c=g+(c-g)*.92;c=pow(c,vec3(1.18));gl_FragColor.rgb=vec3(.072,.075,.084)+c*.925;}`); };
const SK = '#include <common>\n#include <skinning_pars_vertex>\nuniform vec3 l;uniform float h;varying float d;void main(){\n#include <skinbase_vertex>\n#include <begin_vertex>\n#include <skinning_vertex>\nvec4 w=modelMatrix*vec4(transformed,1.);';
const ombra = (tipo, ref, l, col) => new T.ShaderMaterial({ transparent: true, depthWrite: false, stencilWrite: true, stencilRef: ref, stencilFunc: T.NotEqualStencilFunc, stencilZPass: T.ReplaceStencilOp, uniforms: { l: { value: l }, h: { value: 0 }, o: { value: 1 }, k: { value: new T.Color(col) } }, vertexShader: SK + (tipo === 'sole' ? 'w.xy-=l.xy*(w.z-h)/l.z;d=0.;' : 'float k=min((l.z-h)/max(l.z-w.z,.05),3.2);w.xy=l.xy+(w.xy-l.xy)*k;d=length(w.xy-l.xy);') + 'w.z=h+.05;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: 'uniform float o;uniform vec3 k;varying float d;void main(){float a=o*(1.-smoothstep(1.2,6.5,d));if(a<.01)discard;gl_FragColor=vec4(k,a);}' });
const spettro = new T.MeshBasicMaterial({ color: 0xece3cf, depthFunc: T.GreaterDepth, depthWrite: false }); spettro.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <dithering_fragment>', 'if(mod(gl_FragCoord.x+gl_FragCoord.y,7.)>2.2)discard;'); };
const modelli = {}, gente = [], base = new T.Matrix4().makeBasis(V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0));
async function persona(nome, pos, giro, io) {
  modelli[nome] ??= gz(A.persone[nome]).then(b => new GLTFLoader().parseAsync(b, '')); const g = await modelli[nome], s = clone(g.scene), r = new T.Group(), v = new T.Group(); v.matrixAutoUpdate = false; v.matrix.copy(base); v.add(s); r.add(v); sc.add(r);
  const P = { r, pos: [...pos], giro, meta: giro, ombre: [], az: {}, via: [], vel: 0, alt: 1.75 }, ms = []; s.traverse(o => { if (o.isSkinnedMesh) ms.push(o); });
  for (const m of ms) { m.material = stoffa; m.frustumCulled = false; m.renderOrder = 3; const altra = (mat, ord) => { const x = new T.SkinnedMesh(m.geometry, mat); x.bind(m.skeleton, m.bindMatrix); x.frustumCulled = false; x.renderOrder = ord; x.position.copy(m.position); x.quaternion.copy(m.quaternion); x.scale.copy(m.scale); m.parent.add(x); return x; }; P.ombre.push(altra(ombra('sole', 1, sole, 0x1b2036), 1), altra(ombra('fuoco', 2, V3(F.x, F.y, 1.55), 0x231a22), 1)); if (io) altra(spettro, 2); }
  P.mix = new T.AnimationMixer(s); for (const c of g.animations) { P.az[c.name] = P.mix.clipAction(c); P.az[c.name].play().setEffectiveWeight(c.name === 'fermo' ? 1 : 0); } P.mix.update(Math.random() * 5); P.ora = 'fermo'; gente.push(P); return P;
}
const verso = (p, t) => Math.atan2(t[1] - p[1], t[0] - p[0]), gira = (a, b, k) => { let d = (b - a) % 6.28318; if (d > Math.PI) d -= 6.28318; if (d < -Math.PI) d += 6.28318; return a + d * k; };
function muovi(P, dt) {
  let v = 0; if (P.via.length) { const t = P.via[0], d = Math.hypot(t[0] - P.pos[0], t[1] - P.pos[1]), p = P.passo * dt; P.meta = verso(P.pos, t); if (d <= p) { P.pos = [...t]; P.via.shift(); if (!P.via.length && P.arriva) { const f = P.arriva; P.arriva = null; f(); } } else { P.pos[0] += (t[0] - P.pos[0]) / d * p; P.pos[1] += (t[1] - P.pos[1]) / d * p; } v = 1; } else if (P.tasti) v = 1;
  P.vel += ((v ? 1 : 0) - P.vel) * Math.min(1, dt * 9); P.giro = gira(P.giro, P.meta, Math.min(1, dt * 9)); const w = P.az.cammina ? P.vel : 0, pa = P.ora === 'parla' ? 1 : 0; P.pa = (P.pa ?? 0) + (pa - (P.pa ?? 0)) * Math.min(1, dt * 5); P.az.cammina?.setEffectiveWeight(w).setEffectiveTimeScale(P.passo / P.natura); P.az.parla?.setEffectiveWeight((1 - w) * P.pa); P.az.fermo.setEffectiveWeight((1 - w) * (1 - P.pa));
  const h = quota(...P.pos); P.z = (P.z ?? h) + (h - (P.z ?? h)) * Math.min(1, dt * 14); P.r.position.set(P.pos[0], P.pos[1], P.z); P.r.rotation.z = P.giro; const df = Math.hypot(P.pos[0] - F.x, P.pos[1] - F.y); P.ombre.forEach((o, i) => { o.material.uniforms.h.value = P.z; o.material.uniforms.o.value = i % 2 ? .52 * uF.value * LIM(1.5 - df / 5, 0, 1) : .30; }); P.mix.update(dt);
}

// ---------- fuoco, scintille, neve
const fi = new T.Mesh(new T.PlaneGeometry(1.0, 1.35), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform float t;float r(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(r(i),r(i+vec2(1,0)),f.x),mix(r(i+vec2(0,1)),r(i+1.),f.x),f.y);}
void main(){vec2 p=v;p.x-=.5;float y=p.y;p.x+=(n(vec2(p.x*3.,y*2.6-t*1.9))-.5)*.34*y;float w=.27*pow(1.-y,.62)*smoothstep(0.,.16,y+.05);float s=w-abs(p.x)-(n(vec2(p.x*9.,y*5.-t*3.1))-.35)*.20*y*1.6;s-=y*.02;if(s<0.)discard;float k=s/.2+(1.-y)*.35;vec3 c=k>.72?vec3(1.,.90,.58):k>.40?vec3(1.,.63,.22):k>.18?vec3(.93,.38,.13):vec3(.62,.20,.12);gl_FragColor=vec4(c,smoothstep(0.,.025,s)*.96);}` }));
fi.matrixAutoUpdate = false; fi.matrix.makeBasis(R, V3(0, 0, 1), R.clone().cross(V3(0, 0, 1))).setPosition(F.clone().add(V3(0, 0, .28)).addScaledVector(D, .1)); fi.renderOrder = 4; fi.frustumCulled = false; sc.add(fi);
const punti = (n, col, size, op) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); const p = new T.Points(g, new T.PointsMaterial({ color: col, size, sizeAttenuation: false, transparent: true, opacity: op, depthWrite: false })); p.frustumCulled = false; p.renderOrder = 5; sc.add(p); return p; };
const sci = punti(26, 0xffa24a, 3, .95), nev = punti(calmo ? 0 : 260, 0xdfe4f2, 2.4, .55), fas = [...Array(300)].map(() => [Math.random(), Math.random(), Math.random()]);
function particelle(t) {
  let b = sci.geometry.attributes.position; for (let i = 0; i < b.count; i++) { const [x, y, z] = fas[i], k = (t * (.35 + z * .4) + x) % 1; b.setXYZ(i, F.x + (y - .5) * .4 + Math.sin(t * 2 + x * 9) * .22 * k, F.y + (z - .5) * .4 + k * .4, F.z + k * (1.1 + y * 1.5)); } b.needsUpdate = true;
  b = nev.geometry.attributes.position; const p = V3(); for (let i = 0; i < b.count; i++) { const [x, y, z] = fas[i], k = (t * (.055 + z * .04) + y) % 1; p.copy(C).addScaledVector(R, (((x + t * .008 + Math.sin(t * .6 + y * 20) * .006) % 1) - .5) * LA).addScaledVector(U, (.5 - k) * AL).addScaledVector(D, 12); b.setXYZ(i, p.x, p.y, p.z); } b.needsUpdate = true;
}

// ---------- stato, dialoghi, taccuino
const st = { esiti: {}, sai: [], segni: {}, promesse: [], fase: 'inizio' }; let io, conChi = null, finito = false;
const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; }, con = () => Object.values(st.esiti).filter(x => x === 'si').length;
function hud() { $('ob').textContent = con() >= G.servono ? `Con te: ${con()}. ${con() < G.persone.length ? 'Puoi parlare ancora, oppure tornare al fuoco.' : 'Torna al fuoco.'}` : `${G.obiettivo} Con te: ${con()}.`; $('hud').classList.toggle('dia', !!conChi); }
function parla(p) {
  if (conChi) return; conChi = p; io.via = []; const P = p.P; P.meta0 ??= P.meta; P.meta = verso(P.pos, io.pos); io.meta = verso(io.pos, P.pos); $('im').src = A.ritratti[p.ritratto]; $('im').alt = 'Ritratto di ' + p.nome; $('nm').textContent = p.nome; $('ch').textContent = p.chi; $('dia').classList.add('on'); hud();
  st.esiti[p.id] ? mostra(p, { t: p.dopo[st.esiti[p.id]] }) : mostra(p, p.nodi[p.avvio]);
}
function mostra(p, n) {
  p.P.ora = 'parla'; clearTimeout(p.zitto); p.zitto = setTimeout(() => p.P.ora = 'fermo', 1200 + n.t.length * 45); $('te').replaceChildren(el('p', '', n.t)); $('te').scrollTop = 0;
  if (n.sai && !st.sai.includes(n.sai)) { st.sai.push(n.sai); $('te').append(el('p', 'n', 'Annotato nel taccuino.')); } if (n.segna) st.segni[n.segna] = 1;
  if (n.esito) { st.esiti[p.id] = n.esito; $('te').append(el('p', 'n', `${p.nome} verrà con te.`)); hud(); }
  const R = n.r ?? [{ t: 'Saluta e vai', fine: 1 }]; $('ri').replaceChildren(...R.map((r, i) => { const b = el('button'), d = el('div', '', r.t), no = r.se && !st.segni[r.se]; b.append(el('i', '', i + 1), d); if (r.p) d.append(el('small', '', 'Prometti: ' + G.promesse[r.p].toLowerCase())); if (no) { b.disabled = true; d.textContent = 'Ti manca qualcosa da sapere.'; d.append(el('small', '', 'Qualcuno qui attorno lo sa.')); } b.onclick = () => { if (r.p) st.promesse.push({ p: r.p, a: p.nome }); r.fine ? chiudi() : mostra(p, p.nodi[r.v]); }; return b; })); if (matchMedia('(hover:hover)').matches) $('ri').querySelector('button:not(:disabled)')?.focus({ preventScroll: true });
}
function chiudi() { const p = conChi; if (!p) return; conChi = null; p.P.ora = 'fermo'; p.P.meta = p.P.meta0; $('dia').classList.remove('on'); document.activeElement?.blur(); hud(); }
function promesse() { const d = el('div', 'pr'); for (const [k, n] of Object.entries(G.promesse)) { const l = st.promesse.filter(x => x.p === k), c = el('div', l.length ? 'd' : ''); c.append(el('b', '', l.length), n); d.append(c); } return d; }
function foglio(tit, corpo, tasto, f) { const d = el('div'); d.append(...corpo); const b = el('button', 'az', tasto); b.onclick = () => { $('fo').classList.remove('on'); f?.(); }; $('ma').replaceChildren(el('h2', '', tit), d, b); $('fo').classList.add('on'); $('fo').scrollTop = 0; b.focus({ preventScroll: true }); }
const lista = v => { const u = el('ul'); u.append(...v.map(x => el('li', '', x))); return u; }, chiAvuto = () => st.promesse.map(x => `${G.promesse[x.p]}, a ${x.a}`);
$('tb').onclick = () => foglio('Taccuino', [el('h3', '', 'Le tue promesse'), promesse(), ...(st.promesse.length ? [lista(chiAvuto())] : [el('p', '', 'Finora non hai promesso niente a nessuno.')]), el('h3', '', 'Che cosa hai saputo'), ...(st.sai.length ? [lista(st.sai)] : [el('p', '', 'Ancora niente. Fai domande.')])], 'Torna in strada');
function fine() { const f = G.finale, n = G.persone.filter(p => st.esiti[p.id] === 'si').map(p => p.nome); finito = true; foglio(f.titolo, [el('p', '', f.testo), el('h3', '', 'Con te sono venuti'), el('p', '', n.join(', ') + '.'), el('h3', '', 'Che cosa hai promesso'), promesse(), ...(st.promesse.length ? [lista(chiAvuto()), el('p', '', f.conto)] : [el('p', '', f.zero)]), el('p', 'pi', f.documentato)], 'Rigioca la notte', () => { st.esiti = {}; st.sai = []; st.segni = {}; st.promesse = []; finito = false; io.pos = [...G.protagonista.pos]; hud(); }); }

// ---------- comandi
const etichette = []; const vai = (p, f) => { io.via = strada(io.pos, p); io.arriva = f ?? null; if (!io.via.length && f) f(); };
const versoPersona = p => { const d = Math.hypot(io.pos[0] - p.pos[0], io.pos[1] - p.pos[1]); if (d < 1.25) return parla(p); const g = p.P.meta0 ?? p.P.meta; vai([p.pos[0] + .95 * Math.cos(g + .5), p.pos[1] + .95 * Math.sin(g + .5)], () => parla(p)); }, alFuoco = () => { const k = Math.atan2(io.pos[1] - F.y, io.pos[0] - F.x); vai([F.x + 1.1 * Math.cos(k), F.y + 1.1 * Math.sin(k)], fine); };
const tasti = {}; addEventListener('keydown', ev => { if ($('fo').classList.contains('on')) return; if (conChi) { const n = +ev.key; if (n) $('ri').children[n - 1]?.click(); if (ev.key === 'Escape') chiudi(); return; } tasti[ev.code] = 1; if (/Arrow/.test(ev.code)) ev.preventDefault(); }); addEventListener('keyup', ev => { delete tasti[ev.code]; }); addEventListener('blur', () => { for (const k in tasti) delete tasti[k]; });
const terra = (cx, cy) => { const w = innerWidth, h = innerHeight, u = vista.x + (cx / w - .5) * vista.h * w / h, v = vista.y + (.5 - cy / h) * vista.h, o = C.clone().addScaledVector(R, u).addScaledVector(U, v); let z = 0; for (let i = 0; i < 3; i++) { const p = o.clone().addScaledVector(D, (z - o.z) / D.z); z = quota(p.x, p.y); if (i === 2) return [p.x, p.y]; } };
const dita = new Map(); let pizz = 0, segno = null; const cv = $('c');
cv.addEventListener('pointerdown', ev => { dita.set(ev.pointerId, [ev.clientX, ev.clientY, ev.clientX, ev.clientY]); cv.setPointerCapture(ev.pointerId); if (dita.size === 2) pizz = 0; });
cv.addEventListener('pointermove', ev => { const d = dita.get(ev.pointerId); if (!d) return; d[2] = ev.clientX; d[3] = ev.clientY; if (dita.size === 2) { const [a, b] = [...dita.values()], l = Math.hypot(a[2] - b[2], a[3] - b[3]); if (pizz) vista.mira = LIM(vista.mira * pizz / l, 4.2, AL); pizz = l; } });
cv.addEventListener('pointerup', ev => { const d = dita.get(ev.pointerId), solo = dita.size === 1 && !pizz; dita.delete(ev.pointerId); if (!dita.size) pizz = 0; if (!d || !solo || conChi || finito || Math.hypot(d[2] - d[0], d[3] - d[1]) > 14) return; const t = terra(ev.clientX, ev.clientY); vai(t); segno = { p: t, t: 1 }; });
cv.addEventListener('pointercancel', ev => dita.delete(ev.pointerId)); cv.addEventListener('wheel', ev => { ev.preventDefault(); vista.mira = LIM(vista.mira * Math.exp(ev.deltaY * .001), 4.2, AL); }, { passive: false });
const anello = new T.Mesh(new T.RingGeometry(.17, .235, 24), new T.MeshBasicMaterial({ color: 0xece3cf, transparent: true, depthWrite: false })); anello.renderOrder = 2; sc.add(anello);

// ---------- ciclo
let ultimaH = 0; const altoVista = () => conChi && innerWidth <= 720 ? Math.ceil(innerHeight * .38) : innerHeight;      // sul telefono il dialogo copre la parte bassa
function inquadra(dt, subito) {
  const w = innerWidth, h = altoVista(), asp = w / h, lar = w > 720; if (h !== ultimaH) misura(); vista.h += (vista.mira - vista.h) * (subito ? 1 : Math.min(1, dt * 6)); const H = Math.min(conChi && !lar ? 4.4 : vista.h, AL, LA / asp), W = H * asp; if (!conChi || lar) vista.h = H; const m = V3(io.pos[0], io.pos[1], .9); if (conChi) m.lerp(V3(conChi.pos[0], conChi.pos[1], .9), .5); let [x, y] = suSchermo(m); if (conChi) lar ? x += W * Math.min(440, w * .42) / w / 2 : y += .15;
  const mx = Math.max(0, LA / 2 - W / 2), my = Math.max(0, AL / 2 - H / 2), ex = conChi && lar ? W * .2 : 0, ey = 0; x = LIM(x, -mx, mx + ex); y = LIM(y, -my - ey, my); const k = subito ? 1 : 1 - Math.exp(-dt * 4.5); vista.x += (x - vista.x) * k; vista.y += (y - vista.y) * k;
  cam.left = -W / 2; cam.right = W / 2; cam.top = H / 2; cam.bottom = -H / 2; cam.updateProjectionMatrix(); cam.matrix.makeBasis(R, U, D).setPosition(C.clone().addScaledVector(R, vista.x).addScaledVector(U, vista.y).addScaledVector(D, S.camera.dist)); cam.matrixWorldNeedsUpdate = true; cam.updateMatrixWorld(true);
}
const px = p => { const [u, v] = suSchermo(p), w = innerWidth, h = innerHeight; return [w / 2 + (u - vista.x) / vista.h * h, h / 2 - (v - vista.y) / vista.h * h]; };
function misura() { ren.setPixelRatio(Math.min(devicePixelRatio, 2) * scala); ultimaH = altoVista(); $('c').style.height = ultimaH + 'px'; ren.setSize(innerWidth, ultimaH, false); } let scala = 1, lento = 0; addEventListener('resize', misura);
let prima = 0, tempo = 0; const tempi = [];
function passo(ora) {
  const vero = Math.min(.25, (ora - prima) / 1000 || .016), dt = Math.min(.05, vero); prima = ora; tempo += dt; tempi.push(vero); if (tempi.length > 60) tempi.shift(); if (tempo > 3 && tempi.length === 60 && !q.has('pieno')) { const m = tempi.reduce((a, b) => a + b) / 60; if (m > .030 && scala > .55) { scala *= .82; misura(); tempi.length = 0; } }
  const fl = calmo ? 1 : 1 + .10 * Math.sin(tempo * 9.1) * Math.sin(tempo * 5.3) + .07 * Math.sin(tempo * 17.7); uF.value = fl * .98; lf.intensity = LUCE.fuoco * fl; lf.position.x = F.x + (calmo ? 0 : .05 * Math.sin(tempo * 11)); fi.material.uniforms.t.value = calmo ? 1 : tempo; particelle(tempo);
  io.tasti = false; if (!conChi && !finito && !$('fo').classList.contains('on')) { const x = (tasti.KeyD || tasti.ArrowRight ? 1 : 0) - (tasti.KeyA || tasti.ArrowLeft ? 1 : 0), y = (tasti.KeyW || tasti.ArrowUp ? 1 : 0) - (tasti.KeyS || tasti.ArrowDown ? 1 : 0); if (x || y) { io.via = []; io.arriva = null; const g = Math.atan2(R.y * x - D.y * y / Math.cos(e), R.x * x - D.x * y / Math.cos(e)), s = io.passo * dt; for (const d of [0, .5, -.5, 1, -1]) { const p = [io.pos[0] + Math.cos(g + d) * s, io.pos[1] + Math.sin(g + d) * s]; if (libero(...p)) { io.pos = p; io.meta = g + d; io.tasti = true; break; } } } }
  for (const P of gente) { if (P.ronda && !P.via.length) { P.attesa -= dt; if (P.attesa < 0) { P.ronda.i = (P.ronda.i + 1) % P.ronda.giro.length; P.via = strada(P.pos, P.ronda.giro[P.ronda.i]); P.attesa = P.ronda.pausa; } } muovi(P, dt); }
  if (segno) { segno.t -= dt * 1.4; anello.position.set(segno.p[0], segno.p[1], quota(...segno.p) + .05); anello.material.opacity = Math.max(0, segno.t); anello.scale.setScalar(1.5 - segno.t * .5); if (segno.t < 0) segno = null; } anello.visible = !!segno;
  inquadra(dt); for (const t of etichette) { const [x, y] = px(V3(t.p[0], t.p[1], t.z)), d = Math.hypot(t.p[0] - io.pos[0], t.p[1] - io.pos[1]), off = conChi || finito || t.se && !t.se() || x < 0 || y < 0 || x > innerWidth || y > innerHeight; t.b.style.left = x + 'px'; t.b.style.top = y + 'px'; t.b.classList.toggle('lontano', !!off); t.b.tabIndex = off ? -1 : 0; if (t.id) t.b.classList.toggle('si', st.esiti[t.id] === 'si'); t.b.style.zIndex = 100 - Math.round(d); }
  ren.render(sc, cam);
}
async function avvio() {
  $('ti').textContent = G.titolo; await Promise.all([terreno(), dipinto()]); const g = G.protagonista; io = await persona(g.modello, g.pos, 2.4, true); io.natura = g.velocita; io.passo = g.velocita * 1.35;
  await Promise.all(G.persone.map(async p => { p.P = await persona(p.modello, p.pos, verso(p.pos, p.guarda === 'fuoco' ? [F.x, F.y] : p.guarda)); const b = el('button', '', p.nome); b.onclick = () => versoPersona(p); $('et').append(b); etichette.push({ b, p: p.pos, z: (p.modello === 'anziana' ? 1.72 : 2.12) + quota(...p.pos), id: p.id }); }));
  for (const p of G.passanti ?? []) { const P = await persona(p.modello, p.giro[0], 0); P.natura = p.velocita; P.passo = p.velocita; P.ronda = { ...p, i: 0 }; P.attesa = 2; } for (const P of gente) { P.natura ??= 1; P.passo ??= 1; }
  { const b = el('button', 'v', 'Torna al fuoco'); b.onclick = alFuoco; $('et').append(b); etichette.push({ b, p: [F.x, F.y], z: 2.15, se: () => con() >= G.servono }); }
  misura(); inquadra(0, true); hud(); $('car').remove(); foglio(G.titolo, [el('h3', '', G.luogo), ...G.apertura.map(x => el('p', '', x)), el('p', 'pi', 'Tocca il terreno per camminare, tocca un nome per parlare. Da tastiera: WASD o frecce, numeri per rispondere.')], 'Avvicinati al fuoco'); ren.setAnimationLoop(passo);
}
window.__g = { st, get io() { return io; }, gente, tempi, vista, LUCE, libero, strada, ren, get scala() { return scala; }, parla: i => parla(G.persone.find(p => p.id === i)), chiudi, luci: { ls, lc, lf } };
avvio().catch(x => { $('car')?.replaceChildren('Il gioco non si apre in questo browser: ' + x.message); console.error(x); });
