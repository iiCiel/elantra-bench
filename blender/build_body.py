# Elantra Bench: 2018 Hyundai Elantra SEL (AD, pre-facelift) body, built in Blender.
#
# Run headless from the repo root:
#   D:\Tools\blender\blender-4.5.16-windows-x64\blender.exe -b -P blender\build_body.py -- [norender] [noexport]
#
# Writes assets/elantra_body.glb (Draco) and, unless "norender", Cycles renders plus
# side-by-side comparisons with real photos into renders/.
#
# Sources for size: Edmunds 2018 Elantra SEL specs (length 179.9 in, width 70.9 in,
# height 56.5 in, wheelbase 106.3 in, track 61.2/61.6 in, P205/55R16 on 16x6.5 in alloys).
# Side/top profiles are the tables traced from a 1:25 four-view drawing, shared with bench.html.
#
# Blender layout: metres, nose toward -Y, front axle at y=0, rear axle at y=+2.7, ground z=0,
# car's left side (driver) on +X. At export the model is mirrored so car-left lands on the
# page's -x (bench.html convention: sd>0 is the right side).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DO_RENDER = 'norender' not in ARGS
DO_EXPORT = 'noexport' not in ARGS
ASSETS = os.path.join(ROOT, 'assets'); RENDERS = os.path.join(ROOT, 'renders')
os.makedirs(ASSETS, exist_ok=True); os.makedirs(RENDERS, exist_ok=True)
HDRI = os.environ.get('EB_HDRI',os.path.join(ASSETS,'ahornsteig.hdr'))

# ---------------------------------------------------------------- profiles (page units: 100 mm)
TOP = [[8.5,6.71],[8.2,7.03],[7.8,7.32],[7,7.67],[6,8.07],[5,8.39],[4,8.66],[3,8.95],[2,9.14],[1,9.35],[0,9.55],[-1,9.66],[-2,9.76],[-2.7,9.92],[-3.5,10.12],[-4.5,10.55],[-5.5,11.08],[-6.5,11.56],[-7.5,12.03],[-8.5,12.5],[-9.5,12.95],[-10.5,13.42],[-11.5,13.8],[-12.5,14.04],[-14,14.2],[-16,14.3],[-18,14.36],[-20,14.28],[-22,14.08],[-23,13.93],[-24,13.72],[-25,13.4],[-26,12.98],[-27,12.63],[-28,12.29],[-29,11.96],[-30,11.62],[-31,11.32],[-32,11.15],[-33,10.95],[-34,10.87],[-35,10.86],[-36.3,10.94]]
BELT = [[8.5,6.25],[7,6.95],[6,7.4],[4,8.05],[2,8.55],[0,8.95],[-2.7,9.45],[-4.5,9.68],[-7.5,9.82],[-11.5,9.98],[-14,10.1],[-18,10.25],[-22,10.45],[-25,10.62],[-28,10.7],[-31,10.72],[-33,10.45],[-35,10.26],[-36.3,10.02]]
HW = [[8.5,4.21],[8.2,5.15],[7.8,5.72],[7.4,6.23],[7,6.74],[6.5,7.32],[6,7.83],[5,8.55],[4,8.78],[3,8.87],[2,8.93],[-30,8.93],[-31,8.82],[-32,8.82],[-33,8.73],[-34,8.51],[-35,8.14],[-35.5,7.80],[-36,7.15],[-36.3,6.36]]
GW = [[-2.7,7.6],[-6,7.15],[-10,6.6],[-14,6.22],[-18,6.18],[-22,6.25],[-25,6.18],[-28,6.5],[-31,6.9],[-33,7.0]]  # round 2: narrower C-pillar shoulder, no puff
FLOOR = [[8.5,2.1],[8,1.92],[6,1.9],[-2.6,1.9],[-14,1.9],[-16.5,1.9],[-25,1.9],[-31,2.3],[-34,2.40],[-36.3,2.61]]
ROCK = [[8.5,2.15],[6,1.95],[-2.6,1.96],[-24,1.96],[-30,2.2],[-32,2.31],[-34,2.36],[-36.3,2.61]]
CREASE = [[8.5,5.6],[6,6.4],[3.2,7.3],[2.2,7.36],[-4,7.75],[-10,8.15],[-15.9,8.54],[-21,8.92],[-25.8,9.27],[-30.3,9.42],[-31.2,9.45],[-36.3,9.35]]
LOWC = [[8.5,3.3],[-4.2,3.55],[-10,3.24],[-16,3.36],[-21,3.54],[-23,3.61],[-36.3,4.4]]
ZB = dict(HOOD_B=-2.52,  # round 2: hood runs back to 60 mm from the glass (was 100), so the black cowl is a thin strip, not a band
          COWL_B=-2.75, WS_TOP=-10.7, BL_TOP=-25.2, BL_BOT=-33.0, TRUNK_F=-33.2,  # round 2: long sloped rear glass, short deck (bp_2018: glass ends ~300 mm before the tail)
          DFF=-4.25, DSPLIT=-15.7, DRR=-25.7, FGF=-5.6, FGR=-15.2, RGF=-16.25, RGR=-25.45, QGF=-25.95, QGR=-27.3)
# Length: tables run 8.5 .. -36.3 but the bumper/grille bulges add ~0.085 m, so the exported GLB measures 4.564 m before this tweak; the nose is nudged +5 mm to hit the spec exactly. The 2017-18 Elantra (AD) is 179.9 in = 4.569 m long on a 2.70 m wheelbase
# (Edmunds / Hyundai spec; side blueprint: https://www.the-blueprints.com/blueprints/cars/hyundai/ , Wikimedia side view
# https://commons.wikimedia.org/wiki/Category:Hyundai_Elantra_(AD)). Stretch only the overhangs: front axle z=0, rear axle z=-27.
# Deep work r1: measured GLB overhangs were 912 front / 960 rear; the AD spec split is 880 / 990 (sum 1870 = 4570 - 2700),
# so the front tables shrink and the rear tables grow. Blueprint check: tools/compare_bp.py.
def _stretch(z):
    if z > 0: return z * 0.9675
    if z < -27: return -27 + (z + 27) * 1.032
    return z
for _t in (TOP, BELT, HW, GW, FLOOR, ROCK, CREASE, LOWC):
    for _r in _t: _r[0] = round(_stretch(_r[0]), 3)
for _k in ZB: ZB[_k] = round(_stretch(ZB[_k]), 3)
ZF, ZR = _stretch(8.5), _stretch(-36.3)
ARCH_R = 3.53
TRK = 7.8

def tab(t, z):
    if z >= t[0][0]: return t[0][1]
    if z <= t[-1][0]: return t[-1][1]
    for (z0, v0), (z1, v1) in zip(t, t[1:]):
        if z0 >= z >= z1:
            f = (z - z0) / (z1 - z0) if z1 != z0 else 0
            return v0 + (v1 - v0) * f

