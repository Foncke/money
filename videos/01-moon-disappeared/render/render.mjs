// Renders "What if the moon disappeared tonight?" with the computer's graphics card.
// Usage: npm run render            (high quality, 4K internal render, scaled to 1080x1920)
//        npm run render -- --quality standard   (1080p internal render, faster)
//        npm run render:test       (first 3 seconds only, to check the setup)
// Options: --from <frame> --to <frame> --out <file> --headless
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright-core';
import ffmpegPath from 'ffmpeg-static';

const dir = path.dirname(fileURLToPath(import.meta.url));
const FPS = 60, TOTAL = 3240;
const arg = (name, def) => {const i = process.argv.indexOf('--' + name); return i < 0 ? def : (process.argv[i + 1] ?? true)};
const quality = arg('quality', 'high');
const from = +arg('from', 0), to = Math.min(TOTAL, +arg('to', TOTAL));
const headless = process.argv.includes('--headless');
const out = path.resolve(dir, arg('out', '../moon-disappeared-1080x1920-60fps-gpu.mp4'));
const scale = quality === 'high' ? 2 : 1;

// Small static file server for the scene page.
const types = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.jpg': 'image/jpeg', '.png': 'image/png', '.json': 'application/json'};
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) {res.writeHead(404); res.end(); return}
  res.writeHead(200, {'Content-Type': types[path.extname(p)] || 'application/octet-stream'});
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

// Use the installed Chrome or Edge, which can use the graphics card.
const flags = ['--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--force-high-performance-gpu'];
let browser;
const tries = process.env.CHROME_PATH ? [{executablePath: process.env.CHROME_PATH}] : [{channel: 'chrome'}, {channel: 'msedge'}, {}];
for (const t of tries) {
  try {browser = await chromium.launch({...t, headless, args: flags}); console.log('Browser:', t.channel || t.executablePath || 'Playwright Chromium'); break}
  catch {}
}
if (!browser) {console.error('Could not start Chrome or Edge. Install Google Chrome, or set CHROME_PATH to a Chrome executable.'); process.exit(1)}

const page = await browser.newPage({viewport: {width: 540, height: 960}});
page.on('pageerror', e => console.error('Page error:', e.message));
console.log('Loading scene (textures take a few seconds)...');
await page.goto(`http://127.0.0.1:${port}/index.html?scale=${scale}&q=${quality === 'high' ? 'high' : 'std'}`);
await page.waitForFunction('window.READY === true', null, {timeout: 600000});
const gpu = await page.evaluate(() => window.GPU);
console.log('Graphics:', gpu);
if (/swiftshader|llvmpipe|software|basic render/i.test(gpu || '')) console.warn('WARNING: the browser is not using the graphics card, so rendering will be slow. Run without --headless and update your graphics driver.');

const W = 1080 * scale, H = 1920 * scale;
console.log(`Rendering frames ${from}-${to - 1} at ${W}x${H}, output 1080x1920, 60 fps, 20 Mbps -> ${out}`);
const ff = spawn(ffmpegPath, ['-v', 'error', '-y',
  '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-ss', (from / FPS).toFixed(4), '-i', path.join(dir, 'audio', 'mix.flac'),
  '-map', '0:v', '-map', '1:a', '-vf', 'scale=1080:1920:flags=lanczos',
  '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-level', '4.2',
  '-b:v', '20M', '-minrate', '20M', '-maxrate', '20M', '-bufsize', '40M', '-x264-params', 'nal-hrd=cbr',
  '-pix_fmt', 'yuv420p', '-r', String(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
  '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], {stdio: ['pipe', 'inherit', 'inherit']});

const t0 = Date.now();
for (let i = from; i < to; i++) {
  const d = await page.evaluate(i => renderFrame(i, .96), i);
  const buf = Buffer.from(d.slice(d.indexOf(',') + 1), 'base64');
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  const done = i - from + 1;
  if (done % 30 === 0 || i === to - 1) {
    const per = (Date.now() - t0) / done, left = (to - i - 1) * per / 1000;
    process.stdout.write(`\r  frame ${i + 1}/${to}  ${(1000 / per).toFixed(1)} fps  about ${Math.ceil(left / 60)} min left   `);
  }
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await browser.close(); server.close();
console.log(`\nDone: ${out}`);
