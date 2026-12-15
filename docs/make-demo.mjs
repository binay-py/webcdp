// Builds docs/demo-session.txt from a REAL run: starts the webcdp MCP server, makes the tool calls Claude
// would make against news.ycombinator.com, and writes each call with its actual (trimmed) output.
//   node docs/make-demo.mjs && node <gif-maker>/scripts/gif.mjs terminal docs/demo-session.txt --out docs/demo.gif
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const srv = spawn(process.execPath, [path.join(here, '../bin/webcdp.mjs')], { stdio: ['pipe', 'pipe', 'inherit'], env: process.env });
let buf = '', id = 0; const wait = new Map();
srv.stdout.on('data', d => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { const m = JSON.parse(buf.slice(0, i)); buf = buf.slice(i + 1); wait.get(m.id)?.(m); } });
const rpc = (method, params) => new Promise(r => { const n = ++id; wait.set(n, r); srv.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: n, method, params }) + '\n'); });
const lines = ['@title webCDP · real tool calls, real output', '@speed 22'];
const home = os.homedir(), pdf = path.join(os.tmpdir(), 'hn.pdf');
const call = async (name, args, shown = args, keep = 4, map = t => t) => {
  const t0 = Date.now(), m = await rpc('tools/call', { name, arguments: args }), ms = Date.now() - t0;
  const c = m.result?.content?.[0], text = c?.type === 'text' ? c.text : c?.type === 'image' ? `(JPEG screenshot, ${Math.round(c.data.length * 0.75 / 1024)} KB)` : '';
  lines.push(`$ ${name} ${JSON.stringify(shown)}`);
  for (const l of map(text).split('\n').filter(Boolean).slice(0, keep)) lines.push((m.result?.isError ? '✘ ' : '') + l.replaceAll(home, '~').slice(0, 92));
  lines.push(`# ${ms} ms`, '@pause 700');
  return text;
};
await rpc('initialize', { protocolVersion: '2025-06-18' });
await call('browser_open', { url: 'https://news.ycombinator.com' }, { url: 'https://news.ycombinator.com' }, 2);
await call('browser_find', { query: 'login link' }, { query: 'login link' }, 2);
await call('browser_eval', { js: `[...document.querySelectorAll('.titleline > a')].slice(0, 3).map(a => a.textContent)` }, { js: "[...document.querySelectorAll('.titleline > a')].slice(0, 3).map(a => a.textContent)" }, 5,
  t => { try { return JSON.parse(t).map((s, i) => `${i + 1}. ${s}`).join('\n'); } catch { return t; } });
await call('browser_control', { action: 'emulate', dark: true }, { action: 'emulate', dark: true }, 1);
await call('browser_control', { action: 'network', op: 'slow3g' }, { action: 'network', op: 'slow3g' }, 1);
await call('browser_control', { action: 'network', op: 'off' }, { action: 'network', op: 'off' }, 1);
const saved = await call('browser_control', { action: 'pdf' }, { action: 'pdf' }, 1);
await call('browser_screenshot', { width: 800 }, { width: 800 }, 1);
await call('browser_close', {}, {}, 1);
lines.push('✓ all in a hidden tab; the browser window never moved', '@pause 2500');
fs.writeFileSync(path.join(here, 'demo-session.txt'), lines.join('\n') + '\n');
const m2 = saved.match(/saved (.*\.pdf)/); if (m2) fs.rmSync(m2[1], { force: true }); // the demo's PDF is not kept
srv.stdin.end(); setTimeout(() => process.exit(0), 500);
console.log(lines.join('\n'));
