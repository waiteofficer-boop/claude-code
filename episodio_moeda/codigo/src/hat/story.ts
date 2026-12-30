// "Cidade da Moeda": cada palavra custa uma moeda (que voa da boca de quem fala até o cofrinho gigante da praça).
// Menos pro herói (o Elad de blocos). Virada: o cofrinho tem óculos e bigode... o cofre da cidade é ele.
// A voz é o relógio: todo corte, moeda, adesivo e cara é ancorado numa palavra com W(linha, palavra).
import * as THREE from "three";
import words from "./words.json";
import { smooth, makeSticker, poseSticker, Sticker } from "./kit";
import { World, PIG } from "./world";
import { Char, Expr } from "./chars";

export const FPS = 30;
export const TOTAL = 1100;
const byLine: { w: string; s: number }[][] = [];
for (const w of words as { w: string; line: number; s: number }[]) (byLine[w.line] ||= []).push(w);
export const W = (l: number, i: number) => Math.round(byLine[l][i].s * FPS);
// pausas dos memes (o cartão do meme cobre a tela nesses trechos; a montagem põe por cima)
export const MEME: [number, number][] = [[341, 383], [641, 686], [889, 936]];

type V = [number, number, number];
type Key = { f: number; p: V; l: V; fov: number };
type Shot = { a: number; name: string; keys: Key[]; creep?: number };
const k = (f: number, p: V, l: V, fov: number): Key => ({ f, p, l, fov });

const H: V = [4, 0, 2];        // o herói na praça
const J: V = [9, 0, 1];        // Joca
const Z: V = [-3, 0, 4];       // Zé (o gancho: fala e paga)
const PAD: V = [-14, 0, -12];  // padeiro atrás do balcão
const VIZ: V = [13.6, 0, -4];  // vizinha na porta
const PREF: V = [0, 7.45, -25.2]; // prefeito na sacada
const HY = 4.6;                // altura do rosto

