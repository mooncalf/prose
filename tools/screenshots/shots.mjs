import { writeFileSync } from 'node:fs';
const targets = await (await fetch('http://127.0.0.1:9344/json')).json();
const page = targets.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0; const waiting = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); } });
const send = (method, params = {}) => new Promise((res) => { const id = ++seq; waiting.set(id, res); ws.send(JSON.stringify({ id, method, params })); });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const [w, h, out] = [+process.argv[2], +process.argv[3], process.argv[4]];
await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 2, mobile: false });
for (const scheme of ['light', 'dark']) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] });
  await sleep(1500);
  const r = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(`${out}-${scheme}.png`, Buffer.from(r.result.data, 'base64'));
  console.log('saved', `${out}-${scheme}.png`);
}
await send('Emulation.clearDeviceMetricsOverride'); await send('Emulation.setEmulatedMedia', { features: [] });
ws.close();
