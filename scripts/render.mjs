#!/usr/bin/env node
// Blocky Shorts renderer driver — zero npm dependencies (talks to headless Chrome over the DevTools protocol).
//
//   node render.mjs check   <project>                      validate story, write build/info.json + build/events.json
//   node render.mjs preview <project> [--every 0.5|--times 1,2.5] [--scale 0.5] [--cols 6] [--out name.jpg] [--frames]
//                                                           -> build/preview/sheet.jpg (+ single frames with --frames)
//   node render.mjs scan    <project> [--every 0.25]           -> build/scan.json (early QA: dark frames, blocky framing)
//   node render.mjs frames  <project> [--fps 30] [--from N] [--to M] [--budget 280] [--workers 1] [--gpu]
//                                                           -> build/frames/00000.jpg ... (resumable; skips existing)
//
// Env: CHROME_PATH to force a browser binary.
import { spawn, execSync } from 'node:child_process';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [cmd, projArg, ...rest] = process.argv.slice(2);
const opt = {}; for (let i = 0; i < rest.length; i++) { if (rest[i].startsWith('--')) { const k = rest[i].slice(2); const v = rest[i + 1] && !rest[i + 1].startsWith('--') ? rest[++i] : true; opt[k] = v; } }
if (!cmd || !projArg) { console.log(fs.readFileSync(fileURLToPath(import.meta.url)).toString().split('\n').slice(1, 10).join('\n')); process.exit(1); }
const PROJ = path.resolve(projArg); const BUILD = path.join(PROJ, 'build'); fs.mkdirSync(BUILD, { recursive: true });
if (!fs.existsSync(path.join(PROJ, 'story.json'))) { console.error('No story.json in ' + PROJ); process.exit(1); }
// engine selection: story.engine === 'motion' -> engines/motion, otherwise the legacy blocky engine
const ENGINE_KIND = (() => { try { return JSON.parse(fs.readFileSync(path.join(PROJ, 'story.json'), 'utf8')).engine === 'motion' ? 'motion' : 'blocky'; } catch { return 'blocky'; } })();
const ENGINE_ENTRY = ENGINE_KIND === 'motion' ? '/engines/motion/index.html' : '/engine/index.html';
const ENGINE_DIRS = ENGINE_KIND === 'motion' ? [path.join(SKILL, 'engines', 'motion'), path.join(SKILL, 'engines', 'motion', 'data')] : [path.join(SKILL, 'engine', 'js')];

// ---------------------------------------------------------------- find chrome
export function findChrome() {
  const c = [process.env.CHROME_PATH];
  const probeCmd = process.platform === 'win32' ? 'where' : 'command -v';
  for (const n of ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'chrome-headless-shell', 'headless_shell']) {
    try { const out = execSync(`${probeCmd} ${n}`, { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim().split(/\r?\n/)[0]; if (out) c.push(out.trim()); } catch { }
  }
  c.push('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium', 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe');
  const home = os.homedir();
  for (const base of [path.join(home, '.cache/ms-playwright'), path.join(home, '.cache/puppeteer'), path.join(home, 'Library/Caches/ms-playwright'), '/ms-playwright', '/opt/pw-browsers']) {
    try { for (const f of walk(base, 4)) if (/(chrome|headless_shell|chrome-headless-shell|Chromium)(\.exe)?$/.test(f) && fs.statSync(f).isFile()) c.push(f); } catch { }
  }
  return c.find(p => p && fs.existsSync(p));
}
function* walk(dir, depth) { if (depth < 0) return; for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, e.name); if (e.isDirectory()) yield* walk(p, depth - 1); else yield p; } }

