// Wraps bench.html (the page exactly as published on claude.ai) in a full HTML document,
// so index.html opens straight from disk in any browser.
// Usage: node build.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
import { build } from 'esbuild';
const source = readFileSync(join(here, 'bench.html'), 'utf8');

// Keep the file:// edition usable without CDN access, including the compressed body.
const moduleStart = '<script type="module">';
const entry = source.split(moduleStart)[1].split('</script>')[0];
const bundle = await build({
  stdin: { contents: entry, resolveDir: here }, bundle: true, write: false,
  minify: true, format: 'esm', target: 'es2022', legalComments: 'inline'
});
const draco = name => readFileSync(join(here, 'node_modules/three/examples/jsm/libs/draco/gltf', name));
const decoder = {
  'draco_wasm_wrapper.js': draco('draco_wasm_wrapper.js').toString(),
  'draco_decoder.wasm': draco('draco_decoder.wasm').toString('base64')
};
// Inline the Latin font subsets used by the original page, along with their notices.
const fonts = [
  ['barlow-condensed','Barlow Condensed',[500,600,700]],
  ['ibm-plex-mono','IBM Plex Mono',[400,500]],
  ['ibm-plex-sans','IBM Plex Sans',[400,500,600]]
];
const asset = file => readFileSync(join(here,'node_modules',file));
const faces = fonts.flatMap(([id,family,weights]) => weights.map(weight => {
  const file = asset(`@fontsource/${id}/files/${id}-latin-${weight}-normal.woff2`);
  return `@font-face{font-family:"${family}";src:url(data:font/woff2;base64,${file.toString('base64')}) format("woff2");font-weight:${weight};font-display:swap}`;
}));
const notices = [asset('three/LICENSE'), 'Google Draco decoder, Apache 2.0', asset('playwright/LICENSE'), ...fonts.map(([id])=>asset(`@fontsource/${id}/LICENSE`))];
const markup = source.split('<script type="importmap">')[0].replace(/^<link .*fonts\.g.*>$/gm,'');
const hdr = readFileSync(join(here,'assets/ahornsteig.hdr')).toString('base64');
const street = ['asphalt_02_diff_2k.jpg','asphalt_02_nor_gl_1k.jpg'].map(name =>
  'data:image/jpeg;base64,' + readFileSync(join(here,'assets',name)).toString('base64'));
const bench = markup + '<style>' + faces.join('') + '</style>\n<!-- ' + notices.join('\n') + ' -->\n' + moduleStart +
  'window.__street=' + JSON.stringify(street) + ';window.__sky="' + hdr + '";window.__decoder=' + JSON.stringify(decoder) + ';\n' + bundle.outputFiles[0].text + '</script>';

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