def sstep(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def ring(z):
    """Half cross-section at station z: 14 (x, h) points, bottom centre -> roof centre."""
    hw, top, belt = tab(HW, z), tab(TOP, z), tab(BELT, z)
    # The lower edge of the glazing rises gently, then curls up into the trailing pillar.
    belt -= .51 * sstep(-3,-7,z)*sstep(-30,-24,z)
    belt += .37 * sstep(-24,-27.65,z)*sstep(-32,-28,z)
    floor, rock = tab(FLOOR, z), tab(ROCK, z)
    crease = min(tab(CREASE, z), belt - 0.75)
    lowc = min(tab(LOWC, z), crease - 1.6)
    bhw = hw - .85
    # greenhouse factor: 0 over hood and trunk, 1 over the cabin
    g = sstep(-2.75, -4.6, z) * sstep(ZB.TRUNK_F, ZB.TRUNK_F + 1.6, z)
    gw = tab(GW, z)
    # round 2: offsets scale with the glass height so the rows never fold over each other where the rear glass
    # meets the deck (that fold was the hump over the rear glass)
    k = min(1.0, max(0.0, (top - belt) / 2.2))
    cab = [(bhw - 0.075, belt + 0.038 * k), (gw, top - 0.70 * k), (gw - 0.32, top - 0.14 * k), (gw * 0.5, top - 0.03 * k)]
    hood = []
    for s in (0.16, 0.42, 0.66, 0.86):
        f = 1 - (1 - s) ** 2
        hood.append((bhw * (1 - s), belt + (top - belt) * f))
    up = [(hx + (cx - hx) * g, hh + (ch - hh) * g) for (hx, hh), (cx, ch) in zip(hood, cab)]
    mid = (lowc + crease) / 2
    pts = [(0.0, floor), (hw - 0.9, floor), (hw - 0.28, rock), (hw - 0.04, rock + 0.5),
           (hw - 0.02, lowc), (hw + 0.04, mid), (hw + 0.02, crease),
           (hw - 0.32, crease + 0.70 * (belt - crease)), (bhw, belt)] + up + [(0.0, top)]
    return pts

ZB = type('ZB', (), ZB)
MAIN = [8.5, 8.2, 7.8, 7.4, 7.0, 6.5, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0, 0.0, -0.75, -1.75, -2.52, -2.75, -3.5, -4.25,
        -5.6, -7.0, -8.5, -10.7, -12.5, -14.0, -15.2, -15.7, -16.25, -18.0, -20.0, -22.0, -24.0, -25.2,
        -25.45, -25.7, -25.95, -27.0, -27.3, -28.2, -29.2, -30.2, -31.2, -32.2, -33.0, -33.2, -34.0, -34.8, -35.5, -36.3]
MAIN = [round(_stretch(z), 3) for z in MAIN]
FBULGE = [0.25, 0.3, 0.42, 0.5, 0.52, 0.5, 0.42, 0.3, 0.18, 0.12, 0.08, 0.05, 0.03, 0.02]
RBULGE = [0.1, 0.14, 0.22, 0.25, 0.25, 0.24, 0.2, 0.12, 0.05, 0.03, 0.02, 0.01, 0.0, 0.0]
CAPS = [(0.75, 0.6), (0.4, 0.88), (0.0, 1.0)]

# regions (material slots of the cage)
REG = ['body', 'hood', 'trunk', 'doorF', 'doorR', 'glassWS', 'glassRear', 'glassQtr', 'glassDF', 'glassDR',
       'trimBody', 'trimDF', 'trimDR', 'lower', 'grille', 'headlight', 'tailQ', 'tailLid', 'reflector',
       'vent', 'liner', 'cowl']
R = {n: i for i, n in enumerate(REG)}

def region(j, z, seg):
    """Face row j (ring j..j+1) at station-mid z; seg like 'F0'/'R1' on the caps, else None."""
    if j <= 1: return 'lower'
    if seg:
        k = int(seg[1])
        if seg[0] == 'F':
            if j == 2: return 'lower'
            if j >= 8: return 'hood'
            return 'body'
        if j == 2: return 'body'
        if k >= 1 and j in (5, 6, 7): return 'trunk'  # tall lid face, like the real AD lid (plate sits on it)
        if j >= 8: return 'trunk'
        return 'body'
    if j == 2 and z > 7.0: return 'lower'  # round 2: was -33.0; after the short deck that put a black bar round the rear quarters
    if z > ZB.HOOD_B and j >= 8: return 'hood'
    if z > ZB.COWL_B and j >= 11: return 'cowl'
    if z < ZB.TRUNK_F and j >= 8: return 'trunk'
    if ZB.WS_TOP < z < ZB.COWL_B and j >= 11: return 'glassWS'
    if ZB.BL_BOT < z < ZB.BL_TOP and j >= 11: return 'glassRear'
    if ZB.DSPLIT < z < ZB.DFF and 3 <= j <= 9:
        if j == 9: return 'glassDF' if ZB.FGR < z < ZB.FGF else 'trimDF'
        if j == 8: return 'trimDF'
        return 'doorF'
    if ZB.DRR < z < ZB.DSPLIT and 3 <= j <= 9:
        if j == 9: return 'glassDR' if ZB.RGR < z < ZB.RGF else 'trimDR'
        if j == 8: return 'trimDR'
        return 'doorR'
    if ZB.QGF < z < ZB.DRR and j in (8, 9): return 'trimBody'
    return 'body'

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
COL_EXPORT = bpy.data.collections.new('export'); SC.collection.children.link(COL_EXPORT)
COL_RENDER = bpy.data.collections.new('render_only'); SC.collection.children.link(COL_RENDER)

def P(x, h, z):  # page units -> Blender metres
    return Vector((x * 0.1, -z * 0.1, h * 0.1))

# ---------------------------------------------------------------- materials
def mat(name, base, metal=0.0, rough=0.5, coat=0.0, coat_rough=0.03, trans=0.0, emit=None, ior=1.5, alpha=1.0, double=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['IOR'].default_value = ior
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = coat_rough
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[0], 1)
        b.inputs['Emission Strength'].default_value = emit[1]
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    m.use_backface_culling = not double
    return m

M = {
    'paint': mat('paint', (0.022, 0.045, 0.16), metal=0.55, rough=0.32, coat=1.0, coat_rough=0.02),
    'glass': mat('glass', (0.05, 0.06, 0.065), rough=0.02, trans=0.92, ior=1.52),
    'trim': mat('trim_black', (0.012, 0.012, 0.014), rough=0.35, coat=0.4),
    'plastic': mat('plastic_black', (0.035, 0.035, 0.04), rough=0.6),
    'grille': mat('grille_black', (0.008, 0.008, 0.01), rough=0.25, coat=0.6),
    'chrome': mat('chrome', (0.95, 0.95, 0.96), metal=1.0, rough=0.06),
    'lens': mat('lens_clear', (0.9, 0.92, 0.95), rough=0.01, trans=1.0, ior=1.49),
    'optic': mat('glass_projector',(.08,.12,.17),metal=.36,rough=.09,coat=1.0),
    'markerCore': mat('marker_core',(.94,.20,.002),metal=.15,rough=.14,emit=((1,.18,.002),4)),
    'parkCore': mat('parking_core',(.93,.43,.035),metal=.45,rough=.2,emit=((1,.29,.009),4)),
    'opal': mat('swept_trim',(.80,.84,.88),metal=.46,rough=.21,coat=.4),
    'bulb': mat('low_beam',(.68,.57,.4),rough=.15),
    'flute': mat('reflector_flutes',(.62,.65,.66),metal=.94,rough=.19),
    'reverse': mat('reverse_lamp',(.57,.58,.6),metal=.72,rough=.21),
    'rimCut': mat('cut_metal',(.28,.282,.287),metal=.85,rough=.30),
    'darkChrome': mat('graphite',(.065,.069,.072),metal=.75,rough=.27),
    'housing': mat('lamp_housing', (0.035, 0.037, 0.042), metal=0.7, rough=0.28),  # r1: dark smoked housing like the photo, not bright metal
    'satin': mat('chrome_satin', (0.95, 0.96, 0.97), metal=1.0, rough=0.30),  # r1: grille chrome, a little rough so it reads bright from any angle
    'frame': mat('chrome_frame', (0.78, 0.80, 0.83), metal=0.0, rough=0.38),  # round 1: tried metal 1 -> 0.55 -> 0, and faced the band forward; the Blender close-up still shows a black ring (open issue, page uses satinChrome)
    'amber': mat('lamp_amber', (0.95, 0.38, 0.03), rough=0.15, trans=0.6),
    'projector': mat('lamp_projector', (0.85, 0.88, 0.95), rough=0.02, trans=1.0, ior=1.6),
    'tail': mat('lamp_tail', (0.30, 0.008, 0.012), rough=0.06, coat=1.0, trans=0.3, emit=((0.9, 0.02, 0.02), 0.12)),  # r1: dark red lens, was an orange glowing slab
    'tailHousing': mat('lamp_tail_inner', (0.12, 0.01, 0.012), metal=0.6, rough=0.25),
    'tailLed': mat('lamp_tail_led', (0.5, 0.02, 0.02), rough=0.3, emit=((1.0, 0.03, 0.03), 2.0)),
    'reflector': mat('reflector_red', (0.3, 0.01, 0.012), rough=0.2, coat=0.8),
    'liner': mat('wheelwell_liner', (0.018, 0.018, 0.02), rough=0.9),
    'tyre': mat('tyre_rubber', (0.022, 0.022, 0.024), rough=0.82),
    'rim': mat('rim_alloy', (0.125, 0.133, 0.149), metal=0.8, rough=0.42),  # round 3: dark gunmetal satin like r07, was bright silver
    'rimDark': mat('rim_inner', (0.06, 0.06, 0.065), metal=0.8, rough=0.5),
    'mirror': mat('mirror_glass', (0.9, 0.9, 0.92), metal=1.0, rough=0.02),
    'disc': mat('brake_disc', (0.25, 0.24, 0.23), metal=1.0, rough=0.45),
    'interior': mat('interior_dark', (0.03, 0.03, 0.032), rough=0.85),
    'cowl': mat('cowl_black', (0.010, 0.010, 0.012), rough=0.9),
    'ground': mat('ground', (0.09, 0.09, 0.095), rough=0.8),
}
REG_MAT = {'body': 'paint', 'hood': 'paint', 'trunk': 'paint', 'doorF': 'paint', 'doorR': 'paint',
           'glassWS': 'glass', 'glassRear': 'glass', 'glassQtr': 'glass', 'glassDF': 'glass', 'glassDR': 'glass',
           'trimBody': 'trim', 'trimDF': 'trim', 'trimDR': 'trim', 'lower': 'plastic', 'grille': 'grille',
           'headlight': 'lens', 'tailQ': 'tail', 'tailLid': 'tail', 'reflector': 'reflector', 'vent': 'plastic',
           'liner': 'liner', 'cowl': 'cowl'}  # round 2: own matte black so the page can keep it from reading grey

def new_obj(name, me, col=COL_EXPORT):
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def bake(o, keep=False):
    """Apply all modifiers of o into its mesh."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); o.data = me
    return o

# ---------------------------------------------------------------- body cage
def build_cage():
    stations = []  # (z_for_region, seg_for_faces_after, ring pts (x,h,z) list, collapse)
    fr = ring(ZF)
    for xs, f in reversed(CAPS):
        stations.append(dict(z=ZF, pts=[(x * xs, h, ZF + f * FBULGE[i]) for i, (x, h) in enumerate(fr)], xs=xs))
    for z in MAIN:
        stations.append(dict(z=z, pts=[(x, h, z) for x, h in ring(z)], xs=1))
    rr = ring(ZR)
    for xs, f in CAPS:
        stations.append(dict(z=ZR, pts=[(x * xs, h, ZR - f * RBULGE[i]) for i, (x, h) in enumerate(rr)], xs=xs))
    nF = len(CAPS)
    def seg_of(s):  # segment between station s and s+1
        if s < nF: return 'F%d' % (nF - 1 - s)
        if s >= nF + len(MAIN) - 1: return 'R%d' % (s - (nF + len(MAIN) - 1))
        return None
    bm = bmesh.new()
    V = {}
    NJ = 14
    for s, st in enumerate(stations):
        for j, (x, h, z) in enumerate(st['pts']):
            V[(s, j, 1)] = bm.verts.new(P(x, h, z))
            if j in (0, NJ - 1) or st['xs'] == 0:
                V[(s, j, -1)] = V[(s, j, 1)]
            else:
                V[(s, j, -1)] = bm.verts.new(P(-x, h, z))
    crease_edges = []
    for s in range(len(stations) - 1):
        seg = seg_of(s)
        zmid = (stations[s]['z'] + stations[s + 1]['z']) / 2
        for j in range(NJ - 1):
            reg = R[region(j, zmid, seg)]
            for sd in (1, -1):
                q = [V[(s, j, sd)], V[(s + 1, j, sd)], V[(s + 1, j + 1, sd)], V[(s, j + 1, sd)]]
                if sd < 0: q.reverse()
                uniq = []
                for v in q:
                    if v not in uniq: uniq.append(v)
                if len(uniq) < 3: continue
                f = bm.faces.new(uniq); f.material_index = reg
        if seg is None:
            zs = (stations[s]['z'], stations[s + 1]['z'])
            for j, (zmax, zmin, w) in ((6, (3.5, -32.5, 0.85)), (4, (-3.9, -23.5, 0.55))):
                pass
    bm.verts.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('cage'); bm.to_mesh(me); bm.free()
    # creases: character line (ring 6) and lower door crease (ring 4) along the main stations
    cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    vid = {}
    # rebuild lookup: vertex index by (s,j,sd) through position matching
    co = {tuple(round(c, 5) for c in v.co): v.index for v in me.vertices}
    def idx(s, j, sd):
        x, h, z = stations[s]['pts'][j]
        return co.get(tuple(round(c, 5) for c in P(x * sd, h, z)))
    lines = {}
    for s in range(nF, nF + len(MAIN) - 1):
        z0, z1 = stations[s]['z'], stations[s + 1]['z']
        for j, lo, hi, w in ((6, -32.5, 3.6, 0.8), (4, -23.5, -3.9, 0.52), (9,-25.45,-5.6,.78), (10,-24,-7,.69)):
            if lo <= z1 and z0 <= hi:
                for sd in (1, -1):
                    a, b = idx(s, j, sd), idx(s + 1, j, sd)
                    if a is not None and b is not None: lines[frozenset((a, b))] = w
    for s in range(nF + len(MAIN) - 1, len(stations) - 1):  # rear cap: bumper crease across the back
        for sd in (1, -1):
            a, b = idx(s, 4, sd), idx(s + 1, 4, sd)
            if a is not None and b is not None and a != b: lines[frozenset((a, b))] = 0.85
    for e in me.edges:
        w = lines.get(frozenset(e.vertices))
        if w: cr.data[e.index].value = w
    o = new_obj('cage', me)
    for n in REG: me.materials.append(bpy.data.materials.get('reg_' + n) or bpy.data.materials.new('reg_' + n))
    return o

cage = build_cage()
sub = cage.modifiers.new('sub', 'SUBSURF'); sub.levels = 3; sub.render_levels = 3; sub.use_creases = True
sub.boundary_smooth = 'ALL'
bake(cage)

# Shape in metres before the split so both sides of every panel boundary agree.
# All the light and trim projectors below use this same sculpted surface.
def bell(d): return math.exp(-d*d)
for vertex in cage.data.vertices:
    p=vertex.co
    x,y,h=abs(p.x),p.y,p.z
    side = sstep(.765,.855,x)
    doors = sstep(.29,.67,y)*sstep(2.48,2.18,y)
    # Pressed sill and the shadow immediately above it.
    lower = .294+.033*(y-.46)
    dx = doors*(.018*bell((h-lower)/.034)-.018*bell((h-lower-.094)/.075))
    dx += .004*bell((h-.8-.059*(y-1.18))/.035)*sstep(-.55,.25,y)*sstep(3.46,2.94,y)
    for axle in (0,2.70):
        r=math.hypot(h-.316,y-axle)
        dx += .007*bell((r-.381)/.033)-.002*bell((r-.433)/.033)
    p.x += math.copysign(1,p.x)*side*dx
    # Raked B pillar and the swept rear door cut above the arch.
    p.y += sstep(.54,.72,x)*(.052*(h-.76)*bell((y-1.57)/.26)
        +(.19*sstep(.79,1.185,h)-.18*sstep(.84,.38,h))*bell((y-2.57)/.47))
    # Form the rear window corner from the last 180 mm of glass and taper its belt trim.
    p.z -= .010*sstep(.69,.77,x)*sstep(.81,.97,h)*sstep(1.22,1.04,h)*sstep(.3,.78,y)*sstep(2.82,2.43,y)
    # A small return below the deck edge reduces the square transition into the bumper.
    p.y -= .025*sstep(3.34,3.63,y)*sstep(.35,.73,x)*sstep(.64,.41,h)
    # Centre ridges converging on the grille, return surfaces under the fog pockets.
    nose = sstep(-.17,-.62,y)
    p.z += sstep(.08,-.26,y)*sstep(-.835,-.69,y)*sstep(.61,.80,h)*(
        .014*bell((x-.535-.18*y)/.043)-.008*bell((x-.458-.18*y)/.075))
    p.y += nose*sstep(.397,.543,x)*(.031*bell((h-.318)/.047)-.013*bell((h-.24)/.03))
    # Crown the bonnet between its stamped shoulders. The return above the grille
    # drops into a narrow rolled edge, then curves upward to the windshield.
    hood_weight = sstep(-.85,-.725,y)*sstep(.48,.19,y)*sstep(.795,.64,x)*sstep(.62,.78,h)
    if hood_weight:
        crown = .935+.182*y-.166*y*y+.025*y*y*y
        shoulder = .56+.164*y
        crown += .016*bell((x-shoulder)/.036)-.009*bell((x-shoulder+.05)/.065)-.081*x*x
        p.z += hood_weight*.85*(crown-p.z)
    # Continue the fender surface into the A-pillar without a pinched corner.
    blend=sstep(.12,.28,y)*sstep(.56,.30,y)*sstep(.37,.59,x)*sstep(.806,.726,x)*sstep(.893,.964,h)
    p.z += blend*(.947+.173*y+.25*max(0,y-.30)-.082*x*x-p.z)
    # Broader rolled shoulder along the outboard edge of the hood.
    p.z += .009*bell((x-.692-.076*y)/.030)*sstep(-.58,-.32,y)*sstep(.41,.09,y)*sstep(.73,.84,h)
    # Rounded cheek above the air curtain and the horizontal lower chin.
    p.y += nose*sstep(.40,.565,x)*sstep(.88,.72,x)*(
        .018*bell((h-.405)/.082)-.021*bell((h-.249)/.026)-.009*bell((h-.559)/.037))
    p.y += .009*nose*bell((h-.621)/.011)*sstep(.50,.40,x)
    # Rear deck edge, plate recess, bumper ledge and diffuser.
    rear = sstep(3.31,3.61,y)
    p.y += rear*(.022*bell((h-1.013)/.037)-.055*bell(x/.335)*bell((h-.825)/.119)
        -.038*bell((h-.686)/.039)+.010*bell((h-.552)/.099)-.028*sstep(.421,.285,h)
        +.009*bell((h-.484)/.022)-.01*bell((h-.413)/.019))
# Fit the glass to one gently bowed surface per side. Carry the displacement
# into the adjacent seals rather than reflecting the separate topology of each pane.
by_index={v.index:set() for v in cage.data.vertices}
for f in cage.data.polygons:
    region_name=REG[f.material_index]
    for i in f.vertices: by_index[i].add(region_name)
for v in cage.data.vertices:
    x,y,z=map(float,v.co)
    regs=by_index[v.index]
    if regs.intersection({'glassDF','glassDR','trimDF','trimDR','trimBody'}):
        lift=.033*sstep(2.25,2.74,y)*sstep(1.19,1.01,z)
        v.co.z+=lift
        dz=v.co.z-.982
        newx=.796-.345*dz-.233*dz*dz-.011*(y-1.5)**2
        w=1. if regs.intersection({'glassDF','glassDR'}) else .62
        if regs.intersection({'doorF','doorR','body'}): w=.28
        v.co.x=math.copysign((1-w)*abs(x)+w*newx,x)
cage.data.update()

# wheel arches: boolean out a cylinder per wheel, the cut faces become the wheel-well liners
def cutter(y, name):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=128, radius1=ARCH_R * 0.1, radius2=ARCH_R * 0.1, depth=0.9)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = new_obj(name, me, COL_RENDER)
    o.rotation_euler = (0, math.pi / 2, 0)
    for sd in (1,):
        pass
    return o

for y, nm in ((0.0, 'cutF'), (2.7, 'cutR')):
    for sd in (1, -1):
        c = cutter(y, nm)
        c.location = (sd * (TRK * 0.1 + 0.27), y, 0.316)
        c.data.materials.append(bpy.data.materials['reg_liner'])
        bo = cage.modifiers.new('arch', 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
        bo.material_mode = 'TRANSFER'
        bake(cage)
        bpy.data.objects.remove(c)
# after TRANSFER the liner material may sit in a new slot: remap every slot to its region index by name
slot_reg = [REG.index(m.name[4:]) if m and m.name.startswith('reg_') and m.name[4:] in REG else 0 for m in cage.data.materials]
mi = np.zeros(len(cage.data.polygons), dtype=np.int32); cage.data.polygons.foreach_get('material_index', mi)
mi = np.array(slot_reg, dtype=np.int32)[mi]
cage.data.materials.clear()
for n in REG: cage.data.materials.append(bpy.data.materials['reg_' + n])
cage.data.polygons.foreach_set('material_index', mi)
cage.data.shade_smooth()
# round 2: the boolean wall faces read as a stepped, faceted liner. Drop them (keep the inner disc that closes the
# well) and build a smooth separate liner + rolled lip below, once the body BVH exists.
_bm = bmesh.new(); _bm.from_mesh(cage.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if f.material_index == R['liner'] and abs(f.normal.x) < 0.7], context='FACES')
_bm.to_mesh(cage.data); _bm.free()

BODY_BVH = None
def bvh_of(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    t = BVHTree.FromBMesh(bm); bm.free(); return t
BODY_BVH = bvh_of(cage)

# ---------------------------------------------------------------- split into parts
def extract(src, regs, name, side=0):
    """New object with the faces of src whose region is in regs (and x sign == side if side)."""
    bm = bmesh.new(); bm.from_mesh(src.data)
    ids = {R[r] for r in regs}
    kill = [f for f in bm.faces if f.material_index not in ids or (side and (f.calc_center_median().x * side) <= 0)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    # read the region ids BEFORE touching the slots: materials.clear() resets material_index to 0
    mi = np.zeros(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('material_index', mi)
    me.materials.clear()
    used = sorted({REG_MAT[r] for r in regs})
    for u in used: me.materials.append(M[u])
    remap = {R[r]: used.index(REG_MAT[r]) for r in regs}
    mi = np.vectorize(lambda v: remap.get(v, 0))(mi) if len(mi) else mi
    me.polygons.foreach_set('material_index', mi.astype(np.int32))
    me.shade_smooth()
    return new_obj(name, me)

def open_gap(o, d=0.0034):
    """Pull the panel's outer boundary in a little so shut lines read as gaps."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    moves = []
    for v in bm.verts:
        if v.is_boundary:
            inner = [e.other_vert(v) for e in v.link_edges if not e.is_boundary]
            if inner:
                c = sum((u.co for u in inner), Vector()) / len(inner)
                dv = c - v.co
                if dv.length > 1e-6: moves.append((v, dv.normalized() * min(d, dv.length * 0.8)))
    for v, dv in moves: v.co += dv
    bm.to_mesh(o.data); bm.free()

def offset(o, d, name, material, col=COL_EXPORT):
    me = o.data.copy(); me.name = name
    bm = bmesh.new(); bm.from_mesh(me)
    for v in bm.verts: v.co += v.normal * d
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(M[material])
    for p in me.polygons: p.material_index = 0
    return new_obj(name, me, col)

parts = {}
parts['body'] = [extract(cage, ['body', 'trimBody', 'lower', 'vent', 'liner', 'cowl', 'reflector'], 'body')]
parts['hood'] = [extract(cage, ['hood'], 'hood')]
parts['trunk'] = [extract(cage, ['trunk', 'tailLid'], 'trunk')]
parts['glass'] = [extract(cage, ['glassWS', 'glassRear', 'glassQtr'], 'glass')]
for d in ('F', 'R'):
    for sd, lr in ((1, 'L'), (-1, 'R')):
        parts['door' + d + lr] = [extract(cage, ['door' + d, 'glass' + 'D' + d, 'trim' + 'D' + d], 'door' + d + lr, side=sd)]
for k in ('hood', 'trunk', 'doorFL', 'doorFR', 'doorRL', 'doorRR'):
    # render-only dark backing under each panel so the shut line reads as a dark recessed seam, never as light showing through
    offset(parts[k][0], -0.006, 'seam_' + k, 'trim', col=COL_RENDER)
    open_gap(parts[k][0])

# ---------------------------------------------------------------- geometry helpers
def tube(points, radius, name, material, closed=False, col=COL_EXPORT, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points): p.co = (*c, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name + '_c', cu); col.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = name
    bpy.data.objects.remove(o)
    me.materials.append(M[material]); me.shade_smooth()
    return new_obj(name, me, col)

def boundary_loops(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    edges = [e for e in bm.edges if e.is_boundary]
    adj = {}
    for e in edges:
        a, b = e.verts
        adj.setdefault(a.index, []).append(b.index); adj.setdefault(b.index, []).append(a.index)
    seen = set(); loops = []
    for start in adj:
        if start in seen: continue
        loop = [start]; seen.add(start); prev = None; cur = start
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in seen]
            if not nxt: break
            prev, cur = cur, nxt[0]; loop.append(cur); seen.add(cur)
        loops.append([bm.verts[i].co.copy() for i in loop])
    nrm = {}
    bm.free()
    return loops

def smooth_pts(pts, it=3):
    pts = [p.copy() for p in pts]
    for _ in range(it):
        pts = [(pts[i - 1] + pts[i] * 2 + pts[(i + 1) % len(pts)]) / 4 for i in range(len(pts))]
    return pts

def join(objs, name):
    objs = [o for o in objs if o]
    base = objs[0]
    bm = bmesh.new()
    mats = []
    for o in objs:
        tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
        remap = []
        for m in o.data.materials:
            if m not in mats: mats.append(m)
            remap.append(mats.index(m))
        for f in tmp.faces: f.material_index = remap[f.material_index] if remap else 0
        me_t = bpy.data.meshes.new('t'); tmp.to_mesh(me_t); tmp.free()
        bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in objs:
        for c in list(o.users_collection): pass
        bpy.data.objects.remove(o)
    me.shade_smooth()
    return new_obj(name, me)

def ray_side(y, h, side):
    """Hit point and normal on the body side at Blender y, height h, on side +1/-1."""
    hit = BODY_BVH.ray_cast(Vector((side * 3.0, y, h)), Vector((-side, 0, 0)))
    return hit[0], hit[1]

def rbox(sx, sy, sz, name, material, levels=2, taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
        if taper and v.co.x * taper[0] > 0: v.co.z *= taper[1]; v.co.y *= taper[2]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = new_obj(name, me)
    if levels:
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = levels; bake(o)
    o.data.materials.append(M[material]); o.data.shade_smooth()
    return o

def place(o, loc, x_axis=None, normal=None):
    o.location = loc
    if normal is not None:
        q = Vector((1, 0, 0)).rotation_difference(normal)
        o.rotation_euler = q.to_euler()
    bake_transform(o)

def bake_transform(o):
    o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4)

# ---------------------------------------------------------------- projected features (grille, lamps, vents, plate)
# Each feature is drawn as a 2D outline in front view (x, z; looking along +y) or rear view (looking along -y),
# then a quad grid inside the outline is ray-cast onto the body and lifted off it a few mm. This gives the real
# shapes (hexagon grille, long swept headlamps, wraparound tail lamps) on any part of the curved shell.
# Outline numbers read off the reference photos in .refs/web and scaled to the 1.80 m body width.
M['plate'] = mat('plate', (0.82, 0.83, 0.85), rough=0.35)
M['drl'] = mat('lamp_drl', (0.9, 0.92, 0.95), rough=0.1, emit=((1.0, 0.98, 0.95), 1.2))

def lerp_tab(t, x):
    """Piecewise-linear lookup in [(x, v), ...] sorted by x."""
    if x <= t[0][0]: return t[0][1]
    if x >= t[-1][0]: return t[-1][1]
    for (x0, v0), (x1, v1) in zip(t, t[1:]):
        if x0 <= x <= x1: return v0 + (v1 - v0) * (x - x0) / (x1 - x0)

def proj_front(x, z):
    h = BODY_BVH.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
    if h[0] is None: return (None, None)
    n = h[1].normalized(); return (h[0], n if n.y < 0 else -n)

def proj_rear(x, z):
    h = BODY_BVH.ray_cast(Vector((x, 6.0, z)), Vector((0, -1, 0)))
    if h[0] is None: return (None, None)
    n = h[1].normalized(); return (h[0], n if n.y > 0 else -n)

TL_PIV_X, TL_PIV_Y, TL_RAD = 0.66, 3.30, 0.30
def proj_wrap(x, z):
    """Round 2: the rear ray turns round the tail corner for |x| past TL_PIV_X, so a lamp drawn as (|x|, height)
    runs off the back face onto the quarter panel (the AD lamp wraps ~25 cm onto the side, .refs/r08.jpg)."""
    sd = 1 if x >= 0 else -1; t = abs(x)
    if t <= TL_PIV_X: return proj_rear(x, z)
    th = min(math.pi / 2, (t - TL_PIV_X) / TL_RAD)
    yc = TL_PIV_Y - max(0.0, t - TL_PIV_X - TL_RAD * math.pi / 2)
    d = Vector((sd * math.sin(th), math.cos(th), 0))
    h = BODY_BVH.ray_cast(Vector((sd * TL_PIV_X, yc, z)) + d * 4.0, -d)
    if h[0] is None: return (None, None)
    n = h[1].normalized(); return (h[0], n if n.dot(d) > 0 else -n)

def lift(proj, x, z, off):
    p, n = proj(x, z)
    if p is None: return None
    return p + n * off

def even_ts(edgeA, edgeB, t0, t1, proj, n):
    """n+1 parameters with even 3D spacing along the midline (so wrapped ends are not stretched)."""
    ts = [t0 + (t1 - t0) * i / 400 for i in range(401)]
    pts = []
    for t in ts:
        (ax, az), (bx, bz) = edgeA(t), edgeB(t)
        q = lift(proj, (ax + bx) / 2, (az + bz) / 2, 0)
        pts.append(q)
    L = [0.0]
    for p, q in zip(pts, pts[1:]):
        L.append(L[-1] + ((q - p).length if p is not None and q is not None else 0))
    out = []; k = 0
    for i in range(n + 1):
        tgt = L[-1] * i / n
        while k < len(L) - 2 and L[k + 1] < tgt: k += 1
        f = (tgt - L[k]) / (L[k + 1] - L[k]) if L[k + 1] > L[k] else 0
        out.append(ts[k] + (ts[k + 1] - ts[k]) * f)
    return out

def patch(edgeA, edgeB, t0, t1, proj, off, name, material, N=40, Mc=8, even=True, mat_of=None, off2=None, face=None):
    """Grid between two 2D edges (functions of t), projected onto the body and lifted by off."""
    ts = even_ts(edgeA, edgeB, t0, t1, proj, N) if even else [t0 + (t1 - t0) * i / N for i in range(N + 1)]
    bm = bmesh.new(); G = []
    for t in ts:
        (ax, az), (bx, bz) = edgeA(t), edgeB(t)
        row = []
        for k in range(Mc + 1):
            f = k / Mc
            q = lift(proj, ax + (bx - ax) * f, az + (bz - az) * f, off if off2 is None else off + (off2 - off) * f)
            row.append(bm.verts.new(q) if q is not None else None)
        G.append(row)
    for i in range(N):
        for k in range(Mc):
            q = [G[i][k], G[i + 1][k], G[i + 1][k + 1], G[i][k + 1]]
            if any(v is None for v in q): continue
            try:
                f = bm.faces.new(q)
                f.material_index = mat_of(i / N, k / Mc) if mat_of else 0
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0008)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context='FACES')
    bm.normal_update()
    # face the outside: compare with the direction from the body centre
    for f in bm.faces:
        c = f.calc_center_median()
        out = Vector(face) if face else Vector((c.x, (c.y - 1.35) * 1.4, c.z - 0.6))
        if f.normal.dot(out) < 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (material if isinstance(material, (list, tuple)) else [material]): me.materials.append(M[m])
    me.shade_smooth()
    return new_obj(name, me)