const lowA = (f: number, x: number): Key => k(f, [H[0] + x, 2.2, H[2] + 5.6], [H[0], 5.3, H[2]], 52);
export const SHOTS: Shot[] = [
  { a: 0, name: "gancho-ze", keys: [k(0, [Z[0] + 1.8, 5.4, Z[2] + 7.6], [Z[0] + 0.3, HY, Z[2]], 50), k(W(1, 0), [Z[0] + 1.2, 5.6, Z[2] + 6.4], [Z[0] + 0.2, HY + 0.3, Z[2]], 50)] },
  { a: W(1, 0) - 2, name: "heroi-menos", keys: [k(W(1, 0) - 2, [H[0] + 0.6, 5.6, H[2] + 7.6], [H[0], HY, H[2]], 50)], creep: 0.004 },
  { a: W(2, 0) - 1, name: "bla1", keys: [lowA(W(2, 0) - 1, 0.4)], creep: 0.006 },
  { a: W(2, 1) - 1, name: "bla2", keys: [lowA(W(2, 1) - 1, -1.8)], creep: 0.006 },
  { a: W(2, 2) - 1, name: "bla3", keys: [lowA(W(2, 2) - 1, 1.9)], creep: 0.006 },
  { a: W(3, 0) - 2, name: "padeiro", keys: [k(W(3, 0) - 2, [-7.0, 4.6, -15.8], [PAD[0] + 0.6, HY - 0.6, PAD[2] + 0.4], 52), k(W(4, 0) - 2, [-7.6, 4.8, -16.6], [PAD[0] + 0.6, HY - 0.4, PAD[2] + 0.4], 52)] },
  { a: W(4, 0) - 2, name: "vizinha", keys: [k(W(4, 0) - 2, [VIZ[0] - 8.6, 5.0, VIZ[2] + 3.6], [VIZ[0], HY - 0.2, VIZ[2] + 0.9], 56), k(W(5, 0) - 2, [VIZ[0] - 7.8, 5.2, VIZ[2] + 3.0], [VIZ[0], HY, VIZ[2] + 0.9], 56)] },
  { a: W(5, 0) - 2, name: "prefeito-largo", keys: [k(W(5, 0) - 2, [9, 10.5, -15], [0, 11.2, -25], 52), k(W(5, 9) - 2, [7, 11, -17], [0, 11.6, -25], 52)] },
  { a: W(5, 9) - 2, name: "prefeito-faliu", keys: [k(W(5, 9) - 2, [1.8, 12.2, -18.2], [0, 11.9, -25], 48)], creep: 0.004 },
  { a: 383, name: "heroi-de-graca", keys: [k(383, [H[0] + 2.4, 5.4, H[2] + 7.2], [H[0], HY, H[2]], 50)], creep: 0.003 },
  { a: W(7, 0) - 1, name: "bla4", keys: [lowA(W(7, 0) - 1, -1.2)], creep: 0.006 },
  { a: W(7, 1) - 1, name: "bla5", keys: [lowA(W(7, 1) - 1, 1.4)], creep: 0.006 },
  { a: W(7, 2) - 1, name: "bla6", keys: [lowA(W(7, 2) - 1, 0.0)], creep: 0.006 },
  { a: W(8, 0) - 2, name: "ots-joca", keys: [k(W(8, 0) - 2, [H[0] - 2.6, 6.2, H[2] + 3.8], [J[0], HY, J[2]], 48)], creep: 0.003 },
  { a: W(8, 4) - 2, name: "alfabeto", keys: [k(W(8, 4) - 2, [H[0] - 1.0, 5.4, H[2] + 7.0], [H[0], HY, H[2]], 50)], creep: 0.004 },
  { a: W(9, 0) - 2, name: "zero-moedas", keys: [k(W(9, 0) - 2, [H[0] - 1.8, 5.6, H[2] + 7.4], [H[0], HY + 0.2, H[2]], 50)], creep: 0.003 },
  { a: W(10, 0) - 2, name: "joca-grita", keys: [k(W(10, 0) - 2, [J[0] + 1.4, 5.0, J[2] + 7.0], [J[0], HY + 0.4, J[2]], 50), k(W(10, 9), [J[0] + 1.8, 5.6, J[2] + 8.6], [J[0], HY + 0.9, J[2]], 52)] },
  { a: 686, name: "joca-pergunta", keys: [k(686, [H[0] - 2.6, 6.2, H[2] + 3.8], [J[0], HY, J[2]], 48)], creep: 0.003 },
  { a: W(12, 0) - 2, name: "moeda-no-cofre", keys: [k(W(12, 0) - 2, [6, 9.5, -1], [0, 7.2, -10.5], 54), k(W(13, 0) - 2, [5, 13, -4], [0, 7.4, -11], 54)] },
  { a: W(13, 0) - 2, name: "revela-cara", keys: [k(W(13, 0) - 2, [11, 7.5, -9], [0, 5, -13], 54), k(W(13, 2), [6, 5.6, -22], [0, 4.8, -15.5], 52), k(W(14, 0) - 3, [1.2, 5.0, -21.5], [0, 4.6, -15.5], 50)] },
  { a: W(14, 0) - 2, name: "heroi-cofre", keys: [k(W(14, 0) - 2, [H[0] + 0.5, 5.6, H[2] + 8.2], [H[0], HY, H[2]], 50)], creep: 0.006 },
  { a: W(14, 5) - 1, name: "cara-cofre", keys: [k(W(14, 5) - 1, [0.8, 4.8, -23.5], [0, 4.4, -15.5], 50)], creep: 0.006 },
  { a: W(14, 6) - 1, name: "sou-eu", keys: [k(W(14, 6) - 1, [H[0] + 0.3, 5.3, H[2] + 6.2], [H[0], HY + 0.1, H[2]], 48)], creep: 0.006 },
  { a: 936, name: "cta", keys: [k(936, [H[0] + 0.3, 5.8, H[2] + 8.4], [H[0], HY + 0.4, H[2]], 52)], creep: 0.004 },
  { a: W(16, 0) - 2, name: "loop-ze", keys: [k(W(16, 0) - 2, [Z[0] + 1.8, 5.4, Z[2] + 7.6], [Z[0] + 0.3, HY, Z[2]], 50), k(TOTAL, [Z[0] + 1.0, 5.6, Z[2] + 6.0], [Z[0] + 0.2, HY + 0.3, Z[2]], 50)] },
];
const KICKS = [W(5, 10), W(9, 0), W(14, 6)];
export const FLASH_AT = W(14, 6) - 1;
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

