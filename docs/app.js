// Daffodil Smart City campus in 3D. Plan coordinates are metres: x east, y north, z up.
import * as T from 'three';
import { GLTFLoader, MeshoptDecoder, OrbitControls, mergeGeometries } from 'three';

const $ = (id) => document.getElementById(id);
const at = (x, y, z = 0) => new T.Vector3(x, z, -y);           // plan metres to scene
const params = new URLSearchParams(location.search);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const phone = matchMedia('(pointer: coarse)').matches || innerWidth < 700;

// ---------------------------------------------------------------- times and views
const TIMES = {
  morning: { name: 'Morning', az: 128, el: 34, sun: '#fff0d8', power: 3.6, sky: '#3079cf', low: '#bcd8ec', ground: '#8f8a72', amb: 1.35, fog: '#bcd8ec', night: 0, exp: 1.0 },
  day: { name: 'Afternoon', az: 298, el: 36, sun: '#ffe9c4', power: 3.9, sky: '#2f78c8', low: '#c4dbea', ground: '#938c74', amb: 1.3, fog: '#c4dbea', night: 0, exp: 1.0 },
  sunset: { name: 'Sunset', az: 292, el: 9, sun: '#ffa564', power: 3.4, sky: '#5a78b0', low: '#f6cdb0', ground: '#857a72', amb: 1.15, fog: '#f6cdb0', night: 0.5, exp: 1.0 },
  night: { name: 'Night', az: 235, el: 42, sun: '#9db6ea', power: 1.5, sky: '#0a1430', low: '#2a3a60', ground: '#1c2130', amb: 2.6, fog: '#2a3a60', night: 1, exp: 1.15 },
};
const VIEWS = {
  tower: { name: 'Knowledge Tower', from: [52, -92, 13], to: [-98, -36, 25], tall: [[96, -120, 46], [-92, -44, 20]] },
  sky: { name: 'From the air', from: [-96, -322, 122], to: [-12, -62, 0], tall: [[-30, -345, 165], [-34, -70, 0]] },
  gate: { name: 'Main gate', from: [-52, -128, 7.5], to: [-41, -166, 7] },
  entrance: { name: 'Entrance', from: [-46, -78, 7], to: [-98, -42, 13] },
  field: { name: 'Playground', from: [-34, -152, 20], to: [-52, -50, 14] },
  plaza: { name: 'Academic Building 1', from: [-14, -78, 13], to: [36, -34, 8] },
  mosque: { name: 'Mosque', from: [-10, -112, 13], to: [22, -84, 6] },
  court: { name: 'Sports court', from: [-30, -200, 13], to: [4, -170, 3] },
  halls: { name: 'Student halls', from: [40, 60, 62], to: [140, 172, 8] },
  lake: { name: 'Lake', from: [-196, 294, 34], to: [-20, 226, 0] },
};
const NAMES = [['Knowledge Tower', -112, -36, 62], ['Main gate', -42, -165, 14], ['Playground', -40, -88, 4], ['Academic Building 1', 40, -36, 26], ['Mosque', 18, -86, 18], ['Academic Building 2', 43, -88, 20], ['Academic Building 3', 48, -170, 18],
  ['Green Garden', 17, -176, 12], ['Sports court', -7, -175, 5], ['Innovation Lab', 37, 0, 16], ['Convention hall', -64, 176, 18], ['Auditorium', -110, 70, 18], ['Food court', 9, 92, 12], ['Medical centre', 12, 130, 14], ['Golf green', -104, -138, 5], ['RASG halls', 162, 166, 34], ['YKSG halls', 280, -160, 34], ['Lake', 60, 258, 4]];
const PLACE = 'Daffodil Smart City, Birulia';