def edge_line(fn, t0, t1, proj, off, n=60):
    pts = []
    for i in range(n + 1):
        x, z = fn(t0 + (t1 - t0) * i / n)
        q = lift(proj, x, z, off)
        if q is not None: pts.append(q)
    return pts

def outline(edgeA, edgeB, t0, t1, proj, off, n=60):
    return edge_line(edgeA, t0, t1, proj, off, n) + list(reversed(edge_line(edgeB, t0, t1, proj, off, n)))

def relief(cu, material):
    obj = bpy.data.objects.new(cu.name,cu)
    COL_EXPORT.objects.link(obj)
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj)
    me.materials.append(M[material])
    return new_obj(cu.name,me)

def badge(center, right, radius):
    # Oval with four cutouts, proportioned against the Hyundai mark in Simple Icons v13.
    u,v = Vector(right),Vector((0,0,1))
    n = u.cross(v)
    a = [(-.37,.4),(-.56,.35),(-.73,.28),(-.85,.19),(-.91,.10),(-.924,0),
         (-.901,-.086),(-.835,-.17),(-.716,-.258),(-.7,-.26),(-.68,-.24),
         (-.59,-.046),(-.48,.15),(-.33,.37),(-.33,.4)]
    b = [(-.19,.26),(-.205,.19),(-.197,.12),(-.16,.071),(-.102,.056),(-.026,.06),
         (.18,.125),(.36,.20),(.5,.30),(.51,.335),(.49,.36),(.30,.404),(.12,.427),
         (-.016,.431),(-.08,.42),(-.132,.38)]
    for filled in (True,False):
        cu=bpy.data.curves.new('Emblem','CURVE')
        cu.dimensions='2D'
        cu.fill_mode='BOTH'
        cu.extrude=.03 if filled else .023
        cu.bevel_depth=.009 if filled else .012
        cu.bevel_resolution=3
        r=1.035 if filled else 1
        contours=[[(r*math.cos(i*math.pi/48),r*.514*math.sin(i*math.pi/48)) for i in range(96)]]
        if not filled:
            for c in [a,b]:
                for _ in range(2):
                    c=[(k*x+(1-k)*xx,k*y+(1-k)*yy) for (x,y),(xx,yy) in zip(c,c[1:]+c[:1]) for k in (.75,.25)]
                contours.extend([c,[(-x,-y) for x,y in c]])
        for contour in contours:
            sp=cu.splines.new('POLY')
            sp.points.add(len(contour)-1)
            for pt,(x,y) in zip(sp.points,contour): pt.co=(x,y,0,1)
            sp.use_cyclic_u=True
        obj=relief(cu,'trim' if filled else 'satin')
        for pt in obj.data.vertices:
            x,y,z=pt.co
            pt.co=Vector(center)+radius*(x*u+y*v+(z+(.0 if filled else .060)-.032*(x*x+3*y*y))*n)
        yield obj

