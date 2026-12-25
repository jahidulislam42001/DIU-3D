// Compresses the Blender export for phones: WebP textures, quantised and meshopt-compressed geometry.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, quantize, reorder, textureCompress, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import { copyFileSync, statSync } from 'node:fs';

await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read('build/raw.glb');
for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
  const tex = p.getMaterial()?.getBaseColorTexture(), name = p.getMaterial()?.getName();
  if (!tex && name !== 'glass' && name !== 'citywall') p.setAttribute('TEXCOORD_0', null);   // plain colours need no UVs
}
// (positions keep 16 bits so thin details stay in place)
await doc.transform(dedup(), weld(), prune({ keepAttributes: true }), textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 82 }),
  reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 16, quantizeNormal: 8, quantizeColor: 8, quantizeTexcoord: 16, quantizationVolume: 'mesh' }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
await io.write('docs/model/diu-campus.glb', doc);
copyFileSync('build/placement.json', 'docs/model/placement.json');
console.log('docs/model/diu-campus.glb', (statSync('docs/model/diu-campus.glb').size / 1e6).toFixed(2), 'MB');
