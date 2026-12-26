// node build.mjs  ->  runs src/chair.js in headless Chrome and writes result.glb with three.js' GLTFExporter
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const root = path.dirname(fileURLToPath(import.meta.url)), out = path.join(root, 'result.glb'), types = { '.js': 'text/javascript', '.html': 'text/html' };
let chrome, ok = false;
const srv = http.createServer((q, r) => {
  if (q.method === 'POST') { const c = []; q.on('data', (d) => c.push(d)); q.on('end', () => { const b = Buffer.concat(c); r.end();
    if (q.url === '/save') { fs.writeFileSync(out, b); ok = true; console.log('wrote', out, (b.length / 1e6).toFixed(2), 'MB'); } else if (q.url === '/log') console.log(JSON.stringify(JSON.parse(b), null, 1).replace(/\n\s+(?=[-\d\]])/g, ' ').replaceAll('\\n', '\n')); else if (q.url === '/done') { chrome.kill(); srv.close(); process.exit(ok ? 0 : 1); } }); return; }
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream'); r.end(fs.readFileSync(f));
}).listen(0, '127.0.0.1', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'chair-'));
  chrome = spawn(process.env.CHROME || 'google-chrome', ['--headless=new', '--no-sandbox', '--disable-gpu', `--user-data-dir=${dir}`, `http://127.0.0.1:${srv.address().port}/src/export.html`], { stdio: 'ignore' });
});
setTimeout(() => { console.error('timeout'); chrome?.kill(); process.exit(1); }, 240000).unref();
