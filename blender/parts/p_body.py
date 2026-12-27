"""Body panels, glass and lamps. The outer surfaces are the car's own Blender body (assets/elantra_body.glb, unpacked to
.shots/body.json by tools/unpack_body.mjs); what sits behind them is modelled here. x: driver side +, z: front +, y: up from the ground."""
import json, os
from kit import *
from reg import part
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

_B = None
def body(name, *mats):
    global _B
    if _B is None: _B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.shots', 'body.json')))
    out = [M(np.array(q['v']).reshape(-1, 3) * (-1, 1, 1), np.array(q['f']).reshape(-1, 3)[:, ::-1]) for q in _B if q['name'] == 'x_' + name and q['mat'] in mats]
    return weld(join(out), 2e-2)


def comps(m): # connected pieces
    m = weld(m, 2e-2); n = len(m.v); e = np.concatenate([m.f[:, [0, 1]], m.f[:, [1, 2]]]); k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False); fl = lab[m.f[:, 0]]
    out = []
    for i in range(k): u, j = np.unique(m.f[fl == i], return_inverse=True); out.append(M(m.v[u], j.reshape(-1, 3)))
    return out


def pick(m, fn): # keep the triangles whose centre passes the test
    c = m.v[m.f].mean(1); r = M(m.v, m.f[fn(c[:, 0], c[:, 1], c[:, 2])]); u, i = np.unique(r.f, return_inverse=True); return M(r.v[u], i.reshape(-1, 3))


def vnorm(m):
    n = np.zeros_like(m.v); a = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    for i in range(3): np.add.at(n, m.f[:, i], a)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9)


def thick(m, t): # give a sheet a real thickness, edges closed
    m = weld(m, 2e-2); n = vnorm(m); e = np.concatenate([m.f[:, [0, 1]], m.f[:, [1, 2]], m.f[:, [2, 0]]]); s = {tuple(x) for x in e.tolist()}; b = np.array([x for x in s if (x[1], x[0]) not in s]); N = len(m.v)
    f = [m.f, m.f[:, ::-1] + N]
    if len(b): f += [np.stack([b[:, 1], b[:, 0], b[:, 0] + N], 1), np.stack([b[:, 1], b[:, 0] + N, b[:, 1] + N], 1)]
    return M(np.concatenate([m.v, m.v - n * t]), np.concatenate(f))


class Drape:
    """Height of a panel, sampled by rays, to lay inner frames and pads under it."""
    def __init__(self, m, axis=1):
        from embreex import rtcore_scene as rs
        from embreex.mesh_construction import TriangleMesh
        from scipy.spatial import cKDTree
        self.ax = axis; self.oth = [i for i in range(3) if i != axis]; self.sc = rs.EmbreeScene(); TriangleMesh(self.sc, m.v[m.f].astype(np.float32)); self.lo, self.hi = m.lo, m.hi; q = np.concatenate([m.v, m.v[m.f].mean(1)]); self.kd = cKDTree(q[:, self.oth]); self.h = q[:, axis]
    def __call__(self, a, b, top=True):
        a, b = np.ravel(a), np.ravel(b); far = 5000.; o = np.zeros((len(a), 3), np.float32); o[:, self.oth[0]] = a; o[:, self.oth[1]] = b; s = 1 if top else -1; o[:, self.ax] = (self.hi if top else self.lo)[self.ax] + s * 50; d = np.zeros_like(o); d[:, self.ax] = -s
        t = self.sc.run(o, d, np.full(len(a), far, np.float32), query='DISTANCE'); y = o[:, self.ax] - s * t; bad = t > far * .99
        if bad.any(): w, i = self.kd.query(np.stack([a[bad], b[bad]], 1), k=4); w = 1 / (w + 1); y[bad] = (self.h[i] * w).sum(1) / w.sum(1)
        return y


def sheet(p, step, t): # flat plate (x, z) with inner vertices so it can be bent; y from 0 to -t
    b = p.bounds; X = np.arange(b[0] - step, b[2] + step * 2, step); Z = np.arange(b[1] - step, b[3] + step * 2, step); nx, nz = len(X), len(Z); gx, gz = np.meshgrid(X, Z, indexing='ij'); top = np.stack([gx.ravel(), gz.ravel()], 1); i, j = np.meshgrid(np.arange(nx - 1), np.arange(nz - 1), indexing='ij'); a = (i * nz + j).ravel(); q = np.stack([a, a + nz, a + nz + 1, a, a + nz + 1, a + 1], 1).reshape(-1, 3)
    N = nx * nz; V = np.concatenate([np.column_stack([top, np.full(N, 0.)]), np.column_stack([top, np.full(N, -t)])]); rim = np.concatenate([np.arange(nx) * nz, (nx - 1) * nz + np.arange(1, nz), (np.arange(nx - 2, -1, -1)) * nz + nz - 1, np.arange(nz - 2, 0, -1)]); r2 = np.roll(rim, -1)
    F = np.concatenate([q, q[:, ::-1] + N, np.stack([rim, rim + N, r2 + N], 1), np.stack([rim, r2 + N, r2], 1)]); g = M(V, F).fixed() & ext(p, t + 20, 0, -t - 10)
    return M(np.stack([g.v[:, 0], g.v[:, 2], g.v[:, 1]], 1), g.f[:, ::-1]) # (x, up, z)


def lay(p, H, off, t, step=14, bead=None): # drape a plate under a panel; bead(x, z) adds pressed depth
    g = sheet(p, step, t); y = H(g.v[:, 0], g.v[:, 2]) - off; y = y - (bead(g.v[:, 0], g.v[:, 2]) if bead else 0); return M(np.stack([g.v[:, 0], g.v[:, 1] + y, g.v[:, 2]], 1), g.f)


def behind(m, lens, gz, gx, front=True): # keep a housing inside the lamp's lens
    z = Drape(lens, 2)(m.v[:, 0], m.v[:, 1], top=front); v = m.v.copy(); v[:, 2] = np.minimum(v[:, 2], z - gz) if front else np.maximum(v[:, 2], z + gz); v[:, 0] = np.minimum(v[:, 0], Drape(lens, 0)(v[:, 1], v[:, 2]) - gx); return M(v, m.f)


def outline(m, a=2, b=1): # silhouette of a panel, as a polygon in two of its axes
    p = shapely.union_all(shapely.buffer(shapely.polygons(m.v[m.f][:, :, [a, b]]), .6)).buffer(4).buffer(-4.5); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area); return sg.Polygon(p.exterior)


def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


