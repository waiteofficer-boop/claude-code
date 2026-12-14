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
const MCI = ['r03', 'g1', 'r02', 'r07', 'g2', 'r04', 'r01', 'r06', 'g3', 'r10'].map((k) => staticFile(`trial/mc/${k}.jpg`));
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
  {c: 'c01', a: 1.05, b: 5.95, mode: 'hosts'},
  {c: 'c23', a: 6.75, b: 8.25, mode: 'match'},
  {c: 'c02', a: 2.88, b: 5.75, mode: 'panel', fx: [['s', 3.05, 'scratch', 0.55], ['t', 3.45, 'BYE HAALAND 👋'], ['z', 3.0, 1.5, 22, 45, 1.9], ['split', 4.6, 1.1], ['s', 5.1, 'boom', 0.5], ['t', 5.1, 'SOLD ON A FREE 💀', 'y'], ['r', 5.05, 0.75]]},
  {c: 'c03', a: 1.15, b: 4.95, mode: 'stickers'},
  {c: 'c04', a: 1.3, b: 4.95, mode: 'panel', fx: [['timeline', 1.9]]},
  {card: 'SEASON 1'},
  {c: 'c05', a: 3.2, b: 7.0, mode: 'panel', fx: [['z', 3.9, 1.7, 25, 28, 1.7], ['t', 4.35, '2ND 😐'], ['split', 5.9, 1.0], ['t', 5.6, 'ARSENAL BACK TO BACK']]},
  {c: 'c06', a: 1.1, b: 3.75, mode: 'panel', fx: [['s', 2.2, 'boom', 0.55], ['t', 2.25, 'SUNDERLAND?! 😳', 'y'], ['rx', 2.5, 1.0]]},
  {c: 'c08', a: 4.85, b: 7.5, mode: 'panel', fx: [['fz', 4.95, 1.0], ['t', 5.3, 'MOST IMPORTANTLY…'], ['lb', 6.3, 1.1], ['z', 6.3, 1.35, 50, 50, 1.1], ['d', 6.2], ['hero', 6.45, 1.6, 'h1']]},
  {c: 'c09', a: 0.75, b: 6.3, mode: 'counter', n: 25, goalT: 2.02, gamesT: 3.16, games: 50, bg: 'ai4', seed: 7},
  // ---------- fim da season 1
  {c: 'c10', a: 1.2, b: 4.45, mode: 'panel', fx: [['fz', 1.56, 0.9], ['t', 2.04, '+1 ASSIST 🅰️'], ['card', 3.16, 81, 83, 'r07']]},
  {card: 'SEASON 2'},
  {c: 'c11', a: 1.5, b: 5.86, mode: 'panel', fx: [['fz', 3.1, 1.0], ['z', 4.4, 1.6, 30, 30, 1.3], ['t', 5.1, 'IT HAPPENED AGAIN 😩', 'y'], ['s', 5.1, 'scratch', 0.45]]},
  {c: 'c11', a: 5.86, b: 10.5, mode: 'panel', fx: [['z', 6.6, 1.4, 35, 30, 1.8], ['t', 6.84, '2ND… AGAIN 🥈'], ['s', 8.72, 'boom', 0.5], ['t', 8.72, 'UNITED WIN THE LEAGUE 💀', 'y'], ['r', 8.85, 1.3]]},
  {c: 'c12', a: 2.0, b: 4.98, mode: 'panel', fx: [['z', 2.6, 1.3, 50, 50, 2.2], ['t', 2.78, 'BOTTLED THE FA CUP 🍾', 'y'], ['s', 2.78, 'trombone', 0.4], ['rx', 3.75, 1.1]]},
  {c: 'c13', a: 2.8, b: 7.55, mode: 'panel', fx: [['fz', 3.35, 1.2], ['t', 3.98, 'NOT A GOOD SEASON 😬'], ['rx', 4.9, 1.2], ['s', 6.95, 'boom', 0.5], ['t', 7.0, 'CARABAO → UNITED 🤡', 'y']]},
  {c: 'c14', a: 1.35, b: 5.0, mode: 'panel', fx: [['fz', 1.85, 0.75], ['t', 2.0, 'NOWHERE TO BE SEEN 👻'], ['split', 2.6, 1.2], ['z', 4.2, 1.35, 50, 45, 0.8], ['t', 4.32, 'PSG WIN IT 🏆', 'y']]},
  {c: 'c15', a: 0.55, b: 4.6, mode: 'panel', fx: [['fz', 1.0, 1.2], ['t', 1.1, 'NOT IMPORTANT 🤷'], ['d', 2.9], ['lb', 3.0, 1.5], ['z', 3.0, 1.3, 50, 50, 1.5], ['hero', 3.25, 1.4, 'h2']]},
  {c: 'c16', a: 1.1, b: 7.85, mode: 'counter', n: 26, goalT: 3.38, gamesT: 4.64, games: 59, bg: 'ai1', seed: 21, pre: [1.62, 'IMPROVEMENT 📈'], fx: [['card', 6.2, 83, 86, 'r04', 1460]]},
  {c: 'c17', a: 1.8, b: 4.3, mode: 'panel', fx: [['z', 1.9, 1.8, 18, 22, 2.0], ['t', 2.32, '51 GOALS IN 109 GAMES 🔥', 'y']]},
  {card: 'SEASON 3', final: true},
  {c: 'c18', a: 1.3, b: 3.55, mode: 'panel', fx: [['z', 1.5, 1.3, 50, 40, 1.8], ['t', 2.16, 'THIRD & FINAL SEASON']]},
  {c: 'c18', a: 3.72, b: 7.2, mode: 'panel', fx: [['ai', 4.35, 'ai2', 2.7, 'TROPHIES? 🏆'], ['t', 5.4, 'IF ANY 😂', 'y']]},
  {c: 'c18', a: 8.9, b: 13.5, mode: 'panel', fx: [['t', 9.14, 'AGAIN?! 😭', 'y'], ['rx', 9.6, 1.2], ['grid', 10.9, 1.5, '3 IN A ROW: 2ND 🥈'], ['s', 10.9, 'trombone', 0.35], ['t', 12.4, 'CHELSEA WIN THE PREM']]},
  {c: 'c19', a: 1.85, b: 7.0, mode: 'panel', fx: [['fz', 2.3, 0.75], ['ai', 3.05, 'ai2', 1.5, 'FIRST TROPHY!! 🏆', 1], ['s', 3.1, 'cheer', 0.45], ['s', 3.1, 'boom', 0.5], ['split', 4.7, 1.2], ['t', 4.54, 'BEAT LIVERPOOL 🔥'], ['t', 6.18, 'FA CUP ✅', 'y']]},
  {c: 'c20', a: 1.4, b: 4.45, mode: 'panel', fx: [['t', 1.48, 'CARABAO CUP…'], ['s', 2.84, 'scratch', 0.45], ['t', 2.84, 'LIVERPOOL REVENGE 😤', 'y'], ['rx', 3.5, 0.95]]},
  {c: 'c21', a: 2.2, b: 6.05, mode: 'panel', fx: [['z', 2.7, 1.5, 50, 45, 1.4], ['t', 2.8, 'PSG BACK TO BACK 🏆🏆'], ['split', 4.1, 1.5], ['t', 4.08, 'LIKE REAL LIFE 😂', 'y']]},
  {c: 'c21', a: 6.1, b: 10.9, mode: 'panel', fx: [['t', 6.36, "NOT WHY WE'RE HERE"], ['rx', 7.6, 1.15], ['d', 8.8], ['lb', 9.0, 1.9], ['z', 9.2, 1.35, 50, 50, 1.7], ['hero', 9.45, 1.5, 'h3']]},
  {c: 'c22', a: 1.2, b: 7.3, mode: 'counter', n: 31, goalT: 3.88, gamesT: 5.36, games: 53, bg: 'ai4', seed: 33, pre: [2.86, 'BEST SEASON 🔥'], post: [6.42, 'ACTUALLY PRETTY GOOD 👏']},
  {c: 'c23', a: 1.6, b: 3.8, mode: 'panel', fx: [['fz', 1.8, 0.8], ['card', 2.6, 86, 88, 'r03']]},
  {c: 'c23', a: 4.0, b: 6.75, mode: 'panel', fx: [['z', 4.3, 1.3, 50, 50, 2.0], ['t', 4.36, 'ONLY 1 TROPHY IN 3 SEASONS 🤡', 'y'], ['s', 4.9, 'trombone', 0.35], ['rx', 5.4, 0.9]]},
  {c: 'c23', a: 6.85, b: 11.35, mode: 'final', fx: [['hero', 6.9, 1.25, 'h4']]},
  {c: 'c24', a: 0.7, b: 5.55, mode: 'hosts'},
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
const BOOMS = [...EVENTS.filter((x) => x.e[0] === 'rx').map((x) => x.f), ...PIECES.filter((p) => p.card).map((p) => p.from + 4), P('c01').from, at(P('c03'), 3.95), ...TRACK.map((t) => t.f), at(FIN, 8.26), ...EVENTS.filter((x) => x.e[0] === 's' && x.e[2] === 'boom').map((x) => x.f), ...EVENTS.filter((x) => x.e[0] === 'ai').map((x) => x.f)];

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
const MC = 7; // quadros por foto no match cut (~0,23 s)
// match cut no estilo da referência: tela cheia, rosto SEMPRE no mesmo ponto e tamanho, só o fundo muda
const MatchBurst = ({local, n}) => {
  const k = Math.min(n - 1, Math.floor(local / MC)), inCut = local % MC;
  const z = 1.0 + local * 0.0035; // um único zoom contínuo atravessando os cortes
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: '50% 43.5%'}}><Img src={MCI[k % MCI.length]} style={{width: 1920, height: 1080}} /></AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 55% 70% at 50% 45%, transparent 40%, rgba(0,0,0,.75) 100%)'}} />
      <AbsoluteFill style={{background: '#fff', opacity: inCut === 0 ? 0.35 : 0}} />
    </AbsoluteFill>
  );
};
const MatchCut = ({p, f}) => {
  const local = f - p.from;
  const spin = local < p.dur - 10 ? 10 + ((Math.floor(local / 2) * 37) % 90) : null;
  const end = sp(local - (p.dur - 10), 9, 240);
  const all = [...POLA, ...CARDS];
  return (
    <AbsoluteFill style={{background: NAVY}}>
      <LiveBg f={f} />
      {all.map((src, i) => {
        const t = local - i * 2; if (t < 0) return null;
        const y = Math.min(80 + (i % 3) * 230, -500 + t * 70), x = 60 + ((i * 311) % 1500);
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 300, padding: '12px 12px 44px', background: '#fff', boxShadow: '0 16px 30px rgba(0,0,0,.5)', transform: `rotate(${((i * 37) % 30) - 15}deg)`}}><Img src={src} style={{width: 276, height: 276, objectFit: 'cover', display: 'block'}} /></div>;
      })}
      <AbsoluteFill style={{background: 'rgba(8,16,40,.45)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 90, textAlign: 'center'}}><Label text="AND ANTONY FINISHES WITH…" local={local} big /></div>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingTop: 140}}>
        {spin !== null ? <Txt size={330} color={YEL} rot={0} stroke={18}>{spin}</Txt> : <Txt size={330} color={YEL} p={end} rot={-4} stroke={18}>??</Txt>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- LETREIROS novos: etiqueta com caixa, palavra por palavra, destaque e emoji-figurinha ----------
const HOT = /^(\d+\w*|ANTONY|HAALAND|UNITED|PSG|LIVERPOOL|CHELSEA|ARSENAL|SUNDERLAND\?!|CARABAO|AGAIN|AGAIN\?!|FREE|BOTTLED|NOWHERE|GOALS\??!?|TROPHY|TROPHIES\?|FIRST|REVENGE|BEST|STRIKER\?!?|CITY|FINAL|IMPORTANT|LEAGUE)$/;
const isEmoji = (w) => /\p{Extended_Pictographic}/u.test(w);
const Label = ({text, local, kind, big, len = 999}) => {
  const words = text.split(' ').filter((w) => !isEmoji(w));
  const emo = text.split(' ').filter(isEmoji).join(' ');
  const yel = kind === 'y';
  const q = sp(local, 11, 240);
  const fs = big ? 96 : yel ? 104 : 84;
  const rv = interpolate(local, [0, words.length * 1.5 + 3], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', position: 'relative', transform: `perspective(1200px) rotateY(${(1 - q) * -55}deg) rotateX(${(1 - q) * 20}deg) scale(${0.5 + 0.5 * q}) rotate(${yel ? -2.5 : 1.5}deg)`, filter: q < 0.8 ? `blur(${(0.8 - q) * 10}px)` : undefined, opacity: interpolate(local, [len - 5, len], [1, 0], clamp)}}>
      <div style={{position: 'absolute', inset: 0, transform: 'translate(12px, 12px)', background: '#000', borderRadius: 18, clipPath: `inset(-20px ${(1 - rv) * 100}% -20px -20px)`}} />
      <div style={{clipPath: `inset(-30px ${(1 - rv) * 100}% -30px -30px round 18px)`, position: 'relative', display: 'flex', gap: fs * 0.22, background: yel ? YEL : '#fff', border: '7px solid #000', borderRadius: 18, padding: `${fs * 0.1}px ${fs * 0.3}px ${fs * 0.04}px`}}>
        {words.map((w, i) => {
          const wq = sp(local - i * 1.5, 10, 260);
          const hot = HOT.test(w.replace(/[…,.]/g, ''));
          return <span key={i} style={{fontFamily: 'Anton, sans-serif', fontSize: fs, lineHeight: 1.12, color: hot ? (yel ? '#d7263d' : '#1b6fc2') : NAVY, display: 'inline-block', transform: `translateY(${(1 - wq) * 40}px) scale(${0.6 + 0.4 * wq})`, opacity: Math.min(1, wq * 2)}}>{w}</span>;
        })}
      </div>
      {emo && <span style={{position: 'absolute', right: -fs * 1.05, top: -fs * 0.5, fontSize: fs * 1.05, transform: `rotate(${12 + Math.sin(local / 4) * 8}deg) scale(${sp(local - words.length * 2, 8, 260)})`, filter: 'drop-shadow(0 6px 0 rgba(0,0,0,.45))'}}>{emo}</span>}
    </div>
  );
};

// ---------- zoom de reação na cara deles (tela cheia) ----------
const ReactZoomS = ({p, x, f}) => <ReactZoom p={p} local={f - x.f} len={x.e[2]} start={Math.round(p.a * FPS) + (x.f - p.from)} />;
const ReactZoom = ({p, local, len, start}) => {
  const L = Math.round(len * FPS), cam = CAM[p.c];
  const k = interpolate(local, [0, 4, L - 5, L], [0, 1, 1, 0], clamp);
  const sc = 1920 / cam[2], z = interpolate(local, [0, 12], [1.12, 1.0], {...clamp, easing: Easing.bezier(0.2, 0, 0, 1)}) + local * 0.0025;
  const sh = local < 5 ? (5 - local) * 1.4 : 0;
  return (
    <AbsoluteFill style={{opacity: k, background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${z}) translate(${Math.sin(local * 3) * sh}px, ${Math.cos(local * 2.3) * sh}px)`}}>
        <OffthreadVideo muted src={staticFile(`trial/clips/${p.c}.mp4`)} startFrom={start} style={{position: 'absolute', left: -cam[0] * sc, top: -cam[1] * sc - (cam[3] * sc - 1080) / 2, width: 1920 * sc, height: 1080 * sc}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.6) 100%)'}} />
      <AbsoluteFill style={{background: '#fff', opacity: interpolate(local, [0, 4], [0.6, 0], clamp)}} />
      <SpeedLines local={local} len={10} strength={0.4} />
    </AbsoluteFill>
  );
};

// ---------- 2. apresentadores recortados com o tema ATRÁS deles ----------
const Hosts = ({p, f}) => {
  const local = f - p.from;
  const intro = p.c === 'c01';
  const wA = at(p, intro ? 2.5 : 0.8) - p.from, wUp = at(p, intro ? 4.08 : 2.98) - p.from, wCity = at(p, intro ? 4.7 : 4.0) - p.from, w3 = intro ? at(p, 5.45) - p.from : 99999;
  const pa = sp(local - (intro ? 0 : wA), 11, 170);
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
      {false && POLA.map((src, i) => {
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
      {intro && local < 6 && <AbsoluteFill style={{background: '#fff', opacity: interpolate(local, [0, 6], [0.7, 0], clamp)}} />}
      {intro && local < wA && <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center'}}><Label text="HOW MANY GOALS? ⚽" local={local - 3} kind="y" /></div>}
      {intro && local >= wA - 1 && local < wA - 1 + MC * MCI.length && <AbsoluteFill>
        <MatchBurst local={local - wA + 1} n={MCI.length} />
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 90, textAlign: 'center'}}><Label text="ANTONY AS A STRIKER?! 🤡" local={local - wA - 3} kind="y" big /></div>
      </AbsoluteFill>}
      {/* textos na frente */}
      {!intro && local >= wUp && <div style={{position: 'absolute', left: 110, top: 760}}><Label text="WHICH STRIKER? 🤔" local={local - wUp} /></div>}
      {!intro && local >= wCity && <div style={{position: 'absolute', right: 160, top: 880}}><Label text="COMMENT BELOW 👇" local={local - wCity} kind="y" /></div>}
      {intro && local >= wA - 1 + MC * MCI.length && local < w3 && <div style={{position: 'absolute', left: 0, right: 0, top: 700, textAlign: 'center'}}><Label text="UP FRONT FOR CITY 🎯" local={local - wA + 1 - MC * MCI.length} kind="y" big /></div>}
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
// ===== estilo da referência 2: jogo em TELA CHEIA com câmera virtual =====
const SpeedLines = ({local, len = 8, strength = 1}) => {
  const k = interpolate(local, [0, 2, len], [0, 1, 0], clamp) * strength;
  if (k <= 0) return null;
  return (
    <AbsoluteFill style={{opacity: k, background: `repeating-conic-gradient(from ${local * 7}deg at 50% 50%, rgba(255,255,255,.85) 0deg 0.6deg, transparent 0.6deg 7deg)`, WebkitMaskImage: 'radial-gradient(ellipse at center, transparent 38%, #000 75%)', maskImage: 'radial-gradient(ellipse at center, transparent 38%, #000 75%)'}} />
  );
};
const CAM_IN = Easing.bezier(0.33, 0, 0.12, 1);   // arranca e assenta devagar, como operador de câmera
const CAM_OUT = Easing.bezier(0.45, 0, 0.25, 1);
const camAt = (p, local) => {
  // deriva lenta e contínua (Ken Burns) em vez de trancos
  let s = 1.03 + local * 0.0005, ox = 50 + Math.sin(local / 70 + p.i) * 3, oy = 50 + Math.cos(local / 90 + p.i) * 2;
  (p.fx || []).filter((e) => e[0] === 'z').forEach((e) => {
    const zf = at(p, e[1]) - p.from, L = Math.max(30, Math.round(e[5] * FPS) + 10);
    const tin = Math.min(18, Math.round(L * 0.4)), tout = Math.min(16, Math.round(L * 0.35));
    const d = local - zf;
    const k = d < tin ? interpolate(d, [0, tin], [0, 1], {...clamp, easing: CAM_IN}) : interpolate(d, [L - tout, L], [1, 0], {...clamp, easing: CAM_OUT});
    if (k > 0) {
      const target = 1 + (e[2] - 1) * 0.8;
      const hold = d >= tin && d < L - tout ? (d - tin) * 0.0007 : 0; // continua empurrando devagar no hold
      s *= 1 + (target - 1 + hold) * k; ox = ox + (e[3] - ox) * k; oy = oy + (e[4] - oy) * k;
    }
  });
  return {s, ox, oy};
};
// picture-in-picture: as duas bolhas deles por cima da facecam original
const pillBox = (cam) => {
  const W = 660, H = 340;
  const left = Math.max(10, Math.min(1920 - W - 10, cam[0] + cam[2] / 2 - W / 2));
  const top = Math.max(10, Math.min(1080 - H - 10, cam[1] + cam[3] / 2 - H / 2));
  return {left, top, W, H};
};
const PipPill = ({p, f, cam}) => {
  const b = pillBox(cam);
  const e = sp(f - p.from - 2, 13, 170);
  return (
    <div style={{position: 'absolute', left: b.left, top: b.top, width: b.W, height: b.H, transform: `scale(${0.6 + 0.4 * e})`, opacity: Math.min(1, e * 1.5)}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 170, background: `linear-gradient(135deg, ${NAVY}, #24407e)`, border: '7px solid #fff', boxShadow: '0 18px 40px rgba(0,0,0,.55)'}} />
      <Bubble p={p} f={f} who={0} x={18} y={16} d={300} ring={SKY} />
      <Bubble p={p} f={f} who={1} x={342} y={16} d={300} ring={YEL} />
    </div>
  );
};
const FocusPill = ({p, f, cam, k}) => {
  const b = pillBox(cam), S = 1 + 1.15 * k;
  const cx = b.left + b.W / 2, cy = b.top + b.H / 2;
  const x = cx + (960 - cx) * k, y = cy + (520 - cy) * k;
  return (
    <div style={{position: 'absolute', left: x - b.W / 2, top: y - b.H / 2, width: b.W, height: b.H, transform: `scale(${S}) rotate(${(1 - k) * 0 + Math.sin(f / 7) * 0.6 * k}deg)`}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 170, background: `linear-gradient(135deg, ${NAVY}, #24407e)`, border: '7px solid #fff', boxShadow: `0 ${18 + 30 * k}px ${40 + 40 * k}px rgba(0,0,0,.6)`}} />
      <Bubble p={p} f={f} who={0} x={18} y={16} d={300} ring={SKY} />
      <Bubble p={p} f={f} who={1} x={342} y={16} d={300} ring={YEL} />
    </div>
  );
};
const GamePanel = ({p, f, dim = 0}) => {
  const local = f - p.from;
  const dir = p.i % 2 ? 1 : -1;
  const inn = interpolate(local, [0, 11], [1, 0], {...clamp, easing: Easing.bezier(0.2, 0, 0, 1)});
  const c0 = camAt(p, local), c1 = camAt(p, local - 1);
  const vel = Math.min(5, Math.abs(c0.s - c1.s) * 30 + (Math.abs(c0.ox - c1.ox) + Math.abs(c0.oy - c1.oy)) * 0.3);
  const cam = CAM[p.c];
  const zIn = (p.fx || []).filter((e) => e[0] === 'z').map((e) => at(p, e[1]) - p.from).find((zf) => local >= zf && local < zf + 12);
  // zoom de ênfase: a câmera vai até a bolha deles e centraliza
  let fzk = 0;
  (p.fx || []).filter((e) => e[0] === 'fz').forEach((e) => {
    const d = local - (at(p, e[1]) - p.from), L = Math.round(e[2] * FPS) + 8;
    const k = d < 8 ? interpolate(d, [0, 8], [0, 1], {...clamp, easing: CAM_IN}) : interpolate(d, [L - 10, L], [1, 0], {...clamp, easing: CAM_OUT});
    fzk = Math.max(fzk, k);
  });
  const fzT = `scale(${1 + fzk * 0.06})`;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
     <AbsoluteFill style={{transform: fzT, filter: fzk > 0 ? `blur(${fzk * 10}px) brightness(${1 - fzk * 0.45})` : 'none'}}>
      <AbsoluteFill style={{transform: `translateX(${inn * dir * -260}px) scale(${c0.s * (1 + inn * 0.08)})`, transformOrigin: `${c0.ox}% ${c0.oy}%`, filter: `blur(${Math.min(8, inn * 9 + vel)}px) brightness(${1 - dim * 0.55})`}}>
        <OffthreadVideo muted src={staticFile(`trial/clips/${p.c}.mp4`)} startFrom={Math.round(p.a * FPS)} style={{width: 1920, height: 1080}} />
        {cam && fzk === 0 && <PipPill p={p} f={f} cam={cam} />}
      </AbsoluteFill>
     </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 60%, rgba(0,0,0,.45) 100%)'}} />
      {zIn !== undefined && <SpeedLines local={local - zIn} len={12} strength={0.45} />}
      {cam && fzk > 0 && <FocusPill p={p} f={f} cam={cam} k={fzk} />}
    </AbsoluteFill>
  );
};
// divisão na diagonal: cara deles à esquerda, jogo à direita
const SplitDiag = ({p, x, f}) => {
  const local = f - x.f, L = Math.round(x.e[2] * FPS), cam = CAM[p.c];
  const k = interpolate(local, [0, 11, L - 9, L], [0, 1, 1, 0], {...clamp, easing: Easing.bezier(0.33, 0, 0.12, 1)});
  const X = 52 * k, poly = (o) => `polygon(0 0, ${X + o}% 0, ${X - 14 + o}% 100%, 0 100%)`;
  const sc = 1300 / cam[2];
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: '#fff', clipPath: poly(0.9)}} />
      <AbsoluteFill style={{clipPath: poly(0), background: '#000', overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: -cam[0] * sc - 120 + local * 0.8, top: -cam[1] * sc - (cam[3] * sc - 1080) / 2, width: 1920 * sc, height: 1080 * sc, transform: `scale(${1 + local * 0.003})`}}>
          <OffthreadVideo muted src={staticFile(`trial/clips/${p.c}.mp4`)} startFrom={Math.round(p.a * FPS) + (x.f - p.from)} style={{width: '100%', height: '100%'}} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
// grade que se multiplica: 1 -> 4 -> 9 -> 16 reações deles
const GRIDSRC = [['c13', 5.0], ['c06', 2.5], ['c11', 9.0], ['c12', 3.8], ['c18', 9.6], ['c20', 3.6], ['c05', 4.5], ['c21', 7.7], ['c14', 2.5], ['c08', 6.4], ['c02', 3.2], ['c19', 3.5], ['c07', 3.0], ['c15', 1.5], ['c23', 5.4], ['c10', 2.2]];
const GridMul = ({x, f}) => {
  const local = f - x.f, L = Math.round(x.e[2] * FPS);
  const g = local < 6 ? 1 : local < 12 ? 2 : local < 18 ? 3 : 4;
  const z = interpolate(local % 6, [0, 6], [1.25, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const out = interpolate(local, [L - 4, L], [1, 0], clamp);
  const W = 1920 / g, H = 1080 / g;
  return (
    <AbsoluteFill style={{background: '#000', opacity: out, transform: `scale(${local < 24 ? z : 1 + (local - 24) * 0.002})`}}>
      {[...Array(g * g)].map((_, i) => {
        const [c, t] = GRIDSRC[i % GRIDSRC.length], cam = CAM[c], sc = W / cam[2];
        return (
          <div key={i} style={{position: 'absolute', left: (i % g) * W, top: Math.floor(i / g) * H, width: W, height: H, overflow: 'hidden', outline: '3px solid #000'}}>
            <OffthreadVideo muted src={staticFile(`trial/clips/${c}.mp4`)} startFrom={Math.round(t * FPS)} style={{position: 'absolute', left: -cam[0] * sc, top: -cam[1] * sc - (cam[3] * sc - H) / 2, width: 1920 * sc, height: 1080 * sc}} />
          </div>
        );
      })}
      <AbsoluteFill style={{background: '#fff', opacity: local % 6 === 0 && local < 24 ? 0.35 : 0}} />
      {x.e[3] && local >= 18 && <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}><Label text={x.e[3]} local={local - 18} kind="y" big /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
const GamePanelOld = ({p, f, dim = 0}) => {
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
  const enter = sp(f - p.from - who * 4, 13, 170);
  return (
    <div style={{position: 'absolute', left: x, top: y + Math.sin(f / 9 + who * 2) * 4 + (1 - enter) * 120, width: d, height: d, transform: `scale(${1 + lv * 0.05})`}}>
      <div style={{position: 'absolute', inset: -10, borderRadius: '50%', background: `conic-gradient(from ${f * 3}deg, ${ring}, #fff, ${ring})`, boxShadow: '0 18px 40px rgba(5,15,40,.5)'}} />
      <div style={{position: 'absolute', inset: 0, borderRadius: '50%', overflow: 'hidden', background: `radial-gradient(circle at 50% 35%, #9fd0f3, ${who ? '#2f5f9e' : NAVY})`}}>
        <OffthreadVideo muted src={staticFile(`trial/clips/${p.c}.mp4`)} startFrom={Math.round(p.a * FPS)} style={{position: 'absolute', left: d / 2 - (cam[0] + (who ? 0.72 : 0.28) * cam[2]) * (d * 1.75 / cam[3]), top: d * 0.5 - (cam[1] + 0.34 * cam[3]) * (d * 1.75 / cam[3]), width: 1920 * (d * 1.75 / cam[3]), height: 1080 * (d * 1.75 / cam[3])}} />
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
      {p.pre && local >= wPre && local < t0 + 4 && <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}><Label text={p.pre[1]} local={local - wPre} kind="y" big /></AbsoluteFill>}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingBottom: 220}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 420, lineHeight: 0.9, color: YEL, WebkitTextStroke: '18px #000', paintOrder: 'stroke fill', textShadow: '0 20px 0 #000', transform: `scale(${0.4 + 0.6 * big})`}}>{local >= t0 ? n : ''}</div>
        {local >= wG && <Txt size={130} p={sp(local - wG, 10, 230)} rot={-3}>GOALS ⚽</Txt>}
        {local >= wGm && <div style={{marginTop: 20}}><Txt size={90} color={SKY} p={sp(local - wGm, 10, 230)} rot={3}>IN {p.games} GAMES</Txt></div>}
      </AbsoluteFill>
      {p.post && local >= wPost && <div style={{position: 'absolute', left: 0, right: 0, top: 60, textAlign: 'center'}}><Label text={p.post[1]} local={local - wPost} /></div>}
    </AbsoluteFill>
  );
};

// ---------- FINAL: rajada de fotos -> 82 ----------
const Final = ({p, f}) => {
  const local = f - p.from;
  const wN = at(p, 8.26) - p.from, wG = at(p, 9.02) - p.from, wGm = at(p, 9.82) - p.from, wPill = wGm + 14;
  if (local < wN - 4) {
    return (
      <AbsoluteFill>
        <MatchBurst local={local} n={MCI.length} />
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 90, textAlign: 'center'}}><Label text="AND ANTONY FINISHES WITH…" local={local} kind="y" big /></div>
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
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 110, textAlign: 'center'}}><Label text={e[4]} local={local - 3} kind="y" big /></div>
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
  const cm = CAM[pieceAt(f).c];
  const tr = m === 'panel' && cm && cm[0] > 900 && cm[1] < 100;
  return (
    <div style={{position: 'absolute', right: tr ? 720 : 40, top: 26, width: 130, height: 130, borderRadius: 24, background: YEL, border: '6px solid #000', boxShadow: '0 9px 0 rgba(0,0,0,.45)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', transform: `scale(${q}) rotate(${(1 - q) * 60}deg)`}}>
      <div style={{fontFamily: 'Montserrat, sans-serif', fontWeight: 900, fontSize: 20}}>SEASON</div>
      <div style={{fontFamily: 'Anton, sans-serif', fontSize: 72, lineHeight: 1}}>{done.length}</div>
    </div>
  );
};
const SeasonCard = ({text, local, fin}) => {
  const inn = interpolate(local, [-8, 0], [-1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  const out = interpolate(local, [CARD, CARD + 8], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  return (
    <AbsoluteFill style={{transform: `translateX(${(inn + out) * 2200}px) skewX(-10deg)`, background: fin ? 'repeating-linear-gradient(-45deg, #d7263d 0 80px, #b81d31 80px 160px)' : `repeating-linear-gradient(-45deg, ${SKY} 0 80px, #5d9dcf 80px 160px)`}}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 250, color: '#fff', WebkitTextStroke: `16px ${NAVY}`, paintOrder: 'stroke fill', transform: `scale(${0.4 + 0.6 * sp(local - 3, 10, 200)}) skewX(10deg) rotate(-2deg)`, textShadow: `0 18px 0 ${NAVY}`}}>{text}</div>
        {fin && <div style={{position: 'absolute', top: 700, transform: 'skewX(10deg)'}}><Label text="THE FINAL ONE 😮‍💨" local={local - 6} kind="y" /></div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const POPS = EVENTS.filter((x) => x.e[0] === 't').sort((a, b) => a.f - b.f).map((x, i, arr) => ({...x, end: Math.min(x.f + 44, arr[i + 1] ? arr[i + 1].f : 1e9)}));
const Pop = ({text, kind, local, len}) => (
  <div style={{position: 'absolute', left: 0, width: 1920, top: kind === 'y' ? 700 : 760, textAlign: 'center', transform: `translateY(${interpolate(local, [len - 5, len], [0, -40], clamp)}px)`}}>
    <Label text={text} kind={kind} local={local} len={len} />
  </div>
);
const Letterbox = ({local, len}) => {
  const L = Math.round(len * FPS);
  const k = interpolate(local, [0, 4, L - 4, L], [0, 1, 1, 0], clamp);
  return <><div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 130 * k, background: '#000'}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 130 * k, background: '#000'}} /></>;
};


// ---------- destaque do Antony (estilo "character intro") ----------
const HEROS = {
  h1: {acc: '#ff2e88', x: 0.40, dy: 230, tag: 'HOW DID HE DO? 👀', sub: 'SEASON 1 · Nº21 · ST'},
  h2: {acc: '#1fe07a', x: 0.45, dy: 40, tag: 'HOW MANY GOALS? 👀', sub: 'SEASON 2 · OVR 86'},
  h3: {acc: '#2f7bff', x: 0.42, dy: 60, tag: 'SEASON 3 GOALS?! 👀', sub: 'SEASON 3 · OVR 88'},
  h4: {acc: '#ffcc1f', x: 0.6, dy: 20, tag: 'THE VERDICT', sub: 'FINAL · 3 SEASONS'},
};
const BAR = Array.from({length: 46}, (_, i) => 2 + ((i * 7919) % 5) * 2);
const Barcode = ({w = 300, h = 70, color = '#fff'}) => {
  let x = 0;
  return <svg width={w} height={h} viewBox={`0 0 ${BAR.reduce((a, b) => a + b + 2, 0)} 10`} preserveAspectRatio="none">{BAR.map((b, i) => { const r = <rect key={i} x={x} y={0} width={b} height={10} fill={color} />; x += b + 2; return r; })}</svg>;
};
const Hero = ({x}) => {
  const f = useCurrentFrame();
  const [, , len, key] = x.e;
  const L = Math.round(len * FPS);
  const H = HEROS[key];
  const acc = H.acc;
  const inP = sp(f - 3, 14, 170);
  const out = interpolate(f, [L - 7, L], [0, 1], clamp);
  const flash = interpolate(f, [5, 10], [1, 0], clamp);
  const inv = f === Math.round(L * 0.5) || f === Math.round(L * 0.5) + 1;
  const zoom = 1 + f * 0.0028;
  const vid = (alpha) => staticFile(`trial/hero/${key}.${alpha ? 'webm' : 'mp4'}`);
  const VH = 1340, VW = VH * 720 / 1280;
  const cx = 1920 * H.x;
  const wipes = ['#0b0b0b', '#e9dcc3', '#6e1b2c'];
  const wipeX = (i, t0) => interpolate(f, [t0 + i * 2, t0 + i * 2 + 10], [-1.4, 1.4], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const show = f >= 6 && f < L - 3;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      {show && (
        <AbsoluteFill style={{filter: inv ? 'invert(1)' : 'none', transform: `scale(${zoom * (1 + (1 - inP) * 0.25)}) rotate(${(1 - inP) * -7}deg) translateX(${out * -700}px)`}}>
          {/* fundo P&B + duotone */}
          <AbsoluteFill style={{background: '#000'}}>
            <OffthreadVideo muted src={vid(false)} style={{position: 'absolute', width: 1920, height: 1920 * 1280 / 720, top: -(1920 * 1280 / 720 - 1080) * 0.42, left: 0, filter: 'grayscale(1) contrast(1.35) brightness(.75) blur(5px)'}} />
            <AbsoluteFill style={{background: acc, mixBlendMode: 'multiply', opacity: 0.85}} />
            <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 35%, rgba(0,0,0,.7) 100%)'}} />
          </AbsoluteFill>
          {/* barras horizontais */}
          {[[150, acc, 1], [930, '#fff', -1], [980, acc, -1]].map(([y, c, d], i) => (
            <div key={i} style={{position: 'absolute', top: y, left: 0, width: 1920, height: i === 0 ? 34 : 14, background: c, transform: `translateX(${d * (1 - sp(f - 6 - i * 2, 16, 160)) * 1920}px)`, boxShadow: `0 0 24px ${c}`}} />
          ))}
          {/* nome gigante atrás */}
          <div style={{position: 'absolute', top: 150, left: 0, width: 1920, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: 'Anton, sans-serif', fontSize: 600, lineHeight: 1, letterSpacing: 10 + (1 - inP) * 120, color: '#fff', transform: `translateX(${90 - f * 3.2}px) scaleY(${0.6 + 0.4 * inP})`, textShadow: `0 0 60px ${acc}`}}>ANTONY</div>
          <div style={{position: 'absolute', top: -170, left: 0, width: 1920, whiteSpace: 'nowrap', fontFamily: 'Anton, sans-serif', fontSize: 300, lineHeight: 1, color: 'transparent', WebkitTextStroke: `3px ${acc}`, opacity: 0.8, transform: `translateX(${-400 + f * 4}px)`}}>ANTONY ANTONY ANTONY</div>
          {/* recorte colorido com brilho neon */}
          <div style={{position: 'absolute', left: cx - VW / 2, top: -VH * 0.07 + (H.dy || 0), width: VW, height: VH, transform: `translateX(${(1 - inP) * 300}px) scale(${1.02 + f * 0.0022})`, transformOrigin: '50% 30%', filter: `drop-shadow(0 0 5px ${acc}) drop-shadow(0 0 16px ${acc}) drop-shadow(0 0 38px ${acc})`}}>
            <OffthreadVideo transparent muted src={vid(true)} style={{width: VW, height: VH}} />
          </div>
          {/* HUD */}
          <div style={{position: 'absolute', left: cx + VW * 0.32, top: 260, transform: `translateY(${Math.sin(f / 6) * 6}px)`, opacity: sp(f - 12), fontFamily: 'Montserrat, sans-serif', fontWeight: 800, color: '#fff', fontSize: 22, letterSpacing: 3, textShadow: '0 2px 6px #000'}}>
            <Barcode w={260} h={56} />
            <div style={{marginTop: 8}}>ID 0021-MCFC-{String(1000 + f * 37).slice(-4)}</div>
            <div>SUBJECT: ANTONY</div>
            <div style={{color: acc}}>{H.sub}</div>
          </div>
          {[[cx - 260, 120, 0], [cx + 200, 120, 90], [cx + 200, 560, 180], [cx - 260, 560, 270]].map(([bx, by, r], i) => (
            <div key={i} style={{position: 'absolute', left: bx, top: by, width: 60, height: 60, borderTop: `6px solid ${acc}`, borderLeft: `6px solid ${acc}`, transform: `rotate(${r}deg) scale(${1.6 - 0.6 * sp(f - 8 - i)})`, opacity: sp(f - 8 - i)}} />
          ))}
          {/* placa com o nome */}
          <div style={{position: 'absolute', left: 90, bottom: 150, transform: `translateX(${(1 - sp(f - 10, 14, 180)) * -700}px) skewX(-10deg)`}}>
            <div style={{display: 'inline-block', background: '#fff', color: '#0b0b0b', fontFamily: 'Anton, sans-serif', fontSize: 96, lineHeight: 1.05, padding: '4px 28px', boxShadow: `10px 10px 0 ${acc}`}}>ANTONY</div>
            <div style={{marginTop: 14, display: 'inline-block', marginLeft: 20, background: '#0b0b0b', color: '#fff', fontFamily: 'Montserrat, sans-serif', fontWeight: 900, fontSize: 40, padding: '6px 18px', border: `3px solid ${acc}`}}>{H.tag}</div>
          </div>
        </AbsoluteFill>
      )}
      {/* wipes diagonais de entrada e saída */}
      {wipes.map((c, i) => <div key={`wi${i}`} style={{position: 'absolute', top: -200, left: 260, width: 1400, height: 1480, background: c, transform: `translateX(${wipeX(i, 0) * 1900}px) skewX(-22deg)`}} />)}
      {wipes.map((c, i) => <div key={`wo${i}`} style={{position: 'absolute', top: -200, left: 260, width: 1400, height: 1480, background: c, transform: `translateX(${wipeX(2 - i, L - 11) * 1900}px) skewX(-22deg)`}} />)}
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
    </AbsoluteFill>
  );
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

          </Sequence>
        ))}
        {EVENTS.filter((x) => x.e[0] === 'timeline' && f >= x.f && f < x.p.from + x.p.dur).map((x, i) => <Timeline key={i} local={f - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'r').map((x, i) => <Sequence key={`re${i}`} from={x.f} durationInFrames={Math.round(x.e[2] * FPS)}><Reaction p={x.p} f={f} local={f - x.f} len={x.e[2]} /></Sequence>)}
        {EVENTS.filter((x) => x.e[0] === 'split').map((x, i) => <Sequence key={`sp${i}`} from={x.f} durationInFrames={Math.round(x.e[2] * FPS)}><SplitDiag p={x.p} x={x} f={f} /></Sequence>)}
        {EVENTS.filter((x) => x.e[0] === 'grid').map((x, i) => <Sequence key={`gr${i}`} from={x.f} durationInFrames={Math.round(x.e[2] * FPS)}><GridMul x={x} f={f} /></Sequence>)}
        {EVENTS.filter((x) => x.e[0] === 'rx').map((x, i) => <Sequence key={`rx${i}`} from={x.f} durationInFrames={Math.round(x.e[2] * FPS)}><ReactZoomS p={x.p} x={x} f={f} /></Sequence>)}
        {EVENTS.filter((x) => x.e[0] === 'ai' && f >= x.f && f < x.f + x.e[3] * FPS).map((x, i) => <AiShot key={i} e={x.e} local={f - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'card' && f >= x.f && f < x.f + 52).map((x, i) => <CardFlip key={i} e={x.e} local={f - x.f} />)}
        {POPS.filter((x) => f >= x.f && f < x.end).map((x, i) => <Pop key={i} text={x.e[2]} kind={x.e[3]} local={f - x.f} len={x.end - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'lb' && f >= x.f && f < x.f + x.e[2] * FPS).map((x, i) => <Letterbox key={i} local={f - x.f} len={x.e[2]} />)}
        <Tracker f={f} />
        <SeasonBadge f={f} />
      </AbsoluteFill>
      {EVENTS.filter((x) => x.e[0] === 'hero').map((x, i) => <Sequence key={`he${i}`} from={x.f - 4} durationInFrames={Math.round(x.e[2] * FPS) + 4}><Hero x={x} /></Sequence>)}
      {PIECES.filter((q) => q.card && f >= q.from - 8 && f < q.from + q.dur + 8).map((q, i) => <SeasonCard key={i} text={q.card} fin={q.final} local={f - q.from} />)}

      {/* ---------- som ---------- */}
      {PIECES.filter((q) => q.c).map((q, i) => (
        <Sequence key={`v${i}`} from={q.from} durationInFrames={q.dur}>
          <Audio src={staticFile(`trial/clips/${q.c}.mp4`)} startFrom={Math.round(q.a * FPS)} volume={(fr) => interpolate(fr, [0, 2, q.dur - 3, q.dur], [0, 1, 1, 0], clamp)} />
        </Sequence>
      ))}
      <Audio src={staticFile('trial/music.wav')} volume={(fr) => {
        const card = PIECES.some((q) => q.card && fr >= q.from - 6 && fr < q.from + q.dur);
        const m = PIECES[0];
        const fin = fr >= at(FIN, 8.26) - 4 && fr < FIN.from + FIN.dur;
        return (fr < m.from + m.dur ? 0.09 : card ? 0.4 : fin ? 0.3 : 0.1) * interpolate(fr, [DUR - 30, DUR], [1, 0], clamp);
      }} />
      {(() => {
        const m = PIECES[0], S = [];
        const h = P('c01');
        const wA0 = at(h, 2.5) - 1;
        for (let k = 0; k < MCI.length; k++) S.push(<Sequence key={`sh${k}`} from={wA0 + k * MC} durationInFrames={10}><Audio src={staticFile('trial/shutter.wav')} volume={0.5} /></Sequence>);
        S.push(<Sequence key="ris" from={m.from} durationInFrames={45}><Audio src={staticFile('trial/riser.wav')} volume={0.35} /></Sequence>);
        S.push(<Sequence key="shf0" from={m.from} durationInFrames={40}><Audio src={staticFile('trial/shuffle.wav')} volume={0.5} /></Sequence>);
        S.push(<Sequence key="scr" from={m.from + m.dur - 10} durationInFrames={30}><Audio src={staticFile('trial/scratch.wav')} volume={0.6} /></Sequence>);
        S.push(<Sequence key="up" from={wA0 + MC * MCI.length} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.4} /></Sequence>);
        S.push(<Sequence key="hb" from={h.from} durationInFrames={60}><Audio src={staticFile('trial/boom.wav')} volume={0.55} /></Sequence>);
        S.push(<Sequence key="ha" from={at(h, 2.5)} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.45} /></Sequence>);
        S.push(<Sequence key="hq" from={h.from + 3} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.25} /></Sequence>);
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
        for (let k = 0; k < Math.min(MCI.length, Math.ceil((at(FIN, 8.26) - 4 - FIN.from) / MC)); k++) S.push(<Sequence key={`fs${k}`} from={FIN.from + k * MC} durationInFrames={10}><Audio src={staticFile('trial/shutter.wav')} volume={0.45} /></Sequence>);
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
        PIECES.filter((q) => q.mode === 'panel').forEach((q, i) => S.push(<Sequence key={`wp${i}`} from={q.from} durationInFrames={20}><Audio src={staticFile('trial/whip.wav')} volume={0.1} /></Sequence>));
        return S;
      })()}
      {EVENTS.map((x, i) => {
        const e = x.e;
        if (e[0] === 's') return <Sequence key={i} from={x.f} durationInFrames={90}><Audio src={staticFile(`trial/${e[2]}.wav`)} volume={e[3]} /></Sequence>;
        if (e[0] === 't') return <Sequence key={i} from={x.f} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.14} /></Sequence>;
        if (e[0] === 'd') return <Sequence key={i} from={x.f} durationInFrames={60}><Audio src={staticFile('trial/drumroll.wav')} volume={0.45} /></Sequence>;
        if (e[0] === 'card') return <React.Fragment key={i}><Sequence from={x.f} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.35} /></Sequence><Sequence from={x.f + 10} durationInFrames={30}><Audio src={staticFile('trial/flip.wav')} volume={0.6} /></Sequence><Sequence from={x.f + 20} durationInFrames={60}><Audio src={staticFile('trial/ding.wav')} volume={0.4} /></Sequence><Sequence from={x.f + 20} durationInFrames={40}><Audio src={staticFile('trial/sparkle.wav')} volume={0.3} /></Sequence></React.Fragment>;
        if (e[0] === 'ai') return <React.Fragment key={i}><Sequence from={x.f - 6} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.4} /></Sequence><Sequence from={x.f} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.35} /></Sequence></React.Fragment>;
        if (e[0] === 'split') return <Sequence key={i} from={x.f} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.4} /></Sequence>;
        if (e[0] === 'grid') return <React.Fragment key={i}>{[0, 6, 12, 18].map((d) => <Sequence key={d} from={x.f + d} durationInFrames={12}><Audio src={staticFile('trial/shutter.wav')} volume={0.4} /></Sequence>)}</React.Fragment>;
        if (e[0] === 'z') return <Sequence key={i} from={x.f} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.16} /></Sequence>;
        if (e[0] === 'rx') return <React.Fragment key={i}><Sequence from={x.f} durationInFrames={30}><Audio src={staticFile('trial/whip.wav')} volume={0.35} /></Sequence><Sequence from={x.f} durationInFrames={40}><Audio src={staticFile('trial/hit.wav')} volume={0.3} /></Sequence></React.Fragment>;
        if (e[0] === 'hero') return <React.Fragment key={i}><Sequence from={x.f - 6} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.5} /></Sequence><Sequence from={x.f + 2} durationInFrames={60}><Audio src={staticFile('trial/boom.wav')} volume={0.55} /></Sequence><Sequence from={x.f + 3} durationInFrames={12}><Audio src={staticFile('trial/shutter.wav')} volume={0.45} /></Sequence><Sequence from={x.f + Math.round(x.e[2] * FPS * 0.5) - 4} durationInFrames={30}><Audio src={staticFile('trial/hit.wav')} volume={0.35} /></Sequence><Sequence from={x.f + Math.round(x.e[2] * FPS) - 10} durationInFrames={30}><Audio src={staticFile('trial/whip.wav')} volume={0.35} /></Sequence></React.Fragment>;
        if (e[0] === 'fz') return <Sequence key={i} from={x.f - 3} durationInFrames={30}><Audio src={staticFile('trial/whoosh.wav')} volume={0.22} /></Sequence>;
        if (e[0] === 'r') return <Sequence key={i} from={x.f} durationInFrames={30}><Audio src={staticFile('trial/pop_b.wav')} volume={0.25} /></Sequence>;
        return null;
      })}
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Full4" component={Full} durationInFrames={DUR} fps={FPS} width={1920} height={1080} />);
