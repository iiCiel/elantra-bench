# Renders orthographic alpha silhouettes of assets/elantra_body.glb at a fixed scale (PX px per metre)
# for tools/compare_bp.py. Run: blender -b -P tools/silhouette.py -- <outdir>
import bpy, sys, os, math
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
PX = 200
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'elantra_body.glb'))
SC = bpy.context.scene
SC.render.engine = 'BLENDER_WORKBENCH'; SC.render.film_transparent = True
SC.display.shading.light = 'FLAT'; SC.display.shading.color_type = 'SINGLE'
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); SC.collection.objects.link(cam); SC.camera = cam
cd.type = 'ORTHO'
# layout after import: nose -Y, front axle y=0, rear axle y=2.7, ground z=0
views = {  # name: (cam loc, rotation euler, width m, height m, centre in view)
    'side': ((10, 1.35, 0.75), (math.radians(90), 0, math.radians(90)), 5.0, 1.75),
    'top':  ((0, 1.35, 10), (0, 0, math.radians(90)), 5.0, 2.2),
    'front': ((0, -10, 0.75), (math.radians(90), 0, 0), 2.2, 1.75),
}
for nm, (loc, rot, w, h) in views.items():
    cam.location = loc; cam.rotation_euler = rot
    SC.render.resolution_x, SC.render.resolution_y = int(w * PX), int(h * PX)
    cd.ortho_scale = max(w, h)
    SC.render.filepath = os.path.join(OUT, 'sil_' + nm + '.png')
    bpy.ops.render.render(write_still=True)
    print('SIL', nm, SC.render.filepath)
