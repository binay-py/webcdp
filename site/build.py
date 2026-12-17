#!/usr/bin/env python3
"""Builds the webCDP site into site/dist: answer-first pages with JSON-LD, llms.txt, sitemap, robots, og image.
   python3 site/build.py   (stdlib only; og.png needs Pillow if you want it regenerated)"""
import json, os, shutil, html, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DIST = ROOT / 'dist'
BASE = 'https://webcdp.binay.codes'
REPO = 'https://github.com/binay-py/webcdp'
NPM = 'https://www.npmjs.com/package/webcdp'
VERSION = json.load(open(ROOT.parent / 'package.json'))['version']
TODAY = datetime.date.today().isoformat()
INSTALL = 'claude mcp add webcdp -- npx -y webcdp'
AUTHOR = {"@type": "Person", "name": "Binay Bhandari", "url": "https://binay.codes"}

CSS = """
:root{--paper:#f6f7f9;--ink:#14161a;--dim:#5b616b;--line:#dfe2e7;--card:#fff;--amber:#f2a900;--amber-ink:#3d2b00}
@media (prefers-color-scheme:dark){:root{--paper:#101215;--ink:#eceef1;--dim:#9aa1ab;--line:#262a30;--card:#171a1e}}
*{box-sizing:border-box}html,body{overflow-x:clip}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 "IBM Plex Sans",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.wrap{max-width:760px;margin:0 auto;padding:0 20px}a{color:inherit}
:focus-visible{outline:2px solid var(--amber);outline-offset:3px;border-radius:4px}
.top{display:flex;justify-content:space-between;align-items:center;padding:22px 0;font-size:15px}
.top a.brand{font-weight:600;text-decoration:none}.top nav{display:flex;gap:18px;flex-wrap:wrap}
.top nav a{text-decoration:none;color:var(--dim)}.top nav a:hover{color:var(--ink)}
h1{font-size:clamp(32px,6vw,50px);line-height:1.08;letter-spacing:-.025em;margin:44px 0 16px;max-width:18ch}
h1 code,h2 code{font-family:"IBM Plex Mono",monospace;font-size:.86em;background:var(--amber);color:var(--amber-ink);padding:0 .18em;border-radius:6px}
.lede{font-size:19px;color:var(--dim);max-width:60ch;margin:0 0 26px}
.answer{border-left:3px solid var(--amber);padding:2px 0 2px 16px;margin:0 0 28px;font-size:18px}
.install{display:flex;border:1px solid var(--line);background:var(--card);border-radius:10px;overflow:hidden;max-width:600px}
.install pre{margin:0;padding:14px 16px;flex:1;min-width:0;font:14px/1.7 "IBM Plex Mono",monospace;overflow-x:auto}
.install pre span{color:var(--dim);user-select:none}
.copy{border:0;border-left:1px solid var(--line);background:none;color:var(--ink);font:500 14px "IBM Plex Sans",sans-serif;padding:0 18px;cursor:pointer}
.copy:hover{background:var(--paper)}
.sub{font-size:14px;color:var(--dim);margin:10px 0 0}
.demo{margin:48px 0 0;border-radius:12px;overflow:hidden;box-shadow:0 24px 60px -30px rgba(0,0,0,.45)}
.demo img{display:block;width:100%;height:auto}
.cap{font-size:14px;color:var(--dim);margin:10px 0 0}
h2{font-size:27px;letter-spacing:-.015em;line-height:1.25;margin:76px 0 10px}
h3{font-size:18px;margin:28px 0 6px}
p,li{max-width:66ch}
pre.code{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;font:14px/1.7 "IBM Plex Mono",monospace;overflow-x:auto}
code{font-family:"IBM Plex Mono",monospace;font-size:.92em}
table{border-collapse:collapse;width:100%;font-size:15px;margin:12px 0}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600}td:first-child{color:var(--dim)}
.faq details{border-bottom:1px solid var(--line);padding:14px 0}
.faq summary{cursor:pointer;font-weight:600;list-style:none}.faq summary::-webkit-details-marker{display:none}
.faq summary::before{content:"+";display:inline-block;width:1.2em;color:var(--dim)}
.faq details[open] summary::before{content:"\\2212"}
.faq details p{margin:8px 0 0 1.2em;color:var(--ink)}
.crumbs{font-size:14px;color:var(--dim);margin-top:18px}.crumbs a{color:var(--dim)}
.meta{font-size:14px;color:var(--dim)}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.cards a{display:block;border:1px solid var(--line);background:var(--card);border-radius:10px;padding:16px;text-decoration:none}
.cards a b{display:block}.cards a span{color:var(--dim);font-size:15px}
footer{margin:90px 0 40px;padding-top:20px;border-top:1px solid var(--line);font-size:14px;color:var(--dim);display:flex;gap:16px;flex-wrap:wrap}
@media (max-width:620px){.cards{grid-template-columns:1fr}.top nav{gap:12px}}
"""