def lettering():
    cu=bpy.data.curves.new('Trunk lettering','FONT')
    cu.body='ELANTRA'
    cu.shear=.16
    cu.space_character=1.34
    cu.extrude=.035
    cu.bevel_depth=.012
    cu.bevel_resolution=3
    ob=relief(cu,'satin')
    vs=ob.data.vertices
    x0,x1=min(v.co.x for v in vs),max(v.co.x for v in vs)
    for v in vs:
        u,h,d=v.co
        x=.412-.20*(u-x0)/(x1-x0)
        z=.765+.033*h
        v.co=(x,proj_rear(x,z)[0].y+.002+.034*d,z)
    return ob

# ---- hexagon grille (r1 rebuild, ref .refs/r01.jpg): flat bright chrome frame band round a black mesh, five wide flat
# chrome blades tilted a little upward so they catch the sky like the real ones. Point of the hexagon sits high (z 0.48).
HEX = [(-0.427, 0.598), (0.427, 0.598), (0.507, 0.492), (0.392, 0.268), (-0.392, 0.268), (-0.507, 0.492)]  # inner edge
GR_W = [(0.268, 0.392), (0.492, 0.507), (0.598, 0.427)]   # (z, half width) of the same hexagon
gw = lambda z: lerp_tab(GR_W, z)
gA = lambda z: (-gw(z), z); gB = lambda z: (gw(z), z)
def _miter(poly, w):
    """Outward offset of a convex polygon (counter-clockwise in x,z) by w with mitred corners."""
    n = len(poly); out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        d0 = (p1 - p0).normalized(); d1 = (p2 - p1).normalized()
        n0 = Vector((d0.y, -d0.x)); n1 = Vector((d1.y, -d1.x))
        m = (n0 + n1).normalized(); out.append(tuple(p1 + m * (w / max(0.3, m.dot(n0)))))
    return out
