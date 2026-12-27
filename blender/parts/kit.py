"""Modelling kit for the close-up parts.

Everything is in millimetres, in the viewer's axes: x right, y up, z toward the viewer.
Round and flat primitives are built along +z; .up() stands them on +y, .right() lays them on +x.

  lathe / ext / skin / sweep / helix   machined, stamped and moulded shapes with real edge breaks
  SDF                                  castings: blended distance fields, meshed and simplified
  - | &                                exact solid booleans (manifold3d)
  text                                 raised lettering, from Blender's font engine
"""
import math, sys
import numpy as np
import numba as nb
import mapbox_earcut as earcut
import manifold3d as m3
import shapely
import shapely.geometry as sg
import shapely.affinity as sa
from shapely.ops import unary_union

pi = math.pi
cos = lambda d: math.cos(math.radians(d))
sin = lambda d: math.sin(math.radians(d))


# ───────────────────────── mesh ─────────────────────────
class M:
    __slots__ = ('v', 'f')

    def __init__(self, v, f):
        self.v = np.asarray(v, np.float64).reshape(-1, 3); self.f = np.asarray(f, np.int64).reshape(-1, 3)

    def t(self, x=0, y=0, z=0): return M(self.v + (x, y, z), self.f)

    def _r(self, a, i, j):
        c, s = cos(a), sin(a); v = self.v.copy(); v[:, i] = c * self.v[:, i] - s * self.v[:, j]; v[:, j] = s * self.v[:, i] + c * self.v[:, j]
        return M(v, self.f)

    def rx(self, a): return self._r(a, 1, 2)
    def ry(self, a): return self._r(a, 2, 0)
    def rz(self, a): return self._r(a, 0, 1)
    def up(self): return self.rx(-90)
    def down(self): return self.rx(90)
    def right(self): return self.ry(90)
    def left(self): return self.ry(-90)
    def back(self): return self.rx(180)

    def s(self, x, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z
        return M(self.v * (x, y, z), self.f if x * y * z > 0 else self.f[:, ::-1])

    def mirror(self, ax='x'): return self.s(*[(-1 if a == ax else 1) for a in 'xyz'])
    def aim(self, a, b):  # +z axis onto a→b, origin at a
        R = frame(np.subtract(b, a)); return M(self.v @ R.T + np.asarray(a, float), self.f)
    def warp(self, fn): return M(fn(self.v.copy()), self.f)

    def __add__(self, o): return join([self, o]) if o is not None else self
    def __radd__(self, o): return self
    def __sub__(self, o): return boolean(self, o, 'd')
    def __or__(self, o): return boolean(self, o, 'u')
    def __and__(self, o): return boolean(self, o, 'i')

    @property
    def lo(self): return self.v.min(0)
    @property
    def hi(self): return self.v.max(0)
    def vol(self):
        a, b, c = (self.v[self.f[:, i]] for i in range(3)); return float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6)
    def fixed(self): return self if self.vol() >= 0 else M(self.v, self.f[:, ::-1])


def frame(d):
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    u = np.array([0, 1, 0.]) if abs(d[1]) < 0.95 else np.array([1, 0, 0.])
    x = np.cross(u, d); x /= np.linalg.norm(x); y = np.cross(d, x)
    return np.stack([x, y, d], 1)


def flat(ms):
    for m in ms:
        if m is None: continue
        if isinstance(m, M): yield m
        else: yield from flat(m)


def join(*ms):
    vs, fs, n = [], [], 0
    for m in flat(ms): vs.append(m.v); fs.append(m.f + n); n += len(m.v)
    return M(np.concatenate(vs), np.concatenate(fs))


def polar(m, n, r=0, a0=0, axis='z', only=None):
    out = []
    for i in range(n):
        if only is not None and i not in only: continue
        q = m.t(r, 0, 0) if r else m
        out.append(getattr(q, 'r' + axis)(a0 + 360 * i / n))
    return join(out)


def at(m, pts): return join([m.t(*p) for p in pts])


def weld(m, tol=1e-5):
    _, i, inv = np.unique(np.round(m.v / tol).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    f = inv.reshape(-1)[m.f]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return M(m.v[i], f[ok])


def _man(m):
    m = weld(m)
    try: r = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.v, np.float32), tri_verts=np.asarray(m.f, np.uint32)))
    except m3.ManifoldError as e: print('   ! not a solid', len(m.f), round(float(np.ptp(m.v)), 1), file=sys.stderr); return None
    if r.status() != m3.Error.NoError: print('   ! not a solid:', r.status(), len(m.f), file=sys.stderr); return None
    return r


def _solid(m):
    """One mesh may hold several overlapping closed shells: split and union them."""
    m = weld(m); r = _man(m)
    return r


def boolean(a, b, op):
    A = _solid(a) if isinstance(a, M) else a
    bs = [b] if isinstance(b, M) else list(flat(b))
    B = [x for x in (_solid(q) for q in bs) if x is not None]
    if A is None or not B: return a
    bu = m3.Manifold.batch_boolean(B, m3.OpType.Add) if len(B) > 1 else B[0]
    r = A - bu if op == 'd' else A + bu if op == 'u' else A ^ bu
    g = r.to_mesh(); return M(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts))


def union(*ms):
    B = [x for x in (_solid(q) for q in flat(ms)) if x is not None]
    g = m3.Manifold.batch_boolean(B, m3.OpType.Add).to_mesh(); return M(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts))


