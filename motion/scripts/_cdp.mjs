// _cdp.mjs (modificado pelo ambrosio-edit-viral: busca do Chrome no Windows) - shared zero-dependency Chrome DevTools Protocol helper (used by brand.mjs and render.mjs).
// Not a CLI. Exports: findChrome, launchChrome, CDP, parseArgs, die.
//
//   const br = await launchChrome({ args: [...extra flags] });
//   const page = await br.newPage({ width: 1920, height: 1080, scale: 1 });
//   await page.goto(url);  await page.eval('document.title');  await page.shot({format:'png'});
//   await br.close();
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

export function die(msg, code = 1) { console.error(`error: ${msg}`); process.exit(code); }

// Leading '//' comment block of a script, used as --help text.
export function helpFrom(metaUrl) {
  const out = [];
  for (const l of fs.readFileSync(new URL(metaUrl), 'utf8').split('\n')) {
    if (l.startsWith('#!')) continue;
    if (l.startsWith('//')) out.push(l.replace(/^\/\/ ?/, '')); else break;
  }
  return out.join('\n');
}

// [ambrosio-edit-viral] modificado: também procura o Chrome/Edge do Windows e o chrome-headless-shell do cache do HyperFrames.
function hyperframesChrome() {
  const root = path.join(os.homedir(), '.cache', 'hyperframes', 'chrome', 'chrome-headless-shell');
  try {
    for (const v of fs.readdirSync(root).sort().reverse()) {
      for (const sub of ['chrome-headless-shell-win64/chrome-headless-shell.exe', 'chrome-headless-shell-mac-arm64/chrome-headless-shell',
        'chrome-headless-shell-mac-x64/chrome-headless-shell', 'chrome-headless-shell-linux64/chrome-headless-shell']) {
        const p = path.join(root, v, sub); if (fs.existsSync(p)) return p;
      }
    }
  } catch { /* sem cache */ }
  return null;
}
export function findChrome() {
  const pf = process.env['PROGRAMFILES'] || 'C:\Program Files', pf86 = process.env['PROGRAMFILES(X86)'] || 'C:\Program Files (x86)', la = process.env.LOCALAPPDATA || '';
  const c = [process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary',
    path.join(pf, 'Google/Chrome/Application/chrome.exe'), path.join(pf86, 'Google/Chrome/Application/chrome.exe'),
    la && path.join(la, 'Google/Chrome/Application/chrome.exe'),
    path.join(pf86, 'Microsoft/Edge/Application/msedge.exe'), path.join(pf, 'Microsoft/Edge/Application/msedge.exe'),
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', hyperframesChrome()];
  const p = c.find((x) => x && fs.existsSync(x));
  if (!p) die('Google Chrome not found (install Chrome or set CHROME_PATH)');
  return p;
}

// Minimal argv parser: flags = {name: 'string'|'bool'}; returns {pos:[], opt:{}}
export function parseArgs(argv, flags) {
  const pos = [], opt = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const [k, inline] = a.slice(2).split(/=(.*)/s);
      if (!(k in flags)) die(`unknown option --${k} (try --help)`);
      if (flags[k] === 'bool') opt[k] = true;
      else {
        const v = inline !== undefined ? inline : argv[++i];
        if (v === undefined) die(`--${k} needs a value`);
        opt[k] = v;
      }
    } else pos.push(a);
  }
  return { pos, opt };
}

export class CDP {
  constructor(ws) {
    this.ws = ws; this.id = 0; this.pending = new Map(); this.handlers = [];
    ws.addEventListener('message', (e) => {
      const m = JSON.parse(typeof e.data === 'string' ? e.data : Buffer.from(e.data).toString());
      if (m.id !== undefined) {
        const p = this.pending.get(m.id);
        if (!p) return;
        this.pending.delete(m.id); clearTimeout(p.timer);
        if (m.error) p.rej(new Error(`${p.method}: ${m.error.message}`)); else p.res(m.result || {});
      } else for (const h of [...this.handlers]) if (h.method === m.method && (!h.sid || h.sid === m.sessionId)) h.fn(m.params || {}, m);
    });
    ws.addEventListener('close', () => {
      for (const p of this.pending.values()) { clearTimeout(p.timer); p.rej(new Error(`${p.method}: connection closed`)); }
      this.pending.clear(); this.closed = true;
    });
  }
  static async connect(url) {
    const ws = new WebSocket(url);
    await new Promise((res, rej) => {
      ws.addEventListener('open', res, { once: true });
      ws.addEventListener('error', () => rej(new Error('cannot connect to ' + url)), { once: true });
    });
    return new CDP(ws);
  }
  send(method, params = {}, sessionId, timeout = 60000) {
    return new Promise((res, rej) => {
      if (this.closed) return rej(new Error(`${method}: connection closed`));
      const id = ++this.id;
      const timer = setTimeout(() => { this.pending.delete(id); rej(new Error(`${method}: timeout after ${timeout}ms`)); }, timeout);
      this.pending.set(id, { res, rej, method, timer });
      this.ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    });
  }
  on(method, fn, sid) { const h = { method, fn, sid }; this.handlers.push(h); return () => { this.handlers = this.handlers.filter((x) => x !== h); }; }
}