_hx = HEX if sum((HEX[i][0] * HEX[(i + 1) % 6][1] - HEX[(i + 1) % 6][0] * HEX[i][1]) for i in range(6)) > 0 else HEX[::-1]
HEX_OUT = _miter(_hx, 0.019)
def _poly_at(poly):
    def f(t):
        i = min(int(t), len(poly) - 1); u = t - i
        a, b = poly[i % len(poly)], poly[(i + 1) % len(poly)]
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    return f
front = []
front.append(patch(gA, gB, 0.268, 0.598, proj_front, 0.002, 'grille_insert', 'grille', N=33, Mc=40, even=False))
front.append(patch(_poly_at(_hx), _poly_at(HEX_OUT), 0.0, 6.0, proj_front, 0.012, 'grille_frame', 'frame', N=96, Mc=3,
                   even=False, off2=0.006, face=(0, -1, 0)))  # round 1: a third of the band faced backward, smooth shading averaged it to black
front.append(tube(outline(gA, gB, 0.268, 0.598, proj_front, 0.012, n=66), 0.0026, 'grille_frame_edge', 'frame', closed=True))
# round 2: the frame band is a closed thin slab; smooth shading across its 536 back faces averaged the front to black.
# Outward normals + flat shading on the frame and its edge tube so the chrome reads in close_front.
for _o in front[-2:]:
    _bm = bmesh.new(); _bm.from_mesh(_o.data); bmesh.ops.recalc_face_normals(_bm, faces=_bm.faces); _bm.to_mesh(_o.data); _bm.free()
    for _p in _o.data.polygons: _p.use_smooth = False

for k, z in enumerate((0.305, 0.361, 0.418, 0.483, 0.552)):
    w = gw(z) - 0.004
    bA = lambda x, z=z: (x, z + 0.0068); bB = lambda x, z=z: (x, z - 0.0068)
    front.append(patch(bA, bB, -w, w, proj_front, 0.007, 'grille_bar%d' % k, 'satin', N=40, Mc=2, even=False, off2=0.014))
# Fold and shadow immediately above the upper grille rail.
def hood_nose(t):
    return t,.627+.008*(t/.437)**2
parts['hood'].append(tube(edge_line(hood_nose,-.437,.437,proj_front,.003,110),.0036,'Bonnet leading edge','trim'))
parts['hood'].append(tube(edge_line(lambda x:(x,hood_nose(x)[1]+.005),-.436,.436,proj_front,.002,104),.003,'Rolled hem','paint'))
front.extend(badge((0,proj_front(0,.537)[0].y-.022,.537),(1,0,0),.095))
# lower air dam lip under the grille (black)
lipA = lambda x: (x, 0.215); lipB = lambda x: (x, 0.262)
front.append(patch(lipA, lipB, -0.42, 0.42, proj_front, 0.0025, 'air_dam', 'plastic', N=30, Mc=3, even=False))

# ---- headlamps (per side). t = |x| from the inner tip (by the grille corner) to the outer end on the fender
HL_UP = [(.464,.634),(.49,.659),(.62,.71),(.74,.746),(.791,.755),(.83,.749),(.86,.729)]
HL_LO = [(.464,.632),(.49,.609),(.54,.585),(.68,.593),(.76,.605),(.812,.64),(.86,.727)]
lights = []
for sd, lr in ((1, 'L'), (-1, 'R')):
    up=lambda t: (sd*t,lerp_tab(HL_UP,t))
    lo=lambda t: (sd*t,lerp_tab(HL_LO,t))
    def section(t,f):
        return sd*t,lo(t)[1]*(1-f)+up(t)[1]*f
    def blade(t0,t1,low,high,off,name,material,n=44):
        lights.append(patch(lambda t:section(t,low),lambda t:section(t,high),t0,t1,proj_front,
                            off,name+lr,material,N=n,Mc=6))
    blade(.464,.86,0,1,.002,'lamp tub','housing')
    blade(.465,.859,.018,.982,.023,'polycarbonate','lens')
    lights.append(tube(outline(up,lo,.464,.86,proj_front,.012,n=84),.004,'gasket'+lr,'trim',closed=True))
    blade(.464,.807,.065,.14,.012,'chrome return','chrome')
    blade(.466,.818,.844,.89,.008,'eyebrow','darkChrome')
    blade(.80,.856,.07,.94,.01,'marker','amber',24)
    # Raised amber reflector flutes and the two illuminated marker elements.
    blade(.813,.835,.375,.66,.016,'Marker filament','markerCore',12)
    blade(.482,.541,.15,.63,.011,'Parking lamp bowl','amber',18)
    blade(.501,.527,.30,.50,.017,'Parking lamp filament','parkCore',14)
    for tr in [.488,.495,.502,.511,.52,.531,.539]:
        lights.append(tube(edge_line(lambda f:section(tr,f),.17,.65,proj_front,.013,9),.00125,'Condenser','flute'))
    for f in [.28,.47,.66,.83]:
        lights.append(tube(edge_line(lambda t:section(t,f),.801,.854,proj_front,.012,32),.00145,'lens ridges','amber'))
    for t in [.805,.811,.817,.823,.829,.835,.841,.847]:
        lights.append(tube(edge_line(lambda f:section(t,f),.18,.84,proj_front,.011,8),.0011,'marker rib','amber'))
    # Separate reflector facets, high-beam bucket and condenser rings. Each follows the slope
    # of the front fender so there is real parallax between the housing and the cover.
    for i in range(13):
        start=.536+.011*i
        lights.append(patch(lambda t:section(t,.21),lambda t:section(t,.73),start,start+.0108,proj_front,
            .004+.002*(i%2),'high beam flute','flute',N=4,Mc=5,even=False,off2=.010-.003*(i%3)))
    def ring_on_body(t,z,rx,rz,ri,ro,o1,o2,material):
        def circle(a,r):
            return sd*(t+rx*r*math.cos(a)),z+rz*r*math.sin(a)
        lights.append(patch(lambda a:circle(a,ri),lambda a:circle(a,ro),0,2*math.pi,proj_front,o1,
            'projector '+material+lr,material,N=48,Mc=3,even=False,off2=o2))
    # The SEL has one round low beam outboard and a rectangular inboard reflector.
    blade(.531,.596,.345,.515,.011,'high beam shield','darkChrome',12)
    blade(.546,.576,.395,.48,.013,'bulb shield','chrome',10)
    for t,z,rx,rz in [(.715,.669,.044,.060)]:
        for ri,ro,oi,oo,m in [(.006,.42,.021,.020,'bulb'),(.42,.59,.020,.015,'optic'),(.59,.63,.015,.013,'chrome'),
                (.63,.7,.013,.012,'darkChrome'),(.7,.82,.009,.018,'chrome'),
                (.82,.92,.018,.017,'flute'),(.92,1,.017,.007,'darkChrome')]:
            ring_on_body(t,z,rx,rz,ri,ro,oi,oo,m)
    # Upper cut-off and reflector lip.
    blade(.493,.668,.72,.761,.012,'reflector cap','chrome',26)
    blade(.485,.670,.168,.213,.011,'reflector sill','flute',22)
    # Swept bright return around the projector.
    lights.append(patch(lambda f:section(.718+.062*math.sin(f*1.86),.10+.812*f),
        lambda f:section(.739+.063*math.sin(f*1.82),.10+.837*f),0,1,proj_front,.019,'lamp return','opal',N=26,Mc=4))
    lights.append(tube(edge_line(lambda t:section(t,.102),.51,.738,proj_front,.015,60),.003,'Inner light guide','opal'))
    lights.append(tube(edge_line(lambda t:section(t,.970),.478,.851,proj_front,.017,76),.002,'Lens weatherseal','trim'))
    # Upper fender cut continues from the lamp to the bonnet.
    parts['hood'].append(tube(edge_line(up,.464,.774,proj_front,.004,72),.002,'Upper headlamp shut line','trim'))
    # SEL black corner duct. Slatted upright joins a low uninterrupted boot-shaped opening.
    v1=[(.251,.416),(.263,.423),(.279,.604),(.304,.667),(.33,.672),(.43,.613),(.465,.577),(.48,.571)]
    v2=[(.251,.42),(.262,.628),(.28,.722),(.304,.749),(.33,.745),(.43,.677),(.465,.646),(.48,.60)]
    vA=lambda h:(sd*lerp_tab(v1,h),h)
    vB=lambda h:(sd*lerp_tab(v2,h),h)
    front.append(patch(vA,vB,.251,.48,proj_front,.005,'air channel','trim',N=66,Mc=18,even=False))
    front.append(tube(outline(vA,vB,.251,.48,proj_front,.009,n=85),.0045,'return lip','plastic',closed=True))
    for z in [.314,.337,.36,.383,.406,.429,.452]:
        front.append(tube(edge_line(lambda u:(vA(z)[0]+(vB(z)[0]-vA(z)[0])*u,z),.04,.97,proj_front,.009,12),.0036,'air vane','darkChrome'))
    front.append(tube(edge_line(vB,.26,.466,proj_front,.009,48),.006,'pressed bumper','paint'))

