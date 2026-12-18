"""Prepare a packed Blender scene and Cycles still from the bench and generated exterior.
python blender/studio.py base.blend parts_directory output_stem [width] [samples] [front|rear|side|cabin]
"""
import bpy, sys, json, math, os
import numpy as np
from pathlib import Path
from mathutils import Vector
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
base, root, out = [Path(x).resolve() for x in args[:3]]
width=int(args[3]) if len(args)>3 else 1600
samples=int(args[4]) if len(args)>4 else 48
angle=args[5] if len(args)>5 else 'front'
assets = Path(__file__).resolve().parents[1]/'assets'
bpy.ops.wm.open_mainfile(filepath=str(base))
scene=bpy.context.scene
mats=bpy.data.materials
for obj in list(scene.objects):
    if obj.name.startswith(('seam_door','cabin_shell','disc_')):
        bpy.data.objects.remove(obj,do_unlink=True)
for c in scene.collection.children:
    c.name={'export':'Bodywork & wheels','render_only':'Panel liners'}.get(c.name,c.name)
def group(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
hardware=group('Engine & running gear')
cabin=group('Cabin & trim')
studio=group('Location & camera')
def link(obj,col):
    col.objects.link(obj)
    return obj
def shader(m):
    return m.node_tree.nodes['Principled BSDF']
def setmat(name,color=None,metal=None,rough=None,coat=None,trans=None,ior=None):
    m=mats.get(name)
    if not m:
        m=mats.new(name);m.use_nodes=True
    for k,v in [('Base Color',(*color,1) if color else None),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Transmission Weight',trans),('IOR',ior)]:
        if v is not None: shader(m).inputs[k].default_value=v
    return m
cache={}
for part in json.loads((root/'index.json').read_text()):
    data=np.fromfile(root/part['file'],dtype='<f4')
    pos=[];tri=[];ids=[];materials=[];i=0;offs=0;uvs=[]
    while i<len(data):
        n,k=map(int,data[i:i+2]); key=tuple(round(float(x),4) for x in data[i+2:i+8]); i+=8
        display=part.get('displays',{}).get(str(len(pos)))
        if display:
            stem=display['stem']
            key=key+(stem,)
            uvs.append(np.fromfile(root/(stem+'.uv'),dtype='<f4').reshape(n,2))
            mat=cache[key]=setmat(stem,key[:3],0,.54)
            tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(root/(stem+'.png')))
            mat.node_tree.links.new(tex.outputs['Color'],shader(mat).inputs['Emission Color'])
            shader(mat).inputs['Emission Strength'].default_value=display['strength']
        elif part.get('displays'):
            uvs.append(np.zeros((n,2),dtype=np.float32))
        if key not in cache:
            cache[key]=setmat('Part %03d'%len(cache),key[:3],key[3],max(.12,key[4]))
        m=cache[key]
        if m not in materials:materials.append(m)
        pos.append(data[i:i+n*3].reshape((-1,3))); i+=n*3
        tri.append(data[i:i+k].view('<u4').reshape((-1,3))+offs);i+=k;offs+=n
        ids.extend([materials.index(m)]*(k//3))
    me=bpy.data.meshes.new(part['id'])
    # The real-time viewer culls the undersides of the dashboard and bay
    # panels. Give those faces physical clearance for two-sided Cycles rays.
    xyz=np.concatenate(pos)
    x,y,z=xyz.T
    if part['id']=='dash':
        edge=np.clip((.58-y)/.25,0,1)
        z-=edge*np.clip((z-.86)/.09,0,1)*.068
    if part['id']=='body':
        apron=(abs(x)>.56)&(y>-.51)&(y<.235)&(z>.66)
        ceiling=.897+.21*y-.135*y*y-.074*x*x
        z[apron]=np.minimum(z[apron],ceiling[apron])
    me.from_pydata(xyz.tolist(),[],np.concatenate(tri).tolist())
    for m in materials: me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    me.validate();me.update()
    if part['id'] in ('dash','seats','steeringWheel'):
        me.shade_smooth()
    if uvs:
        uv=me.uv_layers.new(name='Instrument faces')
        indices=np.empty(len(me.loops),dtype=np.int32)
        me.loops.foreach_get('vertex_index',indices)
        uv.data.foreach_set('uv',np.concatenate(uvs)[indices].ravel())
    obj=bpy.data.objects.new(part['name'],me)
    link(obj,cabin if part['id'] in ['doors','seats','dash','body','hood','trunk','steeringWheel','console'] else hardware)
    obj['bench_id']=part['id']
print('Bench geometry ready',len(hardware.objects),len(cabin.objects))
# Single-surface glazing with Fresnel reflections on the outside and darkened transmission.
def glazing(name,tint,ior):
    m=mats[name];nt=m.node_tree
    glossy=shader(m); glossy.inputs['Base Color'].default_value=(.012,.016,.021,1)
    glossy.inputs['Transmission Weight'].default_value=0
    glossy.inputs['Metallic'].default_value=1
    glossy.inputs['Base Color'].default_value=(.82,.87,.93,1)
    clear=nt.nodes.new('ShaderNodeBsdfTransparent'); clear.inputs[0].default_value=(*tint,1)
    fres=nt.nodes.new('ShaderNodeFresnel');fres.inputs[0].default_value=ior
    mix=nt.nodes.new('ShaderNodeMixShader')
    # Glass is a single surface. Both sides are viewed from air, so using
    # glass-to-air Fresnel on the back face causes false total reflection.
    geo=nt.nodes.new('ShaderNodeNewGeometry')
    inside=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(geo.outputs['Backfacing'],inside.inputs[0])
    nt.links.new(fres.outputs[0],inside.inputs[1])
    inside.inputs[2].default_value=(.064,.064,.064,1)
    nt.links.new(inside.outputs[0],mix.inputs[0]);nt.links.new(clear.outputs[0],mix.inputs[1])
    nt.links.new(glossy.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
glazing('glass',(.46,.53,.54),1.46)
glazing('lens_clear',(.92,.95,.96),1.48)
paint=setmat('paint',(.016,.041,.185),.67,.27,.88)
shader(paint).inputs['Coat Roughness'].default_value=.076
def texture_grain(m,scale,strength,distance):
    nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=2
    coords=nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(coords.outputs['Object'],noise.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=distance
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],shader(m).inputs['Normal'])
texture_grain(paint,1700,.12,.00026)
texture_grain(mats['tyre_rubber'],520,.35,.0008)
texture_grain(mats['plastic_black'],350,.2,.0006)
texture_grain(mats['wheelwell_liner'],250,.35,.001)
setmat('plate',(.67,.72,.78),.14,.36)
setmat('chrome_satin',(.82,.86,.91),.9,.20)
setmat('glass_projector',(.07,.085,.11),.7,.11,1)
# Die-cut display text on the rear insert. The plate is flat, so the letters share its plane.
lid=bpy.data.objects['trunk']
plate_z=max(v.co.y for v in lid.data.vertices if abs(v.co.x)<.151 and .758<v.co.z<.90)
def label(text,height,depth,z):
    font=bpy.data.curves.new(text,'FONT')
    font.align_x='CENTER';font.align_y='CENTER';font.body=text;font.size=height;font.extrude=.00025
    ob=link(bpy.data.objects.new(text,font),cabin); ob.location=(0,depth,z)
    ob.rotation_euler=(math.pi/2,0,math.pi);font.materials.append(mats['trim_black'])
label('ELANTRA',.034,plate_z+.003,.866)
label('2018 SEL',.051,plate_z+.003,.802)
setmat('chrome_frame',(.72,.75,.78),.86,.20)
setmat('rim_alloy',(.40,.41,.42),.78,.28)
setmat('rim_inner',(.054,.055,.058),.68,.37)
setmat('tyre_rubber',(.024,.022,.021),.06,.83)
setmat('low_beam',(.024,.03,.046),.61,.075,1)
shader(mats['low_beam']).inputs['Emission Color'].default_value=(1,.77,.48,1)
shader(mats['low_beam']).inputs['Emission Strength'].default_value=26
setmat('swept_trim',(.84,.89,.91),.48,.17,.4)
shader(mats['parking_core']).inputs['Emission Strength'].default_value=14
shader(mats['marker_core']).inputs['Emission Strength'].default_value=10
setmat('lamp_amber',(.62,.13,.006),.47,.22,.68,.12)
setmat('lamp_tail',(.30,.004,.007),0,.11,.24,0)
shader(mats['lamp_tail']).inputs['Emission Strength'].default_value=0
glazing('lamp_tail',(.88,.095,.11),1.49)
setmat('lamp_tail_inner',(.265,.009,.013),.18,.25)
setmat('lamp_tail_led',(.45,.028,.034),.41,.21)
shader(mats['lamp_tail_led']).inputs['Emission Strength'].default_value=.14
def texture(nt,filename,color='sRGB',kind='ShaderNodeTexImage'):
    node=nt.nodes.new(kind)
    node.image=bpy.data.images.load(str(assets/filename),check_existing=True)
    node.image.colorspace_settings.name=color
    return node
world=scene.world=bpy.data.worlds.new('Autumn daylight')
world.use_nodes=True;nt=world.node_tree
sky=texture(nt,'ahornsteig.hdr','Linear Rec.709','ShaderNodeTexEnvironment')
coords=nt.nodes.new('ShaderNodeTexCoord'); mapping=nt.nodes.new('ShaderNodeMapping')
mapping.inputs['Rotation'].default_value[2]=math.radians(267)
nt.links.new(coords.outputs['Generated'],mapping.inputs[0]);nt.links.new(mapping.outputs[0],sky.inputs[0])
nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value=1.08
ground=setmat('Asphalt',(.13,.12,.12),0,.91)
nt=ground.node_tree
uv=nt.nodes.new('ShaderNodeTexCoord'); mapping=nt.nodes.new('ShaderNodeMapping')
mapping.inputs['Scale'].default_value=(1/3,1/3,1/3)
nt.links.new(uv.outputs['Object'],mapping.inputs[0])
diff=texture(nt,'asphalt_02_diff_2k.jpg'); normal=texture(nt,'asphalt_02_nor_gl_1k.jpg','Non-Color')
for node in (diff,normal):nt.links.new(mapping.outputs[0],node.inputs[0])
nt.links.new(diff.outputs[0],shader(ground).inputs[0])
nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs[0].default_value=.68
nt.links.new(normal.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],shader(ground).inputs['Normal'])
# Fade the far edge into the environment outside the car's shadow.
dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='LENGTH'
nt.links.new(uv.outputs['Object'],dist.inputs[0])
fall=nt.nodes.new('ShaderNodeMapRange');fall.interpolation_type='SMOOTHERSTEP'
fall.inputs[1].default_value=5;fall.inputs[2].default_value=12
nt.links.new(dist.outputs['Value'],fall.inputs[0])
mix=nt.nodes.new('ShaderNodeMixShader');transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
nt.links.new(fall.outputs[0],mix.inputs[0]);nt.links.new(shader(ground).outputs[0],mix.inputs[1])
nt.links.new(transparent.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
bpy.ops.mesh.primitive_plane_add(size=31,location=(0,1.32,0))
floor=bpy.context.object; floor.name='Pavement';floor.data.materials.append(ground)
for c in list(floor.users_collection):c.objects.unlink(floor)
link(floor,studio)
for name,loc,target,lens in [('front',(5.89,-5.10,1.44),(0,1.09,.69),62),('rear',(5.77,7.98,1.52),(0,1.62,.71),61),('side',(9.6,1.35,1.02),(0,1.35,.7),64),('cabin',(.034,1.757,1.127),(.082,.701,.759),18.55)]:
    d=bpy.data.cameras.new(name);cam=link(bpy.data.objects.new(name,d),studio)
    cam.location=loc;direction=Vector(target)-cam.location
    cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler(); d.lens=lens
    d.dof.use_dof=name!='cabin';d.dof.focus_distance=direction.length-.48;d.dof.aperture_fstop=4.5
    if name==angle:scene.camera=cam
# Broad ceiling bounce illuminates the footwells through the shaded cabin.
fill=bpy.data.lights.new('Headliner bounce','AREA')
fill.energy=4.2
fill.shape='RECTANGLE'
fill.size=.93
fill.size_y=.52
fill.color=(.87,.93,1)
bounce=link(bpy.data.objects.new('Headliner bounce',fill),studio)
bounce.location=(0,1.61,1.32)
bounce.rotation_euler=Vector((0,-.85,-.67)).to_track_quat('-Z','Y').to_euler()
bounce.visible_glossy=False
scene.render.engine='CYCLES'
scene.render.resolution_x=width; scene.render.resolution_y=int(width*.58);scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//Elantra.png'
scene.cycles.samples=samples;scene.cycles.use_denoising=True
scene.cycles.max_bounces=8;scene.cycles.transparent_max_bounces=12
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.48
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active; space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA';space.clip_start=.005
            space.shading.color_type='MATERIAL'
for im in bpy.data.images:
    if im.source=='FILE' and not im.packed_file:im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for dev in prefs.devices:dev.use=dev.type=='OPTIX'
    if any(dev.use for dev in prefs.devices):scene.cycles.device='GPU'
except TypeError:pass
# Optionally render the full set in the same process after saving the default camera.
views=['front','rear','side','cabin'] if '--all-views' in args else [angle]
for view in views:
    scene.camera=next(obj for obj in studio.objects if obj.type=='CAMERA' and obj.data.name==view)
    scene.render.filepath=str(out.with_suffix('.png') if len(views)==1 else out.parent/(view+'.png'))
    bpy.ops.render.render(write_still=True)
