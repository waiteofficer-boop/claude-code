// "Cidade da Chuva": quem reclama ganha uma nuvem chovendo na cabeça. Menos o herói (o Elad de blocos)...
// porque o "chapéu" pontudo que ele nunca tira é um guarda-chuva fechado (abre na virada). A voz é o relógio: W(linha, palavra).
import * as THREE from "three";
import words from "./words.json";
import { smooth, makeSticker, poseSticker, Sticker } from "./kit";
import { World } from "./world";
import { Char, Expr } from "./chars";

export const FPS = 30;
export const TOTAL = 1215;
const byLine: { w: string; s: number }[][] = [];
for (const w of words as { w: string; line: number; s: number }[]) (byLine[w.line] ||= []).push(w);
export const W = (l: number, i: number) => Math.round(byLine[l][i].s * FPS);
export const MEME: [number, number][] = [[434, 475], [844, 886], [1003, 1045]];

type V = [number, number, number];
type Key = { f: number; p: V; l: V; fov: number };
type Shot = { a: number; name: string; keys: Key[]; creep?: number };
const k = (f: number, p: V, l: V, fov: number): Key => ({ f, p, l, fov });

const H: V = [4, 0, 2];
const J: V = [9, 0, 1];
const Z: V = [-3, 0, 4];
const DONA: V = [-14, 0, -12];
const MOT: V = [26, -1.0, 3.7];
const PREF: V = [0, 7.45, -25.2];
const HY = 4.6;

