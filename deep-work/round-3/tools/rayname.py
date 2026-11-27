# Blender: load a saved round-3 .blend and print object + face material each ray hits (found the rear "rail": cabin_shell).
import bpy
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
def hit(o, d):
    ok, loc, nrm, fi, ob, mx = sc.ray_cast(dg, Vector(o), Vector(d))
    if not ok: return None
    me = ob.evaluated_get(dg).data
    m = ob.material_slots[me.polygons[fi].material_index].name if ob.material_slots and fi < len(me.polygons) else None
    return (ob.name, m, tuple(round(c, 3) for c in loc))
for x in (0.0, 0.3, 0.6, 0.8):
    for z in (0.45, 0.55, 0.65, 0.70, 0.75):
        print('REAR x=%.2f z=%.2f' % (x, z), hit((x, 8.0, z), (0, -1, 0)))
for z in (0.25, 0.35, 0.45, 0.55, 0.62):
    print('NOSE x=0.45 z=%.2f' % z, hit((0.45, -4.0, z), (0, 1, 0)))
