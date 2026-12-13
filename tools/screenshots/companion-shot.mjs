// Captures the companion page at 444 x 696 @2x in light and dark, in a throwaway headless Chrome.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
const S = process.argv[2], SETTINGS = process.argv[3], dark = JSON.parse(process.argv[4]);
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--remote-debugging-port=9355', `--user-data-dir=${S}/chrome`, '--no-first-run', '--window-size=444,696', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  let targets;
  for (let i = 0; i < 50; i++) { try { targets = await (await fetch('http://127.0.0.1:9355/json')).json(); if (targets.some((t) => t.type === 'page')) break; } catch {} await sleep(200); }
  const page = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r, { once: true }));
  let seq = 0; const waiting = new Map();
  ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); } });
  const send = (method, params = {}) => new Promise((res) => { const id = ++seq; waiting.set(id, res); ws.send(JSON.stringify({ id, method, params })); });
  const ev = async (expression) => (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.result?.value;
  const shot = async (file) => writeFileSync(file, Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
  await send('Emulation.setDeviceMetricsOverride', { width: 444, height: 696, deviceScaleFactor: 2, mobile: false });
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
  await send('Page.navigate', { url: 'http://127.0.0.1:5317/' }); await sleep(1500);
  await ev(`localStorage.setItem('prose-companion:settings', ${JSON.stringify(JSON.stringify(SETTINGS))}); localStorage.setItem('prose-companion:tuning', JSON.stringify({focus:'line',strength:'medium',keepVoice:true})); 1`);
  await send('Page.navigate', { url: 'http://127.0.0.1:5317/?c=2' }); await sleep(2500);
  await ev(`(()=>{const c=document.getElementById('connect');if(!c.hidden)document.getElementById('connect-button').click();return 1})()`); await sleep(2500);
  console.log('before:', (await ev('document.body.innerText')).slice(0, 160).replace(/\n/g, ' | '));
  await ev(`document.getElementById('do-suggest').click(), 1`);
  for (let i = 0; i < 60; i++) { if ((await ev(`document.getElementById('run-status').innerText`) || '').startsWith('Done')) break; await sleep(500); }
  await ev(`document.head.appendChild(Object.assign(document.createElement('style'),{textContent:'html,body{scrollbar-width:none}::-webkit-scrollbar{display:none}'})), 1`);
  await ev(`document.activeElement?.blur(), scrollTo(0,0), 1`); await sleep(300);
  console.log('after:', (await ev(`document.getElementById('run').innerText`)).replace(/\n/g, ' | '));
  await shot(`${S}/companion-light.png`);
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] });
  await ev(`(()=>{const v=${JSON.stringify(dark)};for(const k in v)document.documentElement.style.setProperty(k,v[k]);document.documentElement.style.colorScheme='dark';return 1})()`);
  await sleep(400);
  await shot(`${S}/companion-dark.png`);
  ws.close();
} finally { chrome.kill(); }
