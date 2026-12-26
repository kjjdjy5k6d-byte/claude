import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { T } from "./zaman";

// Birim: metre. Daire kapısı z=0'da, dışarısı +z, ev içi -z. Banyo kapısı z=-5'te.
export type Sahne = { ciz: (t: number) => void };
const W = 1080, H = 1920;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const sinirla = (x: number) => Math.min(1, Math.max(0, x));
const yumusak = (t: number, a: number, b: number) => { const k = sinirla((t - a) / (b - a)); return k * k * (3 - 2 * k); };

// [zaman, kamera konumu, baktığı nokta]
const YOL: [number, number[], number[]][] = [
  [0, [0.02, 1.6, 1.3], [0.08, 1.33, 0]],
  [1.6, [0.05, 1.56, 1.02], [0.2, 1.16, 0]],
  [2.8, [0.05, 1.56, 1.0], [0.2, 1.16, 0]],
  [4.0, [0, 1.6, 1.0], [0, 1.4, -2]],
  [6.6, [0, 1.6, -0.75], [0.1, 1.3, -4]],
  [7.5, [0.02, 1.6, -0.95], [0.9, 1.25, -3.4]],
  [8.5, [0, 1.6, -1.05], [0.1, 1.3, -4]],
  [9.5, [-0.45, 1.58, -1.55], [-1.85, 1.08, -2.35]],
  [12.3, [-0.8, 1.52, -1.75], [-1.85, 1.05, -2.35]],
  [13.5, [0.25, 1.58, -1.75], [0.95, 0.85, -2.75]],
  [15.0, [0.62, 1.48, -2.05], [0.98, 0.88, -2.75]],
  [20.8, [0.66, 1.47, -2.08], [1.0, 0.95, -2.75]],
  [21.7, [0.45, 1.58, -2.2], [-0.55, 1.15, -5]],
  [25.6, [-0.1, 1.58, -2.95], [-0.55, 1.1, -5]],
  [27.0, [-0.18, 1.57, -3.15], [-0.42, 1.05, -5]],
  [28.6, [-0.12, 1.57, -2.95], [-0.5, 1.15, -5]],
  [32, [-0.05, 1.57, -2.8], [-0.5, 1.15, -5]],
];
const yolda = (t: number, i: 1 | 2) => {
  let n = YOL.findIndex((k) => k[0] > t); if (n < 1) n = n === 0 ? 1 : YOL.length - 1;
  const a = YOL[n - 1], b = YOL[n];
  return V(...(a[i] as [number, number, number])).lerp(V(...(b[i] as [number, number, number])), yumusak(t, a[0], b[0]));
};

