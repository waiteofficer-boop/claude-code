// Cidade da Chuva: quem reclama ganha uma nuvem com chuva em cima da cabeça. A praça, a loja, a prefeitura com sacada,
// a rua com o carro do motorista, uma fonte no meio. O "chapéu" pontudo do herói é um guarda-chuva fechado (abre na virada). Painted-toon look from cartoon-3d-short: two-tone shading, black ink,
// saturated sky gradient, fog = horizon colour.
import * as THREE from "three";
import { box, toon, sign, canvasTex, geo, ink, rng, INK } from "./kit";
import { Char, Look, HAT_H } from "./chars";
import { pbr } from "./tex";

export const SKY_TOP = "#2f73cf", SKY_HOR = "#f3d9b8";

const sky = () => {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(SKY_TOP) }, hor: { value: new THREE.Color(SKY_HOR) } },
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
    fragmentShader: "uniform vec3 top; uniform vec3 hor; varying vec3 vP; void main(){ float h = clamp(vP.y*1.6+0.02,0.0,1.0); gl_FragColor = vec4(mix(hor, top, pow(h,0.8)),1.0); }",
  });
  const s = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), m);
  s.renderOrder = -10;
  return s;
};

const cobbleTex = () => {
  const t = canvasTex(512, 512, (g) => {
    g.fillStyle = "#b9ab93"; g.fillRect(0, 0, 512, 512);
    const r = rng(7);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
      const ox = (y % 2) * 32, l = 200 + r() * 22;
      g.fillStyle = `rgb(${l},${l - 12},${l - 34})`;
      g.beginPath(); g.roundRect(x * 64 + ox + 4, y * 64 + 4, 56, 56, 12); g.fill();
    }
    g.strokeStyle = "rgba(60,50,40,0.55)"; g.lineWidth = 3;
    for (let y = 0; y < 8; y++) for (let x = 0; x < 9; x++) { g.beginPath(); g.roundRect(x * 64 + (y % 2) * 32 - 60 + 64, y * 64 + 4, 56, 56, 12); g.stroke(); }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 30);
  return t;
};

type B = { x: number; z: number; w: number; h: number; d: number; wall: string; roof: string; face: number };
const building = (root: THREE.Object3D, b: B, signText?: [string, string, string]) => {
  const g = new THREE.Group();
  g.position.set(b.x, 0, b.z); g.rotation.y = b.face;
  root.add(g);
  box(g, b.w, b.h, b.d, pbr("Concrete034", b.wall, b.w / 6, b.h / 6, 0.8), 0, b.h / 2, 0, 0.06);
  box(g, b.w + 0.3, 0.5, b.d + 0.3, "#e9e0cc", 0, b.h + 0.25, 0, 0.05); // cornice
  box(g, b.w + 0.2, 0.7, b.d + 0.2, "#8d8273", 0, 0.35, 0, 0.05); // plinth
  // low gable roof: triangle (depth x rise) extruded along the building width
  const rd = b.d + 0.6, rise = b.d * 0.32, rw = b.w + 0.6;
  const sh = new THREE.Shape(); sh.moveTo(-rd / 2, 0); sh.lineTo(rd / 2, 0); sh.lineTo(0, rise); sh.closePath();
  const rg = new THREE.ExtrudeGeometry(sh, { depth: rw, bevelEnabled: false }); rg.center();
  const roof = new THREE.Mesh(rg, pbr("RoofingTiles006", b.roof, 0.3, 0.3, 1.2));
  roof.rotation.y = Math.PI / 2; roof.position.set(0, b.h + 0.5 + rise / 2, 0); roof.castShadow = true;
  ink(roof, rd, rise, rw, 0.06);
  g.add(roof);
  const zf = b.d / 2 + 0.05;
  // windows: two upper rows, warm practical glow
  for (let row = 0; row < 2; row++) for (let i = 0; i < 3; i++) {
    const x = (i - 1) * (b.w / 3.2), y = b.h * (0.55 + row * 0.25);
    box(g, 1.6, 2.0, 0.2, "#efe6d2", x, y, zf, 0.04);
    box(g, 1.2, 1.6, 0.12, toon("#ffcf7a", 0.35), x, y, zf + 0.08, false);
    box(g, 0.12, 1.6, 0.14, "#efe6d2", x, y, zf + 0.12, false);
  }
  // door
  box(g, 2.2, 3.4, 0.3, pbr("Wood049", "#9a6a48", 1, 1.6), 0, 1.7 + 0.7, zf, 0.05);
  box(g, 2.8, 0.3, 0.6, "#d8ccb4", 0, 0.85, zf + 0.25, 0.04);
  if (signText) sign(g, signText[0], signText[1], signText[2], Math.min(b.w - 1.5, 8), 1.8, 0, b.h * 0.36 + 1.6, zf + 0.15);
  return g;
};

