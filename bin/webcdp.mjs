#!/usr/bin/env node
// webcdp: `webcdp` (or `webcdp mcp`) runs the MCP server on stdio for Claude Code and other MCP clients;
// every other command is the CLI (relay, run, tabs, eval, record, ext, cleanup).
const [cmd] = process.argv.slice(2);
if (!cmd || cmd === 'mcp') {
  if (!cmd && process.stdin.isTTY) {
    console.log(`webCDP: let Claude use your own logged-in browser (Brave, Chrome, Edge) in background tabs.

  Add to Claude Code:   claude mcp add webcdp -- npx -y webcdp
  Keep one connection:  npx webcdp relay        (one "Allow" per browser start)
  Run a job script:     npx webcdp run job.mjs
  Other commands:       npx webcdp help

Started without a client: this command speaks MCP on stdin/stdout. Docs: https://github.com/binay-py/webcdp`);
    process.exit(0);
  }
  await import('../scripts/mcp.mjs');
} else {
  if (cmd === 'mcp') process.argv.splice(2, 1);
  const { main } = await import('../scripts/cdp.mjs');
  if (cmd === 'help' || cmd === '--help' || cmd === '-h') process.argv.splice(2);
  await main().catch(e => { console.error(e.message); process.exit(1); });
}
