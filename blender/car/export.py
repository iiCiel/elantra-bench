"""python export.py [out.glb] : builds everything and writes assets/elantra_body.glb through Blender (Draco). Also saves .shots/car/car.blend"""
import os, sys, pickle, numpy as np, bpy
from shapes import *; import car; from wheel import wheel; from skin import OUT
HERE = os.path.dirname(os.path.abspath(__file__)); GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'assets', 'elantra_body.glb')
W = wheel(); N = car.NODE
for nm, y in (('wheelF', 0.), ('wheelR', 2.7)):
    for mat, m in W.items(): N.setdefault(nm + 'L', []).append((mat, m)); N.setdefault(nm + 'R', []).append((mat, m.mirror()))
from car import badge, NODE
NODE['_b'] = []; badge('_b', np.array([.0752, 0, 0]), np.array([0, 1., 0]), np.array([1., 0, 0]), .0195)
for mat, m in NODE.pop('_b'):
    for nm in ('wheelF', 'wheelR'): N[nm + 'L'].append((mat, m)); N[nm + 'R'].append((mat, m.turned(np.diag([-1., -1, 1]))))
bpy.ops.wm.read_factory_settings(use_empty=True); mats = {}
def mat(n):
    if n not in mats: mats[n] = bpy.data.materials.new(n); mats[n].use_backface_culling = True
    return mats[n]
def clean(ms):  # weld equal corners, drop slivers
    m = join(*ms); m = Mesh(m.v.copy(), m.f, m.n); a = np.linalg.norm(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]), axis=1); g = a > 1e-10; key = np.c_[np.round(m.v[m.f[g].ravel()], 6), np.round(m.n[g].reshape(-1, 3), 3)]; u, i = np.unique(key, axis=0, return_inverse=True); f = i.reshape(-1, 3); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return u[:, :3], f[ok], unit(u[:, 3:])
data = {}; tot = 0
for name, items in N.items():
    by = {}
    for k, m in items: by.setdefault(k, []).append(m)
    V, Fc, Nn, Mi = [], [], [], []; o = 0; me = bpy.data.meshes.new(name)
    for j, (k, ms) in enumerate(by.items()): v, f, n = clean(ms); V.append(v); Fc.append(f + o); Nn.append(n); Mi.append(np.full(len(f), j)); o += len(v); me.materials.append(mat(k)); data.setdefault(name, {})[k] = (v, f, n)
    V, Fc, Nn, Mi = map(np.concatenate, (V, Fc, Nn, Mi)); V = V * (-1, 1, 1); Nn = Nn * (-1, 1, 1); Fc = Fc[:, ::-1]; tot += len(Fc); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(3 * len(Fc)); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(Fc), 3, dtype=np.int32)); me.polygons.foreach_set('material_index', Mi.astype(np.int32)); me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(Nn.astype(np.float32)); ob = bpy.data.objects.new('x_' + name, me); bpy.context.scene.collection.objects.link(ob)
    if name.startswith('wheel'): ob.location = ((-1 if name.endswith('L') else 1) * .7815, 2.7 if 'R' in name[5] else 0., .316)
    ob.select_set(True)
pickle.dump(data, open(os.path.join(OUT, 'car.pkl'), 'wb'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'car.blend'), compress=True)
RAW = os.path.join(OUT, 'raw.glb'); bpy.ops.export_scene.gltf(filepath=RAW, export_format='GLB', use_selection=True, export_yup=True, export_normals=True, export_texcoords=False, export_apply=False)
import subprocess; print(subprocess.run(['node', os.path.join(HERE, '..', '..', 'tools', 'pack_body.mjs'), RAW, GLB], capture_output=True, text=True).stdout.strip())  # the pip build of Blender has no Draco, so node packs it
print('triangles', tot, {k: sum(len(q[1]) for q in v.values()) for k, v in data.items()})
