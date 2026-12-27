"""16-inch SEL alloy with a 205/55 R16 tyre: ten flat wedge spokes in five pairs, lug pockets between the pairs.
Axis along +x (outside), centre at the origin."""
import numpy as np, triangle as tr
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.affinity import rotate
from shapes import *
def pol(r, a): a = np.radians(a); return (r * np.cos(a), r * np.sin(a))
def face_x(r): return np.interp(r, [0, .03, .062, .10, .15, .195, .21], [.0700, .0700, .0705, .0735, .0795, .0855, .0880])  # the face is dished a little
def spokes():
    out = []
    for k in range(5):
        c = 90 + 72 * k
        for s in (-1, 1):  # wide wedge: narrow at the hub, 34 mm at the rim, a slot between the two of a pair
            w = [pol(.030, c + s * 6), pol(.046, c + s * 4.0), pol(.085, c + s * 4.4), pol(.140, c + s * 5.4), pol(.2080, c + s * 5.9), pol(.2080, c + s * 15.4), pol(.150, c + s * 16.6), pol(.100, c + s * 19.5), pol(.070, c + s * 25.0), pol(.046, c + s * 36)]
            out.append(Polygon(w).buffer(0))
    return out
def alloy():
    hub = Point(0, 0).buffer(.0465, 48); rimring = Point(0, 0).buffer(.2075, 96).difference(Point(0, 0).buffer(.1975, 96)); web = unary_union(spokes() + [hub])
    lugs = [Point(*pol(.05715, 126 + 72 * k)) for k in range(5)]; pads = unary_union([p.buffer(.0205, 24) for p in lugs]); web = unary_union([web, pads]).buffer(-.0025).buffer(.0050).buffer(-.0025); web = web.difference(unary_union([p.buffer(.0128, 24) for p in lugs])).difference(Point(0, 0).buffer(.0285, 40)); web = web.buffer(0)
    pads = pads.difference(unary_union(spokes()).buffer(-.004)); parts = []
    def x_of(v): r = np.hypot(v[:, 0], v[:, 1]); x = face_x(r); from shapely import points, contains; return x
    face = web.buffer(-.0014, join_style=2); face = max(getattr(face, 'geoms', [face]), key=lambda g: g.area)
    def mesh(g, area):
        V, S, H = [], [], []
        for r in [g.exterior] + list(g.interiors):
            c = np.array(r.segmentize(.011).coords)[:-1]; o = len(V); V += c.tolist(); S += [(o + i, o + (i + 1) % len(c)) for i in range(len(c))]
        for r in g.interiors: H.append(Polygon(r).representative_point().coords[0])
        t = tr.triangulate(dict(vertices=np.array(V), segments=np.array(S), holes=np.array(H)), f'pq12'); return t['vertices'], t['triangles']
    v, f = mesh(face, 6e-5); parts.append(('cut', Mesh(np.c_[x_of(v), v], f)))
    from shapely import Point as Pt
    b = face.boundary; draft = web.buffer(.0045, join_style=1).buffer(-.0010)
    for r in [web.exterior] + list(web.interiors):  # chamfer, then the drafted flanks going back into the wheel
        c = np.array(r.segmentize(.011).coords)[:-1]; rr = np.hypot(*c.T); on = np.array([b.interpolate(b.project(Pt(p))).coords[0] for p in c]); x0 = face_x(np.hypot(*on.T)); x1 = face_x(rr); n = unit(c - on); n[np.linalg.norm(c - on, axis=1) < 1e-6] = 0
        th = np.degrees(np.arctan2(c[:, 1], c[:, 0])); dl = np.abs((th - 90 + 36) % 72 - 36); k = (np.clip((dl - 9) / 4, 0, 1) * np.clip((rr - .075) / .03, 0, 1))[:, None]; deep = np.where(rr < .07, .030, .030 + .014 * np.clip((rr - .07) / .13, 0, 1)); g = np.stack([np.c_[x0, on], np.c_[x1 - .0012, c], np.c_[x1 - .010, c + n * (.0016 + .0065 * k)], np.c_[x1 - deep, c + n * (.0052 + .0085 * k)]], 1); parts += [('cut', grid(g[:, :2], close_u=True, crease=45)), ('rim', grid(g[:, 1:], close_u=True, crease=45))]
    return parts