# ---- tail lamps: wrap from the trunk lid round the corner onto the quarter panel
# round 3: boomerang like .refs/r08.jpg. Pointed inner end on the lid, widest (~13 cm) just round the corner on the
# quarter, tapering to a second point on the side. Top edge sits ~6 cm under the deck edge (level with the plate top).
TL_UP = [(.228,.941),(.43,.957),(.64,.984),(.77,.993),(.91,.984),(1.13,.972),(1.25,.955),(1.315,.926)]
TL_LO = [(.228,.937),(.30,.855),(.42,.832),(.63,.829),(.8,.82),(.95,.822),(1.12,.836),(1.245,.879),(1.315,.922)]
TL_T0, TL_T1 = .228,1.315
tails = []
for sd, lr in ((1, 'L'), (-1, 'R')):
    up = lambda t, sd=sd: (sd * t, lerp_tab(TL_UP, t))
    lo = lambda t, sd=sd: (sd * t, lerp_tab(TL_LO, t))
    tails.append(patch(up, lo, TL_T0, TL_T1, proj_wrap, 0.002, 'tl_housing' + lr, 'tailHousing', N=72, Mc=8))
    tails.append(patch(up, lo, TL_T0, TL_T1, proj_wrap, 0.009, 'tl_lens' + lr, 'tail', N=72, Mc=8))
    def band(t,f):
        return sd*t,lo(t)[1]+f*(up(t)[1]-lo(t)[1])
    # Trapezoidal silver aperture in a burgundy bezel. A small return around
    # the clear inset separates the reflector from the red upper lens.
    def reverse_edge(t,top):
        blend=sstep(.323,.398,t)*sstep(.863,.776,t)
        return band(t,.215+(.099 if top else -.099)*blend)
    for off,mat,pad in [(.0099,'tailHousing',.045),(.0112,'reverse',0)]:
        tails.append(patch(lambda t:(sd*t,reverse_edge(t,False)[1]-pad*.14),
                           lambda t:(sd*t,reverse_edge(t,True)[1]+pad*.14),
                           .325,.861,proj_wrap,off,'Reverse lamp',mat,N=65,Mc=5,even=False))
    for i in range(32):
        t=.368+i*.015
        tails.append(tube(edge_line(lambda f:band(t,f),.139,.29,proj_wrap,.0118,4),.0007,'Lens flute','flute'))
    # Full-width red trough with stepped reflector cups, interrupted by the lid seam.
    for ta,tb in [(.27,.453),(.47,.819),(.825,1.288)]:
        def threshold(t):
            return .332+.051*sstep(.82,.95,t)-.225*sstep(.95,1.16,t)+.116*sstep(ta+.089,ta,t)
        tails.append(patch(lambda t:band(t,threshold(t)),lambda t:band(t,.818+.076*sstep(.85,1.18,t)),ta,tb,proj_wrap,.0049,
                           'Stamped reflector','tailLed',N=34,Mc=6,even=False))
        for j in range(21):
            t=ta+(tb-ta)*(j+.5)/21
            tails.append(tube(edge_line(lambda f:band(t+.009*f,f),threshold(t),.81,proj_wrap,.0058,6),.00073,'Prismatic ribs','tailHousing'))
        tails.append(tube(edge_line(lambda t:band(t,.759+.052*sstep(.8,1.06,t)),ta,tb,proj_wrap,.0072,36),.0036,'Upper reflector ridge','tailLed'))
    tails.append(tube(edge_line(lambda t:band(t,.33+.01*sstep(.8,.97,t)-.14*sstep(.96,1.20,t)),.34,1.21,proj_wrap,.0085,72),.0019,'Reflector return','tailHousing'))
    tails.append(tube(outline(up, lo, TL_T0, TL_T1, proj_wrap, 0.0075, n=80), 0.0035, 'tl_bezel' + lr, 'trim', closed=True))
    for i in range(25):
        t=.35+i*.034
        tails.append(tube(edge_line(lambda f:band(t+.007*f,f),.36,.84,proj_wrap,.0064,6),.00135,'red prism','tail'))
    # Lens shoulder highlights and the visible split at the trunk opening.
    tails.append(tube(edge_line(lambda t:band(t,.906),.3,1.285,proj_wrap,.009,64),.0018,'lens edge','tail'))
    tails.append(tube(edge_line(lambda f:band(.479-.04*f,f),.01,.99,proj_wrap,.012,16),.0019,'lid gap','trim'))
    # round 3: long thin red reflector slit low on the bumper corner, wrapping onto the side (r08), above the diffuser
    rA = lambda t, sd=sd: (sd * t, 0.451+.015*((t-.74)/.36)**6); rB = lambda t, sd=sd: (sd * t, 0.483-.01*((t-.74)/.36)**6)
    front.append(patch(rA, rB, 0.405, 1.12, proj_wrap, 0.0035, 'reflector' + lr, 'reflector', N=24, Mc=2))
    front.append(tube(outline(rA,rB,.405,1.12,proj_wrap,.004,64),.0027,'Reflector recess','trim',closed=True))
    # Mirror the two moulded rubbing strips immediately below the trunk.
    def insert(t,sign):
        return sd*t,.399+.012*t+sign*.021*math.sqrt(max(.002,1-((t-.232)/.224)**10))
    top=lambda t:insert(t,1)
    bottom=lambda t:insert(t,-1)
    front.append(patch(bottom,top,.008,.456,proj_rear,.009,'Bumper pad','plastic',N=56,Mc=8,even=False))
    front.append(tube(outline(bottom,top,.008,.456,proj_rear,.008,80),.003,'Pad radius','trim',closed=True))
# Central valance tapers back into the painted corners below the reflectors.
def apron(x):
    return x,.371-.081*sstep(.395,.732,abs(x))
front.append(patch(lambda x:(x,.277),apron,-.731,.731,proj_rear,.005,'Rear valance','plastic',N=100,Mc=12,even=False))
front.append(tube(edge_line(apron,-.73,.73,proj_rear,.004,130),.004,'Valance return','paint'))
# round 3: the black "rail" round the bumper was the round-2 joint tube + its shadowed crease; gone. The real AD rear has
# a soft horizontal crease just under the lid edge: drawn as a thin paint-coloured ridge, not a black line.
front.append(tube(edge_line(lambda t: (t, 0.700), -0.62, 0.62, proj_rear, 0.0006, n=80), 0.0022, 'bumper_crease', 'paint'))
lid_parts = []
pA = lambda z: (-0.18, z); pB = lambda z: (0.18, z)
lid_parts.append(patch(pA, pB, 0.752, 0.908, proj_rear, 0.0015, 'plate_recess', 'trim', N=6, Mc=12, even=False))
# round 3: recess rim, a paint lip round the plate pocket so it reads sunk into the lid
lid_parts.append(tube(outline(pA, pB, 0.752, 0.908, proj_rear, 0.004, n=40), 0.0035, 'plate_lip', 'paint', closed=True))
qA = lambda z: (-0.152, z); qB = lambda z: (0.152, z)
plate=patch(qA,qB,.757,.909,proj_rear,.005,'plate','plate',N=8,Mc=10,even=False)
plate_y=max(v.co.y for v in plate.data.vertices)+.002
for v in plate.data.vertices: v.co.y=plate_y
lid_parts.append(plate)
lid_parts.extend(badge((0,proj_rear(0,.962)[0].y+.006,.962),(-1,0,0),.069))
lid_parts.append(lettering())

# split the tail lamps between the quarter panels (body) and the trunk lid by which panel each face sits on
trunk_bvh, body_bvh = bvh_of(parts['trunk'][0]), bvh_of(parts['body'][0])
def split_faces(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    on_lid = []
    for f in bm.faces:
        c = f.calc_center_median()
        dl = trunk_bvh.find_nearest(c)[3]; db = body_bvh.find_nearest(c)[3]
        on_lid.append(dl is not None and (db is None or dl < db))
    bl = bm.copy()
    bmesh.ops.delete(bm, geom=[f for f, l in zip(bm.faces, on_lid) if l], context='FACES')
    bl.faces.ensure_lookup_table()
    bmesh.ops.delete(bl, geom=[f for f, l in zip(bl.faces, on_lid) if not l], context='FACES')
    meB = bpy.data.meshes.new(o.name + '_q'); bm.to_mesh(meB); bm.free()
    meL = bpy.data.meshes.new(o.name + '_lid'); bl.to_mesh(meL); bl.free()
    for m in o.data.materials: meB.materials.append(m); meL.materials.append(m)
    meB.shade_smooth(); meL.shade_smooth()
    bpy.data.objects.remove(o)
    return new_obj(meB.name, meB), new_obj(meL.name, meL)
for o in tails:
    q, l = split_faces(o)
    lights.append(q); lid_parts.append(l)

parts['lights'] = [join(lights, 'lights')]
# Recessed black panel edges travel with the corresponding moving parts.
for k in ('hood','trunk','doorFL','doorFR','doorRL','doorRR'):
    loops=boundary_loops(parts[k][0])
    for loop in loops:
        if len(loop)>32:
            parts[k].append(tube(smooth_pts(loop,1),.00155,'Weatherstrip','trim',closed=True))
parts['body'] = [join(parts['body'] + front, 'body')]
parts['trunk'] = [join(parts['trunk'] + lid_parts, 'trunk')]

# ---------------------------------------------------------------- round 2: smooth wheel-arch liners with a rolled lip
def arch_liner(y0, sd, name):
    R0 = ARCH_R * 0.1; hc = 0.316; NA = 96
    a0, a1 = math.radians(-12), math.radians(192)
    bm = bmesh.new(); rows = []; lip = []
    for i in range(NA + 1):
        a = a0 + (a1 - a0) * i / NA
        ca, sa = math.cos(a), math.sin(a)
        hp = BODY_BVH.ray_cast(Vector((sd * 3.0, y0 + (R0 + 0.014) * ca, hc + (R0 + 0.014) * sa)), Vector((-sd, 0, 0)))
        xs = abs(hp[0].x) if hp[0] is not None else 0.86
        row = []
        for k, dx in enumerate((-0.002, 0.03, 0.10, 0.20, 0.30)):
            rr = R0 - 0.004 - (0.012 if k == 0 else 0.0)
            row.append(bm.verts.new((sd * (xs - dx), y0 + rr * ca, hc + rr * sa)))
        rows.append(row)
        lip.append(Vector((sd * (xs - 0.006), y0 + (R0 + 0.002) * ca, hc + (R0 + 0.002) * sa)))
    for i in range(NA):
        for k in range(4):
            f = bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]))
    bm.normal_update()
    for f in bm.faces:  # face the wheel (towards the arch axis)
        c = f.calc_center_median(); toward = Vector((0, y0 - c.y, hc - c.z))
        if f.normal.dot(toward) < 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M['liner']); me.shade_smooth()
    return [new_obj(name, me), tube(lip, 0.011, name + '_lip', 'paint', res=8)]
