import {registerRoot, Composition, AbsoluteFill, useCurrentFrame, spring, interpolate, Easing, Audio, OffthreadVideo, Img, staticFile, Sequence} from 'remotion';
import React from 'react';
import '@fontsource/anton/400.css';
import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';
import LV from './trial-levels.json';
import ANT from './antony-list.json';

const FPS = 30;
const SKY = '#6CABDD';
const NAVY = '#13214a';
const YEL = '#ffe14d';
const GOLD = '#f4c542';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const sp = (f, d = 12, s = 200) => spring({frame: f, fps: FPS, config: {damping: d, stiffness: s}});
const FOTO = (k, t = 'close') => staticFile(`trial/photos/${k}_${t}.jpg`);
const GAME = (n) => staticFile(`trial/antony/${n}`);
// 10 fotos DIFERENTES, rosto sempre no mesmo ponto (match cut de verdade)
const BURST = [FOTO('r03'), FOTO('r01'), GAME('s1_224.jpg'), FOTO('r02'), FOTO('r07'), FOTO('r04'), GAME('s2_500.jpg'), FOTO('r06'), FOTO('r10'), GAME('s3_704.jpg')];
const CARDS = [FOTO('r01', 'mid'), FOTO('r02', 'mid'), FOTO('r04', 'close'), FOTO('r06', 'mid'), FOTO('r07', 'mid'), FOTO('r10', 'mid'), FOTO('r03', 'mid'), GAME('s2_524.jpg'), GAME('s3_680.jpg')];
const POLA = [FOTO('r03', 'mid'), FOTO('r07', 'close'), FOTO('r02', 'close'), FOTO('r10', 'close'), FOTO('r04', 'mid'), FOTO('r01', 'close')];
const antImg = (i) => staticFile(`trial/antony/${ANT[((i % ANT.length) + ANT.length) % ANT.length]}`);

const CAM = {
  c02: [1366, 768, 554, 312], c05: [1366, 768, 554, 312], c06: [1366, 768, 554, 312], c07: [1366, 768, 554, 312], c08: [1366, 768, 554, 312],
  c03: [0, 784, 526, 296], c04: [0, 784, 526, 296], c09: [0, 784, 526, 296], c23: [0, 784, 526, 296],
  c10: [0, 784, 526, 296], c16: [0, 784, 526, 296], c17: [0, 784, 526, 296], c22: [0, 784, 526, 296],
  c11: [1394, 784, 526, 296], c12: [1394, 784, 526, 296], c13: [1394, 784, 526, 296], c14: [1394, 784, 526, 296],
  c15: [1394, 0, 526, 296], c18: [1394, 0, 526, 296], c19: [1394, 0, 526, 296], c20: [1394, 0, 526, 296], c21: [1394, 0, 526, 296],
};