def esc(s): return html.escape(s, quote=True)

def page(path, title, desc, body, ld, crumbs=None):
    url = BASE + path
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    crumb_html = ''
    if crumbs:
        crumb_html = '<div class="crumbs"><a href="/">webCDP</a> / ' + esc(crumbs) + '</div>'
        lds += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "webCDP", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": crumbs, "item": url}]}) + '</script>'
    out = f"""<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="webCDP">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}/og.png">
<link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%2314161a'/%3E%3Ccircle cx='16' cy='16' r='7' stroke='%23f2a900' stroke-width='3' fill='none'/%3E%3Ccircle cx='16' cy='16' r='2' fill='%23fff'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>{lds}</head><body><div class="wrap">
<header class="top"><a class="brand" href="/">webCDP</a><nav><a href="/guides/claude-with-brave/">Claude + Brave</a><a href="/compare/claude-in-chrome/">vs Claude in Chrome</a><a href="{REPO}">GitHub</a></nav></header>
{crumb_html}
<main>{body}</main>
<footer><span>MIT, free</span><a href="{REPO}">GitHub</a><a href="{NPM}">npm</a><a href="/llms.txt">llms.txt</a><span>Made by <a href="https://binay.codes">Binay Bhandari</a></span><span>Updated {TODAY}</span></footer>
</div>
<script>document.querySelectorAll('.copy').forEach(b=>b.onclick=()=>{{navigator.clipboard.writeText(b.dataset.text);b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1500)}})</script>
</body></html>"""
    d = DIST / path.strip('/')
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out)
    return url

def install_box():
    return f'<div class="install"><pre><span>$ </span>{esc(INSTALL)}</pre><button class="copy" data-text="{esc(INSTALL)}">Copy</button></div>'

SOFTWARE = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "webCDP", "alternateName": "brave-cdp",
    "applicationCategory": "DeveloperApplication", "operatingSystem": "Windows, macOS, Linux", "softwareVersion": VERSION,
    "description": "MCP server and CLI that lets Claude (and any MCP client) use your real, logged-in Brave, Chrome or Edge in background tabs over the Chrome DevTools Protocol.",
    "url": BASE + "/", "downloadUrl": NPM, "codeRepository": REPO, "license": "https://opensource.org/licenses/MIT",
    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "author": AUTHOR,
    "featureList": ["Works in your logged-in Brave, Chrome or Edge", "Hidden background tabs", "Find elements by purpose", "Mock API responses and block requests",
                    "Offline and slow 3G emulation", "Cookies and local storage", "Save pages as PDF", "File uploads and downloads", "Saved multi-step jobs", "No npm dependencies"]}

