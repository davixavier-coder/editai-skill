#!/usr/bin/env node
// continuidade.mjs — mede se cada cena NASCE da anterior (algo atravessa a fronteira e se mexe) ou só a SUBSTITUI (slide).
//
// Uso: node continuidade.mjs <film/index.html> [--at 4.4,9.5,12.1] [--janela 0.2] [--out relatorio.json]
//   --at       tempos (s) das fronteiras entre beats. Sem --at, lê window.__beats ([t, ...] ou [{t}, ...]) da composição.
//              {t, hit: true} = batida (corte seco, toque, carimbo): conta no ritmo, não precisa de passagem.
//   --janela   quanto antes/depois da fronteira olhar (padrão 0,2 s).
// Pra cada fronteira, procura elementos com id visíveis dos dois lados que andaram ou mudaram de escala
// ("atravessou"). Elemento que fica parado nos dois lados é "fixo" (não conta: é objeto pregado, não passagem).
// Nota = fronteiras atravessadas / fronteiras. < 0,5 REPROVA (é slideshow), < 0,75 aviso, >= 0,75 ok.
// Ritmo: a maior cena tem que ter >= 4x a menor; se não, aviso (corte de metrônomo).
// Saída 1 se reprovar.
// shortcut: só enxerga o DOM; o que está dentro de canvas/WebGL precisa vir de window.__track(t) -> {id: [x, y, w, h]}.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launchChrome, parseArgs, die, PAGE_LIB } from '../motion/scripts/_cdp.mjs';

const { pos, opt } = parseArgs(process.argv.slice(2), { at: 'v', janela: 'v', out: 'v' });
const src = pos[0] || die('uso: node continuidade.mjs <film/index.html> [--at t1,t2,...]');
if (!fs.existsSync(src)) die(`não achei: ${src}`);
const d = Number(opt.janela ?? 0.2);

const SNAP = `(async (t) => {
  await window.__mdFrame(t);
  const W = innerWidth, H = innerHeight, out = {};
  for (const el of document.querySelectorAll('body [id]')) {
    if (el.closest('script,style,defs,template')) continue;
    if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= +getComputedStyle(e).opacity;
    if (o < 0.05) continue;
    const r = el.getBoundingClientRect();
    const vw = Math.min(W, r.right) - Math.max(0, r.left), vh = Math.min(H, r.bottom) - Math.max(0, r.top);
    if (vw <= 0 || vh <= 0 || vw * vh < 0.002 * W * H) continue;
    if (r.width * r.height > 0.9 * W * H) continue; // chão/câmera/mundo do tamanho da tela ou maior não é passagem
    out[el.id] = [r.left, r.top, r.width, r.height];
  }
  if (typeof window.__track === 'function') Object.assign(out, await window.__track(t));
  return JSON.stringify({ W, H, out });
})`;

const browser = await launchChrome({ args: ['--allow-file-access-from-files'] });
let code = 0;
try {
  const page = await browser.newPage({ width: 1080, height: 1920 });
  await page.goto(pathToFileURL(path.resolve(src)).href, { timeout: 45000 });
  await page.eval(PAGE_LIB);
  await page.eval('window.__mdPrepare()', { timeout: 60000 });
  const info = await page.eval('window.__mdInfo()');
  await page.setViewport(info.width || 1080, info.height || 1920, 1);
  const dur = info.duration;

  const beats = (opt.at ? String(opt.at).split(',').map(Number) : JSON.parse(await page.eval('JSON.stringify(window.__beats || [])')))
    .map((b) => (typeof b === 'number' ? { t: b } : b)).filter((b) => Number.isFinite(b.t) && b.t > 0).sort((a, b) => a.t - b.t);
  const at = beats.filter((b) => !b.hit).map((b) => b.t);
  if (!at.length) die('sem fronteiras: passe --at 4.4,9.5,... ou defina window.__beats na composição');

  const snap = async (t) => JSON.parse(await page.eval(`${SNAP}(${t})`, { timeout: 30000 }));
  const rows = [];
  for (const t of at) {
    const a = await snap(Math.max(0, t - d)), b = await snap(t + d);
    const diag = Math.hypot(a.W, a.H), atravessou = [], fixo = [];
    for (const id of Object.keys(a.out)) {
      if (!b.out[id]) continue;
      const [x0, y0, w0, h0] = a.out[id], [x1, y1, w1, h1] = b.out[id];
      const anda = Math.hypot(x1 + w1 / 2 - x0 - w0 / 2, y1 + h1 / 2 - y0 - h0 / 2) / diag;
      const escala = Math.abs(Math.log(Math.max(1, w1 * h1) / Math.max(1, w0 * h0))) / 2;
      (anda > 0.02 || escala > 0.1 ? atravessou : fixo).push(id);
    }
    rows.push({ t, atravessou, fixo });
  }

  const nota = rows.filter((r) => r.atravessou.length).length / rows.length;
  for (const r of rows) {
    const s = r.atravessou.length ? `atravessa: ${r.atravessou.slice(0, 4).join(', ')}` : 'NADA atravessa (troca de slide)';
    console.log(`${r.t.toFixed(2).padStart(6)}s  ${s}${r.fixo.length ? `   | fixo: ${r.fixo.slice(0, 3).join(', ')}` : ''}`);
  }
  const verdict = nota < 0.5 ? 'REPROVA' : nota < 0.75 ? 'AVISO' : 'OK';
  console.log(`\ncontinuidade ${nota.toFixed(2)}  ${verdict}  (${rows.length} fronteiras)`);

  let ritmo = null;
  if (dur > 0) {
    const marks = [0, ...beats.map((b) => b.t).filter((t) => t < dur), dur], len = marks.slice(1).map((m, i) => m - marks[i]).filter((x) => x > 0);
    ritmo = Math.max(...len) / Math.min(...len);
    console.log(`ritmo       maior/menor cena = ${ritmo.toFixed(1)}x  ${ritmo >= 4 ? 'OK' : 'AVISO: cenas do mesmo tamanho leem como slide (alvo >= 4x)'}`);
  }
  if (opt.out) fs.writeFileSync(opt.out, JSON.stringify({ nota, verdict, ritmo, fronteiras: rows }, null, 1) + '\n');
  if (verdict === 'REPROVA') code = 1;
} finally {
  await browser.close();
}
process.exit(code);
