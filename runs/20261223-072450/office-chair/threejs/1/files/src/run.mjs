// node src/run.mjs [job] [outDir]  - serves the folder, runs a job page in headless Chrome, stores what it posts.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), job = process.argv[2] || 'build', out = path.resolve(process.argv[3] || root), extra = process.argv[4] || '';
const types = { '.js': 'text/javascript', '.html': 'text/html', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary' };
let chrome; const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'chr-')), end = (c) => { chrome?.kill('SIGKILL'); setTimeout(() => { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5 }); process.exit(c); }, 300); };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
  if (q.method === 'POST') { const b = []; q.on('data', (d) => b.push(d)).on('end', () => { r.end(); const B = Buffer.concat(b), n = path.basename(u);
    if (n === '__done') end(0); else if (n === '__error') { console.error(B.toString()); end(1); } else if (n === '__log') console.log(B.toString()); else { fs.writeFileSync(path.join(out, n), B); console.log('wrote', path.join(out, n), B.length); } }); return; }
  const f = u.startsWith('/ext/') ? path.join(out, u.slice(5)) : path.join(root, u);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
}).listen(0, '127.0.0.1', () => { chrome = spawn('google-chrome', ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-first-run', `--user-data-dir=${prof}`, `http://127.0.0.1:${srv.address().port}/src/page.html?job=${job}&${extra}`], { stdio: 'ignore' }); });
setTimeout(() => { console.error('timeout'); end(2); }, 280000);