@part('hood')
def hood(P):
    P.view = dict(az=24, el=9, cut='x', nofloor=1)
    o = body('hood', 'paint'); H0 = Drape(o); H = lambda x, z: np.min([H0(np.ravel(x) + a, np.ravel(z) + b) for a in (-26, 0, 26) for b in (-26, 0, 26)], 0) # stay under the creases
    P.add('Outer panel', thick(o, .9), 'paint', note='Thin steel, painted. Stone chips on the front edge rust first: touch them up.', open=True)
    def edge(x): return float(np.interp(abs(x), [0, 300, 560, 700, 780], [800, 770, 620, 480, 330]))
    X = np.linspace(-735, 735, 60); out = sg.Polygon([(x, -200 + 26 * (abs(x) / 735) ** 2) for x in X] + [(x, edge(x) - 40) for x in X[::-1]])
    holes = [poly([(-560, -70), (-120, -70), (-120, 120), (-560, 90)], 50), poly([(120, -70), (560, -70), (560, 90), (120, 120)], 50), poly([(-520, 200), (-90, 230), (-90, 560), (-330, 520), (-520, 380)], 60), poly([(90, 230), (520, 200), (520, 380), (330, 520), (90, 560)], 60)]
    fr = out.difference(uni(*holes)); dist = lambda x, z: shapely.distance(shapely.boundary(fr), shapely.points(x, z))
    P.add('Inner frame', lay(fr, H, 3, 1.2, 12, lambda x, z: 24 * smooth(8, 34, dist(x, z))), 'paintInner', ex=(0, -170, 0), note='Pressed ribs glued and folded to the skin. They keep it stiff and make it crumple safely in a crash.')
    pd = uni(*[h.buffer(-6) for h in holes], rect(960, 60, 20, 0, 160)).buffer(24).buffer(-10); P.add('Insulation pad', lay(pd, H, 31, 7, 18, lambda x, z: 0 * x), 'foam', ex=(0, -300, 0), note='Quiets the engine and drops onto a fire to smother it. Held by push clips.')
    ck = [(x, z) for x in (-420, -140, 140, 420) for z in (-20, 160, 330)]; P.add('Push clips', join([join(cyl(13, 3, 0, 1, 32), cyl(4, 14, 3, 1, 16)).up().t(x, float(H([x], [z])[0]) - 43, z) for x, z in ck]), 'blackPlastic', ex=(0, -360, 0), note='')
    def hinge(sx): a = np.array([sx * 700, float(H([sx * 690], [-170])[0]) - 34, -170.]); return join(ext(soft(uni(rect(150, 26, 8, 20, 0), hull((90, 0, 14), (120, -50, 14))), 10).difference(uni(circ(5, -30, 0), circ(5, 30, 0), circ(6, 120, -50))), 5, 1).ry(90).t(*a), ext(soft(uni(hull((120, -50, 14), (60, -86, 12)), rect(110, 22, 6, 30, -92)), 8).difference(uni(circ(6, 120, -50), circ(5, 0, -92), circ(5, 60, -92))), 5, 1).ry(90).t(a[0] + 7, a[1], a[2]), bolt(10, 18).right().t(a[0] + 10, a[1] - 50, a[2] - 120))
    P.add('Hinges (2)', join(hinge(-1), hinge(1)), 'eCoat', ex=(0, -210, -160), note='If the hood gap is uneven, the bolts here let it shift.')
    sy = float(H([0], [745])[0]); P.add('Latch striker', [(join(ext(rect(120, 60, 12), 3, .6).up().t(0, sy - 34, 730), sweep(bend([(-26, sy - 34, 730), (-26, sy - 92, 730), (26, sy - 92, 730), (26, sy - 34, 730)], 14), 5, 20)), 'zinc')], ex=(0, -260, 120), note='The loop the latch grabs. Grease it once a year.')
    P.add('Safety catch', ext(soft(poly([(-14, 0), (14, 0), (16, -60), (40, -74), (34, -90), (0, -80), (-14, -50)], 5), 0).difference(circ(4, 0, -12)), 5, 1).t(44, sy - 30, 742), 'zincYellow', ex=(60, -260, 170), note='The hook you lift with your finger. It holds the hood if the main latch lets go on the road.')
    rx = 640; P.add('Prop rod', sweep(bend([(-rx, sy - 60, 560), (-rx + 30, sy - 70, 600), (-120, sy - 96, 690), (150, sy - 96, 700), (170, sy - 80, 700)], 20), 4.6, 16), 'zinc', ex=(0, -420, 140), note='On the passenger side. Push it fully into its hole before you lean in.')
    P.add('Front seal', sweep(np.array([(x, float(H([x], [edge(x) - 70])[0]) - 26, edge(x) - 70) for x in np.linspace(-640, 640, 60)]), 7, 14, inner=2), 'rubber', ex=(0, -90, 160), note='')
    nz = [(sx * 330, float(H([sx * 330], [-205])[0]) - 16, -205) for sx in (-1, 1)]; P.add('Washer nozzles and hose', [(join([box(26, 14, 18, 3).t(*p) for p in nz]), 'blackPlastic'), (sweep(spline([(-330, nz[0][1] - 10, -200), (0, nz[0][1] - 20, -180), (330, nz[1][1] - 10, -200), (560, nz[1][1] - 40, -190)], 60), 3.4, 12), 'rubber')], ex=(0, -120, -220), note='Poke a blocked nozzle clear with a fine pin.')
    for p in P.pieces: # show it propped open, the way you see it standing at the car
        p['prims'] = [(m.rx(-52), t) for m, t in p['prims']]; p['ex'] = [float(x) for x in M(np.array([p['ex']]), np.zeros((0, 3), int)).rx(-52).v[0]]