// ---------------------------------------------------------------- renderer
const canvas = $('view');
let renderer;
try { renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
catch { $('msg').textContent = 'This browser cannot show 3D. Try the latest Chrome or Safari.'; $('bar').remove(); throw new Error('no WebGL'); }
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
// Apply haze before tone mapping, so that the far ground meets the sky without a visible line.
T.ShaderChunk.tonemapping_fragment = T.ShaderChunk.fog_fragment + '\n' + T.ShaderChunk.tonemapping_fragment; T.ShaderChunk.fog_fragment = '';
const scene = new T.Scene();
const camera = new T.PerspectiveCamera(42, 1, 0.6, 3000);
const orbit = new OrbitControls(camera, canvas);
Object.assign(orbit, { enableDamping: true, dampingFactor: 0.07, minDistance: 8, maxDistance: 520, maxPolarAngle: 1.53, zoomSpeed: 0.9, rotateSpeed: 0.55, screenSpacePanning: false });
const sharpest = Math.min(devicePixelRatio, 2), softest = Math.min(devicePixelRatio, 0.65); let ratio = Math.min(sharpest, phone ? 1.5 : 1.25);   // starting resolution, adapted below

const U = { night: { value: 0 }, time: { value: 0 }, day: { value: 1 } };   // shared by all custom shaders

// ---------------------------------------------------------------- sky
const skyMat = new T.ShaderMaterial({
  side: T.BackSide, depthWrite: false, fog: false, toneMapped: true,
  uniforms: { top: { value: new T.Color() }, low: { value: new T.Color() }, sun: { value: new T.Color() }, dir: { value: new T.Vector3() }, night: U.night, time: U.time },
  vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
  fragmentShader: `varying vec3 d; uniform vec3 top, low, sun, dir; uniform float night, time;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
    float fbm(vec2 p){ float a = .5, s = 0.; for(int i=0;i<5;i++){ s += a*n(p); p = p*2.03+17.; a *= .5; } return s; }
    void main(){ vec3 v = normalize(d); float y = max(v.y, 0.);
      vec3 c = mix(low, top, pow(smoothstep(0., .62, y), .62));
      float s = max(dot(v, dir), 0.);
      c += sun * (pow(s, 5.) * .16 + pow(s, 60.) * .30) * (1. - night * .75) * smoothstep(0., .10, v.y);
      c += sun * smoothstep(.99955, .99985, s) * mix(9., 2.2, step(.9, night));
      if (v.y > .015) { vec2 p = v.xz / (v.y + .16) * 1.35 + time * .004;
        float k = smoothstep(.50, .80, fbm(p)) * smoothstep(.015, .24, v.y); float l = fbm(p + dir.xz * .22);
        vec3 cl = mix(vec3(1.), low * .78, l) + sun * .10; c = mix(c, cl * mix(1., .10, step(.9, night)), k * .78);
        if (night > .9) { vec2 q = v.xz / (v.y + .6) * 150.; float r = h(floor(q)); c += step(.9965, r) * (1. - k) * smoothstep(.45, .0, length(fract(q) - .5)) * (.35 + .65 * h(floor(q) + 3.)) * smoothstep(.08, .4, v.y); } }
      gl_FragColor = vec4(c, 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const sky = new T.Mesh(new T.SphereGeometry(1000, 32, 20), skyMat); sky.frustumCulled = false; sky.renderOrder = -1; scene.add(sky);
const envScene = new T.Scene(); const envSky = new T.Mesh(sky.geometry, skyMat); envSky.frustumCulled = false; envScene.add(envSky);
const envGround = new T.Mesh(new T.CircleGeometry(900, 24).rotateX(-Math.PI / 2), new T.MeshBasicMaterial()); envGround.position.y = -12; envScene.add(envGround);
const pmrem = new T.PMREMGenerator(renderer); const envs = {};

const sun = new T.DirectionalLight(); scene.add(sun, sun.target); sun.castShadow = true;
sun.shadow.mapSize.setScalar(phone ? 2048 : 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.12; sun.shadow.radius = 2;
Object.assign(sun.shadow.camera, { near: 20, far: 1100 });
const hemi = new T.HemisphereLight(); scene.add(hemi);
scene.fog = new T.Fog('#fff', 380, 1500);

// ---------------------------------------------------------------- materials that need more than a plain surface
const worldPos = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vNw;').replace('#include <project_vertex>', '#include <project_vertex>\nvP = (modelMatrix * vec4(transformed, 1.)).xyz; vNw = mat3(modelMatrix) * objectNormal;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vNw; uniform float uNight, uTime;\nfloat hs(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }');
  s.uniforms.uNight = U.night; s.uniforms.uTime = U.time; };

// Windows: rooms are drawn inside the glass by the shader, so every bay has depth without extra geometry.
function glass(m) {
  m.color.set('#ffffff'); m.vertexColors = true; m.roughness = 0.09; m.metalness = 0; m.envMapIntensity = 1.25; m.defines = { ...m.defines, USE_UV: '' };
  m.onBeforeCompile = (s) => { worldPos(s);
    s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      vec2 id = floor(vUv), f = fract(vUv); vec3 N = normalize(vNw), Tn = normalize(cross(N, vec3(0., 1., 0.)));
      vec3 V = normalize(vP - cameraPosition), S = vec3(7.4, 3.6, 5.2); vec3 q = vec3(f * S.xy, 0.), r = vec3(dot(V, Tn), V.y, max(-dot(V, N), .02));
      vec3 t = vec3((r.x > 0. ? S.x - q.x : -q.x) / (abs(r.x) < 1e-4 ? 1e-4 : r.x), (r.y > 0. ? S.y - .5 - q.y : -q.y) / (abs(r.y) < 1e-4 ? 1e-4 : r.y), S.z / r.z);
      float tm = min(t.x, min(t.y, t.z)); vec3 h = q + r * tm; float a = hs(id), b = hs(id + 7.3), on = step(.36, b);
      vec3 wall = mix(vec3(.78, .74, .66), vec3(.60, .66, .70), step(.6, a)); vec3 room;
      if (tm == t.y) room = r.y > 0. ? vec3(.72) + 2.2 * step(.36, fract(h.x / 2.45)) * step(fract(h.x / 2.45), .64) * step(.5, fract(h.z / 2.6)) : vec3(.34, .31, .28);
      else { room = wall * (.55 + .45 * h.y / S.y); if (tm == t.z) { room = mix(room, vec3(.93), step(1., h.y) * step(h.y, 2.3) * step(1.2, h.x) * step(h.x, 5.6) * step(.45, a)); }
        room *= mix(1., .42, step(h.y, .85) * step(.4, fract(h.x * .8 + h.z * .7))); }
      room *= 1. - .45 * h.z / S.z;
      float pane = floor(f.x * 5.); float cur = step(hs(id * 3.1 + pane), .10 + .22 * step(.72, a)); vec3 cc = mix(vec3(.12, .29, .47), vec3(.60, .59, .54), step(.45, hs(id + 1.7)));
      cc *= .86 + .14 * sin(f.x * 200.) * smoothstep(.02, .005, fwidth(vUv.x)); room = mix(room, cc * .75, cur);
      float lit = on * smoothstep(.15, .75, uNight); vec3 warm = mix(vec3(1., .80, .52), vec3(.86, .94, 1.), step(.55, a));
      float lamp_ = lit * mix(1.5, .5, cur); vec3 inside = room * (mix(.27, .014, uNight) + .06 * on * (1. - uNight)) ; 
      diffuseColor.rgb = cc * cur * .34 + vec3(.012, .016, .018);`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += inside * vColor.rgb + room * warm * lamp_ * .62;'); };
}
function cityWall(m) {
  m.color.set('#ffffff'); m.vertexColors = true; m.defines = { ...m.defines, USE_UV: '' };
  m.onBeforeCompile = (s) => { worldPos(s);
    s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      vec2 id = floor(vUv), f = fract(vUv); vec2 aa = fwidth(vUv); float w = smoothstep(.2, .2 + aa.x, f.x) * smoothstep(.8, .8 - aa.x, f.x) * smoothstep(.28, .28 + aa.y, f.y) * smoothstep(.8, .8 - aa.y, f.y);
      w = mix(w, .32, smoothstep(.3, .9, max(aa.x, aa.y))); diffuseColor.rgb *= mix(1., .30, w); float lt = step(.72, hs(id + floor(vP.xz * .02))) * w;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vec3(1., .74, .42) * lt * uNight * .8;'); };
}
function water(m) {
  m.color.set('#16302c'); m.roughness = 0.05; m.metalness = 0.1; m.envMapIntensity = 1.35;
  m.onBeforeCompile = (s) => { worldPos(s);
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec2 p = vP.xz; float w = uTime; float d = 1. / (1. + length(vP - cameraPosition) * .035); p += 3. * vec2(sin(p.y * .061 + w * .13), sin(p.x * .047 - w * .11)) + 1.3 * vec2(sin(p.y * .19), cos(p.x * .23));
        vec2 g = vec2(cos(p.x * 1.3 + p.y * .7 + w * 1.1) + .6 * cos(p.x * 3.1 - p.y * 1.7 - w * 1.7) + .4 * cos(p.y * 5.3 + w * 2.1), cos(p.y * 1.1 - p.x * .9 + w * .9) + .6 * cos(p.y * 2.9 + p.x * 2.1 + w * 1.5) + .4 * cos(p.x * 4.7 - w * 1.9)) * .030 * d;
        normal = normalize(normal + (viewMatrix * vec4(g.x, 0., g.y, 0.)).xyz); }`); };
}
function leaves(m, sway) {
  m.side = T.DoubleSide; m.alphaTest = 0.42; m.transparent = false; m.depthWrite = true; m.roughness = 1; m.envMapIntensity = 0.5; m.color.set('#f2ffd9');
  m.onBeforeCompile = (s) => { s.uniforms.uTime = U.time;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <begin_vertex>', `#include <begin_vertex>
      { vec3 o = vec3(0.);
      #ifdef USE_INSTANCING
        o = instanceMatrix[3].xyz;
      #endif
      float k = ${calm ? '0.' : sway} * max(transformed.y, .3); transformed.x += sin(uTime * 1.3 + o.x * .31 + position.x) * k; transformed.z += cos(uTime * 1.1 + o.z * .27 + position.z) * k; }`);
    // both sides of a leaf card use the same soft normal
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);'); };
}
// At night warm uplights graze the concrete and brick of the main building, as in the photos.
function uplit(m) {
  m.onBeforeCompile = (s) => { worldPos(s); s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { float up = .34 + .9 * exp(-vP.y / 9.) + .20 * smoothstep(20., 46., vP.y); float side = .55 + .45 * abs(normalize(vNw).z); totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .60, .27) * up * side * uNight * uNight * .62 * step(abs(normalize(vNw).y), .7); }`); };
}
const glow = [];                                                  // [material, night strength, day strength]
const DECAL = new Set(['line', 'paint', 'water']);

// ---------------------------------------------------------------- loading
async function bytes(url, size) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!r.body) return r.arrayBuffer();
  const total = +r.headers.get('content-length') || size, rd = r.body.getReader(), out = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; out.push(value); n += value.length; $('bar').value = Math.min(n / total, 1) * 0.92; }
  return new Blob(out).arrayBuffer();
}
let place, walls;
const inst = [];
async function load() {
  const [buf, pl] = await Promise.all([bytes('model/diu-campus.glb', 5.3e6), fetch('model/placement.json').then((r) => r.json())]);
  place = pl; $('msg').textContent = 'Setting up the view';
  const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buf, '');
  const mats = new Set(); g.scene.traverse((o) => { if (o.isMesh) mats.add(o.material); });
  const aniso = Math.min(renderer.capabilities.getMaxAnisotropy(), phone ? 4 : 8);
  for (const m of mats) {
    for (const k of ['map', 'normalMap']) if (m[k]) m[k].anisotropy = aniso;
    m.dithering = true; const n = m.name; m.envMapIntensity = 0.9;
    if (n === 'glass') glass(m); else if (n === 'citywall') cityWall(m); else if (n === 'water') water(m); else if (n === 'pool') { water(m); m.color.set('#1f7f9c'); } else if (n === 'leaves' || n === 'bloom') leaves(m, '.006');
    if (n === 'bloom') m.color.setRGB(4.6, 0.52, 0.22); if (n === 'signmesh') { m.transparent = true; m.opacity = 0.62; m.side = T.DoubleSide; m.depthWrite = false; }
    if (n === 'railglass') { m.transparent = true; m.opacity = 0.26; m.depthWrite = false; m.side = T.DoubleSide; m.envMapIntensity = 1.6; }
    if (n === 'canopyglass') { m.transparent = true; m.opacity = 0.45; m.depthWrite = false; m.side = T.DoubleSide; }
    if (n === 'canopy') { m.envMapIntensity = 0.45; m.roughness = 1; }
    m.shadowSide = T.DoubleSide; if (n === 'grass') m.color.set('#f4ffc4'); if (n === 'lawn') m.color.set('#e2f0ac'); if (n === 'scrub') m.color.set('#dbe8b0');
    if (DECAL.has(n)) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
    const e = { signred: ['#ff2a18', 1.3, 0.12], signgreen: ['#38ff8a', 0.9, 0.08], signblue: ['#3f8dff', 1.2, 0.10], sign: ['#ffffff', 1.1, 0.10], lamp: ['#ffd9a0', 5, 0], lampf: ['#fff0cf', 3, 0], warmlit: ['#ffc46a', 0.8, 0] }[n];
    if (e) { m.emissive = new T.Color(e[0]); glow.push([m, e[1], e[2]]); }
  }
  const up = new Map(); g.scene.traverse((o) => { let r = o; while (r.parent && r.parent !== g.scene) r = r.parent; if (o.isMesh && /^(tower|campus)$/.test(r.name) && ['concrete', 'brick', 'plaster', 'copper', 'metalroof'].includes(o.material.name)) { if (!up.has(o.material)) { const c = o.material.clone(); uplit(c); up.set(o.material, c); } o.material = up.get(o.material); } });
  const dummy = new T.Object3D(), parts = {};
  g.scene.updateMatrixWorld(true);
  g.scene.traverse((o) => { if (!o.isMesh) return;
    let r = o; while (r.parent && r.parent !== g.scene) r = r.parent;
    const key = /^(tree_[a-z]+)|^(bus|car|shuttle)/.exec(r.name)?.[0];
    if (key) (parts[key] ??= []).push(o);
    else { o.castShadow = /^(tower|campus|village)/.test(r.name) && !['railglass', 'canopyglass', 'water', 'pool', 'line', 'paint', 'glass'].includes(o.material.name) || (r.name.startsWith('ground') && ['whiteframe', 'steel', 'plaster', 'tileroof', 'slats', 'metalroof'].includes(o.material.name)); o.receiveShadow = true; o.matrixAutoUpdate = false; }
  });
  for (const list of Object.values(parts)) for (const o of list) { let r = o; while (r.parent && r.parent !== g.scene) r = r.parent; r.visible = false; }
  scene.add(g.scene);

  // trees, split into tiles so that those out of sight are skipped
  const tiles = new Map(), blob = [];
  for (const [k, v] of Object.entries(place.trees)) { const size = k === 'far' ? 260 : 110;
    for (let i = 0; i < v.length; i += 5) { const t = { k, p: [v[i], v[i + 1], v[i + 2]], s: v[i + 3], r: v[i + 4] }, id = k + ':' + Math.floor(t.p[0] / size) + ':' + Math.floor(t.p[1] / size); (tiles.get(id) ?? tiles.set(id, []).get(id)).push(t); if (k !== 'far' && !t.p[2]) blob.push(t); } }
  const tint = new T.Color();
  const leafMats = new Map();
  for (const [k, list] of tiles) for (const src of parts['tree_' + k.split(':')[0]]) {
    let mat = src.material; if (mat.name === 'leaves' || mat.name === 'bloom') { if (!leafMats.has(mat)) { const c = mat.clone(), tone = mat.color.clone(); leaves(c, '.011'); if (mat.name === 'bloom') c.color.copy(tone); leafMats.set(mat, c); } mat = leafMats.get(mat); }
    const im = new T.InstancedMesh(src.geometry, mat, list.length);
    list.forEach((t, i) => { dummy.position.copy(at(...t.p)); dummy.rotation.set(0, t.r, 0); dummy.scale.setScalar(t.s); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix.clone().multiply(src.matrixWorld));
      const h = Math.abs(Math.sin(t.p[0] * 12.9 + t.p[1] * 78.2) * 43758) % 1; if (mat.name === 'leaves' || mat.name === 'canopy') im.setColorAt(i, mat.name === 'canopy' ? tint.setRGB(1.15 + h * 0.9, 1.2 + ((h * 7) % 1) * 0.6, 0.9 + ((h * 13) % 1) * 0.4) : tint.setRGB(0.80 + h * 0.42, 0.86 + ((h * 7) % 1) * 0.26, 0.72 + ((h * 13) % 1) * 0.3)); });
    im.castShadow = !k.startsWith('far'); im.receiveShadow = false; im.computeBoundingSphere(); im.userData.far = k.startsWith('far'); scene.add(im); inst.push(im);
  }
  { // soft shade under every tree
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 2, 32, 32, 32); gr.addColorStop(0, 'rgba(0,0,0,.62)'); gr.addColorStop(0.55, 'rgba(0,0,0,.36)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const im = new T.InstancedMesh(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), blob.length);
    const w = { rain: 13, flame: 13, round: 8, slim: 5, palm: 6, wooda: 10, woodb: 8, ball: 3, topiary: 5, bush: 2.6 };
    blob.forEach((t, i) => { dummy.position.copy(at(t.p[0], t.p[1], 0.07)); dummy.rotation.set(0, 0, 0); dummy.scale.setScalar(w[t.k] * t.s); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); }); im.frustumCulled = false; scene.add(im); }
  movers(parts); people(); walls = place.solid.map((p) => ({ p, x0: Math.min(...p.map((q) => q[0])), x1: Math.max(...p.map((q) => q[0])), y0: Math.min(...p.map((q) => q[1])), y1: Math.max(...p.map((q) => q[1])) }));
}