// ---------------------------------------------------------------- content-addressed cache key
function sha256File(p) {
  try { return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'); }
  catch { return null; }
}
function computeCacheKey(extra = {}) {
  const h = crypto.createHash('sha256');
  h.update('bs-v2-cache\n');
  h.update('story:' + (sha256File(path.join(PROJ, 'story.json')) || '') + '\n');
  h.update('timing:' + (sha256File(path.join(BUILD, 'timing.json')) || '') + '\n');
  h.update('engine:' + ENGINE_KIND + '\n');
  for (const jsDir of ENGINE_DIRS) {
    if (!fs.existsSync(jsDir)) continue;
    for (const f of fs.readdirSync(jsDir).sort()) {
      if (/\.(js|json|html)$/.test(f)) h.update(`${path.basename(jsDir)}/${f}:${sha256File(path.join(jsDir, f))}\n`);
    }
  }
  h.update('html:' + (sha256File(path.join(SKILL, ENGINE_ENTRY.slice(1))) || '') + '\n');
  h.update('extra:' + JSON.stringify(extra) + '\n');
  return h.digest('hex');
}
function isValidJpeg(p) {
  try {
    const st = fs.statSync(p);
    if (st.size < 256) return false;
    const fd = fs.openSync(p, 'r');
    const hdr = Buffer.alloc(3); const ftr = Buffer.alloc(2);
    fs.readSync(fd, hdr, 0, 3, 0);
    fs.readSync(fd, ftr, 0, 2, st.size - 2);
    fs.closeSync(fd);
    return hdr[0] === 0xff && hdr[1] === 0xd8 && hdr[2] === 0xff && ftr[0] === 0xff && ftr[1] === 0xd9;
  } catch { return false; }
}

// ---------------------------------------------------------------- static server: skill at /, project at /project/
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.otf': 'font/otf', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg' };
function serve() {
  const missing = [];
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]);
    const file = u.startsWith('/project/') ? path.join(PROJ, u.slice(9)) : path.join(SKILL, u);
    fs.readFile(file, (e, d) => {
      if (e) { if (!u.endsWith('favicon.ico') && !u.endsWith('timing.json')) missing.push(u); r.writeHead(404); r.end(); return; }
      r.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      r.end(d);
    });
  });
  return new Promise(res => srv.listen(0, '127.0.0.1', () => res({ srv, missing })));
}
// ---------------------------------------------------------------- minimal CDP client
async function getWS() { if (globalThis.WebSocket) return globalThis.WebSocket; try { return (await import('ws')).default; } catch { console.error('Need Node 22+ (built-in WebSocket) or `npm i ws`.'); process.exit(1); } }
async function launch(chrome, gpu) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'bs-chrome-'));
  const args = ['--headless=new', '--no-sandbox', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--mute-audio', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-background-networking', '--disable-component-update', '--no-default-browser-check', '--disable-sync', '--ignore-gpu-blocklist', 'about:blank'];
  if (!gpu) args.unshift('--use-angle=swiftshader', '--enable-unsafe-swiftshader');
  const p = spawn(chrome, args, { stdio: ['ignore', 'ignore', 'pipe'] });
  const wsUrl = await new Promise((res, rej) => { let buf = ''; const to = setTimeout(() => rej(new Error('Chrome did not start:\n' + buf)), 30000); p.stderr.on('data', d => { buf += d; const m = buf.match(/DevTools listening on (ws:\/\/\S+)/); if (m) { clearTimeout(to); res(m[1]); } }); p.on('exit', c => rej(new Error('Chrome exited ' + c + '\n' + buf))); });
  const WS = await getWS(); const ws = new WS(wsUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0; const pend = new Map();
  ws.onmessage = (m) => { const msg = JSON.parse(typeof m.data === 'string' ? m.data : m.data.toString()); if (msg.id && pend.has(msg.id)) { const { res, rej } = pend.get(msg.id); pend.delete(msg.id); msg.error ? rej(new Error(msg.error.message)) : res(msg.result); } };
  const send = (method, params = {}, sessionId, timeoutMs = 45000) => new Promise((res, rej) => {
    const i = ++id;
    const to = setTimeout(() => { if (pend.has(i)) { pend.delete(i); rej(new Error(`CDP timeout (${timeoutMs}ms): ${method}`)); } }, timeoutMs);
    pend.set(i, { res: v => { clearTimeout(to); res(v); }, rej: e => { clearTimeout(to); rej(e); } });
    ws.send(JSON.stringify({ id: i, method, params, sessionId }));
  });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const evaluate = async (expr, timeoutMs = 60000) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }, sessionId, timeoutMs); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  const close = () => {
    try { ws.close(); } catch { }
    try { p.kill('SIGTERM'); } catch { }
    setTimeout(() => { try { p.kill('SIGKILL'); } catch { } try { fs.rmSync(dir, { recursive: true, force: true }); } catch { } }, 150).unref?.();
  };
  return { send, sessionId, evaluate, close };
}
async function openEngine(chrome, port, missing, q = '') {
  const b = await launch(chrome, !!opt.gpu);
  await b.send('Page.navigate', { url: `http://127.0.0.1:${port}${ENGINE_ENTRY}?project=/project/${q}` }, b.sessionId);
  const timeoutMs = Number(opt.timeout || 90) * 1000;
  const t0 = Date.now();
  while (true) {
    if (missing.includes(ENGINE_ENTRY)) { b.close(); throw new Error(`Engine entry missing (404 ${ENGINE_ENTRY}) at SKILL=` + SKILL); }
    const st = await b.evaluate('JSON.stringify({ready: !!window.READY, err: window.ENGINE_ERROR || null})', 15000).catch(() => '{}');
    const s = JSON.parse(st || '{}'); if (s.ready) break; if (s.err) { b.close(); throw new Error('Engine error: ' + s.err); }
    if (Date.now() - t0 > timeoutMs) { b.close(); throw new Error(`Engine did not become ready in ${timeoutMs / 1000}s (missing: ${missing.join(', ') || 'none'})`); }
    await new Promise(r => setTimeout(r, 250));
  }
  return b;
}
const save = (file, dataUrl) => fs.writeFileSync(file, Buffer.from(dataUrl.split(',')[1], 'base64'));

