// node scoring/render.cjs <jobs.json> [exposure]
// jobs: [{glb, views: [{name, node, size, out}]}]
const { chromium } = require('playwright-core');
const fs = require('fs');
const http = require('http');
const path = require('path');

const root = path.resolve(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png' };

(async () => {
  const [jobsFile, exposure = '2'] = process.argv.slice(2);
  const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8'));

  // Serves the repo root, and each job's glb at /job/<i>.glb
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(req.url.split('?')[0]);
    const m = url.match(/^\/job\/(\d+)\.glb$/);
    const file = m ? jobs[+m[1]].glb : path.join(root, url);
    if (!m && !file.startsWith(root)) { res.writeHead(403); return res.end(); }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
      res.end(data);
    });
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;

  const args = process.platform === 'win32' ? ['--use-angle=d3d11', '--enable-gpu'] : ['--enable-unsafe-swiftshader'];
  const browser = await chromium.launch({ channel: 'chrome', args });
  const page = await browser.newPage({ viewport: { width: 1024, height: 1024 } });
  page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
  page.on('pageerror', e => console.error('pageerror:', e.message));
  await page.goto(`http://127.0.0.1:${port}/scoring/page.html?exposure=${exposure}`);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 300000 });

  for (const [i, job] of jobs.entries()) {
    const views = job.views.map(({ name, node, size }) => ({ name, node, size }));
    const imgs = await page.evaluate(([u, v]) => window.renderGlb(u, v), [`/job/${i}.glb`, views]);
    for (const v of job.views) {
      fs.mkdirSync(path.dirname(v.out), { recursive: true });
      fs.writeFileSync(v.out, Buffer.from(imgs[v.name].split(',')[1], 'base64'));
    }
    console.log('rendered', job.glb);
  }
  await browser.close();
  server.close();
})().catch(e => { console.error(e.message); process.exit(1); });
