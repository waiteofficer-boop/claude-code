// busca no YouTube (aba geral e filtro Shorts) e salva print + lista de títulos/views
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const out = process.argv[2]; const qs = process.argv.slice(3);
  const b = await chromium.launch(); const p = await b.newPage({ locale: 'pt-BR', viewport: { width: 1280, height: 1400 } });
  fs.mkdirSync(out, { recursive: true });
  let n = 0;
  for (const q of qs) for (const [tab, sp] of [['videos', '&sp=EgIQAQ%253D%253D'], ['shorts', '&sp=EgIQCQ%253D%253D']]) {
    await p.goto('https://www.youtube.com/results?search_query=' + encodeURIComponent(q) + sp + '&hl=pt-BR&gl=BR', { waitUntil: 'domcontentloaded' });
    await p.waitForTimeout(4500);
    try { const bt = await p.$('button:has-text("Rejeitar tudo"), button:has-text("Reject all")'); if (bt) { await bt.click(); await p.waitForTimeout(3000); } } catch (e) {}
    const r = await p.evaluate(() => { const o = []; const walk = x => { if (!x || typeof x !== 'object') return;
        if (x.videoRenderer) { const v = x.videoRenderer; o.push([v.title?.runs?.[0]?.text, v.viewCountText?.simpleText || '', v.ownerText?.runs?.[0]?.text || '']); }
        if (x.shortsLockupViewModel) { const v = x.shortsLockupViewModel; o.push(['[short] ' + (v.overlayMetadata?.primaryText?.content || ''), v.overlayMetadata?.secondaryText?.content || '', '']); }
        for (const k in x) walk(x[k]); }; walk(window.ytInitialData); return o.slice(0, 12); });
    n++; const f = out + '/' + String(n).padStart(2, '0') + '_' + tab + '.png';
    await p.screenshot({ path: f });
    console.log('### [' + tab + '] ' + q + '  -> ' + f); r.forEach(x => console.log('   ' + x.join(' | ')));
  }
  await b.close(); })();