@part('trunk')
def trunk(P):
    P.view = dict(az=150, el=26, cut='x')
    o = body('trunk', 'paint'); lid = pick(o, lambda x, y, z: y > 985); H = Drape(lid); P.add('Outer panel', o, 'paint', note='The lid with its small ducktail spoiler edge.', open=True)
    P.add('Edge trim', body('trunk', 'trim_black'), 'blackPlastic', ex=(0, 0, -30), note='', open=True)
    top = sg.Polygon([(x, -3385) for x in np.linspace(-640, 640, 30)] + [(x, -3610) for x in np.linspace(640, -640, 30)]).intersection(outline(lid, 0, 2).buffer(-16)); top = max(getattr(top, 'geoms', [top]), key=lambda a: a.area); fr = top.difference(uni(*[rect(330, 120, 40, x, -3490) for x in (-400, 0, 400)])); d = lambda x, z: shapely.distance(shapely.boundary(fr), shapely.points(x, z))
    B = Drape(o, 2); f2 = lambda q, off, t, bead=None: (lambda g: M(np.stack([g.v[:, 0], g.v[:, 2], g.v[:, 1] + 0 * g.v[:, 0]], 1), g.f[:, ::-1]))(sheet(q, 14, t)) # vertical plate (x, y) facing rear
    P.add('Inner frame: top', lay(fr, H, 4, 1.2, 12, lambda x, z: 18 * smooth(8, 26, d(x, z))), 'paintInner', ex=(0, -110, 60), note='')
    q = poly([(-430, 712), (430, 712), (440, 990), (-440, 990)], 40).intersection(outline(join(o, body('trunk', 'lamp_tail')), 0, 1).buffer(-22)).difference(uni(rect(250, 110, 24, 0, 870), rect(170, 130, 24, -290, 880), rect(170, 130, 24, 290, 880), circ(16, -390, 752), circ(16, 390, 752))); g = f2(q, 0, 1.2); dd = shapely.distance(shapely.boundary(q), shapely.points(g.v[:, 0], g.v[:, 1])); BB = Drape(join(o, body('trunk', 'lamp_tail')), 2); back = np.max([BB(g.v[:, 0] + a, g.v[:, 1] + b, top=False) for a in (-60, -30, 0, 30, 60) for b in (-60, -30, 0, 30, 60)], 0); g = M(np.stack([g.v[:, 0], g.v[:, 1], g.v[:, 2] + back + 8 + 20 * smooth(8, 28, dd)], 1), g.f).fixed()
    P.add('Inner frame: rear', g, 'paintInner', ex=(0, -30, 150), note='Openings give access to the lamps, latch and wiring.')
    P.add('Emblems', body('trunk', 'chrome'), 'chrome', ex=(0, 0, -90), note='Stuck on with foam tape.', open=True)
    P.add('Inner tail lamps', [(body('trunk', 'lamp_tail_inner', 'reflector_flutes'), 'redSolid'), (body('trunk', 'lamp_tail'), 'redLens'), (body('trunk', 'lamp_tail_led', 'lamp_tail_pad'), 'redSolid'), (body('trunk', 'reverse_lamp'), 'silverTrim')], ex=(0, 0, -150), note='The parts of the tail lamps that move with the lid.', open=True)
    P.add('Plate', [(thick(body('trunk', 'plate'), 1), 'label')], ex=(0, -60, -120), note='', open=True)
    l = SDF(1.2, 3).box((0, 726, -3600), (92, 70, 40), 6).box((0, 742, -3600), (130, 26, 8), 3, k=3).cut('box', (0, 696, -3600), (16, 50, 60), 3).mesh(8000); P.add('Latch', [(l, 'zinc'), (ext(soft(uni(circ(17), hull((0, 0, 9), (-20, -16, 7))), 4).difference(uni(circ(5), rect(14, 12, 3, 4, -16))), 7, 1).t(-16, 722, -3620), 'steel'), (box(40, 26, 26, 4).t(48, 752, -3594), 'blackPlastic')], ex=(0, -160, 90), note='Grabs a loop on the body. A bad switch in here is why a trunk light stays on or the dash says trunk open.')
    P.add('Glow-in-the-dark release', [(join(SDF(1, 5).cap([(-30, 0, 0), (30, 0, 0)], 7).cap([(-30, 0, 0), (0, 46, 0)], 6).cap([(30, 0, 0), (0, 46, 0)], 6).mesh(4000)).t(110, 730, -3566), 'greenPlastic')], ex=(80, -190, 130), note='Pull it to get out if someone is shut inside.')
    gn = lambda sx: join(sweep(spline([(sx * 560, 1010, -3400), (sx * 566, 1000, -3330), (sx * 568, 930, -3240), (sx * 566, 850, -3230), (sx * 562, 800, -3290)], 50), 13, 20), box(60, 6, 130, 4).t(sx * 560, 1014, -3440), box(12, 70, 90, 6).t(sx * 578, 800, -3290), cyl(7, 40, -20, 1, 24).right().t(sx * 570, 800, -3290)); P.add('Hinge arms (2)', join(gn(-1), gn(1)), 'paintInner', ex=(0, -60, 200), note='Goosenecks that swing down into the trunk: they can crush tall cargo.')
    P.add('Torsion bars', join([sweep(bend([(sx * 556, 830, -3256), (sx * 548, 800, -3300), (-sx * 520, 806 + sx * 8, -3310), (-sx * 548, 830, -3330)], 14), 4, 14) for sx in (-1, 1)]), 'springBlack', ex=(0, -140, 230), note='Twisted steel rods that lift the lid. Strong stored force: do not unhook by hand.')
    pr = [(-650, 1000, -3376), (-520, 900, -3530), (-480, 720, -3600), (-400, 690, -3622), (0, 684, -3630), (400, 690, -3622), (480, 720, -3600), (520, 900, -3530), (650, 1000, -3376), (560, 1040, -3345), (0, 1066, -3340), (-560, 1040, -3345)]; pr = spline(pr, 160, closed=True); lim = np.max([BB(np.clip(pr[:, 0], -560, 560) + a, np.clip(pr[:, 1], 700, 930) + b, top=False) for a in (-40, 0, 40) for b in (-40, 0, 40)], 0) + 30; pr[:, 2] = np.where(pr[:, 1] < 985, np.maximum(pr[:, 2], lim), pr[:, 2]); P.add('Weatherstrip', sweep(pr, 9, 14, closed=True), 'rubber', ex=(0, -30, 280), note='Keeps rain out. Water in the spare-tire well usually comes from here or a tail lamp gasket.')
    wr = spline([(-40, 760, -3590), (-240, 800, -3580), (-520, 880, -3540), (-560, 1000, -3440), (-566, 960, -3300)], 70); wr[:, 2] = np.maximum(wr[:, 2], np.max([BB(np.clip(wr[:, 0], -500, 0) + a, np.clip(wr[:, 1], 700, 930) + b, top=False) for a in (-30, 0, 30) for b in (-30, 0, 30)], 0) + 34); P.add('Wiring', sweep(wr, 6, 16), 'loom', ex=(0, -80, 170), note='Bends every time the lid opens. Broken wires near the hinge kill the plate lights or release.')


def mirror_asm(P, at=(0, 0, 0), whole=True):
    """Driver side mirror. Glass faces the driver (-z), arm on the door side (-x)."""
    T = lambda m: m.t(*at)
    def shape(v): x, y, z = v.T; t = (x + 100) / 200; f = np.clip((z + 40) / 90, 0, 1); s = (1.04 - .16 * t) * (1 - .22 * f * f); return np.stack([x * (1 - .13 * f * f), y * s + 5 * t, z - 16 * t * t], 1)
    s = SDF(1.3, 4).box((0, 0, 0), (212, 136, 96), 40).cut('box', (0, 0, -52), (190, 114, 34), 16, k=5).cut('box', (0, 0, -20), (150, 96, 100), 22); o = s.mesh(60000); hs = box(300, 200, 200, .1).t(0, 88, 60).rx(6); up = (o & hs).warp(shape); dn = (o - hs.t(0, 1.2, -.5)).warp(shape)
    arm = SDF(1.4, 14).box((-112, -52, 4), (120, 26, 56), 11, rot=(0, 0, 10)).cap([(-60, -52, 4), (10, -58, 2)], [16, 12], k=16).cyl((-156, -74, 4), (-156, -44, 4), 36, 32, rnd=4).box((-196, -58, 4), (16, 70, 120), 7, k=12).mesh(16000)
    gl = ext(soft(sg.Polygon([(-88, -54), (84, -44), (88, 50), (-88, 54)]), 24, 24), 2.4, .5).ry(180).t(2, 2, -35); at_ = lambda m, z: m.t(0, 0, z)
    sig = sweep(np.array([(x, -4 - 2 * abs(x) / 80, 50.4 - 14 * ((x + 100) / 200) ** 2 - 8 * (abs(x - 10) / 90) ** 2) for x in np.linspace(-40, 96, 40)]), rect(5, 9, 2), up=(0, 1, 0))
    bits = [('Painted cap', [(up, 'paint')], (0, 40, 130), 'Snaps off, so a scraped one can be swapped without the whole mirror.'), ('Lower housing', [(dn, 'blackPlastic')], (0, -40, 60), ''), ('Turn signal', [(sig, 'amberLens')], (0, 10, 190), 'LED strip. The whole strip is replaced, not a bulb.'), ('Arm and pivot', [(arm, 'blackPlastic')], (-90, -40, 0), 'Folds back when pushed, so a bump does not snap it.'), ('Mirror glass', [(gl, 'mirror')], (0, 0, -150), 'Pries off its clips. Warm it with a hair dryer first in winter.')]
    if whole:
        w = [sweep(spline([(x, 42, -30), (x + 8, 20, -30), (x, 0, -30), (x + 8, -20, -30), (x, -40, -30)], 30), .9, 6) for x in np.linspace(-72, 66, 12)]; bits += [('Heater wires', [(join(w), 'copper')], (0, 0, -115), 'Melt frost when the rear defroster is on.'), ('Backing plate', [(ext(soft(sg.Polygon([(-82, -48), (78, -38), (82, 44), (-82, 48)]), 20, 20).difference(polar_holes()), 3, .6).t(2, 2, -28), 'blackPlastic')], (0, 0, -80), ''), ('Adjuster motors', [(join(SDF(1, 4).cyl((0, 0, -14), (0, 0, 8), 40, rnd=3).box((0, 0, 12), (62, 60, 20), 5).mesh(9000)), 'whitePlastic'), (join([cyl(5, 16, -24, 1.4, 20).t(x, y, 0) for x, y in ((24, 16), (-24, -16), (24, -16))]), 'blackPlastic'), (plug(20, 12, 16, 3)[0].t(0, -36, 14), 'greyPlastic')], (0, 0, -25), 'Two tiny motors tilt the glass up-down and side to side.'), ('Wiring', [(sweep(spline([(0, -40, 16), (-50, -46, 10), (-110, -52, 4), (-160, -56, 4), (-240, -70, 4), (-290, -120, 4)], 50), 4, 12), 'loom')], (-90, -70, 0), '')]
    for n, pr, ex, note in bits: P.add(n, [(T(m), t) for m, t in pr], ex=ex, note=note)


