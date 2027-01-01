// Cidade da Moeda: a praça, a padaria, a prefeitura com sacada, a casa da vizinha e o COFRINHO gigante no meio
// (porquinho de costas pra praça: a cara de óculos e bigode só aparece na virada). Painted-toon look from cartoon-3d-short: two-tone shading, black ink,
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


export const PIG = { x: 0, z: -11, slotY: 7.4 };   // cofrinho: virado pro norte (-z); a praça vê o rabo e o buraco da moeda

const pigFaceTex = () => canvasTex(512, 384, (g) => {
  g.fillStyle = "#f29bb4"; g.fillRect(0, 0, 512, 384);
  g.fillStyle = INK; g.strokeStyle = INK;
  [[170, 150], [342, 150]].forEach(([x, y]) => { g.beginPath(); g.ellipse(x, y, 22, 32, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#fff"; g.beginPath(); g.arc(x - 6, y - 12, 7, 0, Math.PI * 2); g.fill(); g.fillStyle = INK; });
  g.lineWidth = 16; [[170, 150], [342, 150]].forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 62, 0, Math.PI * 2); g.stroke(); });
  g.beginPath(); g.moveTo(232, 146); g.lineTo(280, 146); g.stroke();
  g.fillStyle = "#5a3a22"; g.lineWidth = 7;
  g.beginPath(); g.moveTo(256, 290); g.bezierCurveTo(216, 270, 160, 282, 140, 322); g.bezierCurveTo(182, 310, 220, 322, 256, 308);
  g.bezierCurveTo(292, 322, 330, 310, 372, 322); g.bezierCurveTo(352, 282, 296, 270, 256, 290); g.fill(); g.stroke();
});