const lowA = (f: number, x: number): Key => k(f, [H[0] + x, 2.2, H[2] + 6.2], [H[0], 5.6, H[2]], 54);
export const SHOTS: Shot[] = [
  { a: 0, name: "gancho-ze", keys: [k(0, [Z[0] + 1.8, 6.4, Z[2] + 10.0], [Z[0] + 0.3, 5.6, Z[2]], 54), k(W(1, 0), [Z[0] + 1.2, 6.6, Z[2] + 9.0], [Z[0] + 0.2, 5.8, Z[2]], 54)] },
  { a: W(1, 0) - 2, name: "heroi-menos", keys: [k(W(1, 0) - 2, [H[0] + 0.6, 6.0, H[2] + 8.4], [H[0], HY + 0.6, H[2]], 50)], creep: 0.004 },
  { a: W(2, 0) - 1, name: "cal1", keys: [lowA(W(2, 0) - 1, 0.4)], creep: 0.006 },
  { a: W(2, 2) - 1, name: "cal2", keys: [lowA(W(2, 2) - 1, -1.8)], creep: 0.006 },
  { a: W(2, 4) - 1, name: "cal3", keys: [lowA(W(2, 4) - 1, 1.9)], creep: 0.006 },
  { a: W(3, 0) - 2, name: "motorista", keys: [k(W(3, 0) - 2, [19.6, 5.0, 13.5], [MOT[0], 4.0, MOT[2]], 52), k(W(4, 0) - 2, [20.4, 5.2, 12.2], [MOT[0], 4.3, MOT[2]], 52)] },
  { a: W(4, 0) - 2, name: "loja", keys: [k(W(4, 0) - 2, [-7.0, 5.2, -16.4], [DONA[0] + 0.6, HY + 1.0, DONA[2] + 0.4], 60), k(W(5, 0) - 2, [-7.6, 5.4, -17.0], [DONA[0] + 0.6, HY + 1.2, DONA[2] + 0.4], 60)] },
  { a: W(5, 0) - 2, name: "prefeito", keys: [k(W(5, 0) - 2, [9, 11, -14], [0, 12.2, -25], 54), k(W(5, 6) - 2, [7.5, 11.5, -16], [0, 12.6, -25], 54)] },
  { a: W(5, 6) - 2, name: "enchente", keys: [k(W(5, 6) - 2, [15, 13, 14], [0, 1.5, -8], 55), k(MEME[0][0], [13, 11, 12], [0, 1.5, -8], 55)] },
  { a: MEME[0][1], name: "heroi-reclama", keys: [k(MEME[0][1], [H[0] + 1.6, 7.4, H[2] + 10.5], [H[0], 6.0, H[2]], 54)], creep: 0.003 },
  { a: W(7, 0) - 1, name: "cal4", keys: [lowA(W(7, 0) - 1, -1.2)], creep: 0.006 },
  { a: W(7, 2) - 1, name: "cal5", keys: [lowA(W(7, 2) - 1, 1.4)], creep: 0.006 },
  { a: W(7, 4) - 1, name: "cal6", keys: [lowA(W(7, 4) - 1, 0.0)], creep: 0.006 },
  { a: W(8, 0) - 2, name: "ots-joca", keys: [k(W(8, 0) - 2, [H[0] - 2.6, 6.2, H[2] + 3.8], [J[0], HY, J[2]], 48)], creep: 0.003 },
  { a: W(8, 4) - 2, name: "segunda", keys: [k(W(8, 4) - 2, [H[0] - 1.0, 6.4, H[2] + 9.0], [H[0], 5.6, H[2]], 52)], creep: 0.004 },
  { a: W(9, 0) - 2, name: "nada1", keys: [k(W(9, 0) - 2, [H[0] + 2.5, 8.0, H[2] + 12.5], [H[0] + 1.5, 5.4, H[2]], 54)], creep: 0.004 },
  { a: W(10, 0) - 2, name: "internet", keys: [k(W(10, 0) - 2, [H[0] + 1.2, 6.4, H[2] + 9.0], [H[0], 5.6, H[2]], 52)], creep: 0.004 },
  { a: W(11, 0) - 2, name: "joca-reclama", keys: [k(W(11, 0) - 2, [J[0] + 1.4, 6.0, J[2] + 9.5], [J[0], 5.6, J[2]], 54)], creep: 0.003 },
  { a: MEME[1][1], name: "olhou-chapeu", keys: [k(MEME[1][1], [J[0] + 1.2, 5.0, J[2] + 2.2], [H[0], 6.5, H[2]], 48)], creep: 0.004 },
  { a: W(13, 0) - 2, name: "nunca-tiro", keys: [k(W(13, 0) - 2, [H[0] + 0.5, 6.6, H[2] + 5.6], [H[0], 6.0, H[2]], 46)], creep: 0.006 },
  { a: W(14, 0) - 2, name: "guarda-chuva", keys: [k(W(14, 0) - 2, [H[0] + 0.5, 6.8, H[2] + 11.0], [H[0], 6.2, H[2]], 54)], creep: 0.004 },
  { a: MEME[2][1], name: "cta", keys: [k(MEME[2][1], [H[0] + 0.3, 6.8, H[2] + 11.5], [H[0], 6.2, H[2]], 54)], creep: 0.004 },
  { a: W(16, 0) - 2, name: "loop-ze", keys: [k(W(16, 0) - 2, [Z[0] + 1.8, 6.4, Z[2] + 10.0], [Z[0] + 0.3, 5.6, Z[2]], 54), k(TOTAL, [Z[0] + 1.0, 6.6, Z[2] + 8.6], [Z[0] + 0.2, 5.8, Z[2]], 54)] },
];
const RAIO = W(11, 8);
const ABRE = W(14, 5);
const KICKS = [W(5, 8), RAIO, ABRE];
export const FLASHES = [RAIO - 1, ABRE - 1];
export const FLASH_AT = ABRE - 1;
export const shotAt = (f: number) => { let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1].a <= f) i++; return i; };

const lerp3 = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const camAt = (f: number) => {
  const s = SHOTS[shotAt(f)], K = s.keys;
  let p = K[0].p, l = K[0].l, fov = K[0].fov;
  for (let i = 0; i + 1 < K.length; i++) {
    if (f >= K[i].f) {
      const t = smooth((f - K[i].f) / Math.max(1, K[i + 1].f - K[i].f));
      p = lerp3(K[i].p, K[i + 1].p, t); l = lerp3(K[i].l, K[i + 1].l, t); fov = K[i].fov + (K[i + 1].fov - K[i].fov) * t;
    }
  }
  const c = (s.creep ?? 0.0012) * (f - s.a);
  p = lerp3(p, l, Math.min(0.35, c));
  let kick = 0;
  for (const kf of KICKS) { const d = f - kf; if (d >= 0 && d < 7) kick += (d % 2 ? -1 : 1) * (1 - d / 7) * 0.22; }
  return { p, l: [l[0] + kick, l[1] + kick * 0.6, l[2]] as V, fov, roll: kick * 0.04 };
};

