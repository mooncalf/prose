// Prints Prose's dark theme values for the companion (port 9344 is the test copy).
const targets = await (await fetch('http://127.0.0.1:9344/json')).json();
const page = targets.find((t) => t.type === 'page' && !t.url.startsWith('devtools'));
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0; const waiting = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); } });
const send = (method, params = {}) => new Promise((res) => { const id = ++seq; waiting.set(id, res); ws.send(JSON.stringify({ id, method, params })); });
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] });
await new Promise((r) => setTimeout(r, 800));
const names = ['--bg-editor', '--bg-sidebar', '--bg-hover', '--bg-selected', '--text', '--text-muted', '--text-faint', '--accent', '--accent-text', '--border', '--selection', '--radius', '--font-ui', '--font-editor', '--comment-ai', '--draft-accent', '--warn'];
const r = await send('Runtime.evaluate', { expression: `(()=>{const cs=getComputedStyle(document.documentElement);return Object.fromEntries(${JSON.stringify(names)}.map(n=>[n,cs.getPropertyValue(n).trim()]))})()`, returnByValue: true });
console.log(JSON.stringify(r.result.result.value));
await send('Emulation.setEmulatedMedia', { features: [] });
ws.close();
