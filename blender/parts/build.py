"""Build the close-up parts.  python blender/parts/build.py [id ...]   then  node tools/pack_parts.mjs
Needs: pip install bpy numpy numba scipy scikit-image shapely manifold3d mapbox_earcut fast-simplification embreex"""
import sys, os, json, struct, time, glob, importlib, traceback
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import numpy as np
import kit, reg

OUT = os.path.join(here, '..', '..', '.shots', 'parts'); os.makedirs(OUT, exist_ok=True)


def write(part, path):
    bin_, views, acc, meshes, nodes, mats = bytearray(), [], [], [], [], []
    def add(a, comp, typ, target, norm=False, mm=False):
        while len(bin_) % 4: bin_.append(0)
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=a.nbytes, target=target)); bin_.extend(a.tobytes())
        d = dict(bufferView=len(views) - 1, componentType=comp, count=len(a) if typ != 'SCALAR' else a.size, type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    tot = 0; boxes = {}
    for i, p in enumerate(part.pieces):
        prims = []; size = max(np.ptp(np.concatenate([m.v for m, _ in p['prims']]), 0))
        fin = [(kit.finish(m, p['crease']), mt) for m, mt in p['prims'] if len(m.f)]
        allt = np.concatenate([v[f] for (v, n, f), _ in fin]); lo, hi = allt.min((0, 1)), allt.max((0, 1)); b = boxes.setdefault(p['v'], [lo, hi]); b[0], b[1] = np.minimum(b[0], lo), np.maximum(b[1], hi)
        for (v, n, f), mt in fin:
            a = kit.ao(v, n, allt, float(np.clip(size * .2, 2, 55)), f=f); a = .12 + .88 * np.clip(a, 0, 1); c = np.repeat((a * 255).astype(np.uint8)[:, None], 4, 1); c[:, 3] = 255
            if mt not in mats: mats.append(mt)
            prims.append(dict(attributes=dict(POSITION=add(v.astype(np.float32), 5126, 'VEC3', 34962, mm=True), NORMAL=add(n.astype(np.float32), 5126, 'VEC3', 34962), COLOR_0=add(c, 5121, 'VEC4', 34962, True)),
                              indices=add(f.astype(np.uint32).ravel(), 5125, 'SCALAR', 34963), material=mats.index(mt))); tot += len(f)
        meshes.append(dict(primitives=prims))
        vol = sum(abs(m.vol()) for m, _ in p['prims'])
        nodes.append(dict(name=f'p{i}', mesh=len(meshes) - 1, extras=dict(label=p['label'], note=p['note'], ex=p['ex'], v=p['v'], vol=round(vol), **({'open': 1} if p['open'] else {}))))
    ex = dict(id=part.id, vars=part.vars, view=part.view, tris=tot, size=[[round(float(x), 1) for x in (b[1] - b[0])] for _, b in sorted(boxes.items())])
    g = dict(asset=dict(version='2.0', generator='elantra-bench parts'), scene=0, scenes=[dict(nodes=list(range(len(nodes))), extras=ex)], nodes=nodes, meshes=meshes, materials=[dict(name=m) for m in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(bin_))])
    j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4); bin_ += b'\0' * (-len(bin_) % 4)
    with open(path, 'wb') as fh: fh.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bin_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_))
    return tot


want = sys.argv[1:]
for f in sorted(glob.glob(os.path.join(here, 'p_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
bad = [w for w in want if w not in reg.PARTS]
if bad: sys.exit(f'unknown parts: {bad}')
for id in want or reg.PARTS:
    t = time.time()
    try: p = kit.Part(id); reg.PARTS[id](p); n = write(p, os.path.join(OUT, id + '.glb')); print(f'{id:16s} {len(p.pieces):3d} pieces {n:7d} tris {time.time() - t:5.1f}s', flush=True)
    except Exception: print('FAILED', id, flush=True); traceback.print_exc()