liners = []
for y0, fr in ((0.0, 'F'), (2.7, 'R')):
    for sd, lr in ((1, 'L'), (-1, 'R')):
        liners += arch_liner(y0, sd, 'arch_liner' + fr + lr)
parts['body'] = [join(parts['body'] + liners, 'body')]

# ---------------------------------------------------------------- mirrors and handles
for sd, lr in ((1, 'L'), (-1, 'R')):
    door = parts['doorF' + lr][0]
    # Fixed trailing window divider, swept into the door's upper seal.
    bar=[]
    for i in range(29):
        v=i/28
        point,norm=ray_side(2.389+.077*v,1.016+.269*v,sd)
        if point is not None: bar.append(point+norm*.002)
    parts['doorR'+lr].append(tube(bar,.012,'quarter divider','trim'))
    p, n = ray_side(0.535, 0.978, sd)
    head = rbox(0.251, 0.169, 0.147, 'mirror_cap' + lr, 'paint', taper=(sd, 0.78, 0.85))
    head.location = p + Vector((sd * 0.125, 0.02, 0.03)); bake_transform(head)  # round 3c: 25 mm closer to the glass, 15 mm lower (page front view showed it hanging out on a stalk)
    glassm = rbox(0.18, 0.02, 0.09, 'mirror_glass' + lr, 'mirror', levels=1, taper=(sd, 0.8, 1))
    glassm.location = p + Vector((sd * 0.13, 0.103, 0.03)); bake_transform(glassm)
    # round 2: the cap hung in the air on the far side. Now a black sail plate sits flush on the door at the front
    # corner of the window and a short arm runs from it into the cap.
    sail = rbox(0.03, 0.17, 0.09, 'mirror_sail' + lr, 'trim', levels=1)
    place(sail, p - n.normalized() * 0.004, normal=n.normalized())
    # round 3: the checker saw the far cap hovering over the hood corner (thin 55 mm arm). Fatter stalk that runs
    # the full gap from the sail into the cap, so the cap reads as attached from every angle.
    arm = rbox(0.132, 0.12, 0.063, 'mirror_arm' + lr, 'trim', levels=2)  # round 3c: thick body-colour stalk (was a thin black bar that read as a gap)
    arm.location = p + Vector((sd * 0.06, 0.02, -0.002)); bake_transform(arm)
    foot = join([sail, arm], 'mirror_foot' + lr)
    handles = []
    for dk, y in (('F', 1.346), ('R', 2.315)):
        hgt = min(tab(CREASE, -y * 10), tab(BELT, -y * 10) - 0.75) * 0.1 - 0.009
        hp, hn = ray_side(y, hgt, sd)
        hd = rbox(0.04, 0.215, 0.039, 'handle' + dk + lr, 'paint', levels=2)
        hd.location = hp + hn * 0.014; bake_transform(hd)
        rec = rbox(0.009, 0.136, 0.063, 'handle_recess' + dk + lr, 'trim', levels=1)
        rec.location = hp + hn * 0.002; bake_transform(rec)
        pieces=parts['door' + dk + lr]
        pieces.extend([hd,rec])
        for dist in (-.065,.064):
            foot_hd=rbox(.039,.052,.036,'handle mount','paint',levels=2)
            foot_hd.location=hp+hn*.007+Vector((0,dist,.065*dist)); bake_transform(foot_hd)
            pieces.append(foot_hd)
        hd.data.transform(Matrix.Translation(hp) @ Matrix.Rotation(.065,4,'X') @ Matrix.Translation(-hp))
    black = rbox(.222,.121,.045,'mirror plinth','trim',levels=2)
    black.location=p+Vector((sd*.126,.026,-.014)); bake_transform(black)
    signal=[p+Vector((sd*(.09+.115*t),-.055+.025*t*t,.015+.017*t)) for t in [i/20 for i in range(21)]]
    parts['doorF' + lr] += [head, glassm, foot,black,tube(signal,.0038,'mirror lens','flute')]
    if sd==1:
        rim=[]
        for i in range(72):
            a=2*math.pi*i/72
            pt,norm=ray_side(2.80+.078*math.cos(a),.845+.078*math.sin(a),sd)
            if pt is not None: rim.append(pt+norm*.0011)
        parts['body'].append(tube(rim,.0021,'filler shut line','trim',closed=True))
# Swept roof aerial at the back of the roof, tapered toward the windshield.
fin = rbox(.092,.184,.089,'fin','paint',levels=3)
for v in fin.data.vertices:
    v.co.z *= 1 + 10*v.co.y
    v.co.x *= 1 - 6*v.co.z
roof_hit=BODY_BVH.ray_cast(Vector((0,2.416,2)),Vector((0,0,-1)))[0]
fin.location=roof_hit+Vector((0,0,.016)); bake_transform(fin)
parts['body'].append(fin)
# round 3: wipers tried here (ray-cast onto the cage) landed on the mid hood, not the glass base; removed, listed as weak
for k in list(parts):
    if len(parts[k]) > 1: parts[k] = [join(parts[k], k)]

# ---------------------------------------------------------------- wheels: P205/55R16 on 16x6.5 ten-spoke alloys
def lathe(profile, segs, name, material, closed_profile=False):
    bm = bmesh.new(); rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([bm.verts.new((x, r * math.cos(a), r * math.sin(a))) for x, r in profile])
    n = len(profile)
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        for i in range(n if closed_profile else n - 1):
            i2 = (i + 1) % n
            if A[i] is A[i2]: continue
            try: bm.faces.new((A[i], A[i2], B[i2], B[i]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if closed_profile: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M[material]); me.shade_smooth()
    return new_obj(name, me)

def spoke(a_c, side, name, N=7):
    """round 2: one blade of a split pair (16-in SEL rim: 5 twisted split pairs = 10 spokes).
    a_c = pair centre angle, side = -1/+1. Blade runs hub->rim, gap opens toward the rim, tip swept by `tw`."""
    # round 3: flat, wide, faceted blades with hard edges (r07): the pair touches at the hub and opens toward the rim
    r0, r1 = 0.064, 0.200
    d0, d1 = 0.017, 0.046         # half distance between the pair's centre lines (root, tip)
    w0, w1, t = 0.035, 0.060, 0.025  # round 3b: wider so each pair reads as one wide V blade with a slot (r07), not two tubes
    tw = 0.06                       # slight turbine sweep (rad) at the tip
    bm = bmesh.new(); secs = []
    for i in range(N + 1):
        u = i / N
        r = r0 + (r1 - r0) * u
        a = a_c + tw * u ** 1.6
        rad = Vector((0, math.cos(a), math.sin(a))); tng = Vector((0, -math.sin(a), math.cos(a)))
        off = side * (d0 + (d1 - d0) * u)
        w = w0 + (w1 - w0) * u - .005*math.sin(math.pi*u)
        x = 0.067 + 0.013 * u + .009*math.sin(math.pi*u)        # flat face, stepping out slightly to meet the lip
        c = rad * r + tng * off + Vector((x, 0, 0))
        ridge = 0.0036                                 # two flat facets meeting at a hard ridge, off-centre like the real blade
        sec = [bm.verts.new(c + tng * (-w / 2)), bm.verts.new(c + tng * (side * w * 0.12) + Vector((ridge, 0, 0))), bm.verts.new(c + tng * (w / 2)),
               bm.verts.new(c + tng * (w / 2 * 0.8) - Vector((t, 0, 0))), bm.verts.new(c + tng * (-w / 2 * 0.8) - Vector((t, 0, 0)))]
        secs.append(sec)
    for i in range(N):
        A, B = secs[i], secs[i + 1]
        for k in range(5):
            bm.faces.new([A[k], A[(k + 1) % 5], B[(k + 1) % 5], B[k]])
    bm.faces.new(list(reversed(secs[0]))); bm.faces.new(secs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # A small machined edge catches the environment. Split the two face planes
    # from the recessed side cuts before the final join can average their normals.
    bm.normal_update()
    edges=[e for e in bm.edges if e.calc_face_angle(0)>.68]
    bmesh.ops.bevel(bm,geom=edges,offset=.0016,segments=2,affect='EDGES',clamp_overlap=True)
    bm.normal_update()
    bmesh.ops.split_edges(bm,edges=[e for e in bm.edges if e.calc_face_angle(0)>.28])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M['rim']); me.materials.append(M['rimDark'])
    me.materials.append(M['rimCut'])
    me.update()
    for poly in me.polygons:
        poly.use_smooth=False
        tangent=Vector((0,-math.sin(a_c),math.cos(a_c)))
        poly.material_index=1 if poly.normal.x<.68 else (2 if poly.normal.dot(tangent)*side > .05 else 0)
    return new_obj(name, me)

def build_wheel():
    tyre = lathe([(-0.087, 0.2105), (-0.098, 0.220), (-0.106, 0.236), (-0.109, 0.262), (-0.106, 0.286), (-0.094, 0.305), (-0.068, 0.316),
                  (-0.04, 0.3175), (-0.034, 0.311), (-0.028, 0.3175), (0.0, 0.318), (0.028, 0.3175), (0.034, 0.311),
                  (0.04, 0.3175), (0.068, 0.316), (0.094, 0.305), (0.106, 0.286), (0.109, 0.262), (0.106, 0.236), (0.098, 0.220),
                  (0.087, 0.2105), (0.0, 0.206)], 96, 'tyre', 'tyre', closed_profile=True)  # round 2: rounder sidewall bulge
    # round 2: bigger, thinner-lipped 16-in rim (bead seat r 0.203) and a wider hub carrying the 114.3 mm lug circle
    barrel = lathe([(-0.083, 0.208), (-0.075, 0.198), (0.060, 0.198), (0.068, 0.186)], 48, 'barrel', 'rimDark')
    lip = lathe([(0.068, 0.186), (0.079, 0.192), (0.084, 0.203), (0.083, 0.211), (0.078, 0.2145), (0.068, 0.214)], 64, 'lip', 'rim')
    # round 3: smaller hub, ~35% of the 0.203 m rim radius (r07), still covering the 114.3 mm lug circle
    hub = lathe([(0.04, 0.0), (0.064, 0.0), (0.075, 0.024), (0.0775, 0.058), (0.073, 0.068), (0.05, 0.071)], 40, 'hub', 'rim')
    parts_w = [tyre, barrel, lip, hub]
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        for sd_ in (-1, 1):
            parts_w.append(spoke(a, sd_, 'spoke'))
        al = a + math.pi / 5
        # round 2: lug nut = hex body + rounded acorn tip, on the hub face between pairs
        nut = lathe([(0.072, 0.0), (0.072, 0.0105), (0.082, 0.0105), (0.086, 0.007), (0.088, 0.003), (0.088, 0.0)], 6, 'nut', 'chrome')
        nut.location = (0, 0.057 * math.cos(al), 0.057 * math.sin(al)); bake_transform(nut)
        parts_w.append(nut)
        seat = lathe([(.074,.0105),(.079,.0105),(.080,.013),(.076,.016)],28,'lug recess','rimDark')
        seat.location=(0,.057*math.cos(al),.057*math.sin(al)); bake_transform(seat)
        parts_w.append(seat)
    # Valve stem and outer rim bead.
    valve=lathe([(.059,.002),(.076,.004),(.083,.003),(.084,.0001)],14,'valve','tyre')
    valve.location=(0,.154,.098); bake_transform(valve); parts_w.append(valve)
    for rr,xx in [(.226,.103),(.231,.105),(.286,.106),(.29,.104)]:
        parts_w.append(lathe([(xx-.002,rr-.0015),(xx+.001,rr),(xx-.002,rr+.0015)],96,'sidewall moulding','tyre'))
    # Centre cap and retaining ring
    parts_w.append(lathe([(0.0775, 0.0), (0.0805, 0.0), (0.0805, 0.022), (0.0785, 0.027), (0.0765, 0.029)], 32, 'cap_face', 'rimDark'))
    parts_w.append(lathe([(0.0795, 0.026), (0.0815, 0.026), (0.0815, 0.030), (0.0795, 0.030)], 32, 'cap_ring', 'rim', closed_profile=True))
    w = join(parts_w, 'wheel_L')
    return w

wheel_L = build_wheel()
wheel_R = new_obj('wheel_R', wheel_L.data.copy())
wheel_R.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); wheel_R.data.flip_normals()
wheel_L=join([wheel_L,*badge((.081,0,0),(0,1,0),.020)],'wheel_L')
wheel_R=join([wheel_R,*badge((-.081,0,0),(0,-1,0),.020)],'wheel_R')