export const sahneKur = (canvas: HTMLCanvasElement): Sahne => {
  const r = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  r.setSize(W, H, false);
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFShadowMap;
  r.outputColorSpace = THREE.LinearSRGBColorSpace; // renk dönüşümü son geçişte

  const s = new THREE.Scene();
  s.background = new THREE.Color("#08070c");
  const ton = new THREE.DataTexture(new Uint8Array([60, 135, 205, 255]), 4, 1, THREE.RedFormat);
  ton.minFilter = ton.magFilter = THREE.NearestFilter; ton.needsUpdate = true;
  const boya = (c: string, ek: Partial<THREE.MeshToonMaterialParameters> = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: ton, ...ek });
  const isikli = (c: string, g = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(g) });
  const ekle = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, p: THREE.Object3D = s) => {
    const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = !(m instanceof THREE.MeshBasicMaterial); p.add(o); return o;
  };
  const kutu = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, p?: THREE.Object3D) => ekle(new THREE.BoxGeometry(w, h, d), m, x, y, z, p);
  const sil = (a: number, b: number, h: number, m: THREE.Material, x: number, y: number, z: number, p?: THREE.Object3D) => ekle(new THREE.CylinderGeometry(a, b, h, 72), m, x, y, z, p);
  const doku = (w: number, h: number, f: (c: CanvasRenderingContext2D) => void) => {
    const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")!);
    const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; return x;
  };

  // --- Yüzeyler
  const parke = doku(1024, 1024, (c) => {
    for (let i = 0; i < 8; i++) for (let j = 0; j < 3; j++) {
      c.fillStyle = ["#7a4a2e", "#83522f", "#6f4229", "#8a5936"][(i * 5 + j * 3) % 4];
      c.fillRect(i * 128, j * 341 + (i % 2) * 170 - 170, 128, 341); c.fillRect(i * 128, 3 * 341 + (i % 2) * 170 - 170, 128, 341);
      c.strokeStyle = "#3a2018"; c.lineWidth = 4; c.strokeRect(i * 128, j * 341 + (i % 2) * 170 - 170, 128, 341);
    }
  });
  parke.wrapS = parke.wrapT = THREE.RepeatWrapping; parke.repeat.set(4, 5);
  const kagit = doku(512, 512, (c) => {
    c.fillStyle = "#47695f"; c.fillRect(0, 0, 512, 512); c.fillStyle = "#3d5c54";
    for (let i = 0; i < 4; i++) c.fillRect(i * 128, 0, 56, 512);
  });
  kagit.wrapS = kagit.wrapT = THREE.RepeatWrapping; kagit.repeat.set(3, 1);
  const duvar = boya("#ffffff", { map: kagit }), disDuvar = boya("#8c93a6"), lambri = boya("#5b3626");
  const kapiR = boya("#7d2f2b"), pervaz = boya("#e6d3ad"), pirinc = boya("#d9a441"), koyu = boya("#2a2330");

  // --- Apartman holü
  kutu(3, 0.1, 3, boya("#3a3e4e"), 0, -0.05, 1.5);
  kutu(3, 0.1, 3, disDuvar, 0, 2.75, 1.5);
  kutu(1.05, 2.8, 0.12, disDuvar, -1.0, 1.35, 0); kutu(1.05, 2.8, 0.12, disDuvar, 1.0, 1.35, 0); kutu(1, 0.65, 0.12, disDuvar, 0, 2.43, 0);
  kutu(0.1, 2.8, 3, disDuvar, -1.5, 1.35, 1.5); kutu(0.1, 2.8, 3, disDuvar, 1.5, 1.35, 1.5); kutu(3, 2.8, 0.1, disDuvar, 0, 1.35, 3);
  kutu(0.75, 0.03, 0.45, boya("#4c5a45"), 0, 0.015, 0.42);
  for (const z of [0.075, -0.075]) { kutu(0.08, 2.14, 0.05, pervaz, -0.49, 1.07, z); kutu(0.08, 2.14, 0.05, pervaz, 0.49, 1.07, z); kutu(1.06, 0.08, 0.05, pervaz, 0, 2.14, z); }

  // --- Daire kapısı (menteşe solda)
  const kapi = new THREE.Group(); kapi.position.set(-0.45, 0, 0); s.add(kapi);
  kutu(0.9, 2.1, 0.05, kapiR, 0.45, 1.05, 0, kapi);
  for (const [y, h] of [[1.62, 0.68], [0.5, 0.7]]) for (const x of [0.22, 0.66]) kutu(0.27, h, 0.04, boya("#8f3a34"), x, y, 0.025, kapi);
  const no = doku(256, 256, (c) => { c.fillStyle = "#d9a441"; c.fillRect(0, 0, 256, 256); c.fillStyle = "#2a1712"; c.font = "600 210px 'Barlow Condensed'"; c.textAlign = "center"; c.fillText("7", 128, 202); });
  ekle(new THREE.PlaneGeometry(0.13, 0.13), boya("#fff", { map: no }), 0.45, 1.72, 0.045, kapi);
  sil(0.014, 0.014, 0.02, koyu, 0.45, 1.56, 0.045, kapi).rotation.x = Math.PI / 2;
  kutu(0.055, 0.24, 0.012, pirinc, 0.83, 1.07, 0.034, kapi);
  const kilit = sil(0.017, 0.017, 0.02, koyu, 0.83, 1.13, 0.045, kapi); kilit.rotation.x = Math.PI / 2;
  const kol = ekle(new THREE.CapsuleGeometry(0.013, 0.11, 6, 12), pirinc, 0.775, 1.02, 0.075, kapi); kol.rotation.z = Math.PI / 2;

  // --- Ev
  kutu(4.6, 0.1, 5.2, boya("#ffffff", { map: parke }), 0, -0.05, -2.55);
  kutu(4.6, 0.1, 5.2, boya("#c9bda2"), 0, 2.65, -2.55);
  kutu(0.1, 2.7, 5, duvar, -2.2, 1.3, -2.5); kutu(0.1, 2.7, 5, duvar, 2.2, 1.3, -2.5);
  kutu(1.72, 2.7, 0.04, duvar, -1.36, 1.3, -0.08); kutu(1.72, 2.7, 0.04, duvar, 1.36, 1.3, -0.08);
  // banyo kapısı boşluğu: x -0.95..-0.15
  kutu(1.25, 2.7, 0.12, duvar, -1.575, 1.3, -5); kutu(2.35, 2.7, 0.12, duvar, 1.025, 1.3, -5); kutu(0.8, 0.65, 0.12, duvar, -0.55, 2.38, -5);
  kutu(1.25, 0.9, 0.03, lambri, -1.575, 0.45, -4.93); kutu(2.35, 0.9, 0.03, lambri, 1.025, 0.45, -4.93);
  kutu(0.03, 0.9, 5, lambri, 2.14, 0.45, -2.5);
  kutu(0.07, 2.1, 0.06, pervaz, -0.95, 1.05, -4.93); kutu(0.07, 2.1, 0.06, pervaz, -0.15, 1.05, -4.93); kutu(0.87, 0.07, 0.06, pervaz, -0.55, 2.1, -4.93);
  const banyo = new THREE.Group(); banyo.position.set(-0.93, 0, -5); s.add(banyo);
  const banyoR = boya("#c8b78f");
  kutu(0.76, 2.0, 0.045, banyoR, 0.38, 1.045, 0, banyo);
  kutu(0.5, 0.75, 0.05, boya("#b8a67d"), 0.36, 1.5, 0.022, banyo); kutu(0.5, 0.6, 0.05, boya("#b8a67d"), 0.36, 0.5, 0.022, banyo);
  kutu(0.05, 0.19, 0.012, pirinc, 0.69, 1.02, 0.03, banyo);
  const bKolu = new THREE.Group(); bKolu.position.set(0.69, 1.04, 0.07); banyo.add(bKolu);
  const bk = ekle(new THREE.CapsuleGeometry(0.014, 0.1, 6, 12), pirinc, -0.055, 0, 0, bKolu); bk.rotation.z = Math.PI / 2;
  // banyonun içi: aydınlık, buharlı
  const banyoIsik = isikli("#bfe3e6", 1.5);
  kutu(2.4, 2.6, 0.05, banyoIsik, -0.55, 1.3, -6.1);
  const yarik = ekle(new THREE.PlaneGeometry(0.78, 0.045), isikli("#d6f3f2", 1.7), -0.55, 0.023, -4.96);
  const golge = ekle(new THREE.PlaneGeometry(0.2, 0.05), isikli("#0a0c10"), -0.55, 0.024, -4.955);

  // Tezgâh, ocak, çaydanlık
  const dolap = boya("#d8c08a");
  kutu(0.62, 0.86, 2.0, dolap, -1.85, 0.43, -2.5); kutu(0.68, 0.05, 2.06, boya("#4b3a3d"), -1.83, 0.885, -2.5);
  for (let i = 0; i < 4; i++) { kutu(0.015, 0.62, 0.42, boya("#e4cf9c"), -1.535, 0.45, -3.23 + i * 0.49); kutu(0.02, 0.1, 0.015, pirinc, -1.52, 0.65, -3.08 + i * 0.49); }
  kutu(0.36, 0.55, 2.0, dolap, -1.97, 1.95, -2.5);
  for (let i = 0; i < 3; i++) kutu(0.015, 0.46, 0.6, boya("#e4cf9c"), -1.785, 1.95, -3.15 + i * 0.65);
  kutu(0.5, 0.03, 0.55, koyu, -1.83, 0.925, -2.35);
  const alev: THREE.Mesh[] = [];
  for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; const m = ekle(new THREE.ConeGeometry(0.012, 0.045, 8), isikli("#5cb8ff", 2), -1.83 + Math.cos(a) * 0.065, 0.965, -2.35 + Math.sin(a) * 0.065); alev.push(m); }
  const cay = new THREE.Group(); cay.position.set(-1.83, 0.99, -2.35); cay.rotation.y = 1.07; s.add(cay);
  const celik = boya("#b9c4cf"), celik2 = boya("#d5dde4");
  const profil = (p: number[][]) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), 36);
  const egriProfil = (p: number[][]) => new THREE.LatheGeometry(new THREE.SplineCurve(p.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(40), 64);
  ekle(egriProfil([[0.001, 0], [0.09, 0.002], [0.115, 0.035], [0.107, 0.085], [0.078, 0.12], [0.066, 0.127]]), celik, 0, 0, 0, cay);
  ekle(egriProfil([[0.062, 0.125], [0.078, 0.152], [0.07, 0.195], [0.045, 0.22], [0.001, 0.23]]), celik2, 0, 0, 0, cay);
  sil(0.07, 0.07, 0.006, koyu, 0, 0.128, 0, cay);
  ekle(new THREE.SphereGeometry(0.014, 16, 12), koyu, 0, 0.243, 0, cay);
  const agiz = (y: number, k: number) => { const o = ekle(new THREE.CylinderGeometry(0.009, 0.016, 0.11 * k, 14), y > 0.1 ? celik2 : celik, 0.12 * k + 0.012, y, 0, cay); o.rotation.z = -0.85; };
  agiz(0.085, 1); agiz(0.19, 0.75);
  const kulp = (y: number, k: number) => { const o = ekle(new THREE.TorusGeometry(0.045 * k, 0.009, 10, 24, Math.PI), koyu, -0.095 * k, y, 0, cay); o.rotation.z = Math.PI / 2; };
  kulp(0.065, 1); kulp(0.175, 0.75);
  const bardak = (x: number, z: number, y = 0.91) => {
    ekle(new THREE.CylinderGeometry(0.05, 0.045, 0.008, 24), boya("#f3ead6"), x, y + 0.004, z);
    ekle(profil([[0, 0.008], [0.022, 0.008], [0.026, 0.03], [0.02, 0.052], [0.028, 0.08], [0, 0.08]]), boya("#a83a17"), x, y, z);
  };
  bardak(-1.68, -1.9); bardak(-1.72, -1.72);
  const buharDoku = doku(128, 128, (c) => { const g = c.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
  const buhar = Array.from({ length: 12 }, () => { const o = new THREE.Sprite(new THREE.SpriteMaterial({ map: buharDoku, transparent: true, depthWrite: false, color: "#fff0d8" })); s.add(o); return o; });

  // Masa, sandalye, abajur, çerçeve
  const ahsap = boya("#8a5230");
  sil(0.55, 0.55, 0.04, ahsap, 1.15, 0.74, -2.85); sil(0.04, 0.05, 0.7, ahsap, 1.15, 0.37, -2.85); sil(0.25, 0.28, 0.04, ahsap, 1.15, 0.02, -2.85);
  ekle(new THREE.CylinderGeometry(0.4, 0.4, 0.006, 72), boya("#f0e4c8"), 1.15, 0.764, -2.85);
  const sand = new THREE.Group(); sand.position.set(1.55, 0, -3.65); sand.rotation.y = 0.5; s.add(sand);
  kutu(0.42, 0.04, 0.42, ahsap, 0, 0.45, 0, sand); for (const x of [-0.18, 0.18]) { kutu(0.04, 0.95, 0.04, ahsap, x, 0.475, -0.19, sand); kutu(0.04, 0.45, 0.04, ahsap, x, 0.225, 0.19, sand); }
  kutu(0.4, 0.1, 0.025, ahsap, 0, 0.9, -0.19, sand); kutu(0.4, 0.07, 0.025, ahsap, 0, 0.7, -0.19, sand);
  bardak(1.42, -2.7, 0.767);
  const tablo = (x: number, y: number, w: number, h: number, c: string) => { kutu(w, h, 0.03, boya("#c79a4b"), x, y, -4.92); kutu(w - 0.07, h - 0.07, 0.034, boya(c), x, y, -4.92); };
  tablo(0.55, 1.65, 0.42, 0.55, "#c4683f"); tablo(1.15, 1.75, 0.5, 0.36, "#2f5364"); tablo(1.7, 1.55, 0.3, 0.4, "#d8b35c");
  kutu(1.6, 0.012, 2.2, boya("#8c3a35"), 0.35, 0.006, -3.0); kutu(1.4, 0.014, 2.0, boya("#c9794b"), 0.35, 0.007, -3.0);
  // sarkıt
  sil(0.006, 0.006, 0.7, koyu, 0.55, 2.3, -2.7);
  ekle(new THREE.CylinderGeometry(0.07, 0.24, 0.2, 32, 1, true), boya("#d98b2b", { side: THREE.DoubleSide, emissive: "#8a4a10" }), 0.55, 1.98, -2.7);
  const ampul = ekle(new THREE.SphereGeometry(0.055, 20, 16), isikli("#ffe2a0", 2.4), 0.55, 1.93, -2.7);

  // --- Işık
  const ortam = new THREE.HemisphereLight("#ffd9a0", "#4a3550", 1.15); s.add(ortam);
  const ana = new THREE.PointLight("#ffca8a", 9, 14, 1.3); ana.position.set(0.55, 1.8, -2.7); ana.castShadow = true;
  ana.shadow.mapSize.set(1024, 1024); ana.shadow.bias = -0.004; ana.shadow.normalBias = 0.03; ana.shadow.radius = 2; s.add(ana);
  const hol = new THREE.PointLight("#9db8ff", 3.2, 5, 1.2); hol.position.set(0.5, 2.45, 1.7); s.add(hol);
  const banyoL = new THREE.PointLight("#bff4f5", 0, 6, 1.2); banyoL.position.set(-0.5, 1.7, -5.6); s.add(banyoL);
  const yerL = new THREE.PointLight("#bff4f5", 0.35, 1.6, 1.5); yerL.position.set(-0.55, 0.1, -4.8); s.add(yerL);

  // --- Eller (kameraya bağlı). Avuç -z yönüne uzanır, başparmak solda (sağ el).
  const kam = new THREE.PerspectiveCamera(78, W / H, 0.04, 30); s.add(kam);
  const tenDis = boya("#d99a72"), kumasDis = boya("#33475f"), mansetDis = boya("#26364a");
  const tenIc = boya("#8a5238"), kumasIc = boya("#1f2c3d"), mansetIc = boya("#172231");
  const elYap = (kivrim: number, ten: THREE.Material = tenDis, kumas: THREE.Material = kumasDis, manset: THREE.Material = mansetDis) => {
    const g = new THREE.Group();
    const avuc = ekle(new RoundedBoxGeometry(0.082, 0.034, 0.092, 5, 0.016), ten, 0, 0, 0, g); void avuc;
    const parmak = (x: number, boy: number, aci: number, y0: number, z0: number, yan = 0, kal = 0.0095) => {
      let p: THREE.Object3D = new THREE.Group(); p.position.set(x, y0, z0); p.rotation.order = "YXZ"; p.rotation.set(-aci * 0.5, yan, 0); g.add(p);
      for (const k of [0.45, 0.32, 0.26]) {
        const u = boy * k; const m = ekle(new THREE.CapsuleGeometry(kal, u, 6, 14), ten, 0, 0, -u / 2, p); m.rotation.x = Math.PI / 2;
        const n = new THREE.Group(); n.position.z = -u; n.rotation.x = -aci; p.add(n); p = n;
      }
    };
    [[-0.03, 0.078], [-0.01, 0.086], [0.011, 0.08], [0.031, 0.064]].forEach(([x, b], i) => parmak(x, b, kivrim + i * 0.06, 0.002, -0.042));
    parmak(-0.036, 0.068, 0.22, -0.006, 0.012, 0.55, 0.0115);
    const bilek = ekle(new THREE.CapsuleGeometry(0.026, 0.07, 8, 18), ten, 0, -0.001, 0.07, g); bilek.rotation.x = Math.PI / 2; bilek.scale.set(1.1, 1, 0.8);
    const m = sil(0.042, 0.045, 0.035, manset, 0, 0, 0.115, g); m.rotation.x = Math.PI / 2;
    const k = sil(0.044, 0.06, 0.42, kumas, 0, 0, 0.33, g); k.rotation.x = Math.PI / 2;
    return g;
  };
  // Anahtar tutan sağ el: dünya uzayında kilide gider
  const anahtarEl = new THREE.Group(); s.add(anahtarEl);
  const ae = elYap(1.05); ae.rotation.set(0.1, 0, 1.15); ae.position.set(0.012, -0.012, 0.125); anahtarEl.add(ae);
  const anahtar = new THREE.Group(); anahtarEl.add(anahtar);
  kutu(0.007, 0.012, 0.062, celik2, 0, 0, 0.005, anahtar); kutu(0.005, 0.016, 0.014, celik2, 0, -0.01, -0.016, anahtar);
  const bas = sil(0.02, 0.02, 0.006, pirinc, 0, 0, 0.048, anahtar); bas.rotation.z = Math.PI / 2;
  // Çerçeve + iki el: fotoğrafa bakma anı, kamera uzayında
  const cerceve = new THREE.Group(); s.add(cerceve);
  kutu(0.2, 0.26, 0.016, boya("#6b2f22"), 0, 0, 0, cerceve); kutu(0.172, 0.232, 0.018, boya("#f3e8cf"), 0, 0, 0.001, cerceve);
  const fotoHedef = new THREE.WebGLRenderTarget(720, 1000, { type: THREE.HalfFloatType, samples: 4 });
  ekle(new THREE.PlaneGeometry(0.148, 0.205), new THREE.MeshBasicMaterial({ map: fotoHedef.texture }), 0, 0, 0.0115, cerceve);
  const solEl = new THREE.Group(), sagEl = new THREE.Group();
  const se = elYap(0.55, tenIc, kumasIc, mansetIc), sg = elYap(0.55, tenIc, kumasIc, mansetIc); se.scale.x = -1; solEl.add(se); sagEl.add(sg); cerceve.add(solEl, sagEl);
  // Sol ve sağ el çerçeveyi yanlardan kavrar: parmaklar arkada, başparmak önde
  sagEl.position.set(0.118, -0.075, -0.012); sagEl.rotation.set(1.0, 0.5, 0.15);
  solEl.position.set(-0.118, -0.075, -0.012); solEl.rotation.set(1.0, -0.5, -0.15);

  // --- Fotoğrafın içi: aynı kapı, içeriden çekilmiş, eşikte duran siluet
  const kisi = new THREE.Group(); s.add(kisi);
  const palto = boya("#33475f"), pant = boya("#23222c");
  const govde = ekle(new RoundedBoxGeometry(0.42, 0.62, 0.22, 5, 0.08), palto, 0, 1.18, 0, kisi); void govde;
  for (const x of [-0.1, 0.1]) ekle(new THREE.CapsuleGeometry(0.07, 0.72, 6, 14), pant, x, 0.47, 0, kisi);
  for (const x of [-1, 1]) { const k = ekle(new THREE.CapsuleGeometry(0.052, 0.52, 6, 14), palto, x * 0.255, 1.13, 0.02, kisi); k.rotation.z = x * 0.12; ekle(new THREE.SphereGeometry(0.047, 14, 12), tenDis, x * 0.292, 0.83, 0.02, kisi); }
  sil(0.05, 0.055, 0.1, tenDis, 0, 1.52, 0, kisi); const kafa = ekle(new THREE.SphereGeometry(0.115, 24, 20), tenDis, 0, 1.65, 0, kisi); kafa.scale.y = 1.18;
  const sac = ekle(new THREE.SphereGeometry(0.124, 24, 20, 0, Math.PI * 2, 0, 1.45), boya("#1f1a1c"), 0, 1.675, 0.012, kisi); sac.scale.y = 1.12; sac.rotation.x = 0.25;
  kisi.position.set(0, 0, -0.25); kisi.rotation.y = Math.PI;
  kapi.rotation.y = 1.5; cerceve.visible = false; anahtarEl.visible = false;
  const fk = new THREE.PerspectiveCamera(40, 0.72, 0.1, 20); fk.position.set(-0.7, 1.75, -4.75); fk.lookAt(-0.02, 1.12, -0.3);
  const fotoIsik = new THREE.PointLight("#ffffff", 3.2, 9, 0.8); fotoIsik.position.copy(fk.position); s.add(fotoIsik);
  hol.intensity = 0.8; r.setRenderTarget(fotoHedef); r.render(s, fk); hol.intensity = 3.2; r.setRenderTarget(null);
  fotoIsik.intensity = 0; kisi.visible = false; cerceve.visible = true;

  // --- Son geçiş: mürekkep çizgisi + hafif balıkgözü + gren + kenar kararması
  const renk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  const norm = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  norm.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
  const nm = new THREE.MeshNormalMaterial();
  const u = { renk: { value: renk.texture }, norm: { value: norm.texture }, der: { value: norm.depthTexture }, t: { value: 0 }, bul: { value: new THREE.Vector2() }, poz: { value: 1 } };
  const gec = new THREE.ShaderMaterial({
    uniforms: u, depthTest: false,
    vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }",
    fragmentShader: `
      varying vec2 v; uniform sampler2D renk,norm,der; uniform float t,poz; uniform vec2 bul;
      const vec2 px=vec2(1./${W}.,1./${H}.);
      float d(vec2 p){ float z=texture2D(der,p).r*2.-1.; return 2.*.04*30./(30.04-z*(29.96)); }
      vec3 n(vec2 p){ return texture2D(norm,p).xyz*2.-1.; }
      float rnd(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      vec2 egri(vec2 p,float k){ vec2 q=p-.5; vec2 a=vec2(q.x*.5625,q.y); float r2=dot(a,a); return .5+q*(1.+k*r2)/(1.+k*.33); }
      vec3 srgb(vec3 c){ return mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(.0031308,c)); }
      void main(){
        vec2 p=egri(v,.42); vec2 yon=(v-.5);
        vec3 c; c.r=texture2D(renk,egri(v,.428)).r; c.g=texture2D(renk,p).g; c.b=texture2D(renk,egri(v,.412)).b;
        if(dot(bul,bul)>1e-7){ c=vec3(0.); for(int i=0;i<9;i++) c+=texture2D(renk,p+bul*(float(i)/8.-.5)).rgb; c/=9.; }
        float d0=d(p); float w=1.5; vec2 a=vec2(px.x*w,0.),b=vec2(0.,px.y*w);
        float lap=abs(d(p+a)+d(p-a)-2.*d0)+abs(d(p+b)+d(p-b)-2.*d0);
        float e1=smoothstep(.035,.09,lap/d0);
        float e2=smoothstep(.35,.9,length(n(p+a)-n(p-a))+length(n(p+b)-n(p-b)));
        float e=max(e1,e2)*(1.-smoothstep(5.5,8.,d0))*(1.-smoothstep(.002,.02,length(bul)));
        c=mix(c,vec3(.018,.01,.022),e*.88);
        c*=poz; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
        c=srgb(c);
        float vg=smoothstep(.95,.25,length(vec2(yon.x*.8,yon.y)));
        c*=mix(.42,1.,vg);
        c+=(rnd(floor(v*vec2(540.,960.))+floor(t*15.))-.5)*.045;
        gl_FragColor=vec4(c,1.);
      }`,
  });
  const ts = new THREE.Scene(); ts.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), gec)); const tk = new THREE.Camera();
  const saydam = [...buhar, golge, yarik];

  const kamKur = (t: number) => {
    const p = yolda(t, 1), h = yolda(t, 2);
    const hiz = yolda(t + 0.05, 1).distanceTo(yolda(t - 0.05, 1)) * 10;
    const adim = Math.min(1, hiz / 0.5);
    p.y += Math.sin(t * 1.9) * 0.006 + Math.abs(Math.sin(t * 5.6)) * 0.032 * adim;
    p.x += Math.sin(t * 5.6) * 0.012 * adim;
    const kork = yumusak(t, 25.6, 28.6);
    h.x += Math.sin(t * 0.9) * 0.012 + Math.sin(t * 23) * 0.004 * kork; h.y += Math.sin(t * 1.3 + 1) * 0.012 + Math.sin(t * 29) * 0.004 * kork;
    kam.position.copy(p); kam.up.set(Math.sin(t * 5.6) * 0.008 * adim + Math.sin(t * 0.7) * 0.006, 1, 0); kam.lookAt(h);
    kam.fov = 78 - 9 * yumusak(t, 25.6, 28.4); kam.updateProjectionMatrix(); kam.updateMatrixWorld(true);
  };

  const ciz = (t: number) => {
    // Hareket bulanıklığı için bakış farkı
    kamKur(t - 0.012); const q0 = V(0, 0, -1).applyQuaternion(kam.quaternion).multiplyScalar(5).add(kam.position);
    kamKur(t); const f = q0.project(kam); u.bul.value.set(f.x * 0.5, f.y * 0.5); if (u.bul.value.length() < 0.006) u.bul.value.set(0, 0);

    kapi.rotation.y = 1.5 * yumusak(t, T.kapiAc, T.kapiAc + 1.5);
    kol.rotation.x = 0;
    const cevir = yumusak(t, T.anahtarCevir, T.anahtarCevir + 0.45);
    const gir = yumusak(t, T.anahtarGir - 0.75, T.anahtarGir + 0.25), cik = yumusak(t, T.kapiAc - 0.1, T.kapiAc + 0.55);
    anahtarEl.visible = t < T.kapiAc + 0.7;
    anahtarEl.position.set(0.38, 1.13, 0.068).lerp(V(0.5, 0.95, 0.5), Math.max(1 - gir, cik));
    anahtarEl.rotation.set(0.22, 0.3, -1.35 * cevir * (1 - cik));

    // Çerçeve: masada durur, ele alınır, bırakılır
    const al = yumusak(t, T.fotoAl, T.fotoAl + 0.8) * (1 - yumusak(t, T.fotoBirak - 0.35, T.fotoBirak + 0.3));
    const yakin = yumusak(t, 17.4, 20.2);
    const mp = V(1.0, 0.895, -2.72), mq = new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.18, -0.35, 0));
    const ep = kam.localToWorld(V(0.004, 0.066 - 0.004 * yakin, -0.31 + 0.045 * yakin)), eq = kam.quaternion.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.04, 0.03, Math.sin(t * 1.4) * 0.012)));
    cerceve.position.copy(mp).lerp(ep, al); cerceve.quaternion.copy(mq).slerp(eq, al);
    solEl.visible = sagEl.visible = al > 0.02;
    const gel = 1 - yumusak(al, 0, 0.45); solEl.position.set(-0.118 - gel * 0.12, -0.075 - gel * 0.3, -0.012 + gel * 0.05); sagEl.position.set(0.118 + gel * 0.12, -0.075 - gel * 0.3, -0.012 + gel * 0.05);

    alev.forEach((m, i) => { m.scale.y = 0.85 + 0.3 * Math.sin(t * 19 + i * 2.1); });
    buhar.forEach((o, i) => { const k = (t * 0.32 + i / 12) % 1; o.position.set(-1.72 + Math.sin(k * 5 + i) * 0.035 * k + k * 0.05, 1.22 + k * 0.5, -2.29 + Math.cos(k * 4 + i * 2) * 0.03 * k); const b = 0.05 + k * 0.17; o.scale.set(b, b, 1); o.material.opacity = 0.34 * Math.sin(k * Math.PI); });

    // Banyo: ışık yarığında gezinen gölge, dönen kol, aralanan kapı
    const gx = t < 23.3 ? 1 : t < 24.7 ? 1 - 2 * yumusak(t, 23.3, 24.7) : -1 + 1.15 * yumusak(t, 25.8, 26.7);
    golge.position.x = -0.55 + gx * 0.5; golge.visible = Math.abs(gx) < 0.75;
    bKolu.rotation.z = 0.75 * yumusak(t, T.kolDon, T.kolDon + 0.7);
    const aral = yumusak(t, T.kapiAral, T.karanlik + 0.3); banyo.rotation.y = 0.62 * aral;
    banyoL.intensity = 5 * aral; yerL.intensity = 0.4 + 1.2 * aral;
    // Sarkıt: su kesilince titrer, sonra kısılır
    const titre = t > 25.6 && t < 27 ? (Math.sin(t * 61) * Math.sin(t * 37) > 0.1 ? 0.25 : 1) : 1;
    const guc = (t >= 27 ? 0.3 : 1) * titre;
    ana.intensity = 9 * guc; ortam.intensity = 0.35 + 0.8 * guc; (ampul.material as THREE.MeshBasicMaterial).color.set("#ffe2a0").multiplyScalar(0.3 + 2.1 * guc);
    u.t.value = t; u.poz.value = 0.82;

    r.setRenderTarget(renk); r.render(s, kam);
    const g = saydam.map((o) => o.visible); saydam.forEach((o) => { o.visible = false; });
    const oto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; s.overrideMaterial = nm;
    r.setRenderTarget(norm); r.render(s, kam);
    s.overrideMaterial = null; r.shadowMap.autoUpdate = oto; saydam.forEach((o, i) => { o.visible = g[i]; });
    r.setRenderTarget(null); r.render(ts, tk);
  };
  return { ciz };
};
