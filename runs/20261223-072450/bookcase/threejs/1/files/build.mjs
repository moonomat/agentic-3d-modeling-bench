// node build.mjs            -> writes result.glb and previews/*.png
// node build.mjs nopreview                    -> only writes result.glb
// node build.mjs viewonly only=front,back     -> only re-renders (some) previews from result.glb
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn } from 'node:child_process';
const root = import.meta.dirname, types = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary' };
fs.mkdirSync(path.join(root, 'previews'), { recursive: true });
let chrome; const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'chr-'));
const srv = http.createServer((q, r) => { const u = new URL(q.url, 'http://x');
  if (q.method === 'POST') { const b = []; q.on('data', c => b.push(c)).on('end', () => { r.end(); const d = Buffer.concat(b);
    if (u.pathname === '/save') { const n = u.searchParams.get('name'); fs.writeFileSync(path.join(root, n), d); console.log('wrote', n, d.length); }
    if (u.pathname === '/log') console.log(d.toString());
    if (u.pathname === '/done') { chrome.kill(); srv.close(); setTimeout(() => process.exit(0), 300); } }); return; }
  const f = path.join(root, u.pathname); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1', () => { chrome = spawn(process.env.CHROME || 'google-chrome', ['--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--enable-unsafe-swiftshader', '--use-angle=swiftshader',
  '--user-data-dir=' + prof, `http://127.0.0.1:${srv.address().port}/src/page.html?${process.argv.slice(2).join('&')}`], { stdio: 'ignore' }); });