// ---------------------------------------------------------------- life: traffic and people
const lanes = [];
function movers(parts) {
  const still = place.vehicles.map((v) => ({ ...v, still: true })); const cols = ['#d9dadd', '#1c1d20', '#8a1f17', '#2a3f63', '#c9b68c', '#f2f2ef', '#5a6066'];
  const track = (pts, side) => { const seg = []; let L = 0; for (let i = 1; i < pts.length; i++) { const [a, b] = [pts[i - 1], pts[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); seg.push({ a, b, l, s: L, r: Math.atan2(b[1] - a[1], b[0] - a[0]) }); L += l; }
    return { L, at: (s) => { const g = seg.find((q) => s < q.s + q.l) ?? seg.at(-1), f = (s - g.s) / g.l, next = seg[seg.indexOf(g) + 1], bend = next && f > 0.8 ? (f - 0.8) * 2.5 : 0; let turn = next ? next.r - g.r : 0; turn -= Math.round(turn / 6.283) * 6.283; const r = g.r + turn * bend;
      return [g.a[0] + (g.b[0] - g.a[0]) * f + Math.sin(r) * side, g.a[1] + (g.b[1] - g.a[1]) * f - Math.cos(r) * side, 0, r]; } }; };
  const main = place.road, there = track(main, -2.1), back = track([...main].reverse(), -2.1), loop = track([...place.loop, place.loop[0]], 0.8), road = [];
  for (let i = 0; i < 26; i++) { const q = i % 2 ? there : back; road.push({ k: i % 5 === 4 ? 'bus' : 'car', path: q.at, a: 0, b: q.L, s: q.L * i / 26, v: 9 + (i % 3) * 0.02 }); }
  for (let i = 0; i < 3; i++) road.push({ k: 'shuttle', path: loop.at, a: 0, b: loop.L, s: loop.L * i / 3, v: 3.2 });
  const all = { car: [], bus: [], shuttle: [] }; for (const v of [...still, ...road]) all[v.k].push(v);
  for (const [k, list] of Object.entries(all)) { const meshes = parts[k].map((src) => { const im = new T.InstancedMesh(src.geometry, src.material, list.length); im.userData.base = src.matrixWorld.clone(); im.castShadow = true; im.receiveShadow = false; im.frustumCulled = false;
      if (src.material.name === 'tint') list.forEach((v, i) => im.setColorAt(i, v.c ? new T.Color(...v.c) : new T.Color(k === 'bus' ? ['#e8ebee', '#1d4f9a'][i % 2] : k === 'shuttle' ? '#1f7a45' : cols[i % cols.length]))); scene.add(im); return im; });
    lanes.push({ list, meshes }); }
  drive(0, true);
}
const M4 = new T.Matrix4(), Q = new T.Quaternion(), UP = new T.Vector3(0, 1, 0), ONE = new T.Vector3(1, 1, 1);
function drive(dt, all) {
  for (const { list, meshes } of lanes) { list.forEach((v, i) => { if (v.still && !all) return; let p = v.p, r = v.r; if (!v.still) { v.s += v.v * dt; if (v.s > v.b) v.s = v.a; const q = v.path(v.s); p = q; r = q[3]; }
      M4.compose(at(p[0], p[1], 0), Q.setFromAxisAngle(UP, r), ONE); for (const m of meshes) m.setMatrixAt(i, M4.clone().multiply(m.userData.base)); }); for (const m of meshes) m.instanceMatrix.needsUpdate = true; }
}
const crowd = { list: [], mesh: null };
function people() {
  const col = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(c, i * 3); g.setAttribute('color', new T.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
  const leg = (z) => col(new T.CapsuleGeometry(0.085, 0.62, 2, 6).translate(0, 0.42, z), [0.09, 0.10, 0.15]);
  const geo = mergeGeometries([leg(0.1), leg(-0.1), col(new T.CapsuleGeometry(0.19, 0.42, 2, 8).scale(0.78, 1, 1.1).translate(0, 1.12, 0), [1, 1, 1]), col(new T.CapsuleGeometry(0.06, 0.48, 2, 5).translate(0, 1.08, 0.27), [0.9, 0.9, 0.9]), col(new T.CapsuleGeometry(0.06, 0.48, 2, 5).translate(0, 1.08, -0.27), [0.9, 0.9, 0.9]),
    col(new T.SphereGeometry(0.125, 8, 6).translate(0.01, 1.62, 0), [0.42, 0.26, 0.17]), col(new T.SphereGeometry(0.138, 8, 6).scale(1, 0.85, 1).translate(-0.025, 1.67, 0), [0.03, 0.025, 0.025])]);
  const mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 });
  mat.onBeforeCompile = (s) => { s.uniforms.uTime = U.time; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime; attribute float gait;').replace('#include <begin_vertex>', `#include <begin_vertex>
      if (gait > 0.) { float side = sign(position.z), a = sin(uTime * 6. * gait + instanceMatrix[3].y * 3. + gait * 90.) * .5; if (position.y < .84 && abs(position.z) < .24) { float k = (.84 - position.y); transformed.x += side * a * k; transformed.y += abs(a) * k * .2; } if (abs(position.z) > .2 && position.y > .7) transformed.x -= side * a * (1.4 - position.y) * .7; }`); };
  const paths = [[[-79, -138], [-77, -50]], [[7.5, -140], [9, -44]], [[-60, -176], [-26, -174]], [[-41, -154], [-40, -147.5]], [[-60, -21.5], [2, -24]], [[13, -42], [34, -44]], [[14, -68], [34, -62]], [[-62, -150], [-20, -152]], [[27, 30], [29, 116]], [[-79, -46], [-88, -49]], [[8, -150], [8, -195]], [[-92, 122], [24, 122]], [[-120, -167], [-70, -176]]];
  let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 9; i++) rnd();
  const add = (o) => crowd.list.push({ s: rnd(), ...o });
  for (let i = 0; i < 78; i++) { const p = paths[i % paths.length]; add({ p, off: (rnd() - 0.5) * 2.4, dir: rnd() < 0.5 ? 1 : -1, v: 0.9 + rnd() * 0.6 }); }
  for (let i = 0; i < 20; i++) add({ c: [-60 + rnd() * 44, -122 + rnd() * 70], rad: 2 + rnd() * 7, v: 2 + rnd() * 1.6, dir: rnd() < 0.5 ? 1 : -1, shirt: i % 2 ? '#1c8a4c' : '#2459b8' });
  for (let i = 0; i < 8; i++) add({ c: [-11 + rnd() * 9, -184 + rnd() * 17], rad: 1 + rnd() * 2.4, v: 1.8 + rnd(), dir: rnd() < 0.5 ? 1 : -1, shirt: i % 2 ? '#f2f2ef' : '#e2b01f' });
  const st = (x, y, z, n, sp) => { for (let i = 0; i < n; i++) add({ at: [x + (rnd() - 0.5) * sp, y + (rnd() - 0.5) * sp, z], v: 0, a: rnd() * 6.3 }); };
  st(24, -52, 0, 14, 16); st(-44, -149, 0, 8, 7); st(-78, -60, 0, 6, 5); st(-20, -29, 0, 5, 5); st(8, -86, 0, 6, 5); st(-60, -174, 0, 6, 9); st(6, -170, 0, 6, 8); st(-24, -178, 0, 4, 6); st(28, 88, 0, 4, 4);

  const im = crowd.mesh = new T.InstancedMesh(geo, mat, crowd.list.length), shirts = ['#d8d4cc', '#22304a', '#7a1f1a', '#3f6b57', '#c7a23a', '#8fb1cc', '#2a2a2c', '#b9527a', '#e6e2da', '#5b4a7a'], g = new Float32Array(crowd.list.length);
  crowd.list.forEach((o, i) => { im.setColorAt(i, new T.Color(o.shirt ?? shirts[Math.floor(rnd() * shirts.length)])); g[i] = o.v ? Math.max(0.8, o.v * 0.8) : 0; });
  geo.setAttribute('gait', new T.InstancedBufferAttribute(g, 1)); im.castShadow = false; im.frustumCulled = false; scene.add(im); move(0);
}
function move(dt) {
  crowd.list.forEach((o, i) => { let x, y, z = 0, r;
    if (o.at) { [x, y, z] = o.at; r = o.a; }
    else if (o.c) { o.s += o.v * o.dir * dt / o.rad / 6.283; const a = o.s * 6.283; x = o.c[0] + Math.cos(a) * o.rad; y = o.c[1] + Math.sin(a) * o.rad * 0.7; r = a + o.dir * Math.PI / 2; }
    else { const [a, b] = o.p, L = Math.hypot(b[0] - a[0], b[1] - a[1]); o.s += o.v * o.dir * dt / L; if (o.s > 1) { o.s = 1; o.dir = -1; } if (o.s < 0) { o.s = 0; o.dir = 1; }
      const ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L; x = a[0] + (b[0] - a[0]) * o.s - uy * o.off; y = a[1] + (b[1] - a[1]) * o.s + ux * o.off; r = Math.atan2(uy, ux) + (o.dir < 0 ? Math.PI : 0); }
    M4.compose(at(x, y, z), Q.setFromAxisAngle(UP, r), ONE); crowd.mesh.setMatrixAt(i, M4); });
  crowd.mesh.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- time of day
const sunDir = new T.Vector3(), lit = new T.Vector3(1e9, 0, 0); let reach = 0;
// The shadow map covers the part of the campus being looked at, finer when the camera is close.
function shade(force) {
  const c = walking ? at(me.x, me.y) : flight ? flight.tb : orbit.target, d = walking ? 60 : (flight ? flight.b : camera.position).distanceTo(c), want = d < 75 ? 85 : d < 190 ? 130 : 210;
  if (!force && want === reach && Math.hypot(c.x - lit.x, c.z - lit.z) < want * 0.3) return;
  reach = want; lit.set(c.x, 0, c.z); const s = sun.shadow.camera; s.left = s.bottom = -want; s.right = s.top = want; s.updateProjectionMatrix();
  sun.target.position.copy(lit); sun.position.copy(lit).addScaledVector(sunDir, 520); sun.target.updateMatrixWorld(); sun.shadow.normalBias = want / 1000; renderer.shadowMap.needsUpdate = true;
}
let hour = null, halo; const WARM = new T.Color('#fff0dc');
function setTime(k) {
  const t = TIMES[k]; hour = k; const az = T.MathUtils.degToRad(t.az), el = T.MathUtils.degToRad(t.el);
  const dir = new T.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); if (k === 'sunset') dir.y = Math.max(dir.y, 0.15);
  const u = skyMat.uniforms; u.top.value.set(t.sky); u.low.value.set(t.low); u.sun.value.set(t.sun); u.dir.value.copy(dir).normalize();
  U.night.value = t.night; scene.fog.color.set(t.fog).convertSRGBToLinear();   // three hands haze to the shader in screen colours, but here it is mixed before tone mapping
  sun.color.set(t.sun); sun.intensity = t.power; sunDir.copy(dir).normalize(); shade(true);
  hemi.color.set(t.low).lerp(WARM, t.night > 0.9 ? 0 : 0.7); hemi.groundColor.set(t.ground); hemi.intensity = t.amb * 1.12;
  envGround.material.color.set(t.ground); if (!envs[k]) { const e = renderer.toneMapping; renderer.toneMapping = T.NoToneMapping; envs[k] = pmrem.fromScene(envScene, 0.01, 1, 2000).texture; renderer.toneMapping = e; } scene.environment = envs[k]; scene.environmentIntensity = t.amb * (k === 'night' ? 0.55 : 0.5);
  renderer.toneMappingExposure = t.exp; for (const [m, n, d] of glow) m.emissiveIntensity = d + (n - d) * t.night; if (halo) halo.forEach((h) => { h.visible = t.night > 0.3; h.material.opacity = h.userData.o * t.night; });
  renderer.shadowMap.needsUpdate = true; document.body.dataset.time = k;
  document.querySelector('meta[name=theme-color]').content = t.sky; for (const b of $('times').children) b.setAttribute('aria-pressed', b.dataset.k === k);
}
function addHalos() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,.42)'); g.addColorStop(0.6, 'rgba(255,255,255,.08)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const map = new T.CanvasTexture(c); halo = [];
  const put = (x_, y, z, w, h, col, o, plane) => { const m = plane ? new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map, color: col, blending: T.AdditiveBlending, depthWrite: false, transparent: true, fog: false })) : new T.Sprite(new T.SpriteMaterial({ map, color: col, blending: T.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
    m.position.copy(at(x_, y, z)); m.scale.set(w, h, 1); if (plane) m.rotation.y = plane; m.userData.o = o; scene.add(m); halo.push(m); };
  put(-83.5, -30, 43, 34, 22, '#dbe9ff', 0.30, Math.PI / 2); put(-41, -176, 10, 26, 15, '#9fc4ff', 0.30, 1e-6);
  for (const [x_, y] of place.lamps) put(x_, y, 5.6, 5, 5, '#ffd9a0', 0.7);
  put(-111, -34, 44, 46, 26, '#ffc070', 0.22);
  // light pools under the lamps and warm light on the forecourts
  const more = [[-41, -168, 40], [-80, -45, 30], [24, -54, 34], [-7, -175, 40], [-40, -88, 95], [-60, -60, 60], [18, -100, 22], [37, 12, 24]], n = place.lamps.length + more.length;
  const pool = new T.InstancedMesh(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map, color: '#ffc98c', blending: T.AdditiveBlending, depthWrite: false, transparent: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), n), d = new T.Object3D();
  [...place.lamps.map((l) => [l[0], l[1], 20]), ...more].forEach(([x_, y, s], i) => { d.position.copy(at(x_, y, 0.16)); d.scale.setScalar(s); d.updateMatrix(); pool.setMatrixAt(i, d.matrix); });
  pool.frustumCulled = false; pool.userData.o = 0.6; scene.add(pool); halo.push(pool);
}

// ---------------------------------------------------------------- camera moves
const fit = () => camera.aspect < 0.8 ? 1 + (0.8 - camera.aspect) * 1.25 : 1;       // step back on tall, narrow screens
const lens = () => walking ? 64 : 42 + Math.max(0, 0.8 - camera.aspect) * 46;            // and use a wider lens
let flight = null, touring = false, step = 0, walking = false;
const ease = (t) => t * t * t * (t * (6 * t - 15) + 10);
function pose(k) { const v = VIEWS[k], tall = camera.aspect < 0.8 && v.tall, to = at(...(tall ? tall[1] : v.to)), from = at(...(tall ? tall[0] : v.from)); if (!tall && !v.near && !v.keep) from.sub(to).multiplyScalar(fit()).add(to); return { from, to }; }
function goTo(k, ms = 2600) {
  const p = pose(k); setWalk(false); orbit.minDistance = VIEWS[k].near ?? 8; for (const b of $('views').children) b.setAttribute('aria-pressed', b.dataset.k === k); $('place').textContent = VIEWS[k].name;
  if (calm || !ms) { camera.position.copy(p.from); orbit.target.copy(p.to); orbit.update(); return; }
  const a = camera.position.clone(), far = a.distanceTo(p.from), lift = Math.min(60, far * 0.28), mid = a.clone().lerp(p.from, 0.5); mid.y = Math.max(a.y, p.from.y, inside(mid) ? 62 : 0) + lift * 0.5;
  flight = { t: 0, ms: ms + far * 7, a, m: mid, b: p.from, ta: orbit.target.clone(), tb: p.to, straight: far < 40 };
}
const inside = (v) => v.x > -165 && v.x < -75 && v.z > -20 && v.z < 110;      // the tall tower
function fly(dt) {
  flight.t = Math.min(1, flight.t + dt * 1000 / flight.ms); const e = ease(flight.t), { a, m, b, ta, tb } = flight;
  if (flight.straight) camera.position.lerpVectors(a, b, e); else { const k = 1 - e; camera.position.set(0, 0, 0).addScaledVector(a, k * k).addScaledVector(m, 2 * k * e).addScaledVector(b, e * e); }
  orbit.target.lerpVectors(ta, tb, e); if (flight.t === 1) { flight = null; hold = 0; }
}
let hold = 0; const TOUR = ['sky', 'gate', 'field', 'tower', 'entrance', 'plaza', 'mosque', 'court', 'halls', 'lake'];
function setTour(on) { touring = on; $('tour').setAttribute('aria-pressed', on); $('tour').lastElementChild.textContent = on ? 'Stop' : 'Tour'; orbit.autoRotate = on && !calm; orbit.autoRotateSpeed = 0.55; if (on) { step = 0; goTo(TOUR[0]); } }

// ---------------------------------------------------------------- walking
const me = { x: -38, y: -146, z: 0, yaw: 0, pitch: 0.05 }, keys = new Set(), joy = { x: 0, y: 0, id: null }; let look = null;
const within = (poly, x, y) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [a, b] = poly[i], [d, e] = poly[j]; if ((b > y) !== (e > y) && x < (d - a) * (y - b) / (e - b) + a) c = !c; } return c; };
function floorAt(x, y) {                                          // 0 where the visitor can stand, null when blocked
  if (x < -170 || x > 130 || y < -235 || y > 232) return null;
  for (const w of walls) if (x > w.x0 && x < w.x1 && y > w.y0 && y < w.y1 && within(w.p, x, y)) return null; return 0;
}
function setWalk(on) {
  if (on === walking) return; walking = on; $('walk').setAttribute('aria-pressed', on); $('walk').lastElementChild.textContent = on ? 'Exit' : 'Walk'; $('stick').hidden = !on || !phone; orbit.enabled = !on; flight = null; camera.fov = lens(); camera.updateProjectionMatrix();
  if (on) { if (touring) setTour(false); Object.assign(me, { x: -38, y: -147, z: 0, yaw: -0.35, pitch: 0.12 }); for (const b of $('views').children) b.setAttribute('aria-pressed', false); $('place').textContent = 'On foot'; say(phone ? 'Use the stick to walk. Drag to look around.' : 'Walk with W A S D or the arrow keys. Drag to look around.'); }
  else { keys.clear(); joy.x = joy.y = 0; const d = new T.Vector3(); camera.getWorldDirection(d); orbit.target.copy(camera.position).addScaledVector(d, 30); }
}
function stroll(dt) {
  const f = (keys.has('w') || keys.has('arrowup') ? 1 : 0) - (keys.has('s') || keys.has('arrowdown') ? 1 : 0) - joy.y, s = (keys.has('d') ? 1 : 0) - (keys.has('a') ? 1 : 0) + joy.x; me.yaw += ((keys.has('arrowright') ? 1 : 0) - (keys.has('arrowleft') ? 1 : 0)) * dt * 1.6;
  const v = (keys.has('shift') ? 9 : 4.6) * dt, dx = (Math.sin(me.yaw) * f + Math.cos(me.yaw) * s) * v, dy = (Math.cos(me.yaw) * f - Math.sin(me.yaw) * s) * v;
  const pad = 0.45; for (const [a, b] of [[dx, 0], [0, dy]]) { if (!a && !b) continue; const h = floorAt(me.x + a + Math.sign(a) * pad, me.y + b + Math.sign(b) * pad, me.z), g = floorAt(me.x + a, me.y + b, me.z); if (h !== null && g !== null) { me.x += a; me.y += b; me.z = g; } }
  const eye = at(me.x, me.y, me.z + 1.65); camera.position.x = eye.x; camera.position.z = eye.z; camera.position.y += (eye.y - camera.position.y) * Math.min(1, dt * 12);
  camera.lookAt(camera.position.x + Math.sin(me.yaw) * Math.cos(me.pitch), camera.position.y + Math.sin(me.pitch), camera.position.z - Math.cos(me.yaw) * Math.cos(me.pitch));
}
canvas.addEventListener('pointerdown', (e) => { if (touring) setTour(false); flight = null; $('hint').classList.remove('on'); if (walking && !look) { look = { id: e.pointerId, x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); } });
canvas.addEventListener('pointermove', (e) => { if (!look || e.pointerId !== look.id) return; me.yaw -= (e.clientX - look.x) * 0.0046; me.pitch = Math.max(-1.1, Math.min(1.25, me.pitch + (e.clientY - look.y) * 0.004)); look.x = e.clientX; look.y = e.clientY; });
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, (e) => { if (look?.id === e.pointerId) look = null; });
canvas.addEventListener('wheel', () => { if (touring) setTour(false); flight = null; }, { passive: true });
const stick = $('stick'), knob = stick.firstElementChild;
const push = (e) => { const r = stick.getBoundingClientRect(); let x = (e.clientX - r.left - r.width / 2) / 42, y = (e.clientY - r.top - r.height / 2) / 42; const l = Math.max(1, Math.hypot(x, y)); joy.x = x / l; joy.y = y / l; knob.style.translate = `${joy.x * 36}px ${joy.y * 36}px`; };
stick.addEventListener('pointerdown', (e) => { joy.id = e.pointerId; stick.setPointerCapture(e.pointerId); push(e); }); stick.addEventListener('pointermove', (e) => { if (e.pointerId === joy.id) push(e); });
for (const n of ['pointerup', 'pointercancel']) stick.addEventListener(n, () => { joy.id = null; joy.x = joy.y = 0; knob.style.translate = ''; });
addEventListener('keydown', (e) => { if (e.target.closest?.('button, dialog') && !walking) return; if (walking && e.key === 'Escape') return leaveWalk(); if (walking) { keys.add(e.key.toLowerCase()); if (e.key.startsWith('Arrow')) e.preventDefault(); } });
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase())); addEventListener('blur', () => keys.clear());
const leaveWalk = () => { setWalk(false); goTo('tower'); };

// ---------------------------------------------------------------- controls
let hintTimer; function say(t) { const h = $('hint'); h.textContent = t; h.classList.add('on'); clearTimeout(hintTimer); hintTimer = setTimeout(() => h.classList.remove('on'), 4200); }
const chip = (box, k, name, fn) => { const b = document.createElement('button'); b.textContent = name; b.dataset.k = k; b.setAttribute('aria-pressed', false); b.onclick = () => fn(k, b); box.append(b); };
for (const [k, v] of Object.entries(TIMES)) chip($('times'), k, v.name, setTime);
for (const [k, v] of Object.entries(VIEWS)) chip($('views'), k, v.name, (k_, b) => { if (touring) setTour(false); goTo(k_); b.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', inline: 'center', block: 'nearest' }); });
$('tour').onclick = () => setTour(!touring); $('walk').onclick = () => (walking ? leaveWalk() : setWalk(true)); $('about').onclick = () => $('info').showModal(); $('close').onclick = () => $('info').close(); $('info').onclick = (e) => { if (e.target === $('info')) $('info').close(); };
const tags = NAMES.map(([n, x, y, z]) => { const el = document.createElement('span'); el.textContent = n; $('names').append(el); return { el, p: at(x, y, z), w: 0 }; }); let named = false;
$('label').onclick = () => { named = !named; $('label').setAttribute('aria-pressed', named); $('names').classList.toggle('on', named); for (const t of tags) t.w = t.el.offsetWidth; };
const V3 = new T.Vector3();
function tagNames() {
  const used = []; const list = tags.map((t) => { V3.copy(t.p).project(camera); return { t, x: (V3.x + 1) / 2 * innerWidth, y: (1 - V3.y) / 2 * innerHeight, z: V3.z }; }).sort((a, b) => a.z - b.z);
  for (const { t, x, y, z } of list) { const l = x - t.w / 2, top = y - 44, ok = z < 1 && l > 4 && l + t.w < innerWidth - 4 && top > 60 && y < innerHeight - 120 && !used.some((u) => Math.abs(u[0] - x) < (u[2] + t.w) / 2 + 6 && Math.abs(u[1] - top) < 34); t.el.style.visibility = ok ? 'visible' : 'hidden'; if (ok) { used.push([x, top, t.w]); t.el.style.transform = `translate(${l.toFixed(1)}px, ${top.toFixed(1)}px)`; } }
}
function resize() { camera.aspect = innerWidth / innerHeight; camera.fov = lens(); camera.updateProjectionMatrix(); renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight, false); }
addEventListener('resize', resize);

// ---------------------------------------------------------------- main loop
let last = 0, frames = 0, spent = 0, wait = 1, before = null, drops = 0, thinned = false;
function frame(now) {
  requestAnimationFrame(frame); const gap = (now - last) / 1000 || 0; last = now; if (document.hidden) { wait = 1; return; } tick(Math.min(0.1, gap));
  if (wait > 0) { wait -= gap; frames = spent = 0; } else { spent += gap; frames++; if (spent > 0.6 && frames > 3) { adapt(spent / frames * 1000); frames = spent = 0; } }
}
// Fit the resolution to the device: lower it when frames are slow, raise it again when there is room.
function adapt(ms) {
  const set = (r) => { ratio = r; wait = 0.25; resize(); };
  if (before) { const b = before; before = null; if (ms > b.ms * 0.9) { drops = 9; return set(b.ratio); } }   // fewer pixels did not help, so keep the sharper picture
  if (ms > 26 && ratio > softest && drops < 6) { before = { ms, ratio }; drops++; set(Math.max(softest, ratio * Math.max(0.6, Math.sqrt(20 / ms)))); }
  else if (ms > 34 && !thinned) { thinned = true; for (const im of inst) if (im.userData.far) im.count = Math.ceil(im.count / 2); wait = 0.5; }      // still slow: plant the distant woods half as densely
  else if (ms < 17.5 && ratio < sharpest && drops < 2) set(Math.min(sharpest, ratio * 1.15));
}
function tick(dt) {
  U.time.value += dt; if (!calm) { drive(dt); move(dt); }
  if (walking) stroll(dt); else { if (flight) fly(dt); else if (touring && (hold += dt) > (calm ? 4 : 5.5)) { step = (step + 1) % TOUR.length; goTo(TOUR[step]); hold = 0; } orbit.update(dt); const t = orbit.target; t.x = Math.max(-170, Math.min(300, t.x)); t.z = Math.max(-280, Math.min(210, t.z)); t.y = Math.max(0, Math.min(60, t.y)); camera.position.y = Math.max(1.2, camera.position.y); }
  shade(); sky.position.copy(camera.position); if (named) tagNames(); renderer.render(scene, camera);
}

try {
  await load(); addHalos(); resize();
  const k0 = VIEWS[location.hash.slice(1)] ? location.hash.slice(1) : 'tower'; setTime(TIMES[params.get('time')] ? params.get('time') : 'morning'); goTo(k0, 0);
  $('bar').value = 0.96; await new Promise((r) => setTimeout(r)); tick(0); $('bar').value = 1; $('load').classList.add('done'); setTimeout(() => $('load').remove(), 900);
  if (params.has('still')) window.diu = { setTime, goTo, tick, camera, orbit, renderer, setWalk, me, VIEWS, at, scene, floorAt, fly: () => { while (flight) tick(0.1); } };
  else { say('Drag to turn, pinch to zoom'); if (!phone) say('Drag to turn, scroll to zoom'); requestAnimationFrame(frame); }
} catch (e) { console.error(e); $('msg').textContent = 'The campus could not be loaded. Check your connection and reload the page.'; $('bar').remove(); }
