import { chromium } from 'playwright';   // run from a folder whose node_modules has playwright (toolbox setup_web.sh: ~/animtools)
import path from 'path'; import fs from 'fs'; import { pathToFileURL } from 'url';
const times = process.argv.slice(2).map(Number);
const b = await chromium.launch({ executablePath: process.env.CHROME_PATH || (fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined), args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files'] });
const page_file = process.env.PAGE || 'film.html';
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', e => console.error('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.error('console', m.text()); });
await p.goto(pathToFileURL(path.resolve(page_file)).href);
await p.waitForFunction(() => window.__ready, null, { timeout: 120000 });
for (const t of times) { const t0 = Date.now(); await p.evaluate(t => window.renderAt(t), t); await p.screenshot({ path: `st_${t.toFixed(1)}.jpg`, type: 'jpeg', quality: 88 }); console.log(t, Date.now() - t0, 'ms'); }
await b.close();