// ---------- abertura: começa no ápice ----------
// modos: match (rajada de fotos), hosts (apresentadores com texto atrás), panel (jogo + PiP), stickers (figurinhas), counter (número gigante)
const EDL = [
  {c: 'c23', a: 6.2, b: 8.2, mode: 'match'},
  {c: 'c01', a: 1.05, b: 5.95, mode: 'hosts'},
  {c: 'c02', a: 2.85, b: 5.75, mode: 'panel', fx: [['s', 3.05, 'scratch', 0.55], ['t', 3.45, 'HAALAND 👋'], ['z', 3.0, 1.35, 22, 45, 2.7], ['s', 5.1, 'boom', 0.5], ['t', 5.1, 'SOLD ON A FREE 💀', 'y'], ['r', 5.05, 0.75]]},
  {c: 'c03', a: 1.4, b: 4.95, mode: 'stickers'},
  {c: 'c04', a: 1.6, b: 4.35, mode: 'panel', fx: [['timeline', 1.9]]},
  {card: 'SEASON 1'},
  {c: 'c05', a: 3.85, b: 7.0, mode: 'panel', fx: [['z', 4.0, 1.4, 30, 30, 1.6], ['t', 4.35, '2ND 😐'], ['t', 5.6, 'ARSENAL BACK TO BACK']]},
  {c: 'c06', a: 1.1, b: 3.55, mode: 'panel', fx: [['s', 2.2, 'boom', 0.55], ['t', 2.25, 'SUNDERLAND?! 😳', 'y'], ['r', 2.45, 1.05]]},
  {c: 'c08', a: 4.85, b: 7.4, mode: 'panel', fx: [['t', 5.3, 'MOST IMPORTANTLY…'], ['lb', 6.3, 1.1], ['z', 6.3, 1.35, 50, 50, 1.1], ['d', 6.2], ['t', 6.55, 'HOW DID ANTONY DO? 👀', 'y']]},
  {c: 'c09', a: 1.0, b: 5.2, mode: 'counter', n: 25, goalT: 2.02, gamesT: 3.16, games: 50, bg: 'ai4', seed: 7},
  // ---------- fim da season 1
  {c: 'c10', a: 1.2, b: 4.3, mode: 'panel', fx: [['t', 2.04, '+1 ASSIST 🅰️'], ['card', 3.16, 81, 83, 'r07']]},
  {c: 'c10', a: 4.7, b: 6.4, mode: 'panel', fx: [['t', 5.0, 'SEASON 2… 👀']]},
  {card: 'SEASON 2'},
  {c: 'c11', a: 2.4, b: 5.75, mode: 'panel', fx: [['z', 4.6, 1.3, 50, 40, 1.15], ['t', 5.1, 'IT HAPPENED AGAIN 😩', 'y'], ['s', 5.1, 'scratch', 0.45]]},
  {c: 'c11', a: 5.8, b: 10.3, mode: 'panel', fx: [['z', 6.6, 1.4, 35, 30, 1.8], ['t', 6.84, '2ND… AGAIN 🥈'], ['s', 8.72, 'boom', 0.5], ['t', 8.72, 'UNITED WIN THE LEAGUE 💀', 'y'], ['r', 8.85, 1.3]]},
  {c: 'c12', a: 2.4, b: 4.9, mode: 'panel', fx: [['z', 2.6, 1.3, 50, 50, 2.2], ['t', 2.78, 'BOTTLED THE FA CUP 🍾', 'y'], ['s', 2.78, 'trombone', 0.4]]},
  {c: 'c13', a: 3.9, b: 7.45, mode: 'panel', fx: [['t', 3.98, 'NOT A GOOD SEASON 😬'], ['s', 6.95, 'boom', 0.5], ['t', 7.0, 'CARABAO → UNITED 🤡', 'y']]},
  {c: 'c14', a: 1.7, b: 5.0, mode: 'panel', fx: [['t', 2.0, 'NOWHERE TO BE SEEN 👻'], ['z', 4.2, 1.35, 50, 45, 0.8], ['t', 4.32, 'PSG WIN IT 🏆', 'y']]},
  {c: 'c15', a: 0.75, b: 4.5, mode: 'panel', fx: [['t', 1.1, 'NOT IMPORTANT 🤷'], ['d', 2.9], ['lb', 3.0, 1.5], ['z', 3.0, 1.3, 50, 50, 1.5], ['t', 3.36, 'HOW MANY GOALS? 👀', 'y']]},
  {c: 'c16', a: 1.4, b: 7.4, mode: 'counter', n: 26, goalT: 3.38, gamesT: 4.64, games: 59, bg: 'ai1', seed: 21, pre: [1.62, 'IMPROVEMENT 📈'], fx: [['card', 6.2, 83, 86, 'r04', 1460]]},
  {c: 'c17', a: 1.8, b: 4.0, mode: 'panel', fx: [['t', 2.32, '51 GOALS IN 109 GAMES 🔥', 'y']]},
  {c: 'c17', a: 4.6, b: 6.3, mode: 'panel', fx: [['t', 5.5, 'FINAL SEASON… 😮‍💨']]},
  {card: 'SEASON 3'},
  {c: 'c18', a: 1.3, b: 3.35, mode: 'panel', fx: [['t', 2.16, 'THIRD & FINAL SEASON']]},
  {c: 'c18', a: 4.3, b: 7.1, mode: 'panel', fx: [['ai', 4.35, 'ai2', 2.7, 'TROPHIES? 🏆'], ['t', 5.4, 'IF ANY 😂', 'y']]},
  {c: 'c18', a: 8.9, b: 13.5, mode: 'panel', fx: [['t', 9.14, 'AGAIN?! 😭', 'y'], ['ai', 10.9, 'ai3', 1.45, '3 IN A ROW: 2ND 🥈'], ['s', 10.9, 'trombone', 0.35], ['t', 12.4, 'CHELSEA WIN THE PREM']]},
  {c: 'c19', a: 2.2, b: 7.0, mode: 'panel', fx: [['ai', 3.05, 'ai2', 1.5, 'FIRST TROPHY!! 🏆', 1], ['s', 3.1, 'cheer', 0.45], ['s', 3.1, 'boom', 0.5], ['t', 4.54, 'BEAT LIVERPOOL 🔥'], ['t', 6.18, 'FA CUP ✅', 'y']]},
  {c: 'c20', a: 1.4, b: 4.4, mode: 'panel', fx: [['t', 1.48, 'CARABAO CUP…'], ['s', 2.84, 'scratch', 0.45], ['t', 2.84, 'LIVERPOOL REVENGE 😤', 'y'], ['r', 3.45, 0.95]]},
  {c: 'c21', a: 2.6, b: 5.85, mode: 'panel', fx: [['t', 2.8, 'PSG BACK TO BACK 🏆🏆'], ['t', 4.08, 'LIKE REAL LIFE 😂', 'y']]},
  {c: 'c21', a: 6.1, b: 10.9, mode: 'panel', fx: [['t', 6.36, "NOT WHY WE'RE HERE"], ['d', 8.8], ['lb', 9.0, 1.9], ['z', 9.2, 1.35, 50, 50, 1.7], ['t', 9.62, 'HOW MANY GOALS?! 👀', 'y']]},
  {c: 'c22', a: 1.6, b: 7.1, mode: 'counter', n: 31, goalT: 3.88, gamesT: 5.36, games: 53, bg: 'ai4', seed: 33, pre: [2.86, 'BEST SEASON 🔥'], post: [6.42, 'ACTUALLY PRETTY GOOD 👏']},
  {c: 'c23', a: 1.6, b: 3.4, mode: 'panel', fx: [['card', 2.6, 86, 88, 'r03']]},
  {c: 'c23', a: 4.0, b: 6.3, mode: 'panel', fx: [['z', 4.3, 1.3, 50, 50, 2.0], ['t', 4.36, 'ONLY 1 TROPHY IN 3 SEASONS 🤡', 'y'], ['s', 4.9, 'trombone', 0.35]]},
  {c: 'c23', a: 6.85, b: 11.2, mode: 'final'},
  {c: 'c24', a: 0.7, b: 5.4, mode: 'hosts'},
];
const CARD = 26;
let acc = 0;
const PIECES = EDL.map((p, i) => {
  const dur = p.card ? CARD : Math.round((p.b - p.a) * FPS);
  const q = {...p, i, from: acc, dur};
  acc += dur;
  return q;
});
const DUR = acc;
const at = (p, t) => p.from + Math.round((t - (p.a ?? 0)) * FPS);
const EVENTS = PIECES.flatMap((p) => (p.fx || []).map((e) => ({p, e, f: at(p, e[1])})));
const P = (c, k = 0) => PIECES.filter((p) => p.c === c)[k];
const pieceAt = (f) => PIECES.find((p) => f >= p.from && f < p.from + p.dur) || PIECES[PIECES.length - 1];
const levelAt = (f) => {
  const p = pieceAt(f);
  if (!p.c) return 0;
  const arr = LV[p.c] || [];
  return arr[Math.min(arr.length - 1, Math.max(0, Math.round(p.a * FPS + (f - p.from))))] || 0;
};
const GOAL25 = at(P('c09'), 2.02);
const COUNTERS = PIECES.filter((p) => p.mode === 'counter');
let tot = 0;
const TRACK = COUNTERS.map((p) => { const k = {f: at(p, p.goalT), from: tot, to: tot + p.n}; tot += p.n; return k; });
const FIN = PIECES.find((p) => p.mode === 'final');
const BOOMS = [...PIECES.filter((p) => p.card).map((p) => p.from + 4), P('c01').from, at(P('c03'), 3.95), ...TRACK.map((t) => t.f), at(FIN, 8.26), ...EVENTS.filter((x) => x.e[0] === 's' && x.e[2] === 'boom').map((x) => x.f), ...EVENTS.filter((x) => x.e[0] === 'ai').map((x) => x.f)];

// ---------- fundo vivo ----------
const LiveBg = ({f}) => (
  <AbsoluteFill style={{background: `radial-gradient(circle at ${50 + Math.sin(f / 70) * 20}% ${40 + Math.cos(f / 90) * 15}%, #8fc4ec 0%, ${SKY} 35%, #2f5f9e 75%, ${NAVY} 100%)`}}>
    <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(-45deg, rgba(255,255,255,.07) 0 60px, transparent 60px 140px)', backgroundPosition: `${(f * 3) % 198}px 0`}} />
  </AbsoluteFill>
);
const Outline = 'drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 24px 34px rgba(0,0,0,.45))';
const Txt = ({children, size = 130, color = '#fff', rot = -3, p = 1, stroke = 11}) => (
  <span style={{display: 'inline-block', fontFamily: 'Anton, sans-serif', fontSize: size, color, WebkitTextStroke: `${stroke}px #000`, paintOrder: 'stroke fill', textShadow: '0 11px 0 rgba(0,0,0,.6)', transform: `scale(${0.3 + 0.7 * p}) rotate(${(1 - p) * -16 + rot}deg)`, whiteSpace: 'nowrap'}}>{children}</span>
);

