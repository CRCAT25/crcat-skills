// node render.mjs <out.mp4|dir/> --film /films/x.js [--root <episode/phim3d> --w 1920 --h 1080 --fps 60 --n 16 --from s --to s --stills 1,2.5 --crf 14 --hevc 1]
// --n  sub-frames per frame (motion blur + depth of field + edges): 8 draft, 16 good, 32 for wide apertures
// Files are looked for in --root first (the episode's own scenes/films), then in this engine; /assets/... is ai-video-projects/assets.
// Headless Chrome on the Metal GPU, JPEG frames piped into ffmpeg.
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2), opt = {}, pos = [];
for (let i = 0; i < argv.length; i++) argv[i].startsWith('--') ? (opt[argv[i].slice(2)] = argv[++i]) : pos.push(argv[i]);
const [out] = pos; if (opt.film && !opt.film.startsWith('/')) opt.film = '/films/' + opt.film.replace(/\.js$/, '') + '.js';
const MTN = process.env.MTN_ASSETS || path.join(process.env.MTN_PROJECTS || path.join(process.env.HOME, 'ai-video-projects'), 'assets'), EP = opt.root ? path.resolve(opt.root) : ROOT;
const W = +(opt.w || 1920), H = +(opt.h || 1080), FPS = +(opt.fps || 60), OFPS = +(opt.ofps || FPS);
const MIME = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.bin': 'application/octet-stream' };
const browser = await chromium.launch({ channel: 'chrome', headless: true,
  args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader=false'] });
let started = false; const page = await browser.newPage({ viewport: { width: W, height: H } });
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error('[page]', m.text().slice(0, 2000)); });
page.on('pageerror', (e) => { console.error('[pageerror]', e.message); if (!started) process.exit(1); });
await page.route('http://film.local/**', async (route) => {
  const u = new URL(route.request().url());
  const p = decodeURIComponent(u.pathname === '/' ? '/page.html' : u.pathname);
  const f = (p.startsWith('/assets/') ? [[MTN, p.slice(7)]] : [[EP, p], [ROOT, p]]).map(([a, b]) => [a, path.join(a, b)]).filter(([a, x]) => x.startsWith(a) && fs.existsSync(x)).map((x) => x[1])[0];
  if (!f) { console.error('404', p); return route.fulfill({ status: 404, body: 'nf' }); }
  route.fulfill({ contentType: MIME[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) });
});
await page.goto(`http://film.local/page.html?w=${W}&h=${H}&fps=${FPS}&n=${opt.n || 16}${opt.film ? '&film=' + opt.film : ''}`);
await page.waitForFunction(() => window.READY || window.ERR, null, { timeout: 120000 });
const err = await page.evaluate(() => window.ERR);
if (err) { console.error(err); await browser.close(); process.exit(1); }
started = true; const DUR = await page.evaluate(() => window.DUR);

if (opt.stills) {
  fs.mkdirSync(out, { recursive: true });
  for (const ts of opt.stills.split(',').map(Number)) {
    const tA = Date.now();
    const b64 = await page.evaluate((t) => window.frame(t), ts);
    fs.writeFileSync(path.join(out, `f_${ts.toFixed(2)}.jpg`), Buffer.from(b64, 'base64'));
    console.log(`still ${ts} ${Date.now() - tA} ms`);
  }
} else {
  const fa = Math.round(+(opt.from || 0) * FPS), fb = Math.round(+(opt.to || DUR) * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(OFPS), '-i', '-',
    // --hevc: x265 chunks are about half the size of x264 at the same quality (4K60 chunks would not fit on disk otherwise)
    ...(opt.hevc ? ['-c:v', 'libx265', '-preset', opt.preset || 'fast', '-tag:v', 'hvc1', '-x265-params', 'log-level=error'] : ['-c:v', 'libx264', '-preset', opt.preset || 'medium']),
    '-crf', opt.crf || '14', ...(opt.maxrate ? ['-maxrate', opt.maxrate, '-bufsize', opt.maxrate] : []),
    '-pix_fmt', 'yuv420p', '-r', String(OFPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const tA = Date.now();
  for (let i = fa; i < fb; i++) {
    const b64 = await page.evaluate((t) => window.frame(t), i / FPS);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 30 === 0) process.stdout.write(`\r${i - fa}/${fb - fa}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  const s = (Date.now() - tA) / 1000;
  console.log(`\n${fb - fa} frames in ${s.toFixed(1)}s (${(1000 * s / (fb - fa)).toFixed(0)} ms/frame) -> ${out}`);
}
await browser.close();