export class World {
  root = new THREE.Group();
  sun: THREE.DirectionalLight;
  cast: Record<string, Char> = {};
  extras: Char[] = [];
  coins: THREE.Mesh[] = [];
  pig = new THREE.Group();
  placa = new THREE.Group();     // cartaz "BOM DIA" da vizinha
  pao = new THREE.Group();       // pão do padeiro
  podio = new THREE.Group();
  constructor() {
    const R = this.root;
    R.add(sky());
    R.add(new THREE.HemisphereLight("#cfe3ff", "#a08766", 0.45));            // v2: o resto da luz vem do ambiente (env map)
    this.sun = new THREE.DirectionalLight("#ffe2b8", 3.0);                   // sol de fim de tarde, quente, mais baixo
    this.sun.position.set(40, 38, 34); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    const sc = this.sun.shadow.camera; sc.left = -48; sc.right = 48; sc.top = 48; sc.bottom = -48; sc.near = 1; sc.far = 200;
    this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.03; this.sun.shadow.radius = 4;
    const fill = new THREE.DirectionalLight("#9fc4ff", 0.6); fill.position.set(-30, 20, -10); R.add(fill);   // contraluz frio (recorte)
    // nuvens (cartões macios no céu)
    const nuvemTex = canvasTex(512, 256, (g) => { for (let i = 0; i < 14; i++) { const x = 80 + Math.random() * 352, y = 110 + Math.random() * 60, r = 40 + Math.random() * 60;
      const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,255,0.95)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 512, 256); } });
    const nm = new THREE.SpriteMaterial({ map: nuvemTex, transparent: true, depthWrite: false, fog: false });
    [[-160, 120, -420, 180], [120, 150, -460, 220], [320, 110, -300, 160], [-340, 140, -200, 200], [0, 170, 380, 200], [260, 130, 300, 180]].forEach(([x, y, z, w]) => {
      const sp = new THREE.Sprite(nm); sp.position.set(x, y, z); sp.scale.set(w, w / 2, 1); R.add(sp); });
    R.add(this.sun); R.add(this.sun.target);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), pbr("PavingStones070", "#e6dccb", 110, 110, 1.3));
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; R.add(ground);

    // norte: prefeitura (com sacada e púlpito); oeste: padaria; leste: casa da vizinha
    building(R, { x: 0, z: -32, w: 16, h: 15, d: 12, wall: "#c98f6b", roof: "#4f5a7a", face: 0 }, ["PREFEITURA", "#2f3b5c", "#f6e7b8"]);
    box(R, 10, 0.5, 3, "#e9e0cc", 0, 7.2, -24.6, 0.05);                       // sacada
    for (let i = 0; i < 9; i++) box(R, 0.25, 1.4, 0.25, "#e9e0cc", -4.5 + i * 1.12, 8.1, -23.4, 0.03);
    box(R, 10, 0.25, 0.25, "#e9e0cc", 0, 8.85, -23.4, 0.03);
    box(this.podio, 1.6, 1.5, 1.0, "#6b3f2a", 0, 0, 0, 0.04); this.podio.position.set(0, 8.2, -23.9); R.add(this.podio);
    building(R, { x: -20, z: -12, w: 13, h: 10, d: 11, wall: "#e3d2a8", roof: "#b5523b", face: Math.PI / 2 }, ["PADARIA", "#f6ead0", "#8a3b22"]);
    const aw = box(R, 3, 0.3, 9, "#c0563f", -13.6, 6.6, -12, 0.05); aw.rotation.z = -0.35;
    box(R, 2.2, 1.6, 6, pbr("Wood049", "#c08a5a", 1, 2), -12.4, 0.8, -12, 0.04);   // balcão da padaria
    for (let i = 0; i < 5; i++) box(R, 0.9, 0.45, 0.5, "#c8873e", -12.4, 1.85, -14.2 + i * 1.1, 0.03);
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

    // ---- o COFRINHO gigante (porquinho rosa), virado pro norte
    const P = this.pig; P.position.set(PIG.x, 0, PIG.z); R.add(P);
    const rosa = "#f29bb4";
    box(P, 7, 5.6, 9, rosa, 0, 4.2, 0, 0.08);
    [[-2.4, -3.2], [2.4, -3.2], [-2.4, 3.2], [2.4, 3.2]].forEach(([x, z]) => box(P, 1.6, 1.5, 1.6, rosa, x, 0.75, z, 0.06));
    box(P, 1.6, 0.25, 0.5, INK, 0, 7.05, 0.5, false);                          // buraco da moeda
    const fm = new THREE.MeshBasicMaterial({ map: pigFaceTex() }), rm = toon(rosa);
    const cara = new THREE.Mesh(geo(7, 5.6, 0.1), [rm, rm, rm, rm, rm, fm]); cara.position.set(0, 4.2, -4.56); P.add(cara);
    box(P, 2.2, 1.3, 0.8, "#e9829f", 0, 3.95, -4.9, 0.05);                     // focinho (acima do bigode)
    box(P, 0.4, 0.5, 0.1, "#b5506d", -0.5, 3.95, -5.32, false); box(P, 0.4, 0.5, 0.1, "#b5506d", 0.5, 3.95, -5.32, false);
    [[-2.6, 1], [2.6, 1]].forEach(([x]) => { const o = box(P, 1.4, 1.4, 0.4, "#e9829f", x, 7.4, -3.4, 0.05); o.rotation.x = -0.4; });
    const rabo = box(P, 0.35, 0.35, 1.2, "#e9829f", 0, 5.4, 5.0, 0.04); rabo.rotation.x = 0.6;   // rabinho pra praça
    box(P, 7.8, 0.4, 9.8, "#cfc5b4", 0, 0.2, 0, 0.04);                          // pedestal

    // ---- elenco
    const L = (o: Partial<Look>): Look => ({ skin: "#e8b48f", shirt: "#7d8a99", pants: "#3d4352", hair: "#3b2a20", hat: "#a07c5b", ...o });
    const c = this.cast;
    c.hero = new Char(L({ skin: "#f2c19a", shirt: "#17a3a0", pants: "#6b7a3a", hair: "#5a3a22", hat: "#5a3a22", oculos: true, bigode: true }), 2);
    c.joca = new Char(L({ skin: "#b57a52", shirt: "#f08a24", pants: "#2f3a56", hair: "#151515", hairStyle: "messy", hat: "#3d8fd6" }), 2);
    c.padeiro = new Char(L({ skin: "#e9c09a", shirt: "#f4f1ea", pants: "#6b6f78", hair: "#6b5442", apron: "#ffffff", hat: "#fbfaf6", hat2: "#e9e4d8" }), 3);
    c.prefeito = new Char(L({ skin: "#d9a07c", shirt: "#6a3d8f", pants: "#2b2433", hair: "#9a9a9a", sash: "#e2b33c", hat: "#2b2433", hat2: "#3a3046" }), 3);
    c.vizinha = new Char(L({ skin: "#8d5a3b", shirt: "#e0506a", pants: "#3d4352", hair: "#151515", hairStyle: "pony", hat: "#e0506a" }), 1);
    c.ze = new Char(L({ skin: "#f1c6a6", shirt: "#c46b4b", pants: "#4b5563", hair: "#7a4a2a", hat: "#3a6b5a" }), 2);
    Object.values(c).forEach((ch) => R.add(ch.root));
    // cartaz BOM DIA (na mão da vizinha) e pão (na mão do padeiro)
    const pl = sign(this.placa, "BOM DIA", "#fdf6e3", "#c0392b", 2.6, 1.4, 0, 0.9, 0.2, 0, 96); pl.position.set(0, 0.9, 0.2);
    box(this.placa, 0.12, 1.6, 0.12, "#6b4a2b", 0, -0.2, 0, false);
    c.vizinha.prop.add(this.placa);
    box(this.pao, 1.2, 0.55, 0.7, "#c8873e", 0, 0, 0.4, 0.04); c.padeiro.prop.add(this.pao);
    // figurantes: gente calada, cada um com o seu jeito de não falar
    const r = rng(42);
    const shirts = ["#8a9bb0", "#b08a7a", "#7f9c86", "#a99a7a", "#9a86a8", "#c0a070", "#7a8fa0", "#b0907f"];
    const skins = ["#f1c6a6", "#d9a07c", "#8d5a3b", "#e8b48f", "#b57a52", "#f0d0b0"];
    const hats = ["#5a6e8c", "#8c5a5a", "#5a8c6e", "#8c7a5a", "#6e5a8c", "#4f7f86"];
    for (let i = 0; i < 12; i++) {
      const e = new Char(L({ skin: skins[i % 6], shirt: shirts[i % 8], pants: ["#3d4352", "#4a3f35", "#2f3a56"][i % 3], hair: ["#3b2a20", "#151515", "#7a4a2a", "#c9a35a"][i % 4], hairStyle: i % 3 === 0 ? "pony" : "short", hat: hats[i % 6] }), 2);
      e.root.userData.hat = r() < 0.5 ? 1 : 0; e.root.userData.seed = r() * 100;
      this.extras.push(e); R.add(e.root);
    }
    // moedas (pool): voam da boca de quem fala até o buraco do cofrinho
    const ouro = toon("#f5c542", 0.25);
    for (let i = 0; i < 40; i++) {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.12, 20), ouro);
      m.castShadow = true; ink(m, 0.84, 0.12, 0.84, 0.03); m.visible = false; this.coins.push(m); R.add(m);
    }
  }
}