FAQ = [
    ("What is webCDP?", "webCDP is a free, open-source MCP server and command-line tool that lets Claude Code, Claude Desktop or any MCP client control your own logged-in Brave, Chrome or Edge browser over the Chrome DevTools Protocol. It opens pages in hidden background tabs, so you can keep using the browser while Claude works."),
    ("Can Claude use Brave?", f"Yes. Claude in Chrome officially supports Google Chrome, but webCDP works with Brave, Chrome, Edge and Chromium. Install it with <code>{esc(INSTALL)}</code>, then switch on remote debugging at <code>brave://inspect/#remote-debugging</code>."),
    ("How do I let Claude Code use my logged-in browser?", "Add the webCDP MCP server, turn on remote debugging in the browser once, and click Allow when the browser asks. Claude then works in your existing session, so sites where you're already signed in (dashboards, admin pages, social accounts) work without logging in again."),
    ("Does webCDP take over my screen?", "No. New pages open hidden: as off-screen windows on Windows, macOS and X11, and as background tabs on Linux Wayland, where apps can't place windows off-screen. Pages still render, take real mouse clicks and produce screenshots."),
    ("Why does the browser keep asking \"Allow remote debugging?\"", "Brave and Chrome ask for every new DevTools connection. Run <code>npx webcdp relay</code>: it holds one approved connection that every tool call reuses, so you click Allow once per browser start."),
    ("How is webCDP different from Claude in Chrome?", "Claude in Chrome is Anthropic's browser extension with a chat panel and per-site permission prompts. webCDP adds things it doesn't have: hidden tabs, Brave and Edge support, API mocking, request blocking, network throttling, cookie and storage access, PDF export, location and time zone emulation, and saved jobs. It has no per-site permission prompt, so only use it with clients you trust."),
    ("Is webCDP safe?", "It can do anything you can do in that browser, as you. It only listens on 127.0.0.1, has no telemetry and makes no network calls except to your own browser. Unlike Claude in Chrome it doesn't ask before acting on a new site, so use it only with an MCP client you trust."),
    ("Does webCDP need Playwright or Puppeteer?", "No. It's plain Node.js 22+ with no npm dependencies and no browser download. It talks to the browser you already have."),
]

def faq_html():
    return '<div class="faq">' + ''.join(f'<details><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in FAQ) + '</div>'

def faq_ld():
    import re
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in FAQ]}

def article_ld(path, title, desc):
    return {"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": desc, "url": BASE + path,
            "author": AUTHOR, "datePublished": "2026-12-15", "dateModified": TODAY, "about": {"@type": "SoftwareApplication", "name": "webCDP", "url": BASE + "/"}}

def howto_ld(name, steps):
    return {"@context": "https://schema.org", "@type": "HowTo", "name": name, "totalTime": "PT2M",
            "step": [{"@type": "HowToStep", "position": i + 1, "name": s[0], "text": s[1]} for i, s in enumerate(steps)]}

