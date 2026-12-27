// Unpack assets/elantra_body.glb to .shots/body.json (millimetres) so blender/parts/p_body.py can use the car's own panels.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import draco3d from 'draco3dgltf';
import { writeFileSync, mkdirSync } from 'node:fs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'draco3d.decoder': await draco3d.createDecoderModule() });
const doc = await io.read('assets/elantra_body.glb'), out = [];
for (const n of doc.getRoot().listNodes()) {
  const M = n.getWorldMatrix(); for (const p of n.getMesh()?.listPrimitives() || []) {
    const a = p.getAttribute('POSITION'), v = [], e = []; for (let k = 0; k < a.getCount(); k++) { const [x, y, z] = a.getElement(k, e); for (let r = 0; r < 3; r++) v.push(+(1000 * (M[r] * x + M[4 + r] * y + M[8 + r] * z + M[12 + r])).toFixed(2)); }
    out.push({ name: n.getName(), mat: p.getMaterial()?.getName(), v, f: [...p.getIndices().getArray()] });
  }
}
mkdirSync('.shots', { recursive: true }); writeFileSync('.shots/body.json', JSON.stringify(out)); console.log('body.json', out.length, 'meshes');