// ---------------- direção ----------------
const faceTo = (c: Char, x: number, z: number) => { c.root.rotation.y = Math.atan2(x - c.root.position.x, z - c.root.position.z); };
const place = (c: Char, v: V, look?: [number, number]) => { c.root.position.set(v[0], v[1], v[2]); if (look) faceTo(c, look[0], look[1]); };
const talking = (f: number, wins: [number, number][]) => wins.some(([a, b]) => f >= a && f < b) && ((f >> 2) & 1) === 0;
const blinkAt = (f: number, seed: number) => ((f + Math.floor(seed * 37)) % 67) < 3;
const rest = (c: Char) => { c.armL.rotation.set(0, 0, 0); c.armR.rotation.set(0, 0, 0); c.head.rotation.set(0, 0, 0); c.hips.rotation.set(0, 0, 0); c.hips.position.y = 0; c.legL.rotation.set(0, 0, 0); c.legR.rotation.set(0, 0, 0); };
const breathe = (c: Char, f: number, seed: number) => { c.hips.position.y = Math.sin(f * 0.09 + seed) * 0.03; };

const EXTRAS: [number, number][] = [[-7, 7], [-9, 0], [17, 12], [-5, 13], [12, -9], [-12, 10], [-1, -3], [7, -4], [-10, -6], [15, 6], [-3, 16], [3, 16]];
const SLOT = new THREE.Vector3(PIG.x, PIG.slotY, PIG.z + 0.5);
type Voo = { f0: number; quem: string; n: number; gap: number };

export class Director {
  stickers: Sticker[] = [];
  voos: Voo[];
  constructor(public w: World) {
    const c = w.cast, R = w.root;
    const add = (s: Sticker) => { this.stickers.push(s); R.add(s.sprite); };
    const cab = (ch: Char, dy = 2.2) => () => ch.head.localToWorld(new THREE.Vector3(0, dy, 0));
    add(makeSticker("-1", "#ff5a4a", 1.0, W(0, 3), 20, cab(c.ze)));
    add(makeSticker("-1", "#ff5a4a", 1.0, W(0, 9), 20, cab(c.ze)));
    add(makeSticker("0", "#7cf08a", 1.2, W(2, 2), 22, cab(c.hero, 2.0)));
    add(makeSticker("-4", "#ff5a4a", 1.6, W(5, 8) + 2, 30, cab(c.prefeito, 2.4)));
    add(makeSticker("FALIU", "#ff5a4a", 1.2, W(5, 10), 26, new THREE.Vector3(0, 15.6, -24.6)));
    add(makeSticker("GRÁTIS", "#7cf08a", 1.0, W(6, 7), 26, cab(c.hero, 2.2)));
    add(makeSticker("???", "#ffd21f", 1.0, W(8, 3), 24, cab(c.joca, 2.1)));
    add(makeSticker("A B C", "#ffffff", 1.0, W(8, 6), 24, cab(c.hero, 2.1)));
    add(makeSticker("0", "#7cf08a", 1.8, W(9, 0), 34, cab(c.hero, 2.2)));
    add(makeSticker("-5", "#ff5a4a", 1.6, W(10, 9), 26, cab(c.joca, 2.4)));
    add(makeSticker("!!!", "#ffd21f", 1.0, W(14, 6), 30, cab(c.hero, 2.1)));
    add(makeSticker("MOEDA", "#ffd21f", 1.2, W(15, 1), 34, cab(c.hero, 2.4)));
    add(makeSticker("-1", "#ff5a4a", 1.0, W(16, 4), 20, cab(c.ze)));
    // moedas: voam da boca de quem fala até o buraco do cofrinho
    this.voos = [
      { f0: W(0, 3), quem: "ze", n: 1, gap: 0 }, { f0: W(0, 9), quem: "ze", n: 1, gap: 0 },
      { f0: W(5, 5), quem: "prefeito", n: 1, gap: 0 }, { f0: W(5, 6), quem: "prefeito", n: 1, gap: 0 },
      { f0: W(5, 7), quem: "prefeito", n: 1, gap: 0 }, { f0: W(5, 8), quem: "prefeito", n: 1, gap: 0 },
      { f0: W(10, 2), quem: "joca", n: 5, gap: 3 },
      { f0: 690, quem: "joca", n: 3, gap: 6 },
      { f0: W(12, 0) - 4, quem: "joca", n: 1, gap: 0 },
      { f0: W(16, 2), quem: "ze", n: 1, gap: 0 }, { f0: W(16, 6), quem: "ze", n: 1, gap: 0 }, { f0: W(16, 10), quem: "ze", n: 1, gap: 0 },
    ];
  }

