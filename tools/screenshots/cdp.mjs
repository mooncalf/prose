// Tiny DevTools-protocol helper for the test copy of Prose.
// node cdp.mjs eval '<expr>' | shot <file> [w h] | click <x> <y> | key <key> | metrics <w> <h> | media <light|dark>
import { writeFileSync } from 'node:fs';
const port = process.env.PORT ?? '9344';
const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
const page = targets.find((t) => t.type === 'page' && !t.url.startsWith('devtools'));
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0; const waiting = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); } });
const send = (method, params = {}) => new Promise((res) => { const id = ++seq; waiting.set(id, res); ws.send(JSON.stringify({ id, method, params })); });
const [cmd, a, b, c] = process.argv.slice(2);
if (cmd === 'eval') {
  const r = await send('Runtime.evaluate', { expression: a, returnByValue: true, awaitPromise: true });
  console.log(JSON.stringify(r.result.result?.value ?? r.result, null, 1));
} else if (cmd === 'metrics') {
  await send('Emulation.setDeviceMetricsOverride', { width: +a, height: +b, deviceScaleFactor: 2, mobile: false });
  console.log('ok');
} else if (cmd === 'media') {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: a }] });
  console.log('ok');
} else if (cmd === 'shot') {
  const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  writeFileSync(a, Buffer.from(r.result.data, 'base64'));
  console.log('saved', a);
} else if (cmd === 'click') {
  for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased'])
    await send('Input.dispatchMouseEvent', { type, x: +a, y: +b, button: 'left', clickCount: 1 });
  console.log('clicked');
} else if (cmd === 'key') {
  await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: a });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: a });
  console.log('key');
}
ws.close();