def polar_holes(): return uni(*[circ(9, x, y) for x, y in ((40, 24), (-40, -24), (40, -20), (-40, 24))])


def doorpart(P, side, front):
    nm = f"door{'F' if front else 'R'}{'L'}"; pa = body(nm, 'paint'); tr = body(nm, 'trim_black'); gl = body(nm, 'glass')
    if front: keep = lambda m: pick(m, lambda x, y, z: ~((y > 905) & (x > 835) & (z > -760))); pa, tr = keep(pa), keep(tr); pa = join([q for q in comps(pa) if q.lo[1] < 900])
    z0, z1 = pa.lo[2], pa.hi[2]; cz = (z0 + z1) / 2; S = Drape(pa, 0); O = outline(pa); al = join(pa, tr, gl); OA = outline(al); SA = Drape(al, 0)
    P.add('Outer skin', pa, 'paint', note='Thin painted steel. Door dings usually come out with paintless repair, from behind through this gap.', open=True); P.add('Window frame and trim', tr, 'blackPlastic', ex=(0, 60, 0), note='', open=True)
    P.add('Window glass', thick(gl, 3.4), 'glassDark', ex=(-120, 150, 0), note='Tempered: it breaks into small cubes, not blades. It slides in felt-lined channels.', open=True)
    zA, zB = z0 + 30, z1 - (70 if front else 50); base = poly([(zA, 296), (zB, 296), (zB + 10, 700), (zB - 30, 930), (zA + 10, 940), (zA - 6, 700)], 40).intersection(O.buffer(-26)); base = max(getattr(base, 'geoms', [base]), key=lambda q: q.area)
    def place(p2, x, t, b=1): m = ext(p2, t, b); return M(np.stack([np.full(len(m.v), 0.) + x + m.v[:, 2], m.v[:, 1], m.v[:, 0]], 1), m.f[:, ::-1]).fixed()
    sh = 0 if front else 70; ih = uni(poly([(zA + 130 + sh, 440), (cz - 30 + sh, 430), (cz - 30 + sh, 780), (zA + 150, 800)], 50), poly([(cz + 40 + sh, 500), (zB - 70, 500), (zB - 90, 770), (cz + 40 + sh, 790)], 50), *[circ(9, z, y) for z, y in ((zA + 60, 700), (zB - 40, 380), (zA + 50, 830), (zB - 60, 830))])
    P.add('Inner steel shell', place(base.difference(ih), 804, 1.6, .4), 'paintInner', ex=(-90, 0, 0), note='Welded and folded to the skin. The holes are for reaching the window parts.')
    bz = np.linspace(z1 - 60, float(O.intersection(sg.LineString([(z0 - 100, 440), (z1, 440)])).bounds[0]) + 40, 24); by = np.interp(bz, [z0, z1], [430, 500]); P.add('Side impact beam', sweep(np.stack([S(by, bz) - 30, by, bz], 1), 15, 28, inner=2.4), 'steel', ex=(-40, -170, 0), note='High-strength steel tube that keeps a hit car out of your seat.')
    P.add('Vapor barrier', place(base.buffer(-14), 799, .5, 0), 'clearPlastic', ex=(-170, 0, 0), note='Plastic sheet. If it is torn or not stuck back down, rain runs onto the carpet.')
    rz = cz - (40 if front else -40); rail = join(ext(rect(24, 420, 4), 9, 1).ry(90).t(812, 610, rz), [cyl(17, 8, 0, 1, 40).ry(90).t(816, y, rz) for y in (424, 800)]); mt = join(cyl(26, 34, 0, 2, 56).ry(90).t(824, 560, rz - 60), box(30, 40, 90, 6).t(836, 545, rz - 60), cyl(34, 14, 0, 2, 56).ry(90).t(812, 560, rz - 34))
    cab = join([sweep(np.array([(818, 432, rz + s * 16), (818, 792, rz + s * 16)]), 1.4, 8) for s in (-1, 1)] + [sweep(spline([(818, 424, rz - 14), (818, 480, rz - 50), (818, 540, rz - 40)], 20), 1.4, 8)]); cr = box(16, 60, 120, 5).t(820, 700, rz)
    P.add('Window regulator', [(rail, 'galv'), (cab, 'steel'), (cr, 'natural')], ex=(-240, 0, 0), note='A cable pulls the glass carrier up a rail. A frayed cable makes a crunch, then the window drops into the door.'); P.add('Window motor', [(mt, 'blackPlastic'), (cyl(20, 74, 0, 2, 48).t(836, 548, rz - 170), 'zinc')], ex=(-240, -90, -70), note='If it hums and nothing moves, the regulator is broken. No sound at all: switch, fuse or motor.')
    lz, ly = float(O.intersection(sg.LineString([(z0 - 100, 720), (z1, 720)])).bounds[0]) + 14, 720; lx = 830; la = SDF(1.2, 3).box((lx, ly, lz + 26), (50, 110, 60), 8).box((lx, ly, lz), (62, 90, 10), 3, k=3).cut('box', (lx + 24, ly, lz - 4), (40, 20, 30), 3).mesh(9000); P.add('Latch and lock', [(la, 'blackPlastic'), (join(ext(soft(uni(circ(16), hull((0, 0, 9), (16, 18, 7))), 3).difference(circ(5)), 6, 1).ry(180).t(lx + 4, ly - 10, lz - 6)), 'steel'), (join([bolt(6, 12, 'torx').ry(180).t(x, y, lz - 6) for x, y in ((lx - 22, ly + 30), (lx - 22, ly - 34), (lx + 24, ly + 34))]), 'zinc')], ex=(-60, 0, -160), note='Holds the door and the electric lock. Spray lithium grease in the slot if it sticks in winter.')
    hx = lambda y: float(S([y], [z1 - 24])[0]) - 40; P.add('Hinges (2)', join([join(ext(soft(rect(60, 70, 8), 0).difference(uni(circ(6, -14, 18), circ(6, -14, -18))), 7, 1).t(hx(y), y, z1 - 18), cyl(9, 78, -39, 1, 28).up().t(hx(y) + 26, y, z1 - 2), box(9, 56, 46, 3).t(hx(y) + 26, y, z1 + 22)) for y in (430, 720)]), 'paintInner', ex=(0, 0, 130), note='A sagging door that needs lifting to close means worn hinge pins.')
    P.add('Door check strap', [(sweep(np.array([(hx(580), 580, z1 - 90), (hx(580), 580, z1 - 20), (hx(580), 580, z1 + 30)]), rect(18, 6, 2), up=(0, 1, 0)), 'steel'), (box(34, 40, 26, 4).t(hx(580), 580, z1 - 30), 'blackPlastic')], ex=(0, 40, 170), note='Stops the door at two steps. Clicks or fails to hold when worn.')
    sr = 82 if front else 62; sz, sy = (zB - 118, 410) if front else (zB - 100, 400); sp = lambda m: m.ry(-90).t(796, sy, sz); P.add('Speaker', [(sp(lathe([(sr - 8, 0), (sr, 0), (sr, 6), (sr - 6, 8), (sr - 12, 6)], .8, 72)), 'blackPlastic'), (sp(lathe([(0, -8), (16, -8), (sr - 20, 2), (sr - 14, 6), (sr - 8, 4), (sr - 8, 2.6), (sr - 14, 4), (sr - 20, .4), (16, -10), (0, -10)], .6, 72)), 'graphite'), (sp(join(cyl(34, 22, -38, 2, 48), lathe([(30, -18), (sr - 10, -2), (sr - 10, 0), (30, -15)], .4, 48))), 'darkSteel')], ex=(-240, -60, 60), note='A buzz on bass notes is a torn cone edge, or a loose door panel.')
    # door card: upper roll, armrest with pull cup, bottle pocket, speaker grille
    cp = base.buffer(20); cd = sg.Polygon([(-z, y) for z, y in np.array(cp.exterior.coords)]); C = SDF(2, 10); L = zB - zA; pz = cz - 60 if front else cz + 70; pl = L * (.6 if front else .5); az = cz - 10
    C.ext(cd, -8, 8, 5, 'x', at=(780, 0, 0)).cap([(770, 905, zA + 50), (764, 912, cz), (770, 900, zB - 60)], 26, k=22).box((744, 640, az), (74, 52, L * .62), 20, rot=(-3, 0, 0), k=22).box((754, 408, pz), (56, 180, pl), 24, k=16)
    C.cut('box', (742, 668, az + L * .1), (36, 60, 128), 12, k=5).cut('box', (750, 440, pz), (34, 190, pl - 30), 13, k=4).cut('ext', cd.buffer(-9), 1, 60, 2, 'x', at=(780, 0, 0), k=2)
    for i, r in enumerate(range(12, sr - 4, 9)):
        for j in range(int(r * .75)): t = 6.2832 * j / int(r * .75); C.cut('cyl', (740, (sy + r * float(np.sin(t))), sz + r * float(np.cos(t))), (800, sy + r * float(np.sin(t)), sz + r * float(np.cos(t))), 2.6, rnd=.1)
    C.keep('ext', cd, -200, 60, 3, 'x', at=(780, 0, 0)); P.add('Door card', C.mesh(90000), 'dashBlack', ex=(-400, 0, 0), note='A couple of screws hide behind the pull cup and handle, then it pops off its clips all around.')
    clips = [cp.buffer(-22).exterior.interpolate(t, True).coords[0] for t in np.linspace(0, 1, 11, endpoint=False)]; P.add('Panel clips', join([join(cyl(9, 3, 0, .6, 28), cyl(4.4, 14, 2, 1.6, 20)).ry(90).t(789, y, z) for z, y in clips]), 'whitePlastic', ex=(-320, 0, 0), note='These break when the panel is pulled cold or crooked. Buy a few spares first.')
    ins = cp.buffer(-30).intersection(sg.box(zA + 30, 690, zB - 190, 850)); ins = max(getattr(ins, 'geoms', [ins]), key=lambda q: q.area).buffer(-22).buffer(20); P.add('Fabric insert', place(ins, 763, 10, 4), 'fabric', ex=(-460, 0, 0), note='')
    n = 4 if front else 1; P.add('Window switches', [(box(12, 9, 34 * n + 26, 4).rz(0).t(726, 667, az + L * .23), 'piano'), (join([SDF(.8, 2).box((726, 673, az + L * .23 + (i - (n - 1) / 2) * 34), (16, 7, 22), 3, rot=(8, 0, 0)).mesh(700) for i in range(n)]), 'blackPlastic')], ex=(-520, 50, 0), note='Drinks spilled here are the usual reason one window stops.')
    hz = zB - 130; P.add('Inside handle', [(box(10, 52, 116, 5).t(770, 800, hz), 'piano'), (SDF(1, 4).cap([(764, 806, hz + 40), (756, 806, hz), (752, 804, hz - 42)], [8, 9, 7]).mesh(3000), 'silverTrim')], ex=(-520, 0, 0), note='')
    q = OA.buffer(-18); pts = np.array([q.exterior.interpolate(t, True).coords[0] for t in np.linspace(0, 1, 240, endpoint=False)]); w = np.exp(-.5 * (np.arange(-6, 7) / 2.6) ** 2); w /= w.sum(); sm = lambda a: sum(np.roll(a, i, 0) * w[i + 6] for i in range(-6, 7)); xx = np.minimum(SA(pts[:, 1], pts[:, 0]) - 26, np.interp(pts[:, 1], [300, 930, 1340], [822, 800, 625])); P.add('Weatherstrip', sweep(np.column_stack([sm(xx), sm(pts[:, 1]), sm(pts[:, 0])]), 8, 12, closed=True), 'rubber', ex=(-60, 0, 0), note='Wind noise or a wet seat edge starts here.')
    if front: mm = []; Q = type('Q', (), dict(add=lambda s, n, pr, ex=0, note='': mm.extend(pr)))(); mirror_asm(Q, (1006, 1022, -640), False); P.add('Mirror', mm, ex=(60, 60, 90), note='Has its own close-up: pick Mirror above.')