# ───────────────────────── 2D ─────────────────────────
def fil2(pts, f, closed=True, seg=None):
    """Round the corners of a polyline. Points are (x, y) or (x, y, radius)."""
    P = [(p[0], p[1], p[2] if len(p) > 2 else f) for p in pts]; n = len(P); out = []
    for i, (x, y, r) in enumerate(P):
        if (not closed and i in (0, n - 1)) or r <= 0: out.append((x, y)); continue
        a = np.array(P[i - 1][:2], float); b = np.array((x, y), float); c = np.array(P[(i + 1) % n][:2], float)
        u, w = a - b, c - b; lu, lw = np.linalg.norm(u), np.linalg.norm(w)
        if lu < 1e-9 or lw < 1e-9: out.append((x, y)); continue
        u /= lu; w /= lw; cs = float(np.clip(u @ w, -1, 1)); ang = math.acos(cs)
        if ang > pi - 0.05 or ang < 0.02: out.append((x, y)); continue
        d = min(r / math.tan(ang / 2), lu * 0.49, lw * 0.49); rr = d * math.tan(ang / 2)
        bis = (u + w) / np.linalg.norm(u + w); cen = b + bis * (rr / math.sin(ang / 2))
        p0, p1 = b + u * d - cen, b + w * d - cen; a0 = math.atan2(p0[1], p0[0]); da = math.atan2(p0[0] * p1[1] - p0[1] * p1[0], float(p0 @ p1))
        k = seg or max(2, int(math.ceil(abs(da) / (pi / 2) * (3 if rr < 2 else 5 if rr < 8 else 9))))
        for j in range(k + 1): t = a0 + da * j / k; out.append((cen[0] + rr * math.cos(t), cen[1] + rr * math.sin(t)))
    return np.array(out)


def circ(r, x=0, y=0, n=None):
    n = n or max(16, min(96, int(10 + r * 1.6))); a = np.arange(n) * 2 * pi / n
    return sg.Polygon(np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1))


def ell(a, b, x=0, y=0, n=64):
    t = np.arange(n) * 2 * pi / n; return sg.Polygon(np.stack([x + a * np.cos(t), y + b * np.sin(t)], 1))


def rect(w, h, r=0, x=0, y=0):
    p = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    return sg.Polygon(fil2(p, r) if r else p)


def poly(pts, r=0): return sg.Polygon(fil2(pts, r) if r else [p[:2] for p in pts])
def hull(*cs): return unary_union([circ(c[2], c[0], c[1]) if isinstance(c, tuple) else c for c in cs]).convex_hull
def uni(*s): return unary_union([q for q in s])
def soft(p, r, r2=None):  # fillet the inside corners by r, round the outside ones by r2
    p = p.buffer(r, quad_segs=6).buffer(-r, quad_segs=6); r2 = r if r2 is None else r2
    return p.buffer(-r2, quad_segs=6).buffer(r2, quad_segs=6) if r2 else p
def strip(pts, w, cap=1): return sg.LineString(pts).buffer(w / 2, quad_segs=6, cap_style=cap)
def mov(p, x=0, y=0, a=0): return sa.translate(sa.rotate(p, a, origin=(0, 0)), x, y)
def ringn(p, n, r, a0=0): return uni(*[mov(sa.translate(p, r, 0), a=a0 + 360 * i / n) for i in range(n)])


def _rings(p):
    p = sg.polygon.orient(shapely.simplify(p, 0.012), 1.0)
    out = []
    for r in [p.exterior, *p.interiors]:
        q = np.array(r.coords)[:-1]; keep = np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 0.02; q = q[keep]
        if len(q) > 2: out.append(q)
    return out


def _off(q, b):
    d1 = q - np.roll(q, 1, 0); d2 = np.roll(q, -1, 0) - q
    d1 /= np.linalg.norm(d1, axis=1)[:, None]; d2 /= np.linalg.norm(d2, axis=1)[:, None]
    n1 = np.stack([-d1[:, 1], d1[:, 0]], 1); n2 = np.stack([-d2[:, 1], d2[:, 0]], 1)
    s = n1 + n2; k = 2 / np.maximum((s * s).sum(1), 0.6); return q + s * k[:, None] * b


def ext(p, h, b=0.5, z=0, seg=2):
    """Extrude a shapely polygon (holes allowed) from z to z+h with broken edges of size b."""
    if isinstance(p, sg.MultiPolygon): return join([ext(q, h, b, z, seg) for q in p.geoms])
    if isinstance(p, (list, np.ndarray)): p = sg.Polygon(p)
    R = _rings(p); b = min(b, h * 0.45)
    lv = [(0, 0), (0, h)] if b <= 0 else [(b * (1 - math.sin(j / seg * pi / 2)), b * (1 - math.cos(j / seg * pi / 2))) for j in range(seg + 1)]
    if b > 0: lv = lv + [(i, h - q) for i, q in lv[::-1]]
    P2 = [np.concatenate([_off(q, i) if i else q for q in R]) for i, _ in lv]; n = len(P2[0])
    V = np.concatenate([np.column_stack([q, np.full(n, z + zz)]) for q, (_, zz) in zip(P2, lv)]); F = []
    s = 0
    for q in R:
        k = len(q); i = np.arange(k); j = (i + 1) % k
        for l in range(len(lv) - 1):
            a, c = s + l * n, s + (l + 1) * n
            F.append(np.stack([a + i, a + j, c + j], 1)); F.append(np.stack([a + i, c + j, c + i], 1))
        s += k
    ends = np.cumsum([len(q) for q in R]).astype(np.uint32)
    T = np.asarray(earcut.triangulate_float64(P2[0], ends)).reshape(-1, 3).astype(np.int64)
    a = P2[0][T]; ar = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])
    T = np.where((ar < 0)[:, None], T[:, ::-1], T)
    F.append(T[:, ::-1]); F.append(T + (len(lv) - 1) * n)
    return M(V, np.concatenate(F))


def box(w, h, d, r=1.0, x=0, y=0, z=0, b=None):
    """w,h,d centred on x,y,z; r rounds the vertical edges, b the rims."""
    r = min(r, w * 0.49, h * 0.49); return ext(rect(w, h, r), d, min(r * .6 if r else .6, 0.6 if d < 8 else 1.2) if b is None else b, -d / 2).t(x, y, z)


