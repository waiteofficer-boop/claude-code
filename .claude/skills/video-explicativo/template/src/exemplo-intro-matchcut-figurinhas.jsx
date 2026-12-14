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
  {c: 'c09', a: 1.0, b: 5.2, mode: 'counter'},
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
const P = (c) => PIECES.find((p) => p.c === c);
const pieceAt = (f) => PIECES.find((p) => f >= p.from && f < p.from + p.dur) || PIECES[PIECES.length - 1];
const levelAt = (f) => {
  const p = pieceAt(f);
  if (!p.c) return 0;
  const arr = LV[p.c] || [];
  return arr[Math.min(arr.length - 1, Math.max(0, Math.round(p.a * FPS + (f - p.from))))] || 0;
};
const GOAL25 = at(P('c09'), 2.02);
const BOOMS = [at(P('c02'), 5.1), at(P('c06'), 2.2), at(P('c03'), 3.95), GOAL25, P('c01').from, ...PIECES.filter((p) => p.card).map((p) => p.from + 4)];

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
  const wA = at(p, 2.5) - p.from, wUp = at(p, 4.08) - p.from, wCity = at(p, 4.7) - p.from, w3 = at(p, 5.45) - p.from;
  const pa = sp(local - wA, 11, 170);
  return (
    <AbsoluteFill>
      <LiveBg f={f} />
      <AbsoluteFill style={{opacity: 0.45, transform: `scale(${1.1 + local * 0.002})`}}><Img src={staticFile('trial/ai/ai1.png')} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(5px)'}} /></AbsoluteFill>
      {/* texto atrás das pessoas */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 30, textAlign: 'center', opacity: Math.min(1, pa * 1.5), transform: `translateY(${(1 - pa) * 140}px) scale(${0.85 + 0.15 * pa})`}}>
        <span style={{fontFamily: 'Anton, sans-serif', fontSize: 470, lineHeight: 1, color: '#fff', WebkitTextStroke: `14px ${NAVY}`, paintOrder: 'stroke fill', letterSpacing: 6, textShadow: `0 20px 0 ${NAVY}`}}>ANTONY</span>
      </div>
      <div style={{position: 'absolute', left: 0, bottom: -70, width: 1920, height: 1080, transform: `scale(${1.02 + local * 0.0012})`, transformOrigin: '50% 100%', filter: Outline}}>
        <OffthreadVideo transparent muted src={staticFile(`trial/matte/${p.c}.webm`)} startFrom={Math.round(p.a * FPS)} style={{width: 1920, height: 1080}} />
      </div>
      {local >= wA && local < wUp + 6 && POLA.map((src, i) => {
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
      {local >= wUp && <div style={{position: 'absolute', left: 120, top: 700}}><Txt size={120} p={sp(local - wUp, 10, 230)} rot={-5}>UP FRONT 🎯</Txt></div>}
      {local >= wCity && <div style={{position: 'absolute', right: 120, top: 760}}><Txt size={120} color={SKY} p={sp(local - wCity, 10, 230)} rot={4}>FOR CITY</Txt></div>}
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
        <OffthreadVideo src={staticFile(`trial/clips/${p.c}.mp4`)} startFrom={Math.round(p.a * FPS)} style={{width: PW, height: PH}} />
        {cam && <div style={{position: 'absolute', left: cam[0] * PS, top: cam[1] * PS, width: cam[2] * PS, height: cam[3] * PS, background: `repeating-linear-gradient(-45deg, ${NAVY} 0 26px, #1d3070 26px 52px)`, backgroundPosition: `${(f * 2) % 74}px 0`, display: 'flex', alignItems: 'center', justifyContent: 'center', borderTop: cam[1] > 0 ? '5px solid #fff' : undefined, borderLeft: cam[0] > 0 ? '5px solid #fff' : undefined, borderRight: cam[0] === 0 ? '5px solid #fff' : undefined}}>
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
      <OffthreadVideo transparent muted src={staticFile(`trial/matte/${p.c}.webm`)} startFrom={Math.round(p.a * FPS + (f - p.from) - local)} style={{width: W, height: H}} />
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
const SIM = (() => {
  const R = 64, G = 2800, FLOOR = 1080 - 6, L = 40, RIGHT = 1880, N = 25, SUB = 10, DT = 1 / FPS / SUB, FR = 200;
  let seed = 7;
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
})();

const Counter = ({p, f}) => {
  const local = f - p.from;
  const w25 = GOAL25 - p.from, w50 = at(p, 3.16) - p.from;
  const n = Math.round(interpolate(local, [w25 - 14, w25 + 6], [0, 25], {...clamp, easing: Easing.out(Easing.cubic)}));
  const big = sp(local - w25 + 14, 10, 200);
  const t0 = w25 - 14;
  const balls = SIM.balls.map((b, i) => {
    const k = local - t0 - b.spawn;
    if (k < 0) return {show: false};
    const fr = SIM.frames[Math.min(SIM.frames.length - 1, local - t0)];
    return {show: true, x: fr[i][0], y: fr[i][1], rot: fr[i][2]};
  });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${1.08 + local * 0.0015})`}}><Img src={staticFile('trial/ai/ai4.png')} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(8,16,40,.5)'}} />
      {balls.map((b, i) => b.show ? <div key={i} style={{position: 'absolute', left: b.x - 64, top: b.y - 64, filter: 'drop-shadow(0 8px 6px rgba(0,0,0,.45))', transform: `rotate(${b.rot}deg)`}}><Ball /></div> : null)}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingBottom: 220}}>
        <div style={{fontFamily: 'Anton, sans-serif', fontSize: 420, lineHeight: 0.9, color: YEL, WebkitTextStroke: '18px #000', paintOrder: 'stroke fill', textShadow: '0 20px 0 #000', transform: `scale(${0.4 + 0.6 * big})`}}>{local >= w25 - 14 ? n : ''}</div>
        {local >= w25 && <Txt size={130} p={sp(local - w25, 10, 230)} rot={-3}>GOALS ⚽</Txt>}
        {local >= w50 && <div style={{marginTop: 20}}><Txt size={90} color={SKY} p={sp(local - w50, 10, 230)} rot={3}>IN 50 GAMES</Txt></div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- placar, contador de temporada, cartelas ----------
const Tracker = ({f}) => {
  const start = P('c02').from;
  if (f < start || pieceAt(f).mode === 'match') return null;
  const v = f < GOAL25 - 14 ? null : Math.round(interpolate(f - GOAL25 + 14, [0, 20], [0, 25], {...clamp, easing: Easing.out(Easing.cubic)}));
  const hot = f >= GOAL25 - 14 && f < GOAL25 + 25;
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
  const card = PIECES.find((p) => p.card);
  if (f < card.from + CARD) return null;
  const q = sp(f - card.from - CARD, 9, 240);
  return (
    <div style={{position: 'absolute', right: 40, top: 26, width: 130, height: 130, borderRadius: 24, background: YEL, border: '6px solid #000', boxShadow: '0 9px 0 rgba(0,0,0,.45)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', transform: `scale(${q}) rotate(${(1 - q) * 60}deg)`}}>
      <div style={{fontFamily: 'Montserrat, sans-serif', fontWeight: 900, fontSize: 20}}>SEASON</div>
      <div style={{fontFamily: 'Anton, sans-serif', fontSize: 72, lineHeight: 1}}>1</div>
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
const Pop = ({text, kind, local}) => (
  <div style={{position: 'absolute', left: PX, width: PW, top: kind === 'y' ? 560 : 640, textAlign: 'center', opacity: interpolate(local, [36, 44], [1, 0], clamp)}}>
    <Txt size={kind === 'y' ? 138 : 106} color={kind === 'y' ? YEL : '#fff'} p={sp(local, 10, 230)} rot={kind === 'y' ? -3 : 2}>{text}</Txt>
  </div>
);
const Letterbox = ({local, len}) => {
  const L = Math.round(len * FPS);
  const k = interpolate(local, [0, 4, L - 4, L], [0, 1, 1, 0], clamp);
  return <><div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 130 * k, background: '#000'}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 130 * k, background: '#000'}} /></>;
};

const Intro = () => {
  const f = useCurrentFrame();
  const p = pieceAt(f);
  const shake = BOOMS.reduce((a, b) => { const d = f - b; return d >= 0 && d < 10 ? a + (10 - d) * 1.6 : a; }, 0);
  return (
    <AbsoluteFill style={{background: NAVY, overflow: 'hidden'}}>
      <LiveBg f={f} />
      <AbsoluteFill style={{transform: `translate(${Math.sin(f * 2.7) * shake}px, ${Math.cos(f * 2.1) * shake}px)`}}>
        {PIECES.map((q, i) => (
          <Sequence key={i} from={q.from} durationInFrames={q.dur}>
            {q.card ? null : q.mode === 'match' ? <MatchCut p={q} f={f} /> : q.mode === 'hosts' ? <Hosts p={q} f={f} /> : q.mode === 'stickers' ? <Stickers p={q} f={f} /> : q.mode === 'counter' ? <Counter p={q} f={f} /> : <GamePanel p={q} f={f} />}
          </Sequence>
        ))}
        {p.mode === 'panel' && <>
          <Bubble p={p} f={f} who={0} x={1555} y={150} d={320} ring={SKY} />
          <Bubble p={p} f={f} who={1} x={1555} y={560} d={320} ring={YEL} />
        </>}
        {EVENTS.filter((x) => x.e[0] === 'timeline' && f >= x.f && f < x.p.from + x.p.dur).map((x, i) => <Timeline key={i} local={f - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'r' && f >= x.f && f < x.f + x.e[2] * FPS).map((x, i) => <Reaction key={i} p={x.p} f={f} local={f - x.f} len={x.e[2]} />)}
        {EVENTS.filter((x) => x.e[0] === 't' && f >= x.f && f < x.f + 44).map((x, i) => <Pop key={i} text={x.e[2]} kind={x.e[3]} local={f - x.f} />)}
        {EVENTS.filter((x) => x.e[0] === 'lb' && f >= x.f && f < x.f + x.e[2] * FPS).map((x, i) => <Letterbox key={i} local={f - x.f} len={x.e[2]} />)}
        <Tracker f={f} />
        <SeasonBadge f={f} />
      </AbsoluteFill>
      {PIECES.filter((q) => q.card && f >= q.from - 8 && f < q.from + q.dur + 8).map((q, i) => <SeasonCard key={i} text={q.card} local={f - q.from} />)}

      {/* ---------- som ---------- */}
      <Audio src={staticFile('trial/music.wav')} volume={(fr) => {
        const card = PIECES.some((q) => q.card && fr >= q.from - 6 && fr < q.from + q.dur);
        const m = PIECES[0];
        return (fr < m.from + m.dur ? 0.06 : card ? 0.4 : 0.12) * interpolate(fr, [DUR - 30, DUR], [1, 0.4], clamp);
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
        const c = P('c09');
        SIM.hits.filter((h, i, a) => i === 0 || h - a[i - 1] >= 2).forEach((h, i) => S.push(<Sequence key={`b${i}`} from={GOAL25 - 14 + h} durationInFrames={10}><Audio src={staticFile('trial/ball.wav')} volume={0.12 + (i % 3) * 0.04} /></Sequence>));
        S.push(<Sequence key="g25" from={GOAL25} durationInFrames={60}><Audio src={staticFile('trial/boom.wav')} volume={0.6} /></Sequence>);
        S.push(<Sequence key="g25d" from={GOAL25 + 2} durationInFrames={60}><Audio src={staticFile('trial/ding.wav')} volume={0.4} /></Sequence>);
        S.push(<Sequence key="g50" from={at(c, 3.16)} durationInFrames={20}><Audio src={staticFile('trial/popk.wav')} volume={0.25} /></Sequence>);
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
        if (e[0] === 'r') return <Sequence key={i} from={x.f} durationInFrames={30}><Audio src={staticFile('trial/pop_b.wav')} volume={0.25} /></Sequence>;
        return null;
      })}
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Intro30" component={Intro} durationInFrames={DUR} fps={FPS} width={1920} height={1080} />);