  moedas(f: number) {
    const w = this.w; let k = 0;
    w.coins.forEach((m) => (m.visible = false));
    const DUR = 22;
    for (const v of this.voos) for (let i = 0; i < v.n; i++) {
      const t = f - (v.f0 + i * v.gap);
      const m = w.coins[k++ % w.coins.length];
      if (t < 0 || t > DUR) continue;
      const boca = w.cast[v.quem].head.localToWorld(new THREE.Vector3(0, 0.35, 0.8));
      const u = t / DUR, e = smooth(u);
      m.visible = true;
      m.position.set(boca.x + (SLOT.x - boca.x) * e + (i - v.n / 2) * 0.3 * Math.sin(u * Math.PI),
        boca.y + (SLOT.y - boca.y) * e + 5.5 * Math.sin(u * Math.PI), boca.z + (SLOT.z - boca.z) * e);
      m.rotation.set(t * 0.5, 0, t * 0.3);
      const s = u > 0.9 ? (1 - u) * 10 : 1; m.scale.set(s, s, s);
    }
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const w = this.w, c = w.cast, si = shotAt(f), shot = SHOTS[si].name;
    Object.values(c).forEach(rest); w.extras.forEach(rest);
    const ca = camAt(f);
    cam.position.set(...ca.p); cam.fov = ca.fov; cam.up.set(0, 1, 0); cam.lookAt(...ca.l);
    cam.rotateZ(ca.roll); cam.updateProjectionMatrix();

    // ---- herói (Elad de blocos)
    place(c.hero, H); c.hero.setHat(0);
    let he: Expr = "smug", ht: [number, number][] = [];
    if (shot.startsWith("bla")) { he = "grin"; ht = [[0, TOTAL]]; c.hero.armR.rotation.z = Math.PI * 0.7; c.hero.armL.rotation.z = -Math.PI * 0.7 * ((f >> 3) & 1); }
    if (shot === "heroi-de-graca") { he = "grin"; ht = [[W(6, 0), W(6, 7) + 8]]; c.hero.armR.rotation.x = -1.2; c.hero.armR.rotation.z = 0.3; }
    if (shot === "ots-joca" || shot === "joca-pergunta" || shot === "joca-grita") faceTo(c.hero, J[0], J[2]);
    if (shot === "alfabeto") { he = "proud"; ht = [[W(8, 4), W(8, 9) + 12]]; }
    if (shot === "zero-moedas") he = "smug";
    if (shot === "heroi-cofre") { he = "smug"; }
    if (shot === "sou-eu") { he = f >= W(14, 6) + 4 ? "wink" : "smug"; c.hero.armR.rotation.z = 0.6; }
    if (shot === "cta") { he = f >= W(15, 3) ? "wink" : "grin"; ht = [[W(15, 0), W(15, 2) + 6]]; c.hero.armL.rotation.z = -2.4; c.hero.armR.rotation.z = 2.4; }
    breathe(c.hero, f, 1);
    c.hero.setFace(he, talking(f, ht), he !== "wink" && blinkAt(f, 0.3));

    // ---- Zé (gancho e loop): fala e paga
    place(c.ze, Z); c.ze.root.rotation.y = 0.35; c.ze.setHat(1);
    c.ze.setFace(f >= W(0, 9) + 6 && f < W(16, 0) - 2 ? "worried" : "smile", talking(f, [[W(0, 0), W(0, 9) + 8], [W(16, 0), TOTAL]]), blinkAt(f, 0.7));
    c.ze.armR.rotation.x = talking(f, [[W(0, 0), W(0, 9)], [W(16, 0), TOTAL]]) ? -0.8 : -0.5;
    breathe(c.ze, f, 2);

    // ---- padeiro: vende só apontando
    place(c.padeiro, PAD); c.padeiro.root.rotation.y = Math.PI / 2; c.padeiro.setHat(3);
    c.padeiro.armL.rotation.x = -1.2; c.padeiro.armL.rotation.z = 0.25 + 0.15 * Math.sin(f * 0.3);   // aponta o pão com a outra mão
    c.padeiro.setFace("smile", false, blinkAt(f, 0.2)); breathe(c.padeiro, f, 3);

    // ---- vizinha: bom dia de cartaz
    place(c.vizinha, VIZ); c.vizinha.root.rotation.y = -Math.PI / 2; c.vizinha.setHat(0);
    c.vizinha.armR.rotation.x = -1.35 - 0.08 * Math.sin(f * 0.4); c.vizinha.armR.rotation.z = 0.35; c.vizinha.setFace("smile", false, blinkAt(f, 0.5)); breathe(c.vizinha, f, 4);

    // ---- prefeito na sacada: 4 palavras e faliu
    place(c.prefeito, PREF); c.prefeito.root.rotation.y = 0; c.prefeito.setHat(3);
    const faliu = f >= W(5, 10);
    c.prefeito.setFace(faliu ? "shocked" : "proud", talking(f, [[W(5, 5), W(5, 9)]]), !faliu && blinkAt(f, 0.4));
    if (!faliu) { c.prefeito.armR.rotation.z = Math.PI * 0.75; } else { c.prefeito.armL.rotation.z = -2.6; c.prefeito.armR.rotation.z = 2.6; c.prefeito.head.rotation.x = 0.2; }

    // ---- Joca
    place(c.joca, J, [H[0], H[2]]); c.joca.setHat(1);
    let je: Expr = "suspicious", jt: [number, number][] = [];
    if (shot === "zero-moedas") je = "shocked";
    if (shot === "joca-grita") { c.joca.root.rotation.y = 0.25; je = "grin"; jt = [[W(10, 0), W(10, 7)]]; c.joca.armR.rotation.z = 2.4; c.joca.armL.rotation.z = -2.4; if (f >= W(10, 8)) { je = "shocked"; } }
    if (shot === "joca-pergunta") { je = "worried"; jt = [[686, W(11, 7) + 6]]; c.joca.armR.rotation.x = -1.0; }
    if (shot === "ots-joca") { c.joca.armL.rotation.x = -1.1; c.joca.armR.rotation.x = -1.1; c.joca.armL.rotation.z = 0.6; c.joca.armR.rotation.z = -0.6; }
    if (si >= SHOTS.findIndex((s) => s.name === "sou-eu")) je = "shocked";
    c.joca.setFace(je, talking(f, jt), je !== "shocked" && blinkAt(f, 0.9)); breathe(c.joca, f, 5);

    // ---- figurantes: calados (boca fechada), olhando a praça
    w.extras.forEach((e, i) => {
      const s = e.root.userData.seed as number; const [x, z] = EXTRAS[i];
      place(e, [x, 0, z], [H[0], H[2] - 4]);
      if (i % 4 === 1) { const a = f * 0.012 + s; place(e, [x + Math.cos(a) * 1.0, 0, z + Math.sin(a) * 1.0]); e.root.rotation.y = -a + Math.PI;
        const sw = Math.sin(f * 0.25 + s) * 0.45; e.legL.rotation.x = sw; e.legR.rotation.x = -sw; e.armL.rotation.x = -sw * 0.7; e.armR.rotation.x = sw * 0.7; }
      if (i % 4 === 2) { e.armR.rotation.x = -2.2; e.armR.rotation.z = 0.5; }   // mão na boca: nem tosse
      let ee: Expr = i % 3 === 0 ? "bored" : i % 3 === 1 ? "neutral" : "smile";
      if (si >= SHOTS.findIndex((s) => s.name === "sou-eu") && si < SHOTS.length - 1) { ee = i % 2 ? "shocked" : "awe"; }
      e.setFace(ee, false, blinkAt(f, s)); e.setHat(e.root.userData.hat, 99, 0, f); breathe(e, f, s);
    });

    this.moedas(f);
    w.root.updateMatrixWorld(true);
    this.stickers.forEach((s) => poseSticker(s, f));
  }
}
