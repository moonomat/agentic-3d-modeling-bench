// node build.mjs  -> writes result.glb (three.js + GLTFExporter run in headless Chrome, needed for canvas textures)
import http from 'http'; import fs from 'fs'; import os from 'os'; import path from 'path'; import { spawn } from 'child_process'; import { fileURLToPath } from 'url';
const root = path.dirname(fileURLToPath(import.meta.url)), chrome = process.env.CHROME || 'google-chrome';
const srv = http.createServer((q, r) => { const f = path.join(root, path.normalize(decodeURIComponent(q.url.split('?')[0]))); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': f.endsWith('js') ? 'text/javascript' : 'text/html' }); r.end(e ? '' : d); }); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'wheel-'));
const c = spawn(chrome, ['--headless=new', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=0', '--user-data-dir=' + dir, 'about:blank'], { stdio: 'ignore' }), nap = t => new Promise(r => setTimeout(r, t));
let port, page; for (let i = 0; i < 80 && !page; i++) { await nap(150); try { port ??= fs.readFileSync(path.join(dir, 'DevToolsActivePort'), 'utf8').split('\n')[0]; page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch {} }
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) wait[m.id](m.result); else if (m.method === 'Runtime.exceptionThrown') console.error(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
const send = (method, params = {}) => new Promise(r => { wait[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const ev = async x => { const r = await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text); return r.result.value; };
let code = 0; try { await send('Runtime.enable'); await send('Page.navigate', { url: `http://127.0.0.1:${srv.address().port}/build.html` }); for (let i = 0; i < 50 && !(await ev('window.ready')); i++) await nap(100);
  const r = await ev('build()'), b = Buffer.from(r.glb, 'base64'); fs.writeFileSync(path.join(root, 'result.glb'), b); console.log(r.info.join('\n')); console.log(`result.glb: ${r.triangles} triangles, ${(b.length / 1e6).toFixed(1)} MB`); } catch (e) { console.error(e.message); code = 1; }
ws.close(); c.kill(); srv.close(); process.exit(code);