const tree = (root: THREE.Object3D, x: number, z: number, s = 1) => {
  box(root, 0.8 * s, 3 * s, 0.8 * s, "#7a5233", x, 1.5 * s, z, 0.05);
  box(root, 3.4 * s, 2.4 * s, 3.4 * s, "#5f9e3d", x, 3.8 * s, z, 0.06);
  box(root, 2.2 * s, 1.6 * s, 2.2 * s, "#6fb048", x, 5.6 * s, z, 0.06);
};
const lamp = (root: THREE.Object3D, x: number, z: number) => {
  box(root, 0.3, 6, 0.3, "#2f3540", x, 3, z, 0.04);
  box(root, 0.9, 1, 0.9, toon("#ffd98a", 0.6), x, 6.4, z, 0.05);
  box(root, 1.1, 0.25, 1.1, "#2f3540", x, 7.0, z, 0.04);
};
const bench = (root: THREE.Object3D, x: number, z: number, ry: number) => {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; root.add(g);
  box(g, 3.2, 0.25, 1, pbr("Wood049", "#c08a5a", 2, 1), 0, 1, 0, 0.04); box(g, 3.2, 0.8, 0.2, pbr("Wood049", "#c08a5a", 2, 1), 0, 1.6, -0.45, 0.04);
  box(g, 0.25, 1, 0.9, "#2f3540", -1.3, 0.5, 0, 0.03); box(g, 0.25, 1, 0.9, "#2f3540", 1.3, 0.5, 0, 0.03);
};



/** nuvem pessoal + chuva (pool de gotas) que segue a cabeça de quem reclama */
export class Chuva {
  g = new THREE.Group(); nuvem = new THREE.Group(); gotas: THREE.Mesh[] = []; cinza: THREE.MeshStandardMaterial;
  constructor(R: THREE.Object3D, raio = 1.6) {
    this.cinza = new THREE.MeshStandardMaterial({ color: "#f4f6fa", roughness: 0.9 });
    [[0, 0, 0, 2.0, 1.1, 1.6], [-1.0, -0.15, 0.2, 1.3, 0.9, 1.2], [1.0, -0.1, -0.1, 1.4, 0.95, 1.3], [0.3, 0.45, 0, 1.3, 0.8, 1.1], [-0.4, 0.1, -0.5, 1.2, 0.8, 1.0]]
      .forEach(([x, y, z, w, h, d]) => { const m = new THREE.Mesh(geo(w * raio / 1.6, h, d * raio / 1.6), this.cinza); m.position.set(x * raio / 1.6, y, z * raio / 1.6); m.castShadow = true; this.nuvem.add(m); });
    this.g.add(this.nuvem);
    const gm = new THREE.MeshStandardMaterial({ color: "#8fc3ff", roughness: 0.2, transparent: true, opacity: 0.8 });
    for (let i = 0; i < 70; i++) {
      const d = new THREE.Mesh(geo(0.05, 0.45, 0.05), gm);
      const a = (i * 2.399) % 6.283, r = raio * 0.9 * Math.sqrt(((i * 0.618) % 1));
      d.userData = { x: Math.cos(a) * r, z: Math.sin(a) * r, ph: (i * 0.37) % 1 };
      this.gotas.push(d); this.g.add(d);
    }
    this.g.visible = false; R.add(this.g);
  }
  /** pos: topo da cabeça (mundo); forca 0..1 (gotas e escuridão); altura da queda; nasce = fração de formação 0..1 */
  pose(f: number, pos: THREE.Vector3 | null, forca: number, queda = 3.2, nasce = 1) {
    if (!pos) { this.g.visible = false; return; }
    this.g.visible = true; this.g.position.set(pos.x, pos.y + queda, pos.z);
    const s = Math.max(0.05, nasce); this.nuvem.scale.set(s, s, s);
    const c = 0.96 - 0.62 * forca; this.cinza.color.setRGB(c, c * 1.01, c * 1.04);
    const n = Math.round(this.gotas.length * Math.min(1, forca) * (nasce >= 1 ? 1 : 0));
    this.gotas.forEach((d, i) => {
      d.visible = i < n; if (!d.visible) return;
      const u = ((f * 0.11 * (1 + forca)) + d.userData.ph) % 1;
      d.position.set(d.userData.x, -0.5 - u * (queda - 0.3), d.userData.z);
    });
  }
}

