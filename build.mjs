// Wraps bench.html (the page exactly as published on claude.ai) in a full HTML document,
// so index.html opens straight from disk in any browser.
// Usage: node build.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const bench = readFileSync(join(here, 'bench.html'), 'utf8');

const head = [
  '<!doctype html>',
  '<html lang="en">',
  '<head>',
  '<meta charset="utf-8">',
  '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
  '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>',
  '</head>',
  '<body>',
].join('\n');

// The Blender body (assets/elantra_body.glb) goes in as base64 so index.html still works from disk (file:// can't fetch).
let glb = '';
try { glb = `<script>window.__BODY_GLB_B64="${readFileSync(join(here, 'assets', 'elantra_body.glb')).toString('base64')}";</script>`; } catch { console.log('no assets/elantra_body.glb, procedural body only'); }

writeFileSync(join(here, 'index.html'), `${head}\n${glb}\n${bench}\n</body>\n</html>\n`);
console.log('index.html written');
