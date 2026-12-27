// node tools/pack_body.mjs in.glb out.glb : Draco-compress the car body that blender/car/export.py wrote
import { NodeIO } from '@gltf-transform/core'; import { KHRDracoMeshCompression } from '@gltf-transform/extensions'; import draco3d from 'draco3dgltf'; import { statSync } from 'node:fs';
const [,, a, b] = process.argv; const io = new NodeIO().registerExtensions([KHRDracoMeshCompression]).registerDependencies({ 'draco3d.encoder': await draco3d.createEncoderModule() });
const doc = await io.read(a); doc.createExtension(KHRDracoMeshCompression).setRequired(true).setEncoderOptions({ method: KHRDracoMeshCompression.EncoderMethod.EDGEBREAKER, encodeSpeed: 0, decodeSpeed: 3, quantizationBits: { POSITION: 15, NORMAL: 11 }, quantizationVolume: 'mesh' });
await io.write(b, doc); console.log('packed', statSync(a).size, '->', statSync(b).size);