// ---------- 1. MATCH CUT: rajada de fotos centralizadas (0,2 s cada) ----------
const MC = 6; // quadros por foto
const MatchCut = ({p, f}) => {
  const local = f - p.from;
  const k = Math.floor(local / MC);
  const src = BURST[k % BURST.length];
  const inCut = local % MC;
  const grade = ['none', 'none', 'grayscale(1) contrast(1.4)', 'none', 'sepia(1) hue-rotate(160deg) saturate(2.4) contrast(1.1)'][k % 5];
  const z = 1.0 + (k % 2 ? 0.1 : 0.0) + inCut * 0.012;
  const spin = local < p.dur - 8 ? 10 + ((Math.floor(local / 2) * 37) % 90) : null;
  const end = sp(local - (p.dur - 8), 9, 240);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{filter: `blur(30px) ${grade}`, transform: 'scale(1.3)', opacity: 0.6}}><Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <Img src={src} style={{height: 1080, width: 1080, objectFit: 'cover', filter: grade, transform: `scale(${z})`, border: '10px solid #fff', boxShadow: '0 0 80px rgba(0,0,0,.6)'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: '#fff', opacity: inCut < 2 ? 0.55 - inCut * 0.25 : 0}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,.65) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center'}}><Txt size={86} rot={-2}>AND HE FINISHES WITH…</Txt></div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 60, textAlign: 'center'}}>
        {spin !== null ? <Txt size={300} color={YEL} rot={0} stroke={16}>{spin}</Txt> : <Txt size={300} color={YEL} p={end} rot={-4} stroke={16}>??</Txt>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- 2. apresentadores recortados com o tema ATRÁS deles ----------
const Hosts = ({p, f}) => {
  const local = f - p.from;
  const intro = p.c === 'c01';
  const wA = at(p, intro ? 2.5 : 0.8) - p.from, wUp = at(p, intro ? 4.08 : 2.98) - p.from, wCity = at(p, intro ? 4.7 : 4.0) - p.from, w3 = intro ? at(p, 5.45) - p.from : 99999;
  const pa = sp(local - wA, 11, 170);
  return (
    <AbsoluteFill>
      <LiveBg f={f} />
      <AbsoluteFill style={{opacity: 0.45, transform: `scale(${1.1 + local * 0.002})`}}><Img src={staticFile('trial/ai/ai1.png')} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(5px)'}} /></AbsoluteFill>
      {/* texto atrás das pessoas */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 30, textAlign: 'center', opacity: Math.min(1, pa * 1.5), transform: `translateY(${(1 - pa) * 140}px) scale(${0.85 + 0.15 * pa})`}}>
        <span style={{fontFamily: 'Anton, sans-serif', fontSize: 470, lineHeight: 1, color: '#fff', WebkitTextStroke: `14px ${NAVY}`, paintOrder: 'stroke fill', letterSpacing: 6, textShadow: `0 20px 0 ${NAVY}`}}>{intro ? 'ANTONY' : 'NEXT?'}</span>
      </div>
      <div style={{position: 'absolute', left: 0, bottom: -70, width: 1920, height: 1080, transform: `scale(${1.02 + local * 0.0012})`, transformOrigin: '50% 100%', filter: Outline}}>
        <OffthreadVideo transparent muted src={staticFile(`trial/matte/${p.c}.webm`)} startFrom={Math.round(p.a * FPS)} style={{width: 1920, height: 1080}} />
      </div>
      {intro && local >= wA && local < wUp + 6 && POLA.map((src, i) => {
        const q = sp(local - wA - i * 3, 12, 190);
        if (local < wA + i * 3) return null;
        const out = interpolate(local, [wUp - 4, wUp + 6], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
        const xs = [170, 1420, 470, 1110, 790, 300], ys = [140, 170, 420, 400, 230, 480], rots = [-12, 10, 6, -7, -3, 9];
        const side = xs[i] < 900 ? -1 : 1;
        return <div key={i} style={{position: 'absolute', left: xs[i], top: ys[i] + (1 - q) * 900 + out * 1300, width: 360, padding: '16px 16px 58px', background: '#fff', boxShadow: '0 20px 40px rgba(0,0,0,.5)', transform: `rotate(${rots[i] + (1 - q) * side * 50 + out * side * 25}deg) scale(${0.7 + 0.3 * q})`}}>
          <Img src={src} style={{width: 328, height: 328, objectFit: 'cover', display: 'block'}} />
          <div style={{position: 'absolute', bottom: 12, left: 0, right: 0, textAlign: 'center', fontFamily: 'Anton, sans-serif', fontSize: 30, color: NAVY}}>{['AJAX', 'BETIS', 'BRASIL', 'UNITED', 'BETIS', 'ANTONY'][i]}</div>
        </div>;
      })}
      {/* textos na frente */}
      {local >= wUp && <div style={{position: 'absolute', left: 120, top: 700}}><Txt size={120} p={sp(local - wUp, 10, 230)} rot={-5}>{intro ? 'UP FRONT 🎯' : 'WHICH STRIKER? 🤔'}</Txt></div>}
      {local >= wCity && <div style={{position: 'absolute', right: 120, top: 780}}><Txt size={120} color={intro ? SKY : YEL} p={sp(local - wCity, 10, 230)} rot={4}>{intro ? 'FOR CITY' : 'COMMENT 👇'}</Txt></div>}
      {!intro && local >= wA && <div style={{position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18}}>
        {['HAALAND?', 'ANTONY?', '???'].map((t, i) => { const q = sp(local - wA - 8 - i * 12, 10, 220); return <div key={i} style={{transform: `scale(${q}) rotate(${(i - 1) * 6}deg)`, background: i === 1 ? YEL : '#fff', border: '6px solid #000', borderRadius: 22, padding: '10px 30px', fontFamily: 'Anton, sans-serif', fontSize: 70, boxShadow: '0 10px 0 rgba(0,0,0,.5)'}}>{t}</div>; })}
      </div>}
      {local >= w3 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 470, display: 'flex', justifyContent: 'center', gap: 40}}>
          {[1, 2, 3].map((n) => {
            const q = sp(local - w3 - (n - 1) * 3, 9, 260);
            return <div key={n} style={{width: 150, height: 150, borderRadius: 75, background: YEL, border: '8px solid #000', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton, sans-serif', fontSize: 100, transform: `scale(${q}) rotate(${(1 - q) * 90}deg)`, boxShadow: '0 10px 0 rgba(0,0,0,.5)'}}>{n}</div>;
          })}
          <div style={{alignSelf: 'center'}}><Txt size={110} p={sp(local - w3 - 9, 10, 230)}>SEASONS</Txt></div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------- 3. painel do jogo + PiP ----------
const PW = 1440, PH = 810, PX = 80, PY = 135, PS = PW / 1920;
const GamePanel = ({p, f, dim = 0}) => {
  const local = f - p.from;
  const dir = p.i % 2 ? 1 : -1;
  const inn = interpolate(local, [0, 6], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  let s = 1 + local * 0.0006, ox = 50, oy = 50;
  (p.fx || []).filter((e) => e[0] === 'z').forEach((e) => {
    const zf = at(p, e[1]) - p.from, L = Math.round(e[5] * FPS);
    if (local >= zf && local < zf + L) { const k = interpolate(local - zf, [0, 3, L - 4, L], [0, 1, 1, 0], clamp); s *= 1 + (e[2] - 1) * k; ox = e[3]; oy = e[4]; }
  });
  const cam = CAM[p.c];
  return (
    <div style={{position: 'absolute', left: PX, top: PY, width: PW, height: PH, transform: `perspective(2200px) rotateY(${dir * 4 + inn * dir * 25}deg) rotateX(2deg) translateX(${inn * dir * -500}px)`, filter: `${inn > 0.05 ? `blur(${inn * 14}px)` : ''} brightness(${1 - dim * 0.55})`,
      borderRadius: 28, overflow: 'hidden', border: '7px solid #fff', boxShadow: '0 30px 70px rgba(5,15,40,.55)'}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${s})`, transformOrigin: `${ox}% ${oy}%`}}>
        <OffthreadVideo muted src={staticFile(`trial/clips/${p.c}.mp4`)} startFrom={Math.round(p.a * FPS)} style={{width: PW, height: PH}} />
        {cam && <div style={{position: 'absolute', left: cam[0] * PS, top: cam[1] * PS, width: cam[2] * PS, height: cam[3] * PS, background: `repeating-linear-gradient(-45deg, ${NAVY} 0 26px, #1d3070 26px 52px)`, backgroundPosition: `${(f * 2) % 74}px 0`, display: 'flex', alignItems: 'center', justifyContent: 'center', borderTop: cam[1] > 0 ? '5px solid #fff' : undefined, borderLeft: cam[0] > 0 ? '5px solid #fff' : undefined, borderRight: cam[0] === 0 ? '5px solid #fff' : undefined, borderBottom: cam[1] === 0 ? '5px solid #fff' : undefined}}>
          <span style={{fontFamily: 'Anton, sans-serif', fontSize: 54, color: '#fff', letterSpacing: 3}}>REACTIONS <span style={{color: YEL}}>▶</span></span>
        </div>}
      </div>
    </div>
  );
};
const Bubble = ({p, f, who, x, y, d, ring}) => {
  const lv = levelAt(f);
  const cam = CAM[p.c] || [0, 0, 526, 296];
  const mw = Math.round(cam[2] * 4 / 3) - (Math.round(cam[2] * 4 / 3) % 2), mh = Math.round(cam[3] * 4 / 3) - (Math.round(cam[3] * 4 / 3) % 2);
  const sc = (d * 1.75) / mh, vw = mw * sc, vh = mh * sc;
  const enter = sp(f - P('c02').from - who * 4, 13, 170);
  return (
    <div style={{position: 'absolute', left: x, top: y + Math.sin(f / 9 + who * 2) * 4 + (1 - enter) * 500, width: d, height: d, transform: `scale(${1 + lv * 0.05})`}}>
      <div style={{position: 'absolute', inset: -10, borderRadius: '50%', background: `conic-gradient(from ${f * 3}deg, ${ring}, #fff, ${ring})`, boxShadow: '0 18px 40px rgba(5,15,40,.5)'}} />
      <div style={{position: 'absolute', inset: 0, borderRadius: '50%', overflow: 'hidden', background: `radial-gradient(circle at 50% 35%, #9fd0f3, ${who ? '#2f5f9e' : NAVY})`}}>
        <OffthreadVideo transparent muted src={staticFile(`trial/matte/${p.c}.webm`)} startFrom={Math.round(p.a * FPS)} style={{position: 'absolute', left: d / 2 - (who ? 0.72 : 0.28) * vw, top: d * 0.5 - 0.34 * vh, width: vw, height: vh}} />
      </div>
    </div>
  );
};
const Reaction = ({p, f, local, len}) => {
  const L = Math.round(len * FPS);
  const k = interpolate(local, [0, 5, L - 5, L], [0, 1, 1, 0], {...clamp, easing: Easing.out(Easing.back(1.6))});
  const cam = CAM[p.c];
  const mw = Math.round(cam[2] * 4 / 3), mh = Math.round(cam[3] * 4 / 3);
  const W = 1100, H = (W / mw) * mh;
  return (
    <div style={{position: 'absolute', left: -80, bottom: -40 - (1 - k) * (H + 80), width: W, height: H, transform: `rotate(${4 + Math.sin(local / 3) * 1.5}deg)`, filter: Outline}}>
      <OffthreadVideo transparent muted src={staticFile(`trial/matte/${p.c}.webm`)} startFrom={Math.round(p.a * FPS) + (f - local - p.from)} style={{width: W, height: H}} />
    </div>
  );
};
const Timeline = ({local}) => {
  const draw = interpolate(local, [0, 40], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const xs = [260, 720, 1180];
  return (
    <div style={{position: 'absolute', left: PX, top: PY + PH - 400, width: PW, height: 220}}>
      <div style={{position: 'absolute', left: 120, top: 100, height: 14, width: (1260 - 120) * draw, background: YEL, borderRadius: 7, border: '4px solid #000'}} />
      {xs.map((x, i) => {
        const on = draw >= (x - 120) / 1140;
        const q = sp(local - 6 - i * 10, 10, 220);
        return (
          <div key={i} style={{position: 'absolute', left: x - 34, top: 72, width: 68, height: 68, borderRadius: 34, background: on ? YEL : '#fff', border: '6px solid #000', transform: `scale(${q})`}}>
            <div style={{position: 'absolute', top: 76, left: -60, width: 190, textAlign: 'center', fontFamily: 'Anton, sans-serif', fontSize: 40, color: '#fff', WebkitTextStroke: '6px #000', paintOrder: 'stroke fill'}}>SEASON {i + 1}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 120 + (1260 - 120) * draw - 60, top: -6, width: 120, height: 120, borderRadius: 60, overflow: 'hidden', border: '6px solid #fff', boxShadow: '0 8px 20px rgba(0,0,0,.5)'}}>
        <Img src={FOTO('r03')} style={{width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.6) translateY(4%)'}} />
      </div>
    </div>
  );
};

// ---------- 4. FIGURINHAS ----------
const Sticker = ({img, rating, w = 270, shine = 0}) => (
  <div style={{width: w, height: w * 1.38, borderRadius: 18, padding: 10, background: `linear-gradient(150deg, #fff3b0, ${GOLD} 35%, #b8860b 70%, #ffe680)`, boxShadow: '0 18px 30px rgba(0,0,0,.45)', position: 'relative', overflow: 'hidden'}}>
    <div style={{position: 'absolute', inset: 10, borderRadius: 12, overflow: 'hidden', background: `linear-gradient(180deg, ${SKY}, ${NAVY})`}}>
      <Img src={img} style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '78%', objectFit: 'cover', objectPosition: '50% 20%'}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: '24%', background: NAVY, borderTop: `4px solid ${GOLD}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: w * 0.15, color: '#fff', lineHeight: 1}}>ANTONY</div>
        <div style={{fontFamily: 'Montserrat, sans-serif', fontWeight: 900, fontSize: w * 0.055, color: SKY, letterSpacing: 2}}>ST · MAN CITY</div>
      </div>
      <div style={{position: 'absolute', left: 10, top: 10, width: w * 0.26, height: w * 0.26, borderRadius: '50%', background: YEL, border: '4px solid #000', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton, sans-serif', fontSize: w * 0.15}}>{rating}</div>
      <div style={{position: 'absolute', top: '-40%', left: `${-80 + shine * 260}%`, width: '45%', height: '180%', background: 'linear-gradient(90deg, transparent, rgba(255,255,255,.55), transparent)', transform: 'rotate(20deg)'}} />
    </div>
  </div>
);
const Stickers = ({p, f}) => {
  const local = f - p.from;
  const wIn = at(p, 1.8) - p.from, wFlip = at(p, 3.85) - p.from;
  const N = 9;
  const hero = sp(local - wFlip, 13, 150);
  return (
    <AbsoluteFill>
      <LiveBg f={f} />
      <GamePanel p={p} f={f} dim={Math.min(1, local / 10)} />
      {[...Array(N)].map((_, i) => {
        const a = (i - (N - 1) / 2) * 13;
        const q = sp(local - wIn - i * 2, 13, 160);
        const back = local >= wFlip ? interpolate(local - wFlip, [0, 8], [0, 1], clamp) : 0;
        const x = 960 + Math.sin((a * Math.PI) / 180) * 640, y = 880 - Math.cos((a * Math.PI) / 180) * 380;
        return (
          <div key={i} style={{position: 'absolute', left: x - 135, top: y - 186 + (1 - q) * 900, transform: `rotate(${a + (1 - q) * 120}deg) scale(${0.85 - back * 0.15})`, filter: back ? `blur(${back * 5}px) brightness(${1 - back * 0.4})` : undefined}}>
            <Sticker img={CARDS[i]} rating={[81, 83, 86, 88][i % 4]} shine={((local + i * 7) % 50) / 50} />
          </div>
        );
      })}
      {local >= wFlip && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', perspective: 1600}}>
          <div style={{transform: `rotateY(${(1 - hero) * 180}deg) scale(${0.6 + hero * 0.75}) rotate(${(1 - hero) * -10}deg)`, backfaceVisibility: 'hidden'}}>
            <Sticker img={FOTO('r03', 'mid')} rating={81} w={360} shine={interpolate(local - wFlip, [6, 30], [0, 1], clamp)} />
          </div>
          <div style={{position: 'absolute', right: 180, top: 200}}><Txt size={140} color={YEL} p={sp(local - wFlip - 6, 10, 230)} rot={6}>81 OVR 😬</Txt></div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

// ---------- 5. CONTADOR GIGANTE com bolas caindo ----------
const Ball = ({r = 64}) => (
  <svg width={r * 2} height={r * 2} viewBox="-50 -50 100 100">
    <circle r="48" fill="#fff" stroke="#000" strokeWidth="5" />
    <path d="M0 -18 L17 -6 L11 15 L-11 15 L-17 -6 Z" fill="#000" />
    {[0, 72, 144, 216, 288].map((a) => <path key={a} d="M0 -48 L10 -34 L-10 -34 Z" fill="#000" transform={`rotate(${a})`} />)}
  </svg>
);
// ---------- física real das bolas (pré-calculada, determinística) ----------
const makeSim = (N, seed0) => {
  const R = 64, G = 2800, FLOOR = 1080 - 6, L = 40, RIGHT = 1880, SUB = 10, DT = 1 / FPS / SUB, FR = 200;
  let seed = seed0;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const balls = [...Array(N)].map((_, i) => ({spawn: Math.round(i * 0.85), x: 380 + rnd() * 1160, y: -R - rnd() * 260, vx: (rnd() - 0.5) * 500, vy: rnd() * 300, a: 0, on: false}));
  const frames = [], hits = [];
  for (let f = 0; f < FR; f++) {
    balls.forEach((b) => { if (!b.on && f >= b.spawn) b.on = true; });
    for (let s = 0; s < SUB; s++) {
      const act = balls.filter((b) => b.on);
      act.forEach((b) => {
        b.vy += G * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        if (b.y > FLOOR - R) { if (b.vy > 500) hits.push(f); b.y = FLOOR - R; b.vy = -b.vy * 0.55; b.vx *= 0.985; if (Math.abs(b.vy) < 60) b.vy = 0; }
        if (b.x < L + R) { b.x = L + R; b.vx = Math.abs(b.vx) * 0.6; }
        if (b.x > RIGHT - R) { b.x = RIGHT - R; b.vx = -Math.abs(b.vx) * 0.6; }
      });
      for (let i = 0; i < act.length; i++) for (let j = i + 1; j < act.length; j++) {
        const A = act[i], B = act[j], dx = B.x - A.x, dy = B.y - A.y, d = Math.hypot(dx, dy) || 0.01;
        if (d < 2 * R) {
          const nx = dx / d, ny = dy / d, o = (2 * R - d) / 2;
          A.x -= nx * o; A.y -= ny * o; B.x += nx * o; B.y += ny * o;
          const rv = (B.vx - A.vx) * nx + (B.vy - A.vy) * ny;
          if (rv < 0) { const jn = -(1 + 0.45) * rv / 2; A.vx -= jn * nx; A.vy -= jn * ny; B.vx += jn * nx; B.vy += jn * ny; if (-rv > 600) hits.push(f); }
        }
      }
      act.forEach((b) => { b.a += (b.vx * DT / R) * 57.3; if (b.y >= FLOOR - R - 1) b.vx *= 0.97; b.vx *= 0.998; });
    }
    frames.push(balls.map((b) => [b.x, b.y, b.a]));
  }
  return {balls, frames, hits: [...new Set(hits)]};
};
const SIMS = {};
PIECES.forEach((p) => { if (p.mode === 'counter') SIMS[p.i] = makeSim(p.n, p.seed); if (p.mode === 'final') SIMS[p.i] = makeSim(34, 91); });

const BallPile = ({sim, local}) => sim.balls.map((b, i) => {
  if (local < b.spawn) return null;
  const fr = sim.frames[Math.min(sim.frames.length - 1, local)];
  return <div key={i} style={{position: 'absolute', left: fr[i][0] - 64, top: fr[i][1] - 64, filter: 'drop-shadow(0 8px 6px rgba(0,0,0,.45))', transform: `rotate(${fr[i][2]}deg)`}}><Ball /></div>;
});
const Counter = ({p, f}) => {
  const local = f - p.from;
  const wG = at(p, p.goalT) - p.from, wGm = at(p, p.gamesT) - p.from;
  const n = Math.round(interpolate(local, [wG - 14, wG + 6], [0, p.n], {...clamp, easing: Easing.out(Easing.cubic)}));
  const big = sp(local - wG + 14, 10, 200);
  const t0 = wG - 14;
  const wPre = p.pre ? at(p, p.pre[0]) - p.from : null, wPost = p.post ? at(p, p.post[0]) - p.from : null;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${1.08 + local * 0.0015})`}}><Img src={staticFile(`trial/ai/${p.bg}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(8,16,40,.5)'}} />
      {local >= t0 && <BallPile sim={SIMS[p.i]} local={local - t0} />}
      {p.pre && local >= wPre && local < t0 + 4 && <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}><Txt size={170} color={YEL} p={sp(local - wPre, 10, 230)} rot={-4}>{p.pre[1]}</Txt></AbsoluteFill>}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingBottom: 220}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 420, lineHeight: 0.9, color: YEL, WebkitTextStroke: '18px #000', paintOrder: 'stroke fill', textShadow: '0 20px 0 #000', transform: `scale(${0.4 + 0.6 * big})`}}>{local >= t0 ? n : ''}</div>
        {local >= wG && <Txt size={130} p={sp(local - wG, 10, 230)} rot={-3}>GOALS ⚽</Txt>}
        {local >= wGm && <div style={{marginTop: 20}}><Txt size={90} color={SKY} p={sp(local - wGm, 10, 230)} rot={3}>IN {p.games} GAMES</Txt></div>}
      </AbsoluteFill>
      {p.post && local >= wPost && <div style={{position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center'}}><Txt size={110} p={sp(local - wPost, 10, 230)} rot={3}>{p.post[1]}</Txt></div>}
    </AbsoluteFill>
  );
};

// ---------- FINAL: rajada de fotos -> 82 ----------
const Final = ({p, f}) => {
  const local = f - p.from;
  const wN = at(p, 8.26) - p.from, wG = at(p, 9.02) - p.from, wGm = at(p, 9.82) - p.from, wPill = wGm + 14;
  if (local < wN - 4) {
    const k = Math.floor(local / 5), src = BURST[(k + 3) % BURST.length], inCut = local % 5;
    return (
      <AbsoluteFill style={{background: '#000'}}>
        <AbsoluteFill style={{filter: 'blur(30px)', transform: 'scale(1.3)', opacity: 0.6}}><Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}><Img src={src} style={{width: 1080, height: 1080, objectFit: 'cover', border: '10px solid #fff', transform: `scale(${1 + inCut * 0.015})`}} /></AbsoluteFill>
        <AbsoluteFill style={{background: '#fff', opacity: inCut < 2 ? 0.5 - inCut * 0.22 : 0}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center'}}><Txt size={96} rot={-2}>AND ANTONY FINISHES WITH…</Txt></div>
      </AbsoluteFill>
    );
  }
  const n = Math.round(interpolate(local, [wN - 4, wN + 16], [0, 82], {...clamp, easing: Easing.out(Easing.cubic)}));
  const big = sp(local - wN + 4, 9, 200);
  const all = [...BURST, ...POLA];
  return (
    <AbsoluteFill style={{background: NAVY}}>
      <AbsoluteFill style={{transform: `scale(1.15) translateX(${-local * 1.2}px) rotate(-4deg)`, opacity: 0.55}}>
        {all.map((src, i) => <Img key={i} src={src} style={{position: 'absolute', left: (i % 6) * 360 - 120, top: Math.floor(i / 6) * 360 - 80, width: 350, height: 350, objectFit: 'cover', border: '8px solid #fff', transform: `rotate(${(i % 3 - 1) * 4}deg)`}} />)}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(19,33,74,.55) 30%, rgba(5,10,30,.9) 100%)'}} />
      <BallPile sim={SIMS[p.i]} local={local - wN + 4} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingBottom: 200}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 470, lineHeight: 0.9, color: YEL, WebkitTextStroke: '20px #000', paintOrder: 'stroke fill', textShadow: '0 22px 0 #000', transform: `scale(${0.3 + 0.7 * big}) rotate(${(1 - big) * -20}deg)`}}>{n}</div>
        {local >= wG && <Txt size={140} p={sp(local - wG, 10, 230)} rot={-3}>GOALS ⚽</Txt>}
        {local >= wGm && <div style={{display: 'flex', gap: 30, marginTop: 26}}>
          {['162 GAMES', '88 OVR', '1 TROPHY 🤡'].map((t, i) => { const q = sp(local - wGm - i * 6, 10, 220); return <div key={i} style={{transform: `scale(${q})`, background: i === 1 ? YEL : '#fff', border: '6px solid #000', borderRadius: 999, padding: '10px 34px', fontFamily: 'Anton, sans-serif', fontSize: 64, boxShadow: '0 10px 0 rgba(0,0,0,.5)'}}>{t}</div>; })}
        </div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- figurinha que vira (overall sobe) ----------
const CardFlip = ({e, local}) => {
  const L = 52, x = e[5] ?? 960;
  const q = sp(local, 13, 170);
  const spin = interpolate(local, [8, 20], [0, 360], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const out = interpolate(local, [L - 8, L], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  const rating = spin < 180 ? e[2] : e[3];
  return (
    <div style={{position: 'absolute', left: x - 180, top: 170 + (1 - q) * 900 + out * 1000, perspective: 1600}}>
      {spin > 180 && <div style={{position: 'absolute', left: -170, top: -120, width: 700, height: 760, background: `conic-gradient(from ${local * 4}deg, ${YEL}00, ${YEL}aa, ${YEL}00, ${YEL}aa, ${YEL}00)`, borderRadius: '50%', filter: 'blur(10px)'}} />}
      <div style={{transform: `rotateY(${spin}deg) rotate(${(1 - q) * 20 - 3}deg)`}}><Sticker img={FOTO(e[4], 'mid')} rating={rating} w={360} shine={interpolate(local, [20, 44], [0, 1], clamp)} /></div>
      {spin >= 300 && <div style={{position: 'absolute', left: 40, top: 520, whiteSpace: 'nowrap'}}><Txt size={110} color={YEL} p={sp(local - 20, 9, 240)} rot={-5}>+{e[3] - e[2]} OVR ⬆️</Txt></div>}
    </div>
  );
};
// ---------- animatic de IA ----------
const AiShot = ({e, local}) => {
  const L = Math.round(e[3] * FPS);
  const k = interpolate(local, [0, 4, L - 4, L], [0, 1, 1, 0], clamp);
  const conf = e[5];
  return (
    <AbsoluteFill style={{opacity: k, transform: `scale(${1.04 - 0.04 * k})`}}>
      <AbsoluteFill style={{transform: `scale(${1.08 + local * 0.004}) translateX(${-local * 0.8}px)`}}><Img src={staticFile(`trial/ai/${e[2]}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.7) 100%)'}} />
      <AbsoluteFill style={{background: '#fff', opacity: interpolate(local, [0, 5], [0.8, 0], clamp)}} />
      {conf && [...Array(70)].map((_, i) => { const x = (i * 263) % 1920, y = ((local * (6 + (i % 5))) + i * 97) % 1200 - 100; return <div key={i} style={{position: 'absolute', left: x + Math.sin(local / 5 + i) * 30, top: y, width: 18, height: 30, background: [YEL, SKY, '#fff', GOLD][i % 4], transform: `rotate(${local * 12 + i * 40}deg)`}} />; })}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 110, textAlign: 'center'}}><Txt size={150} color={YEL} p={sp(local - 3, 10, 220)} rot={-3}>{e[4]}</Txt></div>
    </AbsoluteFill>
  );
};

// ---------- placar, contador de temporada, cartelas ----------
const Tracker = ({f}) => {
  const start = P('c02').from;
  const m = pieceAt(f).mode;
  if (f < start || m === 'match' || m === 'final' || m === 'hosts') return null;
  let v = null, hot = false;
  TRACK.forEach((t) => { if (f >= t.f - 14) { v = Math.round(interpolate(f - t.f + 14, [0, 20], [t.from, t.to], {...clamp, easing: Easing.out(Easing.cubic)})); hot = f < t.f + 25; } });
  return (
    <div style={{position: 'absolute', left: PX + 26, top: 34, transform: `translateY(${(1 - sp(f - start, 13, 160)) * -160}px) scale(${hot ? 1.12 : 1})`, transformOrigin: 'left top'}}>
      <div style={{display: 'flex', borderRadius: 20, overflow: 'hidden', border: '5px solid #000', boxShadow: '0 9px 0 rgba(0,0,0,.4)'}}>
        <div style={{background: NAVY, color: '#fff', padding: '10px 20px', fontFamily: 'Montserrat, sans-serif', fontWeight: 900, fontSize: 28, lineHeight: 1.05}}>ANTONY<br /><span style={{color: SKY}}>GOALS ⚽</span></div>
        <div style={{background: hot ? YEL : '#fff', minWidth: 140, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton, sans-serif', fontSize: 72, padding: '0 22px'}}>{v === null ? '???' : v}</div>
      </div>
    </div>
  );
};
const SeasonBadge = ({f}) => {
  const m = pieceAt(f).mode;
  const done = PIECES.filter((p) => p.card && f >= p.from + CARD);
  if (!done.length || m === 'final' || m === 'hosts') return null;
  const card = done[done.length - 1];
  const q = sp(f - card.from - CARD, 9, 240);
  return (
    <div style={{position: 'absolute', right: 40, top: 26, width: 130, height: 130, borderRadius: 24, background: YEL, border: '6px solid #000', boxShadow: '0 9px 0 rgba(0,0,0,.45)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', transform: `scale(${q}) rotate(${(1 - q) * 60}deg)`}}>
      <div style={{fontFamily: 'Montserrat, sans-serif', fontWeight: 900, fontSize: 20}}>SEASON</div>
      <div style={{fontFamily: 'Anton, sans-serif', fontSize: 72, lineHeight: 1}}>{done.length}</div>
    </div>
  );
};
const SeasonCard = ({text, local}) => {
  const inn = interpolate(local, [-8, 0], [-1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  const out = interpolate(local, [CARD, CARD + 8], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  return (
    <AbsoluteFill style={{transform: `translateX(${(inn + out) * 2200}px) skewX(-10deg)`, background: `repeating-linear-gradient(-45deg, ${SKY} 0 80px, #5d9dcf 80px 160px)`}}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 250, color: '#fff', WebkitTextStroke: `16px ${NAVY}`, paintOrder: 'stroke fill', transform: `scale(${0.4 + 0.6 * sp(local - 3, 10, 200)}) skewX(10deg) rotate(-2deg)`, textShadow: `0 18px 0 ${NAVY}`}}>{text}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const POPS = EVENTS.filter((x) => x.e[0] === 't').sort((a, b) => a.f - b.f).map((x, i, arr) => ({...x, end: Math.min(x.f + 44, arr[i + 1] ? arr[i + 1].f : 1e9)}));
const Pop = ({text, kind, local, len}) => (
  <div style={{position: 'absolute', left: PX, width: PW, top: kind === 'y' ? 560 : 640, textAlign: 'center', opacity: interpolate(local, [len - 5, len], [1, 0], clamp), transform: `translateY(${interpolate(local, [len - 5, len], [0, -40], clamp)}px)`}}>
    <Txt size={kind === 'y' ? 138 : 106} color={kind === 'y' ? YEL : '#fff'} p={sp(local, 10, 230)} rot={kind === 'y' ? -3 : 2}>{text}</Txt>
  </div>
);
const Letterbox = ({local, len}) => {
  const L = Math.round(len * FPS);
  const k = interpolate(local, [0, 4, L - 4, L], [0, 1, 1, 0], clamp);
  return <><div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 130 * k, background: '#000'}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 130 * k, background: '#000'}} /></>;
};

const Full = () => {
  const f = useCurrentFrame();
  const p = pieceAt(f);
  const shake = BOOMS.reduce((a, b) => { const d = f - b; return d >= 0 && d < 10 ? a + (10 - d) * 1.6 : a; }, 0);
  return (
    <AbsoluteFill style={{background: NAVY, overflow: 'hidden'}}>
      <LiveBg f={f} />
      <AbsoluteFill style={{transform: `translate(${Math.sin(f * 2.7) * shake}px, ${Math.cos(f * 2.1) * shake}px)`}}>
        {PIECES.map((q, i) => (
          <Sequence key={i} from={q.from} durationInFrames={q.dur}>
            {q.card ? null : q.mode === 'match' ? <MatchCut p={q} f={f} /> : q.mode === 'hosts' ? <Hosts p={q} f={f} /> : q.mode === 'stickers' ? <Stickers p={q} f={f} /> : q.mode === 'counter' ? <Counter p={q} f={f} /> : q.mode === 'final' ? <Final p={q} f={f} /> : <GamePanel p={q} f={f} />}
          </Sequence>
        ))}
        {PIECES.filter((q) => q.mode === 'panel').map((q, i) => (
          <Sequence key={`bb${i}`} from={q.from} durationInFrames={q.dur}>
            <Bubble p={q} f={f} who={0} x={1555} y={150} d={320} ring={SKY} />
            <Bubble p={q} f={f} who={1} x={1555} y={560} d={320} ring={YEL} />
          </Sequence>
        ))}
        {EVENTS.filter((x) => x.e[0] === 'timeline' && f >= x.f && f < x.p.from + x.p.dur).map((x, i) => <Timeline key={i} local={f - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'r').map((x, i) => <Sequence key={`re${i}`} from={x.f} durationInFrames={Math.round(x.e[2] * FPS)}><Reaction p={x.p} f={f} local={f - x.f} len={x.e[2]} /></Sequence>)}
        {EVENTS.filter((x) => x.e[0] === 'ai' && f >= x.f && f < x.f + x.e[3] * FPS).map((x, i) => <AiShot key={i} e={x.e} local={f - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'card' && f >= x.f && f < x.f + 52).map((x, i) => <CardFlip key={i} e={x.e} local={f - x.f} />)}
        {POPS.filter((x) => f >= x.f && f < x.end).map((x, i) => <Pop key={i} text={x.e[2]} kind={x.e[3]} local={f - x.f} len={x.end - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'lb' && f >= x.f && f < x.f + x.e[2] * FPS).map((x, i) => <Letterbox key={i} local={f - x.f} len={x.e[2]} />)}
        <Tracker f={f} />
        <SeasonBadge f={f} />
      </AbsoluteFill>
      {PIECES.filter((q) => q.card && f >= q.from - 8 && f < q.from + q.dur + 8).map((q, i) => <SeasonCard key={i} text={q.card} local={f - q.from} />)}

      {/* ---------- som ---------- */}
      {PIECES.filter((q) => q.c).map((q, i) => (
        <Sequence key={`v${i}`} from={q.from} durationInFrames={q.dur}>
          <Audio src={staticFile(`trial/clips/${q.c}.mp4`)} startFrom={Math.round(q.a * FPS)} volume={(fr) => interpolate(fr, [0, 2, q.dur - 3, q.dur], [0, 1, 1, 0], clamp) * (q.mode === 'match' ? interpolate(fr, [0, 16, 20], [0, 0, 1], clamp) : 1)} />
        </Sequence>
      ))}
      <Audio src={staticFile('trial/music.wav')} volume={(fr) => {
        const card = PIECES.some((q) => q.card && fr >= q.from - 6 && fr < q.from + q.dur);
        const m = PIECES[0];
        const fin = fr >= at(FIN, 8.26) - 4 && fr < FIN.from + FIN.dur;
        return (fr < m.from + m.dur ? 0.06 : card ? 0.4 : fin ? 0.3 : 0.1) * interpolate(fr, [DUR - 30, DUR], [1, 0], clamp);
      }} />
      {(() => {
        const m = PIECES[0], S = [];
        for (let k = 0; k * MC < m.dur - 8; k++) S.push(<Sequence key={`sh${k}`} from={m.from + k * MC} durationInFrames={10}><Audio src={staticFile('trial/shutter.wav')} volume={0.55} /></Sequence>);
        S.push(<Sequence key="ris" from={0} durationInFrames={45}><Audio src={staticFile('trial/riser.wav')} volume={0.35} /></Sequence>);
        S.push(<Sequence key="scr" from={m.from + m.dur - 8} durationInFrames={30}><Audio src={staticFile('trial/scratch.wav')} volume={0.6} /></Sequence>);
        const h = P('c01');
        S.push(<Sequence key="hb" from={h.from} durationInFrames={60}><Audio src={staticFile('trial/boom.wav')} volume={0.55} /></Sequence>);
        S.push(<Sequence key="ha" from={at(h, 2.5)} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.45} /></Sequence>);
        POLA.forEach((_, i) => S.push(<Sequence key={`po${i}`} from={at(h, 2.5) + i * 3} durationInFrames={10}><Audio src={staticFile('trial/shutter.wav')} volume={0.3} /></Sequence>));
        [4.08, 4.7].forEach((t, i) => S.push(<Sequence key={`hp${i}`} from={at(h, t)} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.2} /></Sequence>));
        [0, 3, 6].forEach((d, i) => S.push(<Sequence key={`h3${i}`} from={at(h, 5.45) + d} durationInFrames={20}><Audio src={staticFile(`trial/pop_${'ab'[i % 2]}.wav`)} volume={0.35} /></Sequence>));
        const st = P('c03');
        S.push(<Sequence key="shf" from={at(st, 1.8)} durationInFrames={40}><Audio src={staticFile('trial/shuffle.wav')} volume={0.6} /></Sequence>);
        S.push(<Sequence key="flp" from={at(st, 3.85)} durationInFrames={20}><Audio src={staticFile('trial/flip.wav')} volume={0.6} /></Sequence>);
        S.push(<Sequence key="flb" from={at(st, 3.95)} durationInFrames={60}><Audio src={staticFile('trial/boom.wav')} volume={0.45} /></Sequence>);
        S.push(<Sequence key="sp" from={at(st, 4.1)} durationInFrames={40}><Audio src={staticFile('trial/sparkle.wav')} volume={0.3} /></Sequence>);
        const tl = EVENTS.find((x) => x.e[0] === 'timeline');
        S.push(<Sequence key="tlw" from={tl.f} durationInFrames={40}><Audio src={staticFile('trial/whoosh.wav')} volume={0.4} /></Sequence>);
        [0, 13, 26].forEach((d, i) => S.push(<Sequence key={`tl${i}`} from={tl.f + 6 + i * 10} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.2} /></Sequence>));
        [...COUNTERS, FIN].forEach((c, ci) => {
          const g = c.mode === 'final' ? at(c, 8.26) : at(c, c.goalT);
          SIMS[c.i].hits.filter((h, i, a) => i === 0 || h - a[i - 1] >= 2).forEach((h, i) => S.push(<Sequence key={`b${ci}_${i}`} from={g - 14 + (c.mode === 'final' ? 10 : 0) + h} durationInFrames={10}><Audio src={staticFile('trial/ball.wav')} volume={0.12 + (i % 3) * 0.04} /></Sequence>));
          S.push(<Sequence key={`gb${ci}`} from={g} durationInFrames={60}><Audio src={staticFile('trial/boom.wav')} volume={0.6} /></Sequence>);
          S.push(<Sequence key={`gd${ci}`} from={g + 2} durationInFrames={60}><Audio src={staticFile('trial/ding.wav')} volume={0.4} /></Sequence>);
          if (c.gamesT) S.push(<Sequence key={`gg${ci}`} from={at(c, c.gamesT)} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.25} /></Sequence>);
          if (c.pre) S.push(<Sequence key={`gp${ci}`} from={at(c, c.pre[0])} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.35} /></Sequence>);
          if (c.post) S.push(<Sequence key={`gq${ci}`} from={at(c, c.post[0])} durationInFrames={20}><Audio src={staticFile('trial/pop_a.wav')} volume={0.3} /></Sequence>);
        });
        for (let k = 0; k * 5 < at(FIN, 8.26) - 4 - FIN.from; k++) S.push(<Sequence key={`fs${k}`} from={FIN.from + k * 5} durationInFrames={10}><Audio src={staticFile('trial/shutter.wav')} volume={0.45} /></Sequence>);
        S.push(<Sequence key="fch" from={at(FIN, 8.26)} durationInFrames={90}><Audio src={staticFile('trial/cheer.wav')} volume={0.4} /></Sequence>);
        [0, 6, 12].forEach((d, i) => S.push(<Sequence key={`fp${i}`} from={at(FIN, 9.82) + d} durationInFrames={20}><Audio src={staticFile(`trial/pop_${'ab'[i % 2]}.wav`)} volume={0.3} /></Sequence>));
        const o = P('c24');
        S.push(<Sequence key="ob" from={o.from} durationInFrames={60}><Audio src={staticFile('trial/whoosh.wav')} volume={0.45} /></Sequence>);
        [0, 12, 24].forEach((d, i) => S.push(<Sequence key={`op${i}`} from={at(o, 0.8) + 8 + d} durationInFrames={20}><Audio src={staticFile(`trial/pop_${'ab'[i % 2]}.wav`)} volume={0.3} /></Sequence>));
        [2.98, 4.0].forEach((t, i) => S.push(<Sequence key={`oq${i}`} from={at(o, t)} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.2} /></Sequence>));
        PIECES.filter((q) => q.card).forEach((q, i) => {
          S.push(<Sequence key={`cw${i}`} from={q.from - 8} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.5} /></Sequence>);
          S.push(<Sequence key={`ch${i}`} from={q.from + 4} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.45} /></Sequence>);
        });
        PIECES.filter((q) => q.mode === 'panel').forEach((q, i) => S.push(<Sequence key={`wp${i}`} from={q.from} durationInFrames={20}><Audio src={staticFile('trial/whip.wav')} volume={0.2} /></Sequence>));
        return S;
      })()}
      {EVENTS.map((x, i) => {
        const e = x.e;
        if (e[0] === 's') return <Sequence key={i} from={x.f} durationInFrames={90}><Audio src={staticFile(`trial/${e[2]}.wav`)} volume={e[3]} /></Sequence>;
        if (e[0] === 't') return <Sequence key={i} from={x.f} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.14} /></Sequence>;
        if (e[0] === 'd') return <Sequence key={i} from={x.f} durationInFrames={60}><Audio src={staticFile('trial/drumroll.wav')} volume={0.45} /></Sequence>;
        if (e[0] === 'card') return <React.Fragment key={i}><Sequence from={x.f} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.35} /></Sequence><Sequence from={x.f + 10} durationInFrames={30}><Audio src={staticFile('trial/flip.wav')} volume={0.6} /></Sequence><Sequence from={x.f + 20} durationInFrames={60}><Audio src={staticFile('trial/ding.wav')} volume={0.4} /></Sequence><Sequence from={x.f + 20} durationInFrames={40}><Audio src={staticFile('trial/sparkle.wav')} volume={0.3} /></Sequence></React.Fragment>;
        if (e[0] === 'ai') return <React.Fragment key={i}><Sequence from={x.f - 6} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.4} /></Sequence><Sequence from={x.f} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.35} /></Sequence></React.Fragment>;
        if (e[0] === 'r') return <Sequence key={i} from={x.f} durationInFrames={30}><Audio src={staticFile('trial/pop_b.wav')} volume={0.25} /></Sequence>;
        return null;
      })}
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Full" component={Full} durationInFrames={DUR} fps={FPS} width={1920} height={1080} />);