export async function launchChrome({ args = [], width = 1920, height = 1080, headless = true } = {}) {
  const exe = findChrome();
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'md-chrome-'));
  const flags = [
    headless ? '--headless=new' : '', '--remote-debugging-port=0', `--user-data-dir=${dir}`,
    `--window-size=${width},${height}`, '--no-first-run', '--no-default-browser-check', '--disable-extensions',
    '--disable-sync', '--hide-scrollbars', '--mute-audio', '--force-color-profile=srgb', '--disable-dev-shm-usage',
    '--autoplay-policy=no-user-gesture-required', '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
    '--disable-backgrounding-occluded-windows', '--disable-features=Translate,MediaRouter,OptimizationHints',
    '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-popup-blocking', ...args, 'about:blank',
  ].filter(Boolean);
  const proc = spawn(exe, flags, { stdio: ['ignore', 'ignore', 'pipe'] });
  let dead = false, errTail = '';
  proc.on('exit', () => { dead = true; });
  const wsUrl = await new Promise((res, rej) => {
    const t = setTimeout(() => rej(new Error('Chrome did not report a DevTools URL in 25s\n' + errTail.slice(-600))), 25000);
    proc.stderr.on('data', (d) => {
      errTail += d; const m = /DevTools listening on (ws:\/\/\S+)/.exec(errTail);
      if (m) { clearTimeout(t); res(m[1]); }
    });
    proc.on('exit', (c) => { clearTimeout(t); rej(new Error(`Chrome exited early (code ${c})\n${errTail.slice(-600)}`)); });
  });
  const cdp = await CDP.connect(wsUrl);
  let closed = false;
  const close = async () => {
    if (closed) return; closed = true;
    try { await cdp.send('Browser.close', {}, undefined, 3000); } catch {}
    try { cdp.ws.close(); } catch {}
    if (!dead) { proc.kill('SIGTERM'); await new Promise((r) => { proc.once('exit', r); setTimeout(() => { try { proc.kill('SIGKILL'); } catch {} r(); }, 2000); }); }
    try { fs.rmSync(dir, { recursive: true, force: true }); } catch {}
  };
  process.on('exit', () => { try { proc.kill('SIGKILL'); } catch {} try { fs.rmSync(dir, { recursive: true, force: true }); } catch {} });
  for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { close().finally(() => process.exit(130)); });
  const version = (await cdp.send('Browser.getVersion')).product;

  async function newPage({ width: w = width, height: h = height, scale = 1 } = {}) {
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    const send = (m, p, t) => cdp.send(m, p, sessionId, t);
    const page = {
      sessionId, targetId, send, cdp,
      on: (ev, fn) => cdp.on(ev, fn, sessionId),
      async setViewport(vw, vh, s = 1) {
        await send('Emulation.setDeviceMetricsOverride', { width: vw, height: vh, deviceScaleFactor: s, mobile: false });
      },
      async eval(expression, { timeout = 60000 } = {}) {
        const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }, timeout);
        if (r.exceptionDetails) {
          const d = r.exceptionDetails;
          throw new Error('page eval: ' + (d.exception?.description || d.text || 'exception').split('\n')[0]);
        }
        return r.result.value;
      },
      async goto(url, { timeout = 30000 } = {}) {
        const loaded = new Promise((res) => { const off = page.on('Page.loadEventFired', () => { off(); res(true); }); setTimeout(() => { off(); res(false); }, timeout); });
        const r = await send('Page.navigate', { url });
        if (r.errorText) throw new Error(`navigation failed: ${r.errorText} (${url})`);
        return loaded; // false = load event timed out (page may still be usable)
      },
      async shot({ format = 'png', quality = 90, clip, beyond = false } = {}) {
        const r = await send('Page.captureScreenshot', { format, ...(format === 'jpeg' ? { quality } : {}), ...(clip ? { clip } : {}), captureBeyondViewport: beyond }, 60000);
        return Buffer.from(r.data, 'base64');
      },
      close: () => cdp.send('Target.closeTarget', { targetId }).catch(() => {}),
    };
    await send('Page.enable'); await send('Runtime.enable');
    await page.setViewport(w, h, scale);
    await send('Page.bringToFront').catch(() => {});
    return page;
  }
  return { cdp, proc, version, newPage, close, exe };
}