wheels = {}
for nm, src, x, y in (('wheelFL', wheel_L, 1, 0.0), ('wheelFR', wheel_R, -1, 0.0), ('wheelRL', wheel_L, 1, 2.7), ('wheelRR', wheel_R, -1, 2.7)):
    o = new_obj(nm, src.data); o.location = (x * TRK * 0.1, y, 0.316)
    wheels[nm] = o
bpy.data.objects.remove(wheel_L); bpy.data.objects.remove(wheel_R)

# render-only: brake discs, dark cabin, ground
for nm, o in wheels.items():
    sd = 1 if o.location.x > 0 else -1
    d = lathe([(-0.012, 0.06), (-0.012, 0.15), (0.012, 0.15), (0.012, 0.06)], 40, 'disc_' + nm, 'disc', closed_profile=True)
    for c in list(d.users_collection): c.objects.unlink(d)
    COL_RENDER.objects.link(d); d.location = o.location + Vector((-sd * 0.02, 0, 0))
cab = offset(parts['body'][0], -0.03, 'cabin_shell', 'interior', COL_RENDER)
# round 3: the inward offset pushed OUT where cap normals flip: a dark bar 3 cm past the rear bumper (the "black rail",
# ray-cast hit cabin_shell at y 3.71, z 0.70) and 5 cm past the nose. It only has to darken the view through the glass,
# so keep the cowl-to-deck part (y 0.20 .. 3.30) and drop the rest.
_bm = bmesh.new(); _bm.from_mesh(cab.data)
bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if not (0.20 < v.co.y < 3.30)], context='VERTS')
_bm.to_mesh(cab.data); _bm.free()

print('PARTS', {k: (len(v[0].data.polygons)) for k, v in parts.items()}, 'wheel faces', len(wheels['wheelFL'].data.polygons))
bpy.data.objects.remove(cage)

# ---------------------------------------------------------------- export (page convention: car-left on -x)
if DO_EXPORT:
    names = {**{k: v[0] for k, v in parts.items()}, **wheels}
    for o in names.values():
        o.name = [k for k, v in names.items() if v is o][0]
    # mirror in x for the page (bench.html: sd>0 = right). Do it on copies so renders stay as built.
    tmp = []
    flipped_meshes = {}
    for k, o in names.items():
        me = flipped_meshes.get(o.data.name)
        if me is None:
            me = o.data.copy(); me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals()
            flipped_meshes[o.data.name] = me
        page_name = k
        if k.endswith('L') and k[:-1] in ('doorF', 'doorR', 'wheelF', 'wheelR'): page_name = k[:-1] + 'L'
        e = bpy.data.objects.new('x_' + page_name, me); SC.collection.objects.link(e)
        e.location = (-o.location.x, o.location.y, o.location.z)
        tmp.append(e)
    for o in SC.objects:
        if o is not None and o.name in bpy.context.view_layer.objects: o.select_set(False)
    for e in tmp: e.select_set(True)
    out = os.path.join(ASSETS, 'elantra_body.glb')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_normals=True, export_texcoords=False,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                              export_draco_position_quantization=14, export_draco_normal_quantization=10)
    for e in tmp: bpy.data.objects.remove(e)
    print('GLB', out, os.path.getsize(out))

# ---------------------------------------------------------------- renders + comparisons
def look(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def compose(render_png, ref_png, out_png, h=600):
    def load(p):
        im = bpy.data.images.load(p)
        w0, h0 = im.size
        im.scale(int(w0 * h / h0), h)
        a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32); im.pixels.foreach_get(a)
        return a.reshape(h, im.size[0], 4)
    A, B = load(render_png), load(ref_png)
    gap = np.ones((h, 12, 4), dtype=np.float32)
    C = np.concatenate([A, gap, B], axis=1)
    im = bpy.data.images.new('cmp', C.shape[1], h, alpha=True)
    im.pixels.foreach_set(C.ravel()); im.filepath_raw = out_png; im.file_format = 'PNG'; im.save()

if DO_RENDER:
    SC.render.engine = 'CYCLES'
    SC.cycles.device = 'CPU'; SC.cycles.samples = int(os.environ.get('EB_SAMPLES', '64'))
    SC.cycles.use_denoising = True
    SC.render.resolution_x, SC.render.resolution_y = 1600, 800
    SC.view_settings.view_transform = 'AgX'; SC.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True
    nt = w.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDRI)
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    mp.inputs['Rotation'].default_value[2] = math.radians(140)
    nt.links.new(env.outputs['Color'], nt.nodes['Background'].inputs['Color'])
    nt.nodes['Background'].inputs['Strength'].default_value = 1.0
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    me = bpy.data.meshes.new('ground'); bm.to_mesh(me); bm.free(); me.materials.append(M['ground'])
    new_obj('ground', me, COL_RENDER)
    camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); SC.collection.objects.link(cam); SC.camera = cam
    centre = Vector((0, 1.32, 0.62))
    # r1: 3/4 compares use the blue AD photos .refs/r01.jpg (front-left) and .refs/r02.jpg (rear-left), with the camera
    # placed to frame the car the way each photo does. Extra views (EB_OUT folder) are for the deep-work proof.
    OUT = os.environ.get('EB_OUT')
    if OUT and not os.path.isabs(OUT): OUT = os.path.join(ROOT, OUT)  # round 3: relative paths landed in C:\deep-work
    shots = [
        ('front34', 33, (3.60, -2.68, 1.00), (0.0, 1.15, 0.58), '.refs/r01.jpg'),
        ('side', 40, (8.6, 1.32, 0.95), (0, 1.35, 1.0), '.refs/side_level_bp.png'),  # level side elevation, the-blueprints.com Hyundai Elantra (2017), 4569/2700 mm, scaled to 2.70 m wheelbase
        ('rear34', 33, (4.45, 4.75, 1.05), (0.0, 1.65, 0.60), '.refs/r02.jpg'),
    ]
    if OUT:
        shots += [('front', 0, (0, -8, 0.72), (0, 1.35, 0.72), None), ('rear', 0, (0, 9, 0.72), (0, 1.35, 0.72), None),
                  ('top', 0, (0, 1.35, 9), (0, 1.35, 0), None),
                  ('close_front', 50, (1.25, -2.35, 0.78), (0.18, -0.85, 0.52), None),
                  ('close_rear', 50, (1.35, 4.95, 1.05), (0.28, 3.55, 0.86), None),
                  ('close_mirror', 50, (2.05, -0.35, 1.45), (0.82, 0.80, 1.00), None),  # round 2: mirror + cowl proof
                  ('close_wheel', 50, (2.75, 0.0, 0.34), (0.80, 0.0, 0.32), None)]  # round 2: rim proof next to r07
    only = os.environ.get('EB_SHOTS')
    for nm, lens, loc, tgt, ref in shots:
        if only and nm not in only.split(','): continue
        camd.lens = lens or 50; cam.location = loc
        if nm == 'top': cam.rotation_euler = (0, 0, math.pi / 2)
        else: look(cam, tgt)
        if nm == 'side':  # orthographic, 4.8 m across, so the wheelbase matches the blueprint crop
            camd.type = 'ORTHO'; camd.ortho_scale = 5.3; cam.location = (8.6, 1.40, 1.0); look(cam, (0, 1.40, 1.0))
        elif nm in ('front', 'rear', 'top'):
            camd.type = 'ORTHO'; camd.ortho_scale = 5.0 if nm == 'top' else 3.2
        else:
            camd.type = 'PERSP'
        dst = OUT if (OUT and ref is None) else RENDERS
        if OUT and ref is not None and os.environ.get('EB_COPY_OUT'): dst = RENDERS
        SC.render.filepath = os.path.join(dst, nm + '.png')
        bpy.ops.render.render(write_still=True)
        if ref: compose(SC.render.filepath, os.path.join(ROOT, ref), os.path.join(RENDERS, 'compare_' + nm + '.png'))
        print('RENDERED', nm)

BLEND = os.environ.get('EB_BLEND')
if BLEND and not os.path.isabs(BLEND): BLEND = os.path.join(ROOT, BLEND)
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    print('BLEND', BLEND)
