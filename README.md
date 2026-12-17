# webCDP

Let Claude use your real, logged-in browser (Brave, Chrome or Edge) in background tabs, without taking over your screen. Site and guides: [webcdp.binay.codes](https://webcdp.binay.codes).

[![npm](https://img.shields.io/npm/v/webcdp.svg)](https://www.npmjs.com/package/webcdp)
[![tests](https://github.com/binay-py/webcdp/actions/workflows/test.yml/badge.svg)](https://github.com/binay-py/webcdp/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Node 22+](https://img.shields.io/badge/node-22%2B-339933.svg)](https://nodejs.org)

<img src="docs/demo.gif" width="860" alt="Terminal recording of real webCDP tool calls on Hacker News: open a hidden tab, find the login link by purpose, read the top three stories, switch to dark mode, throttle to slow 3G and back, save the page as a PDF, take a screenshot, close the tab.">

<sub>Real calls and real output, recorded with <code>docs/make-demo.mjs</code>.</sub>

It's an MCP server and a small CLI in plain Node: no npm dependencies, no Playwright, no browser download. It talks to the browser you already use over the Chrome DevTools Protocol, so Claude works inside your real sessions (dashboards, uploads, admin pages, sites that block scripted requests) while you keep using the same browser.

## Install

```
claude mcp add webcdp -- npx -y webcdp
```

Any other MCP client:

```json
{ "mcpServers": { "webcdp": { "command": "npx", "args": ["-y", "webcdp"] } } }
```

Then turn on remote debugging in your browser once: open `brave://inspect/#remote-debugging` (or `chrome://inspect/#remote-debugging`, `edge://inspect/#remote-debugging`) and switch it on. Set `CDP_BROWSER=brave|chrome|edge` if you have more than one.

**The "Allow remote debugging?" prompt.** The browser asks for every new connection. Run the relay and it holds one approved connection that every tool call and job reuses, so you click Allow once per browser start:

```
npx webcdp relay
```

## Try it on Glama

<a href="https://glama.ai/mcp/servers/binay-py/webcdp"><img width="380" height="200" src="https://glama.ai/mcp/servers/binay-py/webcdp/badge" alt="webCDP MCP server on Glama"></a>

webCDP is listed in the [Glama MCP server directory](https://glama.ai/mcp/servers/binay-py/webcdp), where you can:

- browse its tools and check its quality score
- try it online with the [MCP Inspector](https://glama.ai/mcp/inspector)

## What Claude gets

| | Tools |
|---|---|
| Pages and tabs | `browser_open` (hidden by default), `browser_navigate`, `browser_tabs` (your own tabs too), `browser_show`, `browser_close` |
| Reading | `browser_read` (text plus numbered elements; modes `elements`, `text`, `article`), `browser_find` ("search bar", "login button": up to 20 matches by purpose), `browser_screenshot` (page, full page, one element, or a zoomed region) |
| Acting | `browser_click`, `browser_type`, `browser_select` (native and custom dropdowns), `browser_key`, `browser_scroll`, `browser_mouse` (hover, double, triple, right click, drag), `browser_upload` (answers the file picker without showing it), `browser_download`, `browser_dialog` (alert, confirm, prompt) |
| Waiting and batching | `browser_wait` (for text, or for it to go away), `browser_batch` (several steps in one call) |
| Debugging | `browser_logs` (console and network: payload, headers, response, WebSocket messages, the code that sent a request, and which request a value on the page came from), `browser_eval`, `browser_viewport` (iPhone, Android, tablet), `browser_record` (MP4 or GIF), `browser_extension` (install or reload an unpacked extension and read its errors) |
| Control | `browser_control`: block requests, mock an API response, go offline or slow 3G, read and edit cookies and local storage, fake dark mode, location, time zone, language or user agent, save the page as a PDF, run a saved job |

Elements are targeted by their visible text, so Claude writes `browser_click {"text": "Save"}` instead of guessing CSS selectors. It also looks inside shadow DOM and same-origin iframes. Every action reports what changed (new URL, new text, a dialog that opened), so Claude rarely needs a screenshot to check.

## Compared with Claude in Chrome

Read from Claude in Chrome 1.0.112's own tool list. It's a good tool; these are the differences.

| | webCDP | Claude in Chrome |
|---|---|---|
| Browsers | Brave, Chrome, Edge, Chromium | Chrome (officially) |
| Works without taking your screen | yes, hidden tabs | uses visible tabs in a tab group |
| Mock API responses, block requests, offline and slow network | yes | no |
| Cookies and local storage | read, set, clear | no |
| Save the page as a PDF | yes | no |
| Fake location, time zone, dark mode, phone screen | yes | resize only |
| Install, reload and debug your own Chrome extension | yes | no |
| Run a whole saved task in one call | jobs | saved shortcuts |
| Asks before acting on a new site | **no** | **yes** |
| Chat panel inside the browser | no | yes |

## Building a Chrome extension

`npx webcdp ext load ./my-extension --open https://example.com` installs an unpacked extension and opens a page to try it on. It turns developer mode on, there's no folder picker to click through, and the extension is still there after a restart. Run it again to reload. From Claude it's `browser_extension {"action": "load", "ext": "./my-extension"}`.

`ext reload` and `ext errors` then show what broke, with the file and line. Installing needs a browser started with `--remote-debugging-port`.

## Jobs: a whole task in one call

A job is a plain script that runs on the same connection, so a 20-step task costs one call instead of 20:

```js
// hn.mjs: npx webcdp run hn.mjs
export default async ({ page, log }) => {
  const p = await page({ url: 'https://news.ycombinator.com' }); // hidden tab
  log(await p.eval(`[...document.querySelectorAll('.titleline > a')].slice(0, 3).map(a => a.textContent)`));
  await p.close();
};
```

`npx webcdp record https://example.com --out job.mjs` lets you click through a task yourself and writes the job. Steps that change something (Submit, Send, Pay, Delete) are logged as they run, so if a job dies halfway, a rerun stops at that step instead of doing it twice. Claude can run saved jobs from `~/.webcdp/jobs` with `browser_control {"action": "job"}`.

## Hidden tabs

New pages open hidden and the page still behaves as if you were looking at it: animations run, clicks are real mouse events, screenshots work.

- **Windows, macOS, X11:** each hidden page is its own window parked off-screen. Links from other apps still open in your normal window.
- **Linux on Wayland:** apps can't place windows off-screen there, so hidden pages are background tabs in your own window. You'll see them come and go in the tab strip; your current tab stays put.
- `browser_show` brings one forward, for a login or a CAPTCHA.

## Safety

webCDP can do anything you can do in that browser, as you, on every site you're logged in to. Unlike Claude in Chrome, there's no per-site permission prompt. Only use it with an MCP client you trust, keep the debugging port on `127.0.0.1` (the default), and don't run untrusted programs on the same machine while it's on.

- Nothing phones home: no telemetry, no network calls except to your own browser.
- The relay only listens on `127.0.0.1` and needs a token stored in your home folder.
- JavaScript dialogs never hang a call: they're reported and answered with `browser_dialog`.

## Tests

```
npm test             # offline checks
npm run test:live    # 111 checks: a throwaway headless browser and a local test page
CDP_LIVE_EXISTING=1 CDP_BROWSER=brave npm run test:live   # the same checks in your own browser
```

## Also in claude-skills

webCDP started as `brave-cdp` in [claude-skills](https://github.com/binay-py/claude-skills), a set of tested Claude Code skills and hooks. It's maintained here now.

## License

MIT
