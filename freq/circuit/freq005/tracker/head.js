<!doctype html>
<html><head><meta charset="utf-8">
<style>html,body{margin:0;background:#000;overflow:hidden}canvas{display:block}</style>
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}</script>
</head><body>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';
import { OutlineEffect } from 'three/addons/effects/OutlineEffect.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { Pass } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { setupFX } from './fx.js';

const P = new URLSearchParams(location.search);
const W = +(P.get('w') || 1080), H = +(P.get('h') || 1920);
const BEAT = 60 / +(P.get('bpm') || 124), BAR = BEAT * 4;
// shot timing (local clip seconds): A rain walk 0..CUT, B underwater drop CUT..END. Drop hits at CUT.
const CUT = BAR * 4, END = BAR * 8;

// deterministic random
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const ease = (x) => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.45;
document.body.appendChild(renderer.domElement);
const outline = new OutlineEffect(renderer, { defaultThickness: 0.0042, defaultColor: [0.02, 0.02, 0.03], defaultAlpha: 1 });

// 3-band toon ramp (anime cel shading)
function ramp(stops) {
  const d = new Uint8Array(stops.length * 4);
  stops.forEach((v, i) => { d.set([v, v, v, 255], i * 4); });
  const t = new THREE.DataTexture(d, stops.length, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}
const RAMP = ramp([18, 70, 150, 255]);
const toon = (c, extra = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: RAMP, ...extra });

// ---------- character ----------
// Ink-silhouette hero: near-black cel body with a gold fresnel rim (Afro Samurai-style), Soldier rig with its own clips
const RIM = { value: 1.0 };
function inkMat(col) {
  const m = toon(col);
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uRim = RIM;
    sh.fragmentShader = 'uniform float uRim;\n' + sh.fragmentShader.replace('#include <opaque_fragment>',
      `vec3 nn = normal; float nl = length(nn); nn = nl > 1e-5 ? nn / nl : vec3(0., 0., 1.);
       float facing = clamp(dot(nn, normalize(vViewPosition + 1e-6)), 0., 1.);
       float side = smoothstep(-.1, .7, dot(nn, normalize(vec3(-.55, .75, -.35))));
       outgoingLight += vec3(1.0, .70, .28) * smoothstep(.72, .97, 1. - facing) * side * 1.25 * uRim;
       if (any(isnan(outgoingLight)) || any(isinf(outgoingLight))) outgoingLight = vec3(0.);
       outgoingLight = min(outgoingLight, vec3(40.));
       #include <opaque_fragment>`);
  };
  return m;
}
// Hero: David (Mixamo), one GLB per move, each carrying his skin. Ink silhouette + gold rim, scaled to 1.8 m.
const HERO = P.get('hero') || 'david';
const LD = (n) => new GLTFLoader().loadAsync(`./glb/${HERO}_${n}.glb`);
function makeHero(g) {
  const root = new THREE.Group();
  const body = SkeletonUtils.clone(g.scene);
  body.traverse((o) => {
    if (!o.isMesh) return;
    o.frustumCulled = false;
    o.material = inkMat(0x030304);
    o.material.userData.outlineParameters = { visible: false }; // ink silhouette needs no hull outline (it blew up on David's rig)
  });
  body.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(body); const h = box.max.y - box.min.y;
  body.scale.multiplyScalar(1.8 / h); body.position.y = -box.min.y * (1.8 / h);
  root.add(body);
  const mixer = new THREE.AnimationMixer(body);
  const clip = g.animations[0];
  return { root, mixer, clips: { walk: clip, idle: clip, main: clip } };
}