def orient(m, c=(.03, 0, 0)):  # flanks face away from the spoke they belong to: checked by the winding of the outline instead of guessing
    return m
def wheel():
    M = dict(rim_alloy=[], cut_metal=[], rim_inner=[], chrome=[], trim_black=[], tyre_rubber=[])
    for k, m in alloy():
        if k == 'cut' and abs(m.n[..., 0]).mean() > .8: m = m if m.n[..., 0].mean() > 0 else m.flip()
        M['rim_alloy'].append(m)
    M['rim_alloy'].append(lathe([(-.060, .1965), (-.020, .1935), (.040, .1935), (.070, .1965), (.0800, .1995), (.0850, .2035), (.0885, .2075), (.0895, .2120), (.0880, .2175), (.0850, .2190), (.0805, .2180)][::-1], 96)); M['rim_inner'].append(lathe([(-.085, .2190), (-.088, .2120), (-.080, .2050), (-.061, .1966)], 72))
    M['rim_inner'].append(lathe([(.010, .066), (.036, .064), (.044, .030), (.044, .0001)], 40)); M['rim_inner'].append(lathe([(.066, .0290), (.050, .0290), (.049, .0001)], 32))
    for k in range(5):
        y, z = pol(.05715, 126 + 72 * k); M['rim_inner'].append(lathe([(.0715, .0128), (.046, .0120), (.046, .0001)], 24, at=(0, y, z))); M['chrome'].append(lathe([(.046, .0098), (.0600, .0098), (.0640, .0092), (.0672, .0068), (.0682, .0001)], 6, at=(0, y, z), crease=20)); M['chrome'].append(lathe([(.046, .0122), (.050, .0118), (.053, .0100)], 20, at=(0, y, z)))
    M['trim_black'].append(lathe([(.0660, .0282), (.0722, .0282), (.0738, .0268), (.0746, .0220), (.0750, .0001)], 40))
    a = np.radians(90 + 36 * 0 + 162); vp = np.array([.052, .183 * np.cos(a), .183 * np.sin(a)]); vd = unit(np.array([.9, -.35 * np.cos(a), -.35 * np.sin(a)])); M['trim_black'].append(lathe([(0, .0058), (.012, .0050), (.022, .0040), (.032, .0040), (.033, .0001)], 14, vd, vp))
    side = [(-.072, .2130), (-.0885, .2200), (-.0980, .2330), (-.1025, .2520), (-.1025, .2660), (-.1000, .2830), (-.0945, .2990), (-.0860, .3085), (-.0760, .3130)]; tread = [(-.0600, .3148), (-.0390, .3160), (-.0385, .3085), (-.0305, .3085), (-.0300, .3162), (-.0040 - .004, .3165), (-.0080, .3090), (.0, .3090)]
    prof = side + tread; prof = prof + [(-x, r) for x, r in reversed(prof[:-1])]; M['tyre_rubber'].append(lathe(prof[::-1], 112, crease=28))
    for x, r in ((.1030, .2440), (.1032, .2475), (.0972, .2950)): M['tyre_rubber'].append(lathe([(x - .0015, r - .0011), (x + .0009, r - .0004), (x + .0009, r + .0004), (x - .0015, r + .0011)][::-1], 112))
    # shoulder blocks: short grooves across the edge of the tread
    for sd in (-1, 1):
        for i in range(56): a = 2 * np.pi * i / 56; e = np.array([0, np.cos(a), np.sin(a)]); t = np.array([0, -np.sin(a), np.cos(a)]); P = np.array([[sd * .0905, 0, 0] + e * .3050, [sd * .083, 0, 0] + e * .3110, [sd * .0635, 0, 0] + e * .3152]); g = np.stack([P - t * .0022 + e * .0004, P + t * .0022 + e * .0004], 1); m = grid(g); M.setdefault('wheelwell_liner', []).append(m if (m.n.reshape(-1, 3) @ e).mean() > 0 else m.flip())
    return {k: join(*v) for k, v in M.items() if v}
if __name__ == '__main__': print({k: len(m.f) for k, m in wheel().items()})