const faceTo = (c: Char, x: number, z: number) => { c.root.rotation.y = Math.atan2(x - c.root.position.x, z - c.root.position.z); };
const place = (c: Char, v: V, look?: [number, number]) => { c.root.position.set(v[0], v[1], v[2]); if (look) faceTo(c, look[0], look[1]); };
const talking = (f: number, wins: [number, number][]) => wins.some(([a, b]) => f >= a && f < b) && ((f >> 2) & 1) === 0;
const blinkAt = (f: number, seed: number) => ((f + Math.floor(seed * 37)) % 67) < 3;
const rest = (c: Char) => { c.armL.rotation.set(0, 0, 0); c.armR.rotation.set(0, 0, 0); c.head.rotation.set(0, 0, 0); c.hips.rotation.set(0, 0, 0); c.hips.position.y = 0; c.legL.rotation.set(0, 0, 0); c.legR.rotation.set(0, 0, 0); };
const breathe = (c: Char, f: number, seed: number) => { c.hips.position.y = Math.sin(f * 0.09 + seed) * 0.03; };
const ramp = (f: number, a: number, d = 10) => Math.max(0, Math.min(1, (f - a) / d));
const topo = (c: Char, dy = 1.45) => c.head.localToWorld(new THREE.Vector3(0, dy, 0));

const EXTRAS: [number, number][] = [[-7, 7], [-9, 0], [17, 12], [-5, 13], [12, -9], [-12, 10], [-1, -3], [7, -4], [-10, -6], [15, 6], [-3, 16], [3, 16]];