// ---------------------------------------------------------------- main
const chrome = findChrome();
if (!chrome) { console.error('No Chrome/Chromium found. Run scripts/setup.sh, or set CHROME_PATH.'); process.exit(2); }
const { srv, missing } = await serve(); const port = srv.address().port;
const qs = (o) => Object.entries(o).filter(([, v]) => v != null).map(([k, v]) => `&${k}=${v}`).join('');
try {
  if (cmd === 'check') {
    const b = await openEngine(chrome, port, missing, qs({ scale: .25 }));
    const info = await b.evaluate('ENGINE.info()'); const ev = await b.evaluate('ENGINE.events()');
    fs.writeFileSync(path.join(BUILD, 'info.json'), JSON.stringify(info, null, 1)); fs.writeFileSync(path.join(BUILD, 'events.json'), JSON.stringify(ev, null, 1));
    console.log(`OK  duration ${info.duration.toFixed(2)}s  ${info.shots.length} shots  ${info.lines.length} lines  timing: ${info.timing}  sound events: ${ev.length}`);
    info.shots.forEach(s => console.log(`  shot ${s.i + 1}  ${s.start.toFixed(2)}–${s.end.toFixed(2)}s  [${s.set}]  ${s.lines.join(' / ')}`));
    if (info.warnings.length) { console.log('\nWARNINGS:'); info.warnings.forEach(w => console.log('  - ' + w)); } else console.log('\nNo warnings.');
    b.close();
  } else if (cmd === 'preview') {
    const scale = Number(opt.scale || .5); const fps = Number(opt.fps || 30);
    const b = await openEngine(chrome, port, missing, qs({ scale, fps, q: .85 }));
    const info = await b.evaluate('ENGINE.info()');
    let times = opt.times ? String(opt.times).split(',').map(Number) : null;
    if (!times) { const every = Number(opt.every || 0); times = every ? [] : info.shots.flatMap(s => [s.start + .05, (s.start + s.end) / 2, s.end - .08]); if (every) for (let t = 0; t < info.duration; t += every) times.push(+t.toFixed(3)); }
    const dir = path.join(BUILD, 'preview'); fs.mkdirSync(dir, { recursive: true });
    const cols = Number(opt.cols || 6); const name = opt.out || 'sheet.jpg';
    save(path.join(dir, name), await b.evaluate(`ENGINE.sheet(${JSON.stringify(times)}, ${cols}, ${Number(opt.thumb || 240)})`, 120000));
    if (opt.frames) for (const t of times) save(path.join(dir, `t${t.toFixed(2).padStart(6, '0')}.jpg`), await b.evaluate(`ENGINE.frameAt(${t})`, 60000));
    b.close(); console.log(`contact sheet (${times.length} frames): ${path.join(dir, name)}`);
    const w = info.warnings; if (w.length) { console.log('WARNINGS:'); w.forEach(x => console.log('  - ' + x)); }
  } else if (cmd === 'frames') {
    const fps = Number(opt.fps || 0) || undefined; const workers = Number(opt.workers || 1); const budget = Number(opt.budget || 0) * 1000;
    const scale = opt.scale != null ? Number(opt.scale) : undefined;
    const q = opt.q != null ? Number(opt.q) : undefined;
    const dir = path.join(BUILD, 'frames'); fs.mkdirSync(dir, { recursive: true });
    const probe = await openEngine(chrome, port, missing, qs({ fps, scale: scale ?? .25 })); const info = await probe.evaluate('ENGINE.info()'); probe.close();
    const outW = scale != null ? info.renderWidth : info.width;
    const outH = scale != null ? info.renderHeight : info.height;
    const cacheKey = computeCacheKey({ fps: info.fps, scale: scale ?? 1, q: q ?? .93, w: outW, h: outH, backend: opt.gpu ? 'gpu' : 'swiftshader' });
    const manifestPath = path.join(BUILD, 'cache_manifest.json');
    let prevManifest = null;
    try { prevManifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8')); } catch { }
    const force = !!opt.force || !!opt['no-cache'];
    const cacheHit = !force && prevManifest && prevManifest.key === cacheKey;
    if (!cacheHit && prevManifest) {
      const stale = fs.readdirSync(dir).filter(f => f.endsWith('.jpg'));
      if (stale.length) {
        console.log(`Cache invalidated (${force ? 'forced' : 'inputs/engine/settings changed'}): clearing ${stale.length} stale frame(s).`);
        for (const f of stale) { try { fs.unlinkSync(path.join(dir, f)); } catch { } }
      }
    }
    fs.writeFileSync(path.join(BUILD, 'render.json'), JSON.stringify({ fps: info.fps, frames: info.frames, duration: info.duration, width: outW, height: outH, cacheKey }, null, 1));
    const from = Number(opt.from || 0), to = Math.min(Number(opt.to ?? info.frames), info.frames);
    const todo = []; let corrupt = 0;
    for (let i = from; i < to; i++) {
      const fp = path.join(dir, String(i).padStart(5, '0') + '.jpg');
      if (fs.existsSync(fp)) {
        if (isValidJpeg(fp)) continue;
        corrupt++; try { fs.unlinkSync(fp); } catch { }
      }
      todo.push(i);
    }
    if (corrupt) console.log(`Removed ${corrupt} corrupt/empty frame(s) for re-render.`);
    console.log(`${info.frames} frames @ ${info.fps}fps (${info.duration.toFixed(2)}s, ${outW}x${outH}). ${todo.length} to render, ${workers} worker(s). cache: ${cacheHit ? 'hit' : 'miss'}`);
    const T0 = Date.now(); let done = 0, stopped = false;
    await Promise.all(Array.from({ length: workers }, async (_, w) => {
      const b = await openEngine(chrome, port, missing, qs({ fps, scale, q }));
      try {
        for (let k = w; k < todo.length; k += workers) {
          if (budget && Date.now() - T0 > budget) { stopped = true; break; }
          const i = todo[k];
          const dataUrl = await b.evaluate(`ENGINE.frame(${i})`, 60000);
          save(path.join(dir, String(i).padStart(5, '0') + '.jpg'), dataUrl);
          done++;
          if (done % 30 === 0) { const el = (Date.now() - T0) / 1000; console.log(`  ${done}/${todo.length}  ${el.toFixed(0)}s elapsed, ~${(el / done * (todo.length - done)).toFixed(0)}s left`); }
        }
      } finally { b.close(); }
    }));
    const renderedCount = fs.readdirSync(dir).filter(f => f.endsWith('.jpg') && isValidJpeg(path.join(dir, f))).length;
    fs.writeFileSync(manifestPath, JSON.stringify({ key: cacheKey, fps: info.fps, frames: info.frames, rendered: renderedCount, width: outW, height: outH, updatedAt: new Date().toISOString() }, null, 1));
    const left = todo.length - done;
    console.log(stopped || left ? `PAUSED: ${left} frames left — run the same command again to continue.` : `DONE: all ${info.frames} frames in ${dir}`);
  } else if (cmd === 'scan') {  // early QA sweep: luma every --every s (default .25) + blocky framing at 3 points per shot -> build/scan.json
    const b = await openEngine(chrome, port, missing, qs({ scale: Number(opt.scale || .25), fps: Number(opt.fps || 30), q: .6 }));
    const info = await b.evaluate('ENGINE.info()'); const every = Number(opt.every || .25); const times = []; for (let t = 0; t < info.duration; t += every) times.push(+t.toFixed(3));
    const luma = await b.evaluate(`ENGINE.luma(${JSON.stringify(times)})`, 600000);
    const ft = info.shots.flatMap(s => [s.start + (s.end - s.start) * .15, (s.start + s.end) / 2, s.end - (s.end - s.start) * .15].map(v => +v.toFixed(3)));
    const framing = await b.evaluate(`ENGINE.framing ? ENGINE.framing(${JSON.stringify(ft)}) : null`, 120000);
    fs.writeFileSync(path.join(BUILD, 'scan.json'), JSON.stringify({ duration: info.duration, every, luma, framing }));
    b.close(); console.log(`scan: ${luma.length} luma samples, ${framing ? framing.length : 0} framing samples -> ${path.join(BUILD, 'scan.json')}`);
  } else if (cmd === 'eval') {
    const b = await openEngine(chrome, port, missing, qs({ scale: .25 })); console.log(JSON.stringify(await b.evaluate(String(opt.js)), null, 1)); b.close();
  } else { console.error('unknown command ' + cmd); process.exit(1); }
} catch (e) { console.error(String(e.stack || e)); process.exitCode = 1; }
srv.close();