@part('doors')
def doors(P):
    P.view = dict(az=52, el=14, cut='z', v=[{}, {}, dict(az=26, el=14, cut='x')])
    P.variant('Front door'); doorpart(P, 1, True); P.variant('Rear door'); doorpart(P, 1, False); P.variant('Mirror'); mirror_asm(P)


@part('glass')
def glass(P):
    P.view = dict(az=24, el=30, cut='x', v=[{}, dict(az=156, el=32), dict(az=62, el=16, nocut=1)])
    P.variant('Windshield')
    cs = comps(body('glass', 'glass')); w = weld(join([m for m in cs if m.v[:, 2].mean() > -1300]), 2e-2); rg = weld(join([m for m in cs if m.v[:, 2].mean() < -2300]), 2e-2)
    layer = lambda m, d, t: thick(M(m.v - vnorm(m) * d, m.f), t); poly3 = lambda m: outline(m, 0, 2)
    W = Drape(w); rim = lambda D, p, off, r, n=160: sweep((lambda q: np.stack([q[:, 0], D(q[:, 0], q[:, 1]) - off, q[:, 1]], 1))(np.array([p.exterior.interpolate(t, True).coords[0] for t in np.linspace(0, 1, n, endpoint=False)])), r, 10, closed=True)
    P.add('Outer glass', layer(w, 0, 2.1), 'pane', note='Two sheets of glass glued to a plastic film. A chip smaller than a quarter can often be filled.', open=True); P.add('Plastic film', layer(w, 2.1, .8), 'pane', ex=(0, -70, -40), note='Holds everything together when it cracks, so it does not fall on you.', open=True); P.add('Inner glass', layer(w, 2.9, 2.1), 'pane', ex=(0, -140, -80), note='', open=True)
    ow = poly3(w); band = lambda m, D, p, wd, off: (lambda g: M(np.stack([g.v[:, 0], D(g.v[:, 0], g.v[:, 2]) - off + g.v[:, 1], g.v[:, 2]], 1), g.f))(sheet(p.buffer(-3).difference(p.buffer(-wd)), 16, .5))
    P.add('Black edge band', band(w, W, ow, 42, 5.4), 'blackPlastic', ex=(0, -170, -96), note='Baked-on ceramic paint. It shades the glue underneath, because sunlight would break it down.')
    P.add('Urethane bead', rim(W, ow.buffer(-16), 12, 6), 'rubber', ex=(0, -230, -130), note='Black glue that bonds the glass to the body. The windshield is part of the car\'s strength, so it needs its full cure time before driving.')
    top = np.array([0, float(W([0], [-1010])[0]) - 12, -1010.]); n = np.array([0, -.86, -.5]); P.add('Mirror button and mirror', [(cyl(13, 5, 0, .6, 32).aim(top, top + n * 9), 'steel'), (join(SDF(1.2, 6).cap([top + n * 6, top + (0, -46, -46)], [9, 7]).box(top + (0, -58, -62), (236, 62, 26), 12).mesh(9000)), 'blackPlastic'), (ext(rect(222, 50, 20), 1, .3).ry(180).t(*(top + (0, -58, -75.4))), 'mirror')], ex=(0, -230, -200), note='The metal button is glued to the glass. If the mirror falls off, a small button-glue kit fixes it.')
    pt = lambda x, z, d=8: np.array([x, float(W([x], [z])[0]) + d, z]); base = lambda x: float(np.interp(x, *zip(*sorted((p[0], p[1]) for p in np.array(ow.exterior.coords) if p[1] > -700)))) - 46
    def wiper(x0, L):
        xm = x0 - L * .5; p0 = pt(x0, base(x0) + 30, 6); p1 = pt(xm, base(xm) - 10, 22); xs = np.linspace(xm - L / 2, xm + L / 2, 30); bl = np.array([pt(x, base(x) - 14, 8) for x in xs]); sp = sweep(bl + (0, 9, 0), rect(9, 7, 2), up=(0, 1, 0)); rb = sweep(bl, rect(3, 12, 1), up=(0, 1, 0))
        return join(sweep(spline([p0 + (0, 10, 0), p0 * .6 + p1 * .4 + (0, 22, 0), p1 + (0, 4, 0)], 30), rect(17, 8, 2.4), up=(0, 1, 0)), box(26, 16, 18, 3).t(*(p1 - (0, 4, 0))), cyl(14, 26, -14, 3, 32).up().t(*p0)), sp, rb
    a, b = wiper(600, 650), wiper(-20, 400); P.add('Wiper arms (2)', join(a[0], b[0]), 'blackPaint', ex=(0, 120, 90), note='Lift gently: an arm that snaps back can crack the glass.'); P.add('Wiper blades (2)', [(join(a[1], b[1]), 'blackPlastic'), (join(a[2], b[2]), 'softRubber')], ex=(0, 70, 50), note='Streaks mean new blades, every 6 to 12 months.')
    P.variant('Rear window'); R = Drape(rg); og = poly3(rg); lo, hi = rg.lo, rg.hi
    P.add('Tempered glass', layer(rg, 0, 3.6), 'pane', note='One heat-treated sheet. It cannot be filled like a windshield: when it breaks it turns into small cubes.', open=True); P.add('Black edge band', band(rg, R, og, 40, 4), 'blackPlastic', ex=(0, -90, 60), note='')
    ins = og.buffer(-62); ln = []; zs = np.linspace(ins.bounds[1] + 30, ins.bounds[3] - 30, 13); ends = []
    for z in zs:
        q = ins.intersection(sg.LineString([(-900, z), (900, z)])); x0, x1 = q.bounds[0], q.bounds[2]; xs = np.linspace(x0, x1, 30); ln.append(sweep(np.stack([xs, R(xs, np.full(30, z)) - 5, np.full(30, z)], 1), 1.1, 5)); ends.append((x0, x1))
    for i in (0, 1): q = np.array([(e[i], z) for e, z in zip(ends, zs)]); ln.append(sweep(np.stack([q[:, 0], R(q[:, 0], q[:, 1]) - 5, q[:, 1]], 1), rect(14, 1.6, .6), up=(0, 1, 0)))
    P.add('Defroster grid', join(ln), 'copper', ex=(0, -45, 30), note='Thin printed heater lines. A scraper or a sticker can cut one: conductive paint repairs a single break.')
    P.add('Defroster tabs and wires', [(join([box(12, 8, 16, 1.4).t(e, float(R([e], [zs[6]])[0]) - 10, zs[6]) for e in ends[6]]), 'zinc'), (join([sweep(spline([(e, float(R([e], [zs[6]])[0]) - 14, zs[6]), (e * 1.03, float(R([e], [zs[6]])[0]) - 60, zs[6] - 30), (e * 1.05, float(R([e], [zs[6]])[0]) - 130, zs[6] - 20)], 24), 2, 10) for e in ends[6]]), 'wireBlack')], ex=(0, -80, 40), note='If the whole grid is dead, check these tabs and the fuse before the glass.')
    P.add('Urethane bead', rim(R, og.buffer(-16), 11, 6), 'rubber', ex=(0, -130, 90), note='')
    P.variant('Door windows')
    for d, nm, e in (('doorFL', 'Front door glass', 1), ('doorRL', 'Rear door glass', 2)):
        g = body(d, 'glass'); X = Drape(g, 0); o = outline(g); P.add(nm, thick(g, 3.6), 'glassDark', ex=(0, 0, 60 if e == 1 else -60), note='Tempered, 3 to 4 mm thick. Tint film goes on the inside.' if e == 1 else '', open=True)
        q = np.array([o.exterior.interpolate(t, True).coords[0] for t in np.linspace(0, 1, 160, endpoint=False)]); top = q[q[:, 1] > o.bounds[1] + 60]; j = int(np.argmax(np.linalg.norm(np.diff(top, axis=0, append=top[:1]), axis=1))); top = np.roll(top, -j - 1, 0)
        P.add(nm.replace('glass', 'channel'), sweep(np.stack([X(top[:, 1], top[:, 0]) - 2, top[:, 1], top[:, 0]], 1), 7, 10), 'rubber', ex=(0, 90, 60 if e == 1 else -60), note='Felt-lined rubber the glass slides in. Slow windows often just need this cleaned and sprayed with silicone.' if e == 1 else '')
        zc = (o.bounds[0] + o.bounds[2]) / 2; yb = o.bounds[1]; P.add(nm.replace('glass', 'clamps'), join([box(14, 46, 54, 4).t(float(X([yb + 30], [zc + s * 150])[0]) - 2, yb + 4, zc + s * 150) for s in (-1, 1)]), 'blackPlastic', ex=(0, -90, 60 if e == 1 else -60), note='The regulator grips the glass here.' if e == 1 else '')