export class Director {
  stickers: Sticker[] = [];
  constructor(public w: World) {
    const c = w.cast, R = w.root;
    const add = (s: Sticker) => { this.stickers.push(s); R.add(s.sprite); };
    const cab = (ch: Char, dy = 2.4) => () => ch.head.localToWorld(new THREE.Vector3(0, dy, 0));
    add(makeSticker("GAROA", "#8fc3ff", 1.1, W(3, 5), 28, new THREE.Vector3(MOT[0] - 2.5, 7.2, MOT[2] + 1)));
    add(makeSticker("TEMPESTADE", "#ff5a4a", 1.8, W(4, 7), 30, cab(c.dona, 2.8)));
    add(makeSticker("ENCHENTE", "#3d8fd6", 2.0, W(5, 8) + 2, 30, new THREE.Vector3(5, 7, -3)));
    add(makeSticker("SECO!", "#ffd21f", 1.1, W(6, 7), 26, cab(c.hero, 4.6)));
    add(makeSticker("???", "#ffd21f", 1.0, W(8, 3), 24, cab(c.joca, 2.1)));
    add(makeSticker("SEGUNDA", "#ff5a4a", 1.0, W(8, 8), 24, cab(c.hero, 4.6)));
    add(makeSticker("NADA", "#7cf08a", 1.4, W(9, 0), 28, cab(c.hero, 4.8)));
    add(makeSticker("1%", "#ff5a4a", 1.3, W(10, 1) + 3, 22, cab(c.hero, 4.6)));
    add(makeSticker("ZAP!", "#fff27a", 1.6, RAIO, 26, cab(c.joca, 3.0)));
    add(makeSticker("!!!", "#ffd21f", 1.0, ABRE, 26, cab(c.hero, 5.2)));
    add(makeSticker("CHUVA", "#8fc3ff", 1.3, W(15, 1), 34, cab(c.hero, 5.0)));
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const w = this.w, c = w.cast, si = shotAt(f), shot = SHOTS[si].name;
    Object.values(c).forEach(rest); w.extras.forEach(rest);
    const ca = camAt(f);
    cam.position.set(...ca.p); cam.fov = ca.fov; cam.up.set(0, 1, 0); cam.lookAt(...ca.l);
    cam.rotateZ(ca.roll); cam.updateProjectionMatrix();
    const ch = w.chuvas;

    // ---- herói: guarda-chuva fechado (parece chapéu) que abre em ABRE
    place(c.hero, H); c.hero.setHat(0);
    const ab = f - ABRE;
    w.fechado.visible = ab < 0; w.aberto.visible = ab >= 0;
    if (ab >= 0) { const s = ab < 6 ? [0.3, 0.7, 1.12, 1.15, 1.05, 1][ab] : 1; w.aberto.scale.set(s, 1, s); }
    let he: Expr = "smug", ht: [number, number][] = [];
    if (shot.startsWith("cal")) { he = "grin"; ht = [[0, TOTAL]]; c.hero.armR.rotation.z = 2.2 + 0.5 * Math.sin(f * 0.9); c.hero.armR.rotation.x = -0.4; }   // abanando o calor
    if (shot === "heroi-reclama") { he = "grin"; ht = [[W(6, 0), W(6, 5) + 8]]; c.hero.armR.rotation.x = -1.2; c.hero.armR.rotation.z = 0.3; }
    if (shot === "ots-joca" || shot === "olhou-chapeu" || shot === "joca-reclama") faceTo(c.hero, J[0], J[2]);
    if (shot === "segunda" || shot === "internet") { he = "proud"; ht = [[W(8, 4), W(8, 8) + 14], [W(10, 0), W(10, 2) + 10]]; }
    if (shot === "nada1") he = "smug";
    if (shot === "nunca-tiro") { he = "nervous"; }
    if (shot === "guarda-chuva") { he = f >= ABRE + 4 ? "wink" : "smug"; if (ab >= 0) { c.hero.armR.rotation.z = 0.5; } }
    if (shot === "cta") { he = f >= W(15, 3) ? "wink" : "grin"; ht = [[W(15, 0), W(15, 2) + 6]]; c.hero.armL.rotation.z = -2.4; }
    breathe(c.hero, f, 1);
    c.hero.setFace(he, talking(f, ht), he !== "wink" && blinkAt(f, 0.3));
    // nuvem do herói: aparece quando ele reclama; a chuva para no topo do "chapéu"
    const heroChove = (f >= W(6, 2) && f < W(12, 0)) || f >= W(14, 0);
    const alto = ab >= 0 ? topo(c.hero, 1.42 + 2.25) : topo(c.hero, 1.42 + 1.55);
    ch.hero.pose(f, heroChove && si >= 9 ? alto : null, ab >= 0 ? 1.0 : 0.7, 2.6, ramp(f, W(6, 2)));

    // ---- Zé (gancho e loop): reclama e chove
    place(c.ze, Z); c.ze.root.rotation.y = 0.35; c.ze.setHat(1);
    const zeFala: [number, number][] = [[W(0, 0), W(0, 12) + 8], [W(16, 0), TOTAL]];
    const zeA = si >= SHOTS.length - 1 ? W(16, 7) : W(0, 6), zeC = si >= SHOTS.length - 1 ? W(16, 11) : W(0, 9);
    c.ze.setFace(f >= zeC + 4 ? "worried" : "bored", talking(f, zeFala), blinkAt(f, 0.7));
    c.ze.armR.rotation.x = talking(f, zeFala) ? -0.9 : -0.5;
    ch.ze.pose(f, (si === 0 || si === SHOTS.length - 1) && f >= zeA ? topo(c.ze) : null, f >= zeC ? 0.65 : 0, 3.0, ramp(f, zeA));
    breathe(c.ze, f, 2);

    // ---- motorista no conversível: garoa
    place(c.motorista, MOT); c.motorista.root.rotation.y = 0; c.motorista.setHat(1);
    c.motorista.armL.rotation.x = -1.2; c.motorista.armR.rotation.x = -1.2;   // mãos no volante
    c.motorista.setFace(f >= W(3, 5) ? "worried" : "bored", talking(f, [[W(3, 2), W(3, 4) + 8]]), blinkAt(f, 0.4));
    ch.motorista.pose(f, shot === "motorista" && f >= W(3, 2) ? topo(c.motorista) : null, f >= W(3, 5) ? 0.25 : 0, 3.0, ramp(f, W(3, 2)));

    // ---- dona da loja: tempestade
    place(c.dona, DONA); c.dona.root.rotation.y = Math.PI / 2; c.dona.setHat(0);
    c.dona.armL.rotation.x = -1.3; c.dona.armL.rotation.z = 0.3;
    c.dona.setFace(f >= W(4, 7) ? "shocked" : "suspicious", talking(f, [[W(4, 4), W(4, 6) + 8]]), blinkAt(f, 0.5));
    ch.dona.pose(f, shot === "loja" && f >= W(4, 4) ? topo(c.dona) : null, f >= W(4, 7) ? 1.0 : 0, 3.0, ramp(f, W(4, 4)));

    // ---- prefeito: reclama da chuva e vira enchente
    place(c.prefeito, PREF); c.prefeito.root.rotation.y = 0; c.prefeito.setHat(3);
    const inund = f >= W(5, 8);
    c.prefeito.setFace(inund ? "shocked" : "suspicious", talking(f, [[W(5, 3), W(5, 6)]]), !inund && blinkAt(f, 0.4));
    if (inund) { c.prefeito.armL.rotation.z = -2.6; c.prefeito.armR.rotation.z = 2.6; } else c.prefeito.armR.rotation.z = Math.PI * 0.6;
    ch.prefeito.pose(f, (shot === "prefeito" || shot === "enchente") && f >= W(5, 3) ? topo(c.prefeito) : null, f >= W(5, 5) ? 0.9 : 0, 3.4, ramp(f, W(5, 3)));
    const eh = ramp(f, W(5, 7), 25);
    w.enchente.visible = shot === "enchente" && eh > 0; w.enchente.position.y = -0.2 + 1.6 * smooth(eh);

    // ---- Joca: testa o herói, reclama dele e leva um raio
    place(c.joca, J, [H[0], H[2]]); c.joca.setHat(1);
    let je: Expr = "suspicious", jt: [number, number][] = [];
    if (shot === "nada1") je = "shocked";
    if (shot === "joca-reclama") { c.joca.root.rotation.y = 0.2; je = f >= RAIO ? "shocked" : "grin"; jt = [[W(11, 2), W(11, 5) + 6]];
      if (f >= RAIO) { c.joca.armL.rotation.z = -2.7; c.joca.armR.rotation.z = 2.7; } else { c.joca.armR.rotation.x = -1.1; } }
    if (shot === "olhou-chapeu") { je = "awe"; c.joca.head.rotation.x = -0.35; }
    if (shot === "ots-joca") { c.joca.armL.rotation.x = -1.1; c.joca.armR.rotation.x = -1.1; c.joca.armL.rotation.z = 0.6; c.joca.armR.rotation.z = -0.6; }
    if (si >= SHOTS.findIndex((s) => s.name === "guarda-chuva")) je = "shocked";
    c.joca.setFace(je, talking(f, jt), je !== "shocked" && blinkAt(f, 0.9)); breathe(c.joca, f, 5);
    ch.joca.pose(f, shot === "joca-reclama" && f >= W(11, 2) ? topo(c.joca) : null, f >= W(11, 5) ? 1.0 : 0.3, 3.2, ramp(f, W(11, 2)));
    const zr = f - RAIO;
    w.raio.visible = shot === "joca-reclama" && zr >= 0 && zr < 7 && zr % 3 !== 2;
    if (w.raio.visible) { const p = topo(c.joca, 0.4); w.raio.position.set(p.x, p.y - 7.0, p.z); }

    // ---- figurantes (na enchente ficam com água pela canela)
    w.extras.forEach((e, i) => {
      const s = e.root.userData.seed as number; const [x, z] = EXTRAS[i];
      place(e, [x, 0, z], [H[0], H[2] - 4]);
      if (i % 4 === 1) { const a = f * 0.012 + s; place(e, [x + Math.cos(a) * 1.0, 0, z + Math.sin(a) * 1.0]); e.root.rotation.y = -a + Math.PI;
        const sw = Math.sin(f * 0.25 + s) * 0.45; e.legL.rotation.x = sw; e.legR.rotation.x = -sw; e.armL.rotation.x = -sw * 0.7; e.armR.rotation.x = sw * 0.7; }
      let ee: Expr = i % 3 === 0 ? "bored" : i % 3 === 1 ? "neutral" : "smile";
      if (shot === "enchente" && eh > 0.3) { ee = i % 2 ? "shocked" : "worried"; e.armL.rotation.z = -2.5; e.armR.rotation.z = 2.5; }
      if (si >= SHOTS.findIndex((s) => s.name === "guarda-chuva") && si < SHOTS.length - 1) ee = i % 2 ? "shocked" : "awe";
      e.setFace(ee, false, blinkAt(f, s)); e.setHat(e.root.userData.hat, 99, 0, f); breathe(e, f, s);
    });

    w.root.updateMatrixWorld(true);
    this.stickers.forEach((s) => poseSticker(s, f));
  }
}
