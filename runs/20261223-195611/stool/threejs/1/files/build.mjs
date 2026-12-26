// node build.mjs            -> writes result.glb (three.js GLTFExporter running in headless Chrome)
// node build.mjs dev/x.html -> runs another page with the same mini server
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn } from 'node:child_process';
const root = path.dirname(new URL(import.meta.url).pathname), page = process.argv[2] || 'export.html';
const types = { '.js': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary', '.jpg': 'image/jpeg', '.json': 'application/json' };
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'stool-')); let chrome;
const finish = code => { chrome?.kill(); server.close(); server.closeAllConnections(); setTimeout(() => { fs.rmSync(prof, { recursive: true, force: true }); process.exit(code); }, 500); };
const server = http.createServer(async (q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), chunks = []; for await (const c of q) chunks.push(c); const body = Buffer.concat(chunks);
  if (u === '/done') { r.end(); if (body.length) console.error(body.toString()); return finish(body.length ? 1 : 0); }
  if (u.startsWith('/save/')) { const f = path.join(root, path.normalize(u.slice(5))); fs.writeFileSync(f, body); console.log('wrote', f, body.length); return r.end(); }
  const f = path.join(root, path.normalize(u)); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream'); r.end(fs.readFileSync(f));
}).listen(0, '127.0.0.1', () => {
  chrome = spawn(process.env.CHROME || 'google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', `--user-data-dir=${prof}`, `http://127.0.0.1:${server.address().port}/${page}`], { stdio: 'ignore' });
});
setTimeout(() => { console.error('timeout'); finish(1); }, 240000);