// Page-side seek helpers (window.__mdPrepare / __mdInfo / __mdFrame). Moved here from render.mjs by ambrosio-edit-viral.
export const PAGE_LIB = `(() => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const raf2 = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const vids = () => [...document.querySelectorAll('video')];
  window.__mdPrepare = async () => {
    const out = [];
    try { await document.fonts.ready; } catch (e) {}
    await Promise.all([...document.images].map((i) => (i.decode ? i.decode().catch(() => out.push('image failed: ' + (i.currentSrc || i.src))) : null)));
    await Promise.all(vids().map((v) => v.readyState >= 2 ? 0 : new Promise((r) => { v.addEventListener('loadeddata', r, { once: true }); v.addEventListener('error', () => { out.push('video failed: ' + v.currentSrc); r(); }, { once: true }); setTimeout(r, 8000); })));
    if (window.__ready && typeof window.__ready.then === 'function') await window.__ready;
    else if (typeof window.__ready === 'function') await window.__ready();
    for (const m of document.querySelectorAll('video,audio')) { m.muted = true; m.volume = 0; try { m.pause(); } catch (e) {} }
    return out;
  };
  window.__mdInfo = () => {
    const main = document.querySelector('[data-composition-id="main"]');
    const tls = window.__timelines && typeof window.__timelines === 'object' ? window.__timelines : null;
    let d = null, how = null;
    if (typeof window.__duration === 'number') { d = window.__duration; how = 'window.__duration'; }
    else if (main && parseFloat(main.getAttribute('data-duration')) > 0) { d = parseFloat(main.getAttribute('data-duration')); how = 'data-duration'; }
    else if (tls && tls.main && typeof tls.main.duration === 'function') { d = tls.main.duration(); how = '__timelines.main.duration()'; }
    else if (window.gsap && gsap.globalTimeline) { d = gsap.globalTimeline.duration(); how = 'gsap.globalTimeline.duration()'; }
    const strat = typeof window.__seek === 'function' ? '__seek' : (tls && Object.keys(tls).length ? '__timelines' : (window.gsap && gsap.globalTimeline ? 'gsap.globalTimeline' : 'none'));
    return { duration: d, durationFrom: how, strategy: strat, timelines: tls ? Object.keys(tls) : [],
      width: main ? parseInt(main.getAttribute('data-width')) || null : null, height: main ? parseInt(main.getAttribute('data-height')) || null : null,
      videos: vids().length };
  };
  window.__mdFrame = async (t) => {
    if (typeof window.__seek === 'function') { await window.__seek(t); }
    else if (window.__timelines && typeof window.__timelines === 'object' && Object.keys(window.__timelines).length) {
      const names = Object.keys(window.__timelines).sort((a, b) => (a === 'main') - (b === 'main'));
      for (const n of names) { const tl = window.__timelines[n]; if (tl && typeof tl.seek === 'function') { if (tl.pause) tl.pause(); tl.seek(t, false); } }
    } else if (window.gsap && gsap.globalTimeline) { gsap.globalTimeline.pause(); gsap.globalTimeline.seek(t, false); }
    for (const a of document.getAnimations ? document.getAnimations() : []) {
      if (typeof CSSTransition !== 'undefined' && a instanceof CSSTransition) continue;
      try { a.pause(); a.currentTime = t * 1000; } catch (e) {}
    }
    for (const m of document.querySelectorAll('audio')) { m.muted = true; try { m.pause(); } catch (e) {} }
    await Promise.all(vids().map(async (v) => {
      v.muted = true; try { v.pause(); } catch (e) {}
      const dur = isFinite(v.duration) ? v.duration : 1e9;
      const target = Math.min(Math.max(0, t - (parseFloat(v.dataset.start) || 0) + (parseFloat(v.dataset.mediaStart) || 0)), Math.max(0, dur - 0.001));
      if (Math.abs(v.currentTime - target) < 0.0005 && !v.seeking) return;
      await new Promise((res) => { const to = setTimeout(res, 3000); v.addEventListener('seeked', () => { clearTimeout(to); res(); }, { once: true }); v.currentTime = target; });
      if (v.requestVideoFrameCallback) await new Promise((r) => { const to = setTimeout(r, 150); v.requestVideoFrameCallback(() => { clearTimeout(to); r(); }); });
    }));
    await raf2();
    return true;
  };
  return true;
})()`;