def build():
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copy(ROOT.parent / 'docs' / 'demo.gif', DIST / 'demo.gif')
    if (ROOT / 'og.png').exists(): shutil.copy(ROOT / 'og.png', DIST / 'og.png')
    urls = []

    home = f"""<h1>Let Claude use your real browser, <code>quietly</code></h1>
<p class="lede">webCDP is a free MCP server that lets Claude control your own logged-in Brave, Chrome or Edge in background tabs. Your sessions, your cookies, and your screen stays yours.</p>
{install_box()}
<p class="sub">Node 22+. Then switch on remote debugging once in <code>brave://inspect/#remote-debugging</code> (or chrome:// / edge://). <a href="{REPO}">GitHub</a> · <a href="{NPM}">npm</a> · MIT</p>
<figure class="demo"><img src="/demo.gif" width="900" height="560" alt="Real webCDP tool calls on Hacker News: open a hidden tab, find the login link, read the top stories, switch to dark mode, throttle to slow 3G, save a PDF, take a screenshot, close the tab." loading="lazy"></figure>
<p class="cap">Real tool calls and real output, recorded on Hacker News.</p>

<h2>What Claude can do with it</h2>
<p>25 tools. Claude targets elements by their visible text (<code>browser_click {{"text": "Save"}}</code>), including inside shadow DOM and same-origin iframes, and every action reports what changed, so it rarely needs a screenshot.</p>
<ul>
<li><b>Read and act:</b> open hidden tabs, read pages as text with numbered elements, find elements by purpose ("search bar", "login button"), click, type, pick from any dropdown, drag, upload files without the file picker, download files, answer alerts.</li>
<li><b>Control the page:</b> block requests, mock an API's response, go offline or slow 3G, read and edit cookies and local storage, fake dark mode, GPS location, time zone and language.</li>
<li><b>Capture:</b> screenshots (page, element or zoomed region), PDFs, MP4 or GIF recordings, console and network logs with response bodies.</li>
<li><b>Jobs:</b> a whole multi-step task as one script and one call; <code>npx webcdp record</code> writes it while you click.</li>
</ul>

<h2>Guides</h2>
<div class="cards">
<a href="/guides/claude-with-brave/"><b>How to use Claude with Brave</b><span>Set up in two minutes, with or without Claude in Chrome.</span></a>
<a href="/guides/claude-code-logged-in-browser/"><b>Let Claude Code use your logged-in browser</b><span>Your real sessions, no second login, no Playwright.</span></a>
<a href="/compare/claude-in-chrome/"><b>webCDP vs Claude in Chrome</b><span>What each one does, honestly.</span></a>
<a href="{REPO}#jobs-a-whole-task-in-one-call"><b>Jobs and recording</b><span>Turn a clicked-through task into a script.</span></a>
</div>

<h2>Questions</h2>
{faq_html()}"""
    urls.append(page('/', 'webCDP: let Claude use your logged-in Brave, Chrome or Edge',
        'Free MCP server: Claude Code uses your logged-in Brave, Chrome or Edge in hidden tabs. Click, type, upload, mock APIs, cookies, PDFs. No dependencies.',
        home, [SOFTWARE, faq_ld()]))

    brave_steps = [
        ("Install webCDP", f"Run: {INSTALL}"),
        ("Turn on remote debugging in Brave", "Open brave://inspect/#remote-debugging and switch remote debugging on."),
        ("Keep one approved connection", "Run npx webcdp relay and click Allow once when Brave asks."),
        ("Ask Claude to use the browser", "For example: open my analytics dashboard and tell me yesterday's visitors."),
    ]
    t = 'How to use Claude with Brave (Claude in Chrome alternative)'
    d = 'Claude in Chrome targets Google Chrome. To let Claude Code control Brave, install the free webCDP MCP server and turn on remote debugging. Two-minute setup.'
    body = f"""<h1>How to use Claude with Brave</h1>
<p class="meta">Updated {TODAY} · 2-minute setup</p>
<p class="answer"><b>Short answer:</b> Claude in Chrome is built for Google Chrome. To let Claude Code (or Claude Desktop) control <b>Brave</b>, add the free <a href="/">webCDP</a> MCP server and switch on remote debugging in Brave. Claude then works in your real, logged-in Brave, in background tabs.</p>
<h2>Setup</h2>
<h3>1. Install webCDP</h3>{install_box()}
<p>Needs Node.js 22 or newer. For Claude Desktop or another MCP client, add <code>npx -y webcdp</code> as a stdio server.</p>
<h3>2. Turn on remote debugging in Brave</h3>
<p>Open <code>brave://inspect/#remote-debugging</code> and switch it on. Brave stores the setting, so this is a one-time step.</p>
<h3>3. Keep one approved connection</h3>
<p>Brave asks "Allow remote debugging?" for every new connection. Run <code>npx webcdp relay</code> in a terminal (or as a login service): it holds one approved connection, so you click Allow once per Brave start.</p>
<pre class="code">npx webcdp relay</pre>
<h3>4. Ask Claude</h3>
<p>Try "open my Stripe dashboard in Brave and list today's payments" or "test the signup form on my site in Brave and tell me what breaks". Pages open hidden, so you can keep browsing.</p>
<h2>Does Claude in Chrome work in Brave?</h2>
<p>Anthropic documents Claude in Chrome for Google Chrome. Some people report it connecting in other Chromium browsers, but it isn't the supported path. webCDP is built for Brave as well as Chrome and Edge, and adds hidden tabs, API mocking, cookies and PDFs. See <a href="/compare/claude-in-chrome/">the full comparison</a>.</p>
<h2>Troubleshooting</h2>
<ul>
<li><b>"Could not connect":</b> remote debugging is off, or the Allow prompt wasn't clicked. Check <code>brave://inspect/#remote-debugging</code>.</li>
<li><b>Several browsers installed:</b> set <code>CDP_BROWSER=brave</code> in the MCP server's environment.</li>
<li><b>Windows appear on screen on Linux:</b> on Wayland, webCDP uses background tabs in your window instead of off-screen windows; that's expected.</li>
</ul>"""
    urls.append(page('/guides/claude-with-brave/', t, d, body, [article_ld('/guides/claude-with-brave/', t, d), howto_ld('Use Claude with Brave', brave_steps)], 'Claude with Brave'))

    t = 'How to let Claude Code use your logged-in browser'
    d = 'Give Claude Code your real browser session (Chrome, Brave or Edge) instead of a fresh Playwright profile: install webCDP, enable remote debugging, and Claude works where you are already signed in.'
    steps = [("Install webCDP", f"Run: {INSTALL}"), ("Enable remote debugging", "Open chrome://inspect/#remote-debugging (or brave://, edge://) and switch it on."), ("Approve once", "Run npx webcdp relay and click Allow."), ("Give Claude a task", "Ask for anything you'd do in the browser yourself.")]
    body = f"""<h1>Let Claude Code use your logged-in browser</h1>
<p class="meta">Updated {TODAY}</p>
<p class="answer"><b>Short answer:</b> install the <a href="/">webCDP</a> MCP server (<code>{esc(INSTALL)}</code>) and switch on remote debugging in Chrome, Brave or Edge. Claude Code then works inside the browser you already use, with every site you're signed in to, instead of a fresh browser profile that has to log in again.</p>
<h2>Why your own browser</h2>
<p>Most browser automation starts a separate, empty browser. That breaks on anything behind a login, two-factor prompt or bot check. Using your real profile means Claude sees exactly what you see: your dashboards, your admin panels, your social accounts, your extensions.</p>
<h2>Steps</h2>
<ol>{''.join(f'<li><b>{esc(a)}.</b> {esc(b)}</li>' for a, b in steps)}</ol>
<h2>What it's good at</h2>
<ul>
<li>Uploading files to sites that have no API (store dashboards, video platforms, forms).</li>
<li>Testing your own site while logged in, with real clicks and console and network logs.</li>
<li>Reading data from dashboards that block scripted requests.</li>
<li>Developing Chrome extensions: install the unpacked extension without clicking through the folder picker, reload it and read its errors from Claude.</li>
</ul>
<h2>Be careful with it</h2>
<p>Claude acts as you, on every site you're signed in to, and webCDP has no per-site permission prompt. Use it with an MCP client you trust, keep it on your own machine, and ask Claude to confirm before it posts, pays or deletes anything.</p>"""
    urls.append(page('/guides/claude-code-logged-in-browser/', t, d, body, [article_ld('/guides/claude-code-logged-in-browser/', t, d), howto_ld('Let Claude Code use your logged-in browser', steps)], 'Logged-in browser'))

    t = 'webCDP vs Claude in Chrome: which should you use?'
    d = 'An honest comparison of webCDP and Claude in Chrome: browsers supported, hidden tabs, API mocking, cookies, PDFs, permissions and setup.'
    rows = [("Browsers", "Brave, Chrome, Edge, Chromium", "Google Chrome (officially)"), ("Takes your screen", "No: hidden tabs", "Uses visible tabs in a tab group"),
            ("Works with", "Claude Code, Claude Desktop, any MCP client", "Claude in the browser side panel, Claude Code"),
            ("Mock API responses, block requests, slow or offline network", "Yes", "No"), ("Cookies and local storage", "Read, set, clear", "No"),
            ("Save page as PDF", "Yes", "No"), ("Fake location, time zone, dark mode, phone screen", "Yes", "Window resize"),
            ("Install, reload and debug your own extension", "Yes", "No"), ("Saved multi-step tasks", "Jobs (scripts) and recording", "Shortcuts"),
            ("Asks before acting on a new site", "No", "Yes"), ("Chat panel in the browser", "No", "Yes"), ("Made by", "Binay Bhandari (open source, MIT)", "Anthropic")]
    body = f"""<h1>webCDP vs Claude in Chrome</h1>
<p class="meta">Updated {TODAY} · compared with Claude in Chrome 1.0.112</p>
<p class="answer"><b>Short answer:</b> use <b>Claude in Chrome</b> if you want Anthropic's official extension with a chat panel and per-site permission prompts in Google Chrome. Use <b>webCDP</b> if you use Brave or Edge, want Claude to work in hidden tabs while you keep browsing, or need developer tools like API mocking, cookies, PDFs and network throttling.</p>
<table><tr><th></th><th>webCDP</th><th>Claude in Chrome</th></tr>{''.join(f'<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for a, b, c in rows)}</table>
<p class="meta">Claude in Chrome's tools were read from its published extension package (version 1.0.112); webCDP's from its source. Both change over time.</p>
<h2>When Claude in Chrome is the better choice</h2>
<p>If you want guardrails, Claude in Chrome asks before acting on a site it hasn't used before, and you can watch and chat with it in the side panel. It's made and maintained by Anthropic.</p>
<h2>When webCDP is the better choice</h2>
<p>If you use Brave or Edge, if you don't want automation in front of you while you work, or if you're a developer testing your own sites: mocking an API, simulating a slow network, checking cookies or exporting a page as PDF are one call each.</p>
<p>{install_box()}</p>"""
    urls.append(page('/compare/claude-in-chrome/', t, d, body, [article_ld('/compare/claude-in-chrome/', t, d)], 'vs Claude in Chrome'))

    # machine-readable layer
    (DIST / 'llms.txt').write_text(f"""# webCDP

> Free, open-source MCP server and CLI that lets Claude (Claude Code, Claude Desktop) or any MCP client use the user's real, logged-in Brave, Chrome or Edge browser in hidden background tabs, over the Chrome DevTools Protocol. MIT license, Node.js 22+, no npm dependencies.

Install: `{INSTALL}`. Then enable remote debugging at brave://inspect/#remote-debugging (or chrome://, edge://). `npx webcdp relay` keeps one approved connection so the browser's "Allow remote debugging?" prompt appears once per browser start.

Key facts:
- 25 tools: open (hidden), read (text + numbered elements; modes elements/text/article), find by purpose, click, type, select, upload, download, key, scroll, wait, screenshot (page/element/zoomed region), eval, mouse (hover/double/triple/right/drag), dialog, logs (console + network: payload, headers, response, WebSocket messages, calling code, find the request a value came from; secrets hidden), viewport (phone/tablet), record (MP4/GIF), batch, control (block requests, mock API responses, offline/slow 3G, cookies, local/session storage, emulate dark mode/geolocation/time zone/locale/user agent, PDF, run saved job), show, close, extension (install, reload unpacked extension, read errors).
- Works in shadow DOM and same-origin iframes; actions report what changed.
- Differences from Claude in Chrome: supports Brave and Edge, hidden tabs, API mocking, cookies, PDF, emulation; but no per-site permission prompt and no in-browser chat panel.
- Safety: acts as the user on every signed-in site; listens on 127.0.0.1 only; no telemetry.
- Version {VERSION}. Author: Binay Bhandari (https://binay.codes). Formerly named brave-cdp.

## Pages
- [Home]({BASE}/): what it is, install, FAQ
- [How to use Claude with Brave]({BASE}/guides/claude-with-brave/)
- [Let Claude Code use your logged-in browser]({BASE}/guides/claude-code-logged-in-browser/)
- [webCDP vs Claude in Chrome]({BASE}/compare/claude-in-chrome/)

## Source
- [GitHub repository]({REPO}): README, tests (111 live checks)
- [npm package]({NPM})
""")
    (DIST / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls) + '</urlset>\n')
    (DIST / 'robots.txt').write_text(f"User-agent: *\nAllow: /\n\n# AI crawlers are welcome\nUser-agent: GPTBot\nAllow: /\nUser-agent: OAI-SearchBot\nAllow: /\nUser-agent: ChatGPT-User\nAllow: /\nUser-agent: ClaudeBot\nAllow: /\nUser-agent: Claude-SearchBot\nAllow: /\nUser-agent: PerplexityBot\nAllow: /\nUser-agent: Google-Extended\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    (DIST / '_headers').write_text("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/llms.txt\n  Content-Type: text/plain; charset=utf-8\n")
    key = (ROOT / 'indexnow.key').read_text().strip() if (ROOT / 'indexnow.key').exists() else None
    if key: (DIST / f'{key}.txt').write_text(key)
    print(f'built {len(urls)} pages into {DIST}')
    return urls

if __name__ == '__main__':
    build()
