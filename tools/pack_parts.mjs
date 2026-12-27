// Compress the modelled parts (.shots/parts/*.glb) with Draco into parts/<id>.js.
// A script tag can load them from a web server and from disk alike; the page asks for one only when you open that part.
// Usage: node tools/pack_parts.mjs [id ...]
import { readdirSync, mkdirSync, writeFileSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { KHRDracoMeshCompression } from '@gltf-transform/extensions';
import draco3d from 'draco3dgltf';
const io = new NodeIO().registerExtensions([KHRDracoMeshCompression]).registerDependencies({ 'draco3d.encoder': await draco3d.createEncoderModule(), 'draco3d.decoder': await draco3d.createDecoderModule() });
const src = '.shots/parts/', out = 'parts/'; mkdirSync(out, { recursive: true });
const want = process.argv.slice(2); let sum = 0;
for (const f of readdirSync(src).filter((f) => f.endsWith('.glb'))) {
  const id = f.slice(0, -4); if (want.length && !want.includes(id)) continue;
  const doc = await io.read(src + f);
  doc.createExtension(KHRDracoMeshCompression).setRequired(true).setEncoderOptions({ method: KHRDracoMeshCompression.EncoderMethod.EDGEBREAKER, encodeSpeed: 3, decodeSpeed: 5, quantizationBits: { POSITION: 13, NORMAL: 9, COLOR: 6, GENERIC: 8 }, quantizationVolume: 'mesh' });
  const b = Buffer.from(await io.writeBinary(doc)).toString('base64'); sum += b.length;
  writeFileSync(out + id + '.js', `__piece(${JSON.stringify(id)},"${b}")\n`);
}
console.log('packed', (sum / 1e6).toFixed(2), 'MB');