def split(m, sign): return pick(m, lambda x, y, z: (x * 1 > 0) & (z * sign > 0) if sign > 0 else (x > 0) & (z < -1000))


@part('lights')
def lights(P):
    P.view = dict(az=34, el=14, cut='z', v=[{}, dict(az=128, el=16, cut='z')])
    fr = lambda *m: split(body('lights', *m), 1); re_ = lambda *m: split(body('lights', *m), -1)
    P.variant('Headlight'); lens = fr('lens_clear'); lo, hi = lens.lo, lens.hi; c = (lo + hi) / 2
    P.add('Clear lens', lens, 'lens', ex=(30, 0, 200), note='Polycarbonate. Sun turns it yellow: a polishing kit brings it back.', open=True)
    P.add('Bezel', [(fr('lamp_housing'), 'graphite'), (fr('graphite', 'trim_black', 'gap_black'), 'glossPlastic')], ex=(20, 0, 120), note='Dark trim inside the lamp.', open=True); P.add('Light strip', fr('swept_trim'), 'led', ex=(24, 0, 150), note='The hockey-stick shape you see in daytime.', open=True)
    P.add('Projector and rings', [(fr('chrome'), 'chrome'), (fr('glass_projector', 'low_beam'), 'glass')], ex=(14, 0, 90), note='A thick lens focuses the low beam into a sharp cut-off line.', open=True); P.add('High beam reflector', fr('reflector_flutes'), 'chrome', ex=(14, 0, 70), note='', open=True); P.add('Amber side marker and signal', [(fr('lamp_amber'), 'amberLens'), (fr('marker_core', 'parking_core'), 'amberLens')], ex=(60, 0, 100), note='', open=True)
    L, Hh, D = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]; prof = Drape(join(fr('lamp_housing'), lens), 2)
    s = SDF(1.8, 10); ys = c[1]
    A = np.array([(lo[0] + 40, ys - 24, hi[2] - 90), (lo[0] + L * .35, ys - 4, hi[2] - 130), (lo[0] + L * .7, ys + 20, hi[2] - 230), (hi[0] - 46, ys + 40, lo[2] + 90)]); s.cap(A, [42, 62, 66, 40], k=20); s.shell(3)
    s.cut('cap', A + np.array([26, 0, 62]), [44, 66, 70, 44], k=0)
    for t, r in ((.32, 34), (.6, 38)): p = np.array([lo[0] + L * t, ys + 2, hi[2] - 150 - 200 * (t - .3)]); s.cyl(p + (0, 0, -20), p + (0, 0, -66), r, k=6).cut('cyl', p + (0, 0, 30), p + (0, 0, -90), r - 5, rnd=.1)
    P.add('Rear housing', behind(s.mesh(50000), lens, 14, 12), 'blackPlastic', ex=(-10, 0, -70), note='Holds everything and vents a little so it does not fog. Constant water inside means a cracked seal.')
    caps, bulbs, glassb, gold = [], [], [], []
    for t, r in ((.32, 34), (.6, 38)):
        p = np.array([lo[0] + L * t, ys + 2, hi[2] - 150 - 200 * (t - .3)]); caps.append(join(lathe([(0, -72), (r + 3, -72), (r + 3, -56), (r, -56), (r, -68), (0, -68)], 1.4, 64), polar(box(8, 6, 12, 1.4).t(r + 4, 0, -64), 12)).t(*p)); bulbs.append(join(cyl(10, 20, -44, 1, 40), lathe([(0, -24), (17, -24), (17, -21), (0, -21)], .5, 48), box(16, 8, 14, 1).t(0, 0, -50)).t(*p)); glassb.append(lathe([(0, -21), (5.6, -21), (5.6, 8), (4, 12), (0, 13)], 1.4, 32).t(*p)); gold.append(sweep(np.array([(-2, 0, -20), (-2, 0, -4), (0, 1, -2), (2, 0, -4), (2, 0, -20)]), .5, 8).t(*p))
    P.add('Bulb covers (2)', join(caps), 'rubber', ex=(-20, 0, -200), note='Twist off from behind to reach the bulbs.'); P.add('Bulbs (2)', [(join(bulbs), 'zinc'), (join(glassb), 'glass'), (join(gold), 'copper')], ex=(-16, 0, -150), note='Never touch the glass: skin oil makes a hot spot and the bulb dies early. Check the type in the owner\'s manual.')
    tb = lambda p, a: ext(soft(uni(hull((0, 0, 12), (0, 40, 12)), rect(24, 20, 2, 0, -6)), 0).difference(circ(4.6, 0, 40)), 5, 1).rx(a).t(*p); P.add('Mounting tabs', join(tb((lo[0] + L * .2, hi[1] - 44, hi[2] - 130), -60), tb((lo[0] + L * .5, hi[1] - 24, hi[2] - 190), -60), tb((hi[0] - 60, hi[1] - 10, lo[2] + 120), -60)), 'blackPlastic', ex=(-10, 60, -70), note='These snap in small front hits. Repair kits exist, so the whole lamp is not always lost.')
    P.add('Aim adjuster', [(join(cyl(5, 60, 0, .6, 24), gear(14, 1.4, 8, 0, .5, 52), hexhead(8, 8, 60)).back().t(lo[0] + L * .45, ys + 66, hi[2] - 170), 'whitePlastic')], ex=(-16, 90, -150), note='Turn with a screwdriver to raise or lower the beam.')
    pk = [q for q in (plug(30, 20, 26, 4)[0].back(),)][0]; P.add('Connector', pk.t(lo[0] + L * .46, ys - 52, hi[2] - 200), 'greyPlastic', ex=(-16, -70, -120), note='')
    P.variant('Tail light'); lens = pick(re_('lamp_tail'), lambda x, y, z: x > 0); lo, hi = lens.lo, lens.hi; c = (lo + hi) / 2
    P.add('Red lens', lens, 'redLens', ex=(90, 0, -150), note='A crack lets water in and kills the board. Clear tape gets you by until the new one arrives.', open=True); P.add('Inner housing', re_('lamp_tail_inner'), 'redSolid', ex=(30, 0, -40), note='', open=True); P.add('Light bars', re_('lamp_tail_led', 'lamp_tail_pad'), 'redSolid', ex=(60, 0, -100), note='', open=True); P.add('Reverse and signal section', [(pick(re_('reverse_lamp', 'reflector_flutes'), lambda x, y, z: z < -3000), 'silverTrim')], ex=(70, 0, -110), note='', open=True); P.add('Trim', re_('trim_black', 'gap_black'), 'blackPlastic', ex=(20, 0, -20), note='', open=True)
    s = SDF(1.8, 8); A = np.array([(lo[0] + 40, c[1] - 14, lo[2] + 66), (c[0] + 20, c[1], lo[2] + 100), (hi[0] - 66, c[1] + 10, c[2]), (hi[0] - 52, c[1] + 20, hi[2] - 70)]); s.cap(A, [36, 50, 46, 22], k=16)
    sc = [(A[0] + A[1]) / 2, A[1], (A[1] + A[2]) / 2]
    for p in sc: s.cyl(p, p + (-34, 0, 44), 24, k=5)
    P.add('Back housing', behind(s.mesh(20000), lens, 16, 14, False), 'blackPlastic', ex=(-40, 0, 60), note=''); P.add('Bulb sockets', [(join([join(cyl(22, 10, 0, 1.4, 40), box(8, 40, 8, 2).t(0, 0, 12), box(18, 16, 22, 3).t(0, 0, 22)).aim(p + (-34, 0, 44), p + (-68, 0, 88)) for p in sc]), 'grayRubber'), (join([lathe([(0, 0), (5, 0), (8, -14), (8, -24), (0, -32)], 2, 32).aim(p + (-34, 0, 44), p + (-68, 0, 88)) for p in sc]), 'glass')], ex=(-120, 0, 180), note='Quarter turn and pull. Reach them from inside the trunk.')
    P.add('Studs, nuts and gasket', [(join([join(thread(6, 34, 0, 1), nut(6, 7, True, 10).t(0, 0, 20)).aim(p, np.add(p, (-40, 0, 52))) for p in ((lo[0] + 60, c[1] + 34, lo[2] + 100), (c[0] + 40, c[1] - 40, lo[2] + 140), (hi[0] - 80, c[1] + 40, c[2] + 40))]), 'zinc')], ex=(-90, 0, 130), note='Three nuts under the trunk lining hold the lamp. The foam gasket behind it keeps rain out of the trunk.')