# ───────────────────────── solids ─────────────────────────
def lathe(prof, f=0.4, n=None, a=360):
    """Revolve (radius, z[, fillet]) about z. Starts and ends on the axis, or a closed ring section."""
    onax = abs(prof[0][0]) < 1e-9 and abs(prof[-1][0]) < 1e-9
    p = fil2(prof, f, closed=not onax); p[:, 0] = np.maximum(p[:, 0], 0)
    n = n or max(24, min(128, int(24 + p[:, 0].max() * 1.5))); full = a >= 360
    k = n if full else max(3, int(n * a / 360)) + 1; t = np.radians(np.arange(k) * (360 / n if full else a / (k - 1)))
    V = np.stack([np.outer(np.cos(t), p[:, 0]), np.outer(np.sin(t), p[:, 0]), np.tile(p[:, 1], (k, 1))], 2).reshape(-1, 3)
    m = len(p); i, j = np.meshgrid(np.arange(k if full else k - 1), np.arange(m if not onax else m - 1), indexing='ij'); i = i.ravel(); j = j.ravel()
    i2 = (i + 1) % k; j2 = (j + 1) % m
    F = np.concatenate([np.stack([i * m + j, i2 * m + j, i2 * m + j2], 1), np.stack([i * m + j, i2 * m + j2, i * m + j2], 1)])
    r = M(V, F)
    if not full:
        T = np.asarray(earcut.triangulate_float64(p, np.array([m], np.uint32))).reshape(-1, 3).astype(np.int64)
        F2 = np.concatenate([r.f, T[:, ::-1], T + (k - 1) * m]); r2 = weld(M(V, F2)).fixed()
        # make caps agree with the shell
        r = r2 if _ok(r2) else weld(M(V, np.concatenate([r.f, T, (T + (k - 1) * m)[:, ::-1]]))).fixed(); return r
    return weld(r).fixed()


def _ok(m):
    e = np.concatenate([m.f[:, [0, 1]], m.f[:, [1, 2]], m.f[:, [2, 0]]]); k = e[:, 0] * (len(m.v) + 1) + e[:, 1]; return len(np.unique(k)) == len(k)


def cyl(r, h, z=0, b=0.4, n=None, r2=None):
    r2 = r if r2 is None else r2; return lathe([(0, z), (r, z), (r2, z + h), (0, z + h)], min(b, h * 0.4, max(r, r2) * 0.4), n)


def tube(ro, ri, h, z=0, b=0.4, n=None): b = min(b, (ro - ri) * 0.4, h * 0.4); return lathe([(ri, z), (ro, z), (ro, z + h), (ri, z + h)], b, n)