const listras = () => canvasTex(256, 64, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#ffd21f" : "#e0403a"; g.fillRect(i * 32, 0, 32, 64); } });

export class World {
  root = new THREE.Group();
  sun: THREE.DirectionalLight;
  cast: Record<string, Char> = {};
  extras: Char[] = [];
  chuvas: Record<string, Chuva> = {};
  guarda = new THREE.Group(); fechado = new THREE.Group(); aberto = new THREE.Group();
  enchente: THREE.Mesh; raio = new THREE.Group(); carro = new THREE.Group();
  constructor() {
    const R = this.root;
    R.add(sky());
    R.add(new THREE.HemisphereLight("#cfe3ff", "#a08766", 0.45));
    this.sun = new THREE.DirectionalLight("#ffe2b8", 3.0);
    this.sun.position.set(40, 38, 34); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    const sc = this.sun.shadow.camera; sc.left = -48; sc.right = 48; sc.top = 48; sc.bottom = -48; sc.near = 1; sc.far = 200;
    this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.03; this.sun.shadow.radius = 4;
    const fill = new THREE.DirectionalLight("#9fc4ff", 0.6); fill.position.set(-30, 20, -10); R.add(fill);
    R.add(this.sun); R.add(this.sun.target);
    const nuvemTex = canvasTex(512, 256, (g) => { let sd = 11; const rr = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 14; i++) { const x = 80 + rr() * 352, y = 110 + rr() * 60, r = 40 + rr() * 60;
      const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,255,0.95)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 512, 256); } });
    const nm = new THREE.SpriteMaterial({ map: nuvemTex, transparent: true, depthWrite: false, fog: false });
    [[-160, 120, -420, 180], [120, 150, -460, 220], [320, 110, -300, 160], [-340, 140, -200, 200], [0, 170, 380, 200], [260, 130, 300, 180]].forEach(([x, y, z, w]) => {
      const sp = new THREE.Sprite(nm); sp.position.set(x, y, z); sp.scale.set(w, w / 2, 1); R.add(sp); });
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), pbr("PavingStones070", "#e6dccb", 110, 110, 1.3));
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; R.add(ground);

    building(R, { x: 0, z: -32, w: 16, h: 15, d: 12, wall: "#c98f6b", roof: "#4f5a7a", face: 0 }, ["PREFEITURA", "#2f3b5c", "#f6e7b8"]);
    box(R, 10, 0.5, 3, "#e9e0cc", 0, 7.2, -24.6, 0.05);
    for (let i = 0; i < 9; i++) box(R, 0.25, 1.4, 0.25, "#e9e0cc", -4.5 + i * 1.12, 8.1, -23.4, 0.03);
    box(R, 10, 0.25, 0.25, "#e9e0cc", 0, 8.85, -23.4, 0.03);
    building(R, { x: -20, z: -12, w: 13, h: 10, d: 11, wall: "#e3d2a8", roof: "#b5523b", face: Math.PI / 2 }, ["LOJA", "#f6ead0", "#2f6b8a"]);
    const aw = box(R, 3, 0.3, 9, "#2f8ac0", -13.6, 6.6, -12, 0.05); aw.rotation.z = -0.35;
    box(R, 2.2, 1.6, 6, pbr("Wood049", "#c08a5a", 1, 2), -12.4, 0.8, -12, 0.04);
    for (let i = 0; i < 4; i++) box(R, 0.7, 0.7, 0.7, ["#e0506a", "#3fae5a", "#f5c542", "#6a3d8f"][i], -12.4, 1.95, -14 + i * 1.3, 0.03);
    building(R, { x: 20, z: -4, w: 11, h: 9, d: 10, wall: "#b9c7a7", roof: "#566a8c", face: -Math.PI / 2 });
    const walls = ["#e7c9a0", "#d9a98a", "#efe0bd", "#c7b48f", "#e6d2b5", "#9fb8c9"], roofs = ["#9c4a3a", "#566a8c", "#7a5a3c", "#a2573f"];
    for (let i = 0; i < 3; i++) {
      building(R, { x: -36, z: -24 + i * 15, w: 12, h: 9 + (i % 2) * 2.5, d: 10, wall: walls[i], roof: roofs[i % 4], face: Math.PI / 2 });
      building(R, { x: 36, z: -24 + i * 15, w: 12, h: 10 - (i % 2) * 2, d: 10, wall: walls[(i + 2) % 6], roof: roofs[(i + 1) % 4], face: -Math.PI / 2 });
    }
    for (let i = 0; i < 5; i++) building(R, { x: -28 + i * 14, z: 30, w: 13, h: 9 + (i % 3) * 1.8, d: 10, wall: walls[(i + 3) % 6], roof: roofs[(i + 2) % 4], face: Math.PI });
    for (let i = 0; i < 6; i++) building(R, { x: -40 + i * 16, z: -54, w: 14, h: 13 + (i % 3) * 3, d: 12, wall: walls[i % 6], roof: roofs[i % 4], face: 0 });
    [[-27, 8], [27, 14], [-12, 22], [12, 22], [-26, -30], [26, -30]].forEach(([x, z], i) => tree(R, x, z, 1 + (i % 2) * 0.2));
    [[-9, -4], [9, -4], [-9, 10], [9, 10]].forEach(([x, z]) => lamp(R, x, z));
    bench(R, -14, 6, Math.PI / 2); bench(R, 14, 8, -Math.PI / 2);
    // fonte no meio da praça
    box(R, 7, 1.0, 7, "#cfc5b4", 0, 0.5, -11, 0.05); box(R, 6, 0.3, 6, "#5aa7d8", 0, 1.05, -11, false); box(R, 1.2, 3.2, 1.2, "#cfc5b4", 0, 2.2, -11, 0.05); box(R, 2.4, 0.4, 2.4, "#cfc5b4", 0, 3.9, -11, 0.05);
    // rua leste com o carro conversível do motorista
    box(R, 10, 0.06, 60, "#4a4d55", 26, 0.03, 0, false);
    const C = this.carro; C.position.set(26, 0, 4); R.add(C);
    box(C, 2.4, 1.3, 4.6, "#d33a2c", 0, 1.05, 0, 0.05); box(C, 2.2, 0.6, 1.4, "#d33a2c", 0, 1.95, 1.2, 0.04);
    box(C, 2.2, 0.8, 0.12, "#bfe3ff", 0, 2.3, 0.6, 0.02);
    [[-1.2, -1.5], [1.2, -1.5], [-1.2, 1.5], [1.2, 1.5]].forEach(([x, z]) => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.4, 16), toon("#1d1d22")); w.rotation.z = Math.PI / 2; w.position.set(x, 0.55, z); w.castShadow = true; C.add(w); });
    // enchente (sobe na praça quando o prefeito reclama)
    this.enchente = new THREE.Mesh(new THREE.PlaneGeometry(90, 70), new THREE.MeshStandardMaterial({ color: "#3d8fd6", roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.82 }));
    this.enchente.rotation.x = -Math.PI / 2; this.enchente.position.set(0, -0.2, -6); this.enchente.visible = false; R.add(this.enchente);
    // raio: zigue-zague amarelo
    const rm = new THREE.MeshBasicMaterial({ color: "#fff27a" });
    [[0, 20, 0.5, 6, 0.3], [0.8, 14.5, -0.4, 5, -0.35], [0, 9.5, 0.3, 5, 0.3]].forEach(([x, y, z, h, rz]) => { const m = new THREE.Mesh(geo(0.35, h, 0.35), rm); m.position.set(x, y, z); m.rotation.z = rz; this.raio.add(m); });
    this.raio.visible = false; R.add(this.raio);

    const L = (o: Partial<Look>): Look => ({ skin: "#e8b48f", shirt: "#7d8a99", pants: "#3d4352", hair: "#3b2a20", hat: "#a07c5b", ...o });
    const c = this.cast;
    c.hero = new Char(L({ skin: "#f2c19a", shirt: "#17a3a0", pants: "#6b7a3a", hair: "#5a3a22", hat: "#5a3a22", oculos: true, bigode: true }), 2);
    c.joca = new Char(L({ skin: "#b57a52", shirt: "#f08a24", pants: "#2f3a56", hair: "#151515", hairStyle: "messy", hat: "#3d8fd6" }), 2);
    c.motorista = new Char(L({ skin: "#e9c09a", shirt: "#3d6fd6", pants: "#2f3a56", hair: "#6b5442", hat: "#2f3a56" }), 1);
    c.prefeito = new Char(L({ skin: "#d9a07c", shirt: "#6a3d8f", pants: "#2b2433", hair: "#9a9a9a", sash: "#e2b33c", hat: "#2b2433", hat2: "#3a3046" }), 3);
    c.dona = new Char(L({ skin: "#8d5a3b", shirt: "#e0506a", pants: "#3d4352", hair: "#151515", hairStyle: "pony", hat: "#e0506a" }), 1);
    c.ze = new Char(L({ skin: "#f1c6a6", shirt: "#c46b4b", pants: "#4b5563", hair: "#7a4a2a", hat: "#3a6b5a" }), 2);
    Object.values(c).forEach((ch) => R.add(ch.root));
    // o "chapéu" do herói: guarda-chuva fechado (cone listrado pontudo) que abre na virada
    const lm = new THREE.MeshStandardMaterial({ map: listras(), roughness: 0.45 });
    const cf = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.5, 16), lm); cf.position.y = 0.75; cf.castShadow = true; this.fechado.add(cf);
    box(this.fechado, 0.12, 0.35, 0.12, "#2b2433", 0, 1.62, 0, 0.02);
    const ca = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.0, 16, 1, true), lm); (ca.material as THREE.MeshStandardMaterial).side = THREE.DoubleSide; ca.position.y = 1.7; ca.castShadow = true; this.aberto.add(ca);
    box(this.aberto, 0.1, 1.9, 0.1, "#2b2433", 0, 0.95, 0, 0.02); box(this.aberto, 0.14, 0.3, 0.14, "#2b2433", 0, 2.35, 0, 0.02);
    this.guarda.add(this.fechado); this.guarda.add(this.aberto); this.aberto.visible = false;
    this.guarda.position.y = 1.42; c.hero.head.add(this.guarda);
    // nuvens pessoais
    for (const k of ["ze", "motorista", "dona", "prefeito", "hero", "joca"]) this.chuvas[k] = new Chuva(R, k === "prefeito" ? 2.6 : 1.6);
    // figurantes
    const r = rng(42);
    const shirts = ["#8a9bb0", "#b08a7a", "#7f9c86", "#a99a7a", "#9a86a8", "#c0a070", "#7a8fa0", "#b0907f"];
    const skins = ["#f1c6a6", "#d9a07c", "#8d5a3b", "#e8b48f", "#b57a52", "#f0d0b0"];
    const hats = ["#5a6e8c", "#8c5a5a", "#5a8c6e", "#8c7a5a", "#6e5a8c", "#4f7f86"];
    for (let i = 0; i < 12; i++) {
      const e = new Char(L({ skin: skins[i % 6], shirt: shirts[i % 8], pants: ["#3d4352", "#4a3f35", "#2f3a56"][i % 3], hair: ["#3b2a20", "#151515", "#7a4a2a", "#c9a35a"][i % 4], hairStyle: i % 3 === 0 ? "pony" : "short", hat: hats[i % 6] }), 2);
      e.root.userData.hat = r() < 0.5 ? 1 : 0; e.root.userData.seed = r() * 100;
      this.extras.push(e); R.add(e.root);
    }
  }
}