@part('body')
def body_(P):
    P.view = dict(az=36, el=20, cut='x')
    pa = body('body', 'paint')
    P.add('Painted outer panels', pa, 'paint', note='Roof, fenders, quarter panels, sills and both bumper covers. Your blue.', open=True, ex=(0, 620, 0)); P.add('Black trim', body('body', 'plastic_black', 'trim_black', 'cowl_black'), 'blackPlastic', ex=(0, 620, 0), note='', open=True); P.add('Grille', [(body('body', 'grille_black'), 'glossPlastic'), (body('body', 'chrome_frame', 'chrome_satin'), 'silverTrim')], ex=(0, 620, 330), note='', open=True); P.add('Wheel arch liners', body('body', 'wheelwell_liner'), 'blackPlastic', ex=(0, 330, 0), note='Loose ones rub the tire with a flapping noise. Plastic clips are cheap.', open=True); P.add('Rear reflectors', body('body', 'reflector_red'), 'redLens', ex=(0, 620, -200), note='', open=True); P.add('Fog lamp trims', body('body', 'graphite'), 'graphite', ex=(0, 620, 330), note='', open=True)
    Y0 = 200; h = 7
    f = SDF(h, 30); f.ext(poly([(-740, 520), (740, 520), (760, 2350), (560, 2560), (560, 3480), (-560, 3480), (-560, 2560), (-760, 2350)], 60), 255, 285, 12, 'y').cap([(0, 330, -500), (0, 330, -2300)], 110, k=40).cap([(-560, 420, -2300), (560, 420, -2300)], 90, k=60).ext(poly([(-560, 2500), (560, 2500), (560, 3480), (-560, 3480)], 40), 400, 430, 12, 'y', k=30).cyl((-120, 420, -3080), (-120, 260, -3080), 330, 300, k=30); f.shell(9)
    for z in (-1050, -1500): f.cap([(-700, 300, z), (700, 300, z)], 34, k=20)
    P.add('Floor pan', f.mesh(60000), 'galv', note='Pressed steel. The hump is the tunnel for the exhaust; the round well holds the spare. Salt gets it from below: wash the underside in winter.')
    s = SDF(h, 26)
    for sx in (-1, 1): s.cap([(sx * 470, 480, 740), (sx * 470, 480, 200), (sx * 450, 420, -260), (sx * 430, 290, -620)], [60, 66, 66, 40]).cyl((sx * 590, 560, 0), (sx * 560, 860, -60), 130, 110, rnd=20, k=40).cap([(sx * 690, 800, -300), (sx * 680, 780, 300), (sx * 600, 640, 720)], 40, k=30)
    s.shell(8); 
    for sx in (-1, 1): s.cut('cyl', (sx * 560, 820, -50), (sx * 552, 960, -80), 48, rnd=2)
    P.add('Front rails and strut towers', s.mesh(50000), 'galv', ex=(0, 0, 420), note='The rails fold up like an accordion in a crash. The towers carry the front struts.')
    P.add('Bumper beam and crash boxes', SDF(5, 16).cap(spline([(-560, 480, 760), (-300, 480, 812), (0, 480, 824), (300, 480, 812), (560, 480, 760)], 30), 46).box((-470, 480, 770), (110, 90, 70), 14, k=14).box((470, 480, 770), (110, 90, 70), 14, k=14).shell(5).mesh(18000), 'steel', ex=(0, 0, 640), note='Behind the plastic bumper cover. After even a light bump, check this is not bent.')
    rs = SDF(5, 14).cap([(-560, 780, 660), (560, 780, 660)], 26).cap([(-560, 250, 640), (560, 250, 640)], 26).cap([(-560, 250, 640), (-560, 780, 660)], 26).cap([(560, 250, 640), (560, 780, 660)], 26).cap([(0, 500, 660), (0, 780, 660)], 18).mesh(9000); P.add('Radiator support', rs, 'blackPlastic', ex=(0, 180, 540), note='Frame that carries the radiator, lamps and hood latch.')
    d = SDF(h, 24).ext(poly([(-720, 260), (720, 260), (720, 900), (600, 960), (-600, 960), (-720, 900)], 60), -330, -300, 12, 'z').cap([(-700, 930, -300), (700, 930, -300)], 50, k=30).cap([(0, 300, -315), (0, 520, -315)], 110, k=40).shell(9).mesh(26000); P.add('Firewall and cowl', d, 'galv', ex=(0, 170, 240), note='Steel wall between engine and cabin.')
    r = SDF(h, 24)
    for sx in (-1, 1):
        r.cap([(sx * 790, 270, -420), (sx * 800, 266, -1500), (sx * 780, 280, -2450)], 58).cap([(sx * 775, 300, -360), (sx * 770, 900, -380)], 52, k=30).cap([(sx * 760, 920, -400), (sx * 690, 1120, -720), (sx * 610, 1330, -1100)], [44, 36, 34], k=26).cap([(sx * 610, 1335, -1100), (sx * 600, 1380, -1600), (sx * 590, 1350, -2300), (sx * 640, 1190, -2800), (sx * 730, 980, -3180)], [34, 34, 36, 44, 52], k=26).cap([(sx * 790, 290, -1560), (sx * 770, 800, -1570), (sx * 640, 1330, -1610)], [66, 56, 40], k=36).cap([(sx * 780, 300, -2450), (sx * 760, 700, -2520), (sx * 730, 980, -3180)], [58, 70, 52], k=40)
    r.shell(8); P.add('Side frames and pillars', r.mesh(90000), 'steel', ex=(0, 330, 0), note='The safety cage: the strongest steel in the car runs through the sills, B-pillars and roof rails.')
    rb = SDF(5, 14)
    for z, y in ((-1090, 1330), (-1610, 1385), (-2300, 1352)): rb.cap(spline([(-600, y - 26, z), (0, y, z), (600, y - 26, z)], 20), 24)
    P.add('Roof bows', rb.shell(4).mesh(12000), 'steel', ex=(0, 460, 0), note=''); P.add('Rear panel and beam', SDF(h, 20).ext(poly([(-640, 420), (640, 420), (680, 660), (-680, 660)], 40), -3560, -3530, 12, 'z').cap([(-520, 520, -3590), (520, 520, -3590)], 46, k=14).cap([(-500, 400, -2500), (-500, 420, -3540)], 52, k=24).cap([(500, 400, -2500), (500, 420, -3540)], 52, k=24).shell(8).mesh(26000), 'galv', ex=(0, 0, -420), note='')