def ball(r, n=32):
    a = np.linspace(-pi / 2, pi / 2, max(8, n // 2)); return lathe([(r * math.cos(t) if 0 < i < len(a) - 1 else 0, r * math.sin(t)) for i, t in enumerate(a)], 0, n)


def torus(R, r, n=None, k=14):
    a = np.arange(k) * 2 * pi / k; return lathe([(R + r * math.cos(t), r * math.sin(t)) for t in a], 0, n)


def skin(rings, caps=True, closed=False):
    """Skin a list of equal-length 3D rings (each closed)."""
    R = np.asarray(rings, float); k, n = R.shape[:2]; V = R.reshape(-1, 3); K = k if closed else k - 1
    i, j = np.meshgrid(np.arange(K), np.arange(n), indexing='ij'); i = i.ravel(); j = j.ravel(); j2 = (j + 1) % n; i2 = (i + 1) % k
    F = [np.stack([i * n + j, i * n + j2, i2 * n + j2], 1), np.stack([i * n + j, i2 * n + j2, i2 * n + j], 1)]
    if caps and not closed:
        for e, rev in ((0, True), (k - 1, False)):
            r = R[e]; c = r.mean(0); u, s, vt = np.linalg.svd(r - c); q = (r - c) @ vt[:2].T
            T = np.asarray(earcut.triangulate_float64(q.copy(order='C'), np.array([n], np.uint32))).reshape(-1, 3).astype(np.int64)
            nrm = np.cross(np.roll(r, -1, 0) - c, r - c).sum(0) * -1
            tn = np.cross(r[T[:, 1]] - r[T[:, 0]], r[T[:, 2]] - r[T[:, 0]]) @ nrm; T = np.where((tn < 0)[:, None], T[:, ::-1], T)
            F.append(T[:, ::-1] + e * n if rev else T + e * n)
    return weld(M(V, np.concatenate(F))).fixed()


def spline(pts, n=None, closed=False):
    """Smooth curve through the points (centripetal Catmull-Rom)."""
    P = np.asarray(pts, float); N = len(P)
    if N < 3 and not closed: return P if n is None else P[0] + np.linspace(0, 1, n)[:, None] * (P[1] - P[0])
    Q = np.concatenate([P[-1:], P, P[:2]]) if closed else np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    out = []; segs = N if closed else N - 1; k = max(3, (n or segs * 10) // segs)
    for i in range(segs):
        a, b, c, d = Q[i:i + 4]; t0 = 0; t1 = t0 + np.linalg.norm(b - a) ** .5 + 1e-9; t2 = t1 + np.linalg.norm(c - b) ** .5 + 1e-9; t3 = t2 + np.linalg.norm(d - c) ** .5 + 1e-9
        for t in np.linspace(t1, t2, k, endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
            out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    if not closed: out.append(P[-1])
    return np.array(out)


def bend(pts, R, step=None):
    """Straight pipe runs joined by bends of radius R, like a tube bender makes."""
    P = [np.asarray(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = a - b, c - b; lu, lw = np.linalg.norm(u), np.linalg.norm(w); u, w = u / lu, w / lw; ang = math.acos(float(np.clip(u @ w, -1, 1)))
        if ang > pi - 0.03: out.append(b); continue
        d = min(R / math.tan(ang / 2), lu * .48, lw * .48); r = d * math.tan(ang / 2); bis = (u + w) / np.linalg.norm(u + w); cen = b + bis * r / math.sin(ang / 2)
        p0, p1 = b + u * d - cen, b + w * d - cen; th = pi - ang; k = max(4, int(th / (pi / 2) * 10))
        for j in range(k + 1): t = j / k; out.append(cen + (math.sin((1 - t) * th) * p0 + math.sin(t * th) * p1) / math.sin(th))
    out.append(P[-1]); return np.array(out)


def frames(P, closed=False, up=None):
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    if not closed: T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    T /= np.linalg.norm(T, axis=1)[:, None]; X = np.zeros_like(P)
    u = np.asarray(up, float) if up is not None else (np.array([0, 1, 0.]) if abs(T[0][1]) < .9 else np.array([1, 0, 0.]))
    if up is not None:
        X = np.cross(np.tile(u, (len(P), 1)), T); X /= np.linalg.norm(X, axis=1)[:, None]; return T, X, np.cross(T, X)
    x = np.cross(u, T[0]); x /= np.linalg.norm(x); X[0] = x
    for i in range(1, len(P)):
        ax = np.cross(T[i - 1], T[i]); s = np.linalg.norm(ax)
        if s > 1e-9:
            ax /= s; a = math.atan2(s, float(T[i - 1] @ T[i])); x = x * math.cos(a) + np.cross(ax, x) * math.sin(a) + ax * (ax @ x) * (1 - math.cos(a))
        x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x); X[i] = x
    if closed:
        a = math.atan2(float(np.cross(X[-1], X[0]) @ T[0]), float(X[-1] @ X[0]))
        for i in range(len(P)):
            t = a * i / len(P); X[i] = X[i] * math.cos(t) + np.cross(T[i], X[i]) * math.sin(t)
    return T, X, np.cross(T, X)


def sweep(P, r, n=None, closed=False, up=None, inner=0, tw=0):
    """Round (r number or per-point array) or shaped (r = 2D polygon) sweep along a path. inner>0 hollows a pipe."""
    P = np.asarray(P, float); T, X, Y = frames(P, closed, up); k = len(P)
    if isinstance(r, (sg.Polygon,)): sec = _rings(r)[0]; rr = np.ones(k)
    else:
        rr = np.broadcast_to(np.asarray(r, float), (k,)); n = n or int(np.clip(10 + rr.max() * 1.4, 10, 48)); a = np.arange(n) * 2 * pi / n; sec = np.stack([np.cos(a), np.sin(a)], 1)
    def rings(s):
        out = []
        for i in range(k):
            q = sec
            if tw: c_, s_ = cos(tw * i / k), sin(tw * i / k); q = sec @ np.array([[c_, s_], [-s_, c_]])
            out.append(P[i] + (X[i][None] * q[:, :1] + Y[i][None] * q[:, 1:]) * s[i])
        return out
    if inner: # outer skin, then back along the bore: one closed solid
        return skin(rings(rr) + rings(rr - inner)[::-1], caps=False, closed=True) if not closed else join(skin(rings(rr), False, True), M(*_rev(skin(rings(rr - inner), False, True))))
    return skin(rings(rr), caps=not closed, closed=closed)


def _rev(m): return m.v, m.f[:, ::-1]


def helix(R, L, turns, r, n=10, k=22, ends=0.75, R2=None, taper=None):
    """Coil spring on z from 0 to L with closed end turns."""
    N = int(turns * k); t = np.linspace(0, 1, N); a = t * turns * 2 * pi; e = ends / turns
    p = np.interp(t, [0, e, 1 - e, 1], [0, 2 * r * ends, L - 2 * r * ends, L]); p = r + p * (L - 2 * r) / L
    RR = np.interp(t, [0, 1], [R, R if R2 is None else R2]) if taper is None else np.array([taper(q) for q in t])
    return sweep(np.stack([RR * np.cos(a), RR * np.sin(a), p], 1), r, n)


# ───────────────────────── stock hardware ─────────────────────────
def hexp(af, r=0): return sg.Polygon([(af / math.sqrt(3) * cos(30 + 60 * i), af / math.sqrt(3) * sin(30 + 60 * i)) for i in range(6)])


def thread(d, L, z=0, p=None, n=20):
    """Threaded rod: ridges at the real pitch."""
    p = p or {5: .8, 6: 1, 8: 1.25, 10: 1.25, 12: 1.5, 14: 1.5}.get(round(d), 1.5); r = d / 2; p = p * (1 if L < 26 else 1.5); k = max(2, int(L / p)); p = L / k; pr = [(0, z), (r - p * .6, z)]
    for i in range(k): pr += [(r, z + (i + .5) * p), (r - p * .55, z + (i + 1) * p)]
    return lathe(pr + [(0, z + L)], 0, n)


def bolt(d=6, L=20, kind='flange', th=None, hs=None):
    """Bolt seated on z=0: head above, shank and thread below."""
    af = hs or {5: 8, 6: 10, 8: 12, 10: 14, 12: 17, 14: 19}.get(round(d), d * 1.6); hh = d * .75; th = min(L, th or L * .7); out = []
    if kind == 'flange': out += [lathe([(0, 0), (af * .78, 0), (af * .78, d * .16), (af * .5, d * .34), (0, d * .34)], 0, 30), hexhead(af, hh, d * .25)]
    elif kind == 'hex': out += [hexhead(af, hh, 0)]
    elif kind in ('socket', 'torx'):
        r = d * .78; key = hexp(d * .8) if kind == 'socket' else ringn(circ(d * .17, n=16), 6, d * .28).union(circ(d * .28))
        out += [cyl(r, d * .92, 0, .5, 40) - ext(key, d, 0, d * .4)]
    elif kind == 'pan': out += [lathe([(0, 0), (d * .95, 0), (d * .9, d * .35), (d * .4, d * .6), (0, d * .6)], .4, 32) - ext(uni(rect(d * 1.1, d * .18), rect(d * .18, d * 1.1)), d, 0, d * .32)]
    if L > th: out.append(cyl(d * .47, L - th + .2, -(L - th), 0, 20))
    out.append(thread(d, th, -L)); return join(out)


def hexhead(af, h, z=0): # chamfered top like a cold-headed bolt
    c = lathe([(0, z), (af * .6, z), (af * .6, z + h * .8), (af * .47, z + h), (0, z + h)], 0, 36); return c & ext(hexp(af), h + 1, 0, z - .5 if z else z)


def nut(d=8, h=None, flange=False, af=None):
    af = af or {5: 8, 6: 10, 8: 13, 10: 17, 12: 19, 14: 21, 20: 27, 22: 30, 24: 32}.get(round(d), d * 1.5); h = h or d * .8
    b = (lathe([(0, 0), (af * .47, 0), (af * .6, h * .12), (af * .6, h * .88), (af * .47, h), (0, h)], 0, 36) & ext(hexp(af), h, 0))
    if flange: b = b | cyl(af * .72, h * .22, 0, .3, 36)
    return b - thread(d, h + 2, -1)


def washer(d, od=None, t=1.6): return tube((od or d * 2.1) / 2, d / 2 + .25, t, 0, .2)
def oring(R, r): return torus(R, r)
def clampband(r, w=8): # constant-tension spring clamp with its two ears
    b = lathe([(r, -w / 2), (r + 1.1, -w / 2), (r + 1.1, w / 2), (r, w / 2)], .2, 48, a=318).rz(21)
    e = [ext(rect(7, w * .55, 1), 1.2, .2).ry(90).t(0, 0, 0).rz(0).t(r + 3.6, 0, 0).rx(90 * 0).rz(a) for a in (17, -17)]; return join(b, e)
def wormclamp(r, w=9):
    b = lathe([(r, -w / 2), (r + .9, -w / 2), (r + .9, w / 2), (r, w / 2)], .2, 56); s = box(9, 14, w + 3, 2).t(r + 5, 0, 0); return join(b, s, bolt(5, 18, 'hex', hs=7).rx(-90).t(r + 5.5, 9, 0))


def gear(n, mod, w, bore=0, b=.4, z=0, pa=.32, holes=None):
    """Spur gear outline with rounded flanks."""
    rp = n * mod / 2; ro, ri = rp + mod, rp - 1.2 * mod; p = []
    for i in range(n):
        a = 2 * pi * i / n; s = 2 * pi / n
        for r, q in ((ri, -.36), (rp, -.25), (ro, -pa * .38), (ro, pa * .38), (rp, .25), (ri, .36)): p.append((r * math.cos(a + q * s), r * math.sin(a + q * s)))
    g = sg.Polygon(p)
    if bore: g = g.difference(circ(bore))
    if holes is not None: g = g.difference(holes)
    return ext(g, w, b, z, 1)


def sprocket(n, pitch, w, bore=0, z=0, holes=None, b=.4):
    rp = pitch / (2 * math.sin(pi / n)); rr = pitch * .32; g = circ(rp + pitch * .26, n=n * 4).difference(ringn(circ(rr, n=16), n, rp))
    if bore: g = g.difference(circ(bore))
    if holes is not None: g = g.difference(holes)
    return ext(g, w, b, z, 1)


def splined(r, L, n, z=0, d=1.2): # external splines
    p = [];
    for i in range(n):
        s = 2 * pi / n
        for q, R in ((-.3, r - d), (-.16, r), (.16, r), (.3, r - d)): p.append((R * math.cos((i + q) * s), R * math.sin((i + q) * s)))
    return ext(sg.Polygon(p), L, .5, z, 1)


def pvrim(r, ribs, ri, w=None, z=0): # poly-V pulley rim: closed ring section with grooves
    w = w or ribs * 3.56 + 5; x0 = z + (w - ribs * 3.56) / 2; p = [(ri, z), (r + 1.2, z), (r + 1.2, x0 - .6)]
    for i in range(ribs): p += [(r - 2.6, x0 + (i + .5) * 3.56 - .5), (r - 2.6, x0 + (i + .5) * 3.56 + .5), (r, x0 + (i + 1) * 3.56 - .35), (r, x0 + (i + 1) * 3.56 + .35)] if i < ribs - 1 else [(r - 2.6, x0 + (i + .5) * 3.56 - .5), (r - 2.6, x0 + (i + .5) * 3.56 + .5)]
    return p + [(r + 1.2, x0 + ribs * 3.56 + .6), (r + 1.2, z + w), (ri, z + w)]


def bearing(od, idd, w, nb=9, seal=True):
    """Deep-groove ball bearing, centred on z=0. Returns outer, inner, balls+cage, seals."""
    ro, ri = od / 2, idd / 2; rm = (ro + ri) / 2; rb = (ro - ri) * .29; h = w / 2; t = (ro - ri) * .24
    def race(R0, R1, s): # race with a ball groove
        g = [(rm + s * rb * math.cos(a), rb * math.sin(a)) for a in np.linspace(-.85, .85, 9)]
        return lathe([(R0, -h), (R1, -h)] + g + [(R1, h), (R0, h)], .25)
    out = race(ro, ro - t, 1); inn = race(ri, ri + t, -1)
    bl = polar(ball(rb * .985, 18), nb, rm); cg = tube(rm + rb * .34, rm - rb * .34, rb * 2.3, -rb * 1.15, .3) - polar(ball(rb * 1.02, 14), nb, rm)
    sl = join([lathe([(ri + t * .95, z), (ro - t * .95, z), (ro - t * .95, z + .9), (ri + t * .95, z + .9)], .2) for z in (-h + .5, h - 1.4)]) if seal else None
    return out, inn, bl, cg, sl


def bellows(r0, r1, L, n, d=4, t=1.6, neck=8): # corrugated rubber boot, thin walled
    o = [(r0, 0), (r0, neck)]
    for i in range(n):
        a = i / max(1, n - 1); r = r0 + (r1 - r0) * a; z0 = neck + (L - 2 * neck) * i / n; p = (L - 2 * neck) / n; o += [(r - d * .3, z0 + p * .15), (r + d, z0 + p * .5), (r - d * .3 + (r1 - r0) / n * .5, z0 + p * .9)]
    o += [(r1, L - neck), (r1, L)]; i_ = [(r - t, z) for r, z in o][::-1]; return lathe(o + i_, .8)


def plug(w=18, h=12, L=20, pins=2, key=True, wall=1.6):
    """Male connector shell opening toward +z, with its blades and lock ramp. Returns (plastic, pins)."""
    r = min(w, h) * .28; s = ext(rect(w, h, r).difference(rect(w - 2 * wall, h - 2 * wall, r * .7)), L, .35, 0) + ext(rect(w, h, r), 3, .3, -1.5)
    if key: s = join(s, box(w * .34, 2.2, 5, .5).t(0, h / 2 + 1, L * .62), box(w * .5, 1.2, L * .7, .3).t(0, h / 2 + .4, L * .35), box(1.4, h * .5, L * .8, .3).t(w / 2 + .5, 0, L * .42), box(1.4, h * .5, L * .8, .3).t(-w / 2 - .5, 0, L * .42))
    st = (w - 2 * wall) / (pins + .3); return s, join([box(min(2.2, st * .45), .8, L * .72, .2).t((i - (pins - 1) / 2) * st, 0, L * .4) for i in range(pins)])


def socket(w=19, h=13, L=24, wires=2, path=None, r=1.1): # harness-side connector with wires
    b = join(ext(rect(w, h, 2), L, .8), ext(rect(w + 2, h + 2, 2), 4, .6, L - 5), box(w * .4, 2.5, L * .7, .6).t(0, h / 2 + 1.6, L * .5), box(w * .5, 1.5, 3, .4).t(0, h / 2 + 2.4, L * .85))
    ws = []
    if path is not None:
        P = np.asarray(path, float)
        for i in range(wires): ws.append(sweep(P + np.array([(i - (wires - 1) / 2) * r * 2.1, 0, 0]), r, 8))
    return b, (join(ws) if ws else None)


_font = {}
def text(s, size=10, depth=.5, z=0, x=0, y=0, bold=True):
    """Raised lettering facing +z, centred on x,y."""
    import bpy
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = depth / 2; c.resolution_u = 3
    if bold: c.offset = size * .012
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); f = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', f)
    bpy.data.objects.remove(o); return weld(M(v, f), 1e-4).t(x, y, z + depth / 2)


# ───────────────────────── castings: distance fields ─────────────────────────
@nb.njit(cache=True, fastmath=True)
def _polysd(px, py, U, W, S):
    n = len(px)
    for a in range(S.shape[0]):
        for b in range(S.shape[1]):
            u, w = U[a], W[b]; d = 1e18; s = 1.0; j = n - 1
            for i in range(n):
                ex, ey = px[j] - px[i], py[j] - py[i]; wx, wy = u - px[i], w - py[i]; L = ex * ex + ey * ey
                t = 0.0 if L < 1e-12 else min(1.0, max(0.0, (wx * ex + wy * ey) / L)); bx, by = wx - ex * t, wy - ey * t; d = min(d, bx * bx + by * by)
                c1, c2, c3 = w >= py[i], w < py[j], ex * wy > ey * wx
                if (c1 and c2 and c3) or (not c1 and not c2 and not c3): s = -s
                j = i
            v = s * math.sqrt(d); S[a, b] = v if v < S[a, b] else S[a, b]


@nb.njit(cache=True, fastmath=True, parallel=True)
def _apply(F, o, h, lo, hi, C, R, kind, q, tab, t0, th, P, PR, k, op):
    """Blend one primitive into the field over the index box lo..hi. op 0 add, 1 cut, 2 keep."""
    for i in nb.prange(lo[0], hi[0]):
        X = o[0] + i * h - C[0]
        for j in range(lo[1], hi[1]):
            Y = o[1] + j * h - C[1]
            for l in range(lo[2], hi[2]):
                Z = o[2] + l * h - C[2]
                x = R[0, 0] * X + R[1, 0] * Y + R[2, 0] * Z; y = R[0, 1] * X + R[1, 1] * Y + R[2, 1] * Z; z = R[0, 2] * X + R[1, 2] * Y + R[2, 2] * Z
                if kind == 0: # rounded box
                    a, b, c = abs(x) - q[0], abs(y) - q[1], abs(z) - q[2]
                    d = math.sqrt(max(a, 0.) ** 2 + max(b, 0.) ** 2 + max(c, 0.) ** 2) + min(max(a, max(b, c)), 0.) - q[3]
                elif kind == 1: # capped cone r0 at z=0, r1 at z=q2, rounded
                    r = math.sqrt(x * x + y * y); L = q[2]; t = min(1., max(0., z / L)); sl = (q[0] - q[1]) / L
                    a = (r - (q[0] + (q[1] - q[0]) * t)) / math.sqrt(1 + sl * sl); b = abs(z - L / 2) - L / 2
                    d = math.sqrt(max(a, 0.) ** 2 + max(b, 0.) ** 2) + min(max(a, b), 0.) - q[3]
                elif kind == 2: # polyline tube
                    d = 1e9
                    for s in range(len(P) - 1):
                        ex, ey, ez = P[s + 1, 0] - P[s, 0], P[s + 1, 1] - P[s, 1], P[s + 1, 2] - P[s, 2]; wx, wy, wz = X - P[s, 0], Y - P[s, 1], Z - P[s, 2]
                        t = min(1., max(0., (wx * ex + wy * ey + wz * ez) / (ex * ex + ey * ey + ez * ez + 1e-12)))
                        dd = math.sqrt((wx - ex * t) ** 2 + (wy - ey * t) ** 2 + (wz - ez * t) ** 2) - (PR[s] + (PR[s + 1] - PR[s]) * t)
                        if dd < d: d = dd
                elif kind == 5: # ellipsoid
                    k0 = math.sqrt((x / q[0]) ** 2 + (y / q[1]) ** 2 + (z / q[2]) ** 2); k1 = math.sqrt((x / q[0] ** 2) ** 2 + (y / q[1] ** 2) ** 2 + (z / q[2] ** 2) ** 2)
                    d = k0 * (k0 - 1) / (k1 + 1e-9) if k0 > 1e-3 else -min(q[0], min(q[1], q[2]))
                else: # 2D table: 3 = extruded, 4 = revolved
                    if kind == 3: u, w = x, y
                    else: u, w = math.sqrt(x * x + y * y), z
                    a = (u - t0[0]) / th; b = (w - t0[1]) / th; na, nb_ = tab.shape
                    ca = min(max(a, 0.), na - 1.001); cb = min(max(b, 0.), nb_ - 1.001); ia, ib = int(ca), int(cb); fa, fb = ca - ia, cb - ib
                    d = (tab[ia, ib] * (1 - fa) + tab[ia + 1, ib] * fa) * (1 - fb) + (tab[ia, ib + 1] * (1 - fa) + tab[ia + 1, ib + 1] * fa) * fb
                    d += math.sqrt((a - ca) ** 2 + (b - cb) ** 2) * th
                    if kind == 3:
                        b = abs(z - q[0]) - q[1]; a = d + q[2]; b = b + q[2]
                        d = math.sqrt(max(a, 0.) ** 2 + max(b, 0.) ** 2) + min(max(a, b), 0.) - q[2]
                    else: d -= q[2]
                f = F[i, j, l]
                if op == 0:
                    if k > 0: e = max(k - abs(f - d), 0.) / k; f = min(f, d) - e * e * k * .25
                    else: f = min(f, d)
                else:
                    if op == 1: d = -d
                    if k > 0: e = max(k - abs(f - d), 0.) / k; f = max(f, d) + e * e * k * .25
                    else: f = max(f, d)
                F[i, j, l] = f


class SDF:
    """Blend primitives into one casting. k is the fillet where a primitive meets what is already there."""
    def __init__(self, h=1.0, k=3): self.h, self.k, self.ops = h, k, []

    def _put(self, kind, C, R, q, lo, hi, k, op, tab=None, t0=None, th=1., P=None, PR=None):
        self.ops.append(dict(kind=kind, C=np.asarray(C, float), R=np.asarray(R, float), q=np.asarray(q, float), lo=np.asarray(lo, float), hi=np.asarray(hi, float), k=self.k if k is None else k, op=op, tab=tab, t0=t0, th=th, P=P, PR=PR)); return self

    @staticmethod
    def _rot(rot):
        m = M(np.eye(3), np.zeros((0, 3)))
        for ax, a in zip('xyz', rot or (0, 0, 0)):
            if a: m = getattr(m, 'r' + ax)(a)
        return m.v.T

    def box(self, c, s, r=2, rot=None, k=None, op=0):
        R = self._rot(rot); e = np.abs(R) @ (np.asarray(s, float) / 2); q = [max(.01, v / 2 - r) for v in s] + [r]; return self._put(0, c, R, q, np.subtract(c, e), np.add(c, e), k, op)

    def cyl(self, a, b, r, r2=None, rnd=1, k=None, op=0):
        a, b = np.asarray(a, float), np.asarray(b, float); r2 = r if r2 is None else r2; R = frame(b - a); L = np.linalg.norm(b - a); e = max(r, r2) * np.sqrt(np.maximum(0, 1 - R[:, 2] ** 2)) + .01
        a_ = a + R[:, 2] * rnd; return self._put(1, a_, R, [max(.01, r - rnd), max(.01, r2 - rnd), max(.02, L - 2 * rnd), rnd], np.minimum(a, b) - e, np.maximum(a, b) + e, k, op)

    def cap(self, pts, r, k=None, op=0):
        P = np.asarray(pts, float); PR = np.broadcast_to(np.asarray(r, float), (len(P),)).copy(); return self._put(2, (0, 0, 0), np.eye(3), [0] * 4, P.min(0) - PR.max(), P.max(0) + PR.max(), k, op, P=P, PR=PR)

    def ball(self, c, r, k=None, op=0):
        r = np.broadcast_to(np.asarray(r, float), (3,)); return self._put(5, c, np.eye(3), [*r, 0], np.subtract(c, r), np.add(c, r), k, op)

    def _tab(self, polys, th):
        polys = polys.geoms if isinstance(polys, sg.MultiPolygon) else [polys]; b = unary_union(list(polys)).bounds; m = 6 * th
        U = np.arange(b[0] - m, b[2] + m, th); W = np.arange(b[1] - m, b[3] + m, th); S = np.full((len(U), len(W)), 1e9)
        for p in polys:
            q = np.array(p.exterior.coords)[:-1]; s = np.full_like(S, 1e9); _polysd(q[:, 0].copy(), q[:, 1].copy(), U, W, s)
            for r in p.interiors: q = np.array(r.coords)[:-1]; t = np.full_like(S, 1e9); _polysd(q[:, 0].copy(), q[:, 1].copy(), U, W, t); s = np.maximum(s, -t)
            S = np.minimum(S, s)
        return S, np.array([U[0], W[0]]), b

    def ext(self, p, z0, z1, rnd=1, axis='z', at=(0, 0, 0), rot=None, k=None, op=0):
        """Extrude a polygon along an axis. axis 'z': (x,y); 'x': (z,y) seen from +x means polygon u=-z; 'y': (x,-z) seen from above."""
        A = {'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}[axis]; R = self._rot(A) if rot is None else self._rot(rot); tab, t0, b = self._tab(p, max(self.h * .6, .25))
        c = np.array([[x, y, z] for x in (b[0], b[2]) for y in (b[1], b[3]) for z in (z0, z1)]) @ R.T + at
        return self._put(3, at, R, [(z0 + z1) / 2, (z1 - z0) / 2, rnd, 0], c.min(0), c.max(0), k, op, tab, t0, max(self.h * .6, .25))

    def rev(self, prof, a=(0, 0, 0), d=(0, 0, 1), rnd=0, k=None, op=0):
        p = sg.Polygon(prof); th = max(self.h * .5, .2); tab, t0, b = self._tab(p, th); R = frame(d); r = max(abs(b[0]), abs(b[2])); e = r * np.sqrt(np.maximum(0, 1 - R[:, 2] ** 2)); p0, p1 = np.asarray(a) + R[:, 2] * b[1], np.asarray(a) + R[:, 2] * b[3]
        return self._put(4, a, R, [0, 0, rnd, 0], np.minimum(p0, p1) - e, np.maximum(p0, p1) + e, k, op, tab, t0, th)

    def cut(self, name, *a, k=None, **kw): return getattr(self, name)(*a, k=0 if k is None else k, op=1, **kw)
    def keep(self, name, *a, k=None, **kw): return getattr(self, name)(*a, k=0 if k is None else k, op=2, **kw)
    def inset(self, t): self.ops.append(dict(op=10, t=t)); return self  # shrink what exists so far
    def shell(self, t): self.ops.append(dict(op=9, t=t)); return self  # hollow what exists so far

    def mesh(self, tris=20000, agg=5):
        from skimage.measure import marching_cubes
        import fast_simplification
        add = [o for o in self.ops if o['op'] == 0]; lo = np.min([o['lo'] for o in add], 0) - 4 * self.h; hi = np.max([o['hi'] for o in add], 0) + 4 * self.h; h = self.h
        n = np.ceil((hi - lo) / h).astype(int) + 1; F = np.full(n, 1e3, np.float32); lo = lo + h * .137  # keep flat faces off the grid planes
        if n.prod() > 9e7: raise ValueError(f'grid {n}')
        nil = np.zeros((2, 2)); nil3 = np.zeros((2, 3)); nil1 = np.zeros(2)
        for o in self.ops:
            if o['op'] == 10: F += o['t']; continue
            if o['op'] == 9: np.maximum(F, -(F + o['t']), out=F); continue
            m = o['k'] + 5 * h if o['op'] == 0 else o['k'] + 5 * h
            a = np.clip(np.floor((o['lo'] - m - lo) / h), 0, n).astype(np.int64); b = np.clip(np.ceil((o['hi'] + m - lo) / h) + 1, 0, n).astype(np.int64)
            if o['op'] == 2: a, b = np.zeros(3, np.int64), n.astype(np.int64)
            _apply(F, lo, h, a, b, o['C'], o['R'], o['kind'], o['q'], o['tab'] if o['tab'] is not None else nil, o['t0'] if o['t0'] is not None else nil1, o['th'], o['P'] if o['P'] is not None else nil3, o['PR'] if o['PR'] is not None else nil1, float(o['k']), o['op'])
        F[0] = F[-1] = F[:, 0] = F[:, -1] = F[:, :, 0] = F[:, :, -1] = np.maximum(1e-3, 1); v, f, _, _ = marching_cubes(F, 0, spacing=(h, h, h)); v = v + lo
        if len(f) > tris: v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int64), target_count=int(tris), agg=agg)
        return weld(M(v, f)).fixed()


# ───────────────────────── output ─────────────────────────
@nb.njit(cache=True)
def _corner(v, f, start, inc, c):
    n = len(f); N = np.zeros((n, 3)); A = np.zeros(n); O = np.zeros((n, 3, 3))
    for t in range(n):
        a, b, d = v[f[t, 0]], v[f[t, 1]], v[f[t, 2]]; e = np.cross(b - a, d - a); l = math.sqrt((e * e).sum()); A[t] = l
        if l > 1e-12: N[t] = e / l
    for t in range(n):
        for i in range(3):
            p = f[t, i]; s = np.zeros(3)
            for q in range(start[p], start[p + 1]):
                u = inc[q]
                if N[t, 0] * N[u, 0] + N[t, 1] * N[u, 1] + N[t, 2] * N[u, 2] > c: s += N[u] * A[u]
            l = math.sqrt((s * s).sum()); O[t, i] = s / l if l > 1e-12 else N[t]
    return O


def finish(m, crease=38):
    """Weld, compute area-weighted normals with sharp creases, split vertices."""
    m = weld(m, 2e-4); n = len(m.v); fl = m.f.ravel(); o = np.argsort(fl, kind='stable'); start = np.zeros(n + 1, np.int64); np.add.at(start, fl + 1, 1); start = np.cumsum(start)
    C = _corner(m.v, m.f, start, o // 3, cos(crease)); q = np.concatenate([fl[:, None], np.round(C.reshape(-1, 3) * 60).astype(np.int64)], 1)
    _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); return m.v[fl[i]], C.reshape(-1, 3)[i], inv.reshape(-1, 3)


_dirs = None
def ao(v, n, tri_v, dist, rays=36, f=None):
    """Cavity darkening per vertex, from the piece's own geometry. Long triangles are sampled along their length,
    so a shaft next to a collar does not turn dark from end to end."""
    global _dirs
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    if _dirs is None or len(_dirs) != rays:
        i = np.arange(rays) + .5; ph = i * pi * (3 - 5 ** .5); r = np.sqrt(i / rays); _dirs = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - r * r)], 1)
    sc = rs.EmbreeScene(); TriangleMesh(sc, tri_v.astype(np.float32))
    def shade(p, n):
        a = np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); X = np.cross(a, n); X /= np.linalg.norm(X, axis=1)[:, None] + 1e-12; Y = np.cross(n, X); hit = np.zeros(len(p)); O = (p + n * dist * .004).astype(np.float32)
        for d in _dirs:
            D = (X * d[0] + Y * d[1] + n * d[2]).astype(np.float32); t = sc.run(O, D, np.full(len(p), dist, np.float32), query='DISTANCE'); hit += np.where(t < dist * .999, 1 - (t / dist) * .5, 0)
        return 1 - hit / rays
    out = shade(v, n)
    if f is not None:
        c = v[f].mean(1); F = f.ravel(); D = np.repeat(c, 3, 0) - v[F]; L = np.linalg.norm(D, axis=1); big = np.zeros(len(v)); np.maximum.at(big, F, L); lim = dist * .12
        sel = np.where(L > lim)[0]
        if len(sel):
            A = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); w = np.repeat(A, 3); acc = np.zeros(len(v)); ww = np.zeros(len(v))
            for t in (.3, .75): s = shade(v[F[sel]] + D[sel] * t, n[F[sel]]); np.add.at(acc, F[sel], s * w[sel]); np.add.at(ww, F[sel], w[sel])
            m = ww > 0; out[m] = out[m] * .25 + acc[m] / ww[m] * .75
    return out


class Part:
    """A close-up: pieces with a name, a note, materials and a take-apart direction."""
    def __init__(self, id): self.id, self.pieces, self.vars, self.view = id, [], [], None
    def variant(self, name): self.vars.append(name); return self

    def add(self, label, mesh, mat='steel', ex=(0, 0, 0), note='', crease=38, open=False):
        """mesh is one mesh/list, or [(mesh, material), ...] for a piece made of several materials."""
        if isinstance(mesh, list) and mesh and isinstance(mesh[0], tuple): pr = [(join(a), b) for a, b in mesh if a is not None and (not isinstance(a, (list, tuple)) or len(a))]
        else: pr = [(join(mesh), mat)]
        self.pieces.append(dict(label=label, prims=pr, ex=[float(x) for x in ex], note=note, v=max(0, len(self.vars) - 1), crease=crease, open=open)); return self
