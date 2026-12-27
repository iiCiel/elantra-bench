"""Small mesh kit for the car (metres). A Mesh is points, triangles and one normal per triangle corner."""
import numpy as np, triangle as tr
from scipy.spatial import cKDTree
unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-15)
class Mesh:
    def __init__(s, v, f, n=None, crease=35): s.v = np.asarray(v, float); s.f = np.asarray(f, int).reshape(-1, 3); s.n = normals(s.v, s.f, crease) if n is None else np.asarray(n, float)
    def moved(s, d): return Mesh(s.v + np.asarray(d), s.f, s.n)
    def turned(s, R, d=(0, 0, 0)): R = np.asarray(R); return Mesh(s.v @ R.T + np.asarray(d), s.f, s.n @ R.T)
    def mirror(s): return Mesh(s.v * (-1, 1, 1), s.f[:, ::-1], s.n[:, ::-1] * (-1, 1, 1))
    def flip(s): return Mesh(s.v, s.f[:, ::-1], -s.n[:, ::-1])
def join(*ms):
    ms = [m for m in ms if m is not None and len(m.f)]; o = np.cumsum([0] + [len(m.v) for m in ms[:-1]]); return Mesh(np.concatenate([m.v for m in ms]), np.concatenate([m.f + k for m, k in zip(ms, o)]), np.concatenate([m.n for m in ms]))
def normals(v, f, crease=35):  # smooth, but split where faces meet at more than `crease` degrees
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); u = unit(fn); key = np.round(v, 6); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel()[f]; c = np.cos(np.radians(crease)); out = np.repeat(u[:, None], 3, 1).copy()
    o = np.argsort(w.ravel(), kind='stable'); vs = w.ravel()[o]; st = np.r_[0, np.flatnonzero(np.diff(vs)) + 1, len(vs)]; fi, ci = o // 3, o % 3
    for a, b in zip(st[:-1], st[1:]):
        if b - a < 2: continue
        g = fi[a:b]; U = u[g]; W = fn[g]; m = (U @ U.T) >= c; out[g, ci[a:b]] = unit(m @ W)
    return out
def grid(P, close_u=False, close_v=False, crease=35, n=None):  # surface through a net of points
    P = np.asarray(P, float); a, b = P.shape[:2]; i = np.arange(a if close_u else a - 1); j = np.arange(b if close_v else b - 1); I, J = np.meshgrid(i, j, indexing='ij'); I, J = I.ravel(), J.ravel(); q = lambda x, y: (x % a) * b + y % b
    f = np.concatenate([np.stack([q(I, J), q(I + 1, J), q(I + 1, J + 1)], 1), np.stack([q(I, J), q(I + 1, J + 1), q(I, J + 1)], 1)]); v = P.reshape(-1, 3); e = v[f]; ok = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) > 1e-12; return Mesh(v, f[ok], None, crease)
def lathe(prof, seg=48, axis=(1, 0, 0), at=(0, 0, 0), crease=35):  # profile (along axis, radius)
    ax = unit(np.array(axis, float)); h = np.array([0, 0, 1.]) if abs(ax[2]) < .9 else np.array([1., 0, 0]); e1 = unit(np.cross(h, ax)); e2 = np.cross(ax, e1); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); p = np.array(prof, float)
    return grid(np.array(at) + p[None, :, :1] * ax + p[None, :, 1:] * (np.cos(a)[:, None, None] * e1 + np.sin(a)[:, None, None] * e2), close_u=True, crease=crease)
def tube(P, r, seg=8, closed=False, caps=True):
    P = np.asarray(P, float); t = unit(np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)); h = np.array([0, 0, 1.]); e1 = np.zeros_like(P); u = unit(np.cross(t[0], h if abs(t[0][2]) < .9 else np.array([1., 0, 0])))
    for i in range(len(P)): u = unit(u - t[i] * (u @ t[i])); e1[i] = u
    e2 = np.cross(t, e1); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); r = np.broadcast_to(r, len(P)); G = P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * e1[:, None] + np.sin(a)[None, :, None] * e2[:, None]); m = grid(G[:, ::-1], close_u=closed, close_v=True, crease=60)
    if caps and not closed:
        for k, s in ((0, 1), (-1, -1)): c = np.concatenate([[P[k]], G[k]]); f = np.stack([np.zeros(seg, int), 1 + np.arange(seg), 1 + (np.arange(seg) + 1) % seg], 1); m = join(m, Mesh(c, f if s > 0 else f[:, ::-1]))
    return m
def sweep(P, section, up, crease=30, caps=True):  # section (side, up) carried along P; up: one direction per point or one for all
    P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); up = np.broadcast_to(np.asarray(up, float), P.shape); s = unit(np.cross(t, up)); w = np.cross(s, t); q = np.asarray(section, float); q = np.broadcast_to(q, (len(P),) + q.shape[-2:]); G = P[:, None] + q[..., :1] * s[:, None] + q[..., 1:] * w[:, None]; m = grid(G, close_v=True, crease=crease)
    if caps:
        for k in (0, -1): c = flat(G[k]); c = c if (c.n.reshape(-1, 3).mean(0) @ t[k]) * (1 if k else -1) > 0 else c.flip(); m = join(m, c)
    return m
def flat(poly):  # fill one closed outline
    poly = np.asarray(poly, float); c = poly.mean(0); _, _, vt = np.linalg.svd(poly - c); q = (poly - c) @ vt.T; n = len(q); r = tr.triangulate(dict(vertices=q[:, :2], segments=np.stack([np.arange(n), (np.arange(n) + 1) % n], 1)), 'p'); v = r['vertices']; z = np.zeros(len(v)); z[:n] = q[:, 2]; return Mesh(np.c_[v, z] @ vt + c, r['triangles'])
def fill(poly, step, depth=None):  # outline filled with even triangles; depth(q2d, dist to the edge) lifts it along its own normal
    poly = np.asarray(poly, float); poly = poly[:-1] if np.allclose(poly[0], poly[-1]) else poly; P = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / step) + 1))[:-1] for a, b in zip(poly, np.roll(poly, -1, 0))]); c = P.mean(0); _, _, vt = np.linalg.svd(P - c); q = (P - c) @ vt.T; n = len(q)
    r = tr.triangulate(dict(vertices=q[:, :2], segments=np.stack([np.arange(n), (np.arange(n) + 1) % n], 1)), 'pq28a%.12f' % (step * step * .5)); v = r['vertices']; w = 1 / (((v[:, None] - q[None, :, :2]) ** 2).sum(2) + 1e-12); z = (w * q[:, 2]).sum(1) / w.sum(1); d = cKDTree(q[:, :2]).query(v)[0]
    if depth is not None: z = z + depth(v, d)
    m = Mesh(np.c_[v, z] @ vt + c, r['triangles']); return m
def rbox(size, r=.002, seg=2):  # box with rounded edges
    h = np.array(size) / 2; r = min(r, *(h * .99)); k = np.r_[-1, np.linspace(-1, 1, 2)]; import itertools
    n = 2 * seg + 2; t = np.linspace(-1, 1, n); V, F = [], []
    for ax in range(3):
        for sg in (-1, 1):
            u, v = np.meshgrid(np.r_[np.linspace(-1, -.0001, seg + 1), np.linspace(.0001, 1, seg + 1)], np.r_[np.linspace(-1, -.0001, seg + 1), np.linspace(.0001, 1, seg + 1)], indexing='ij'); c = np.zeros(u.shape + (3,)); c[..., ax] = sg; c[..., (ax + 1) % 3] = u; c[..., (ax + 2) % 3] = v
            core = np.sign(c) * (h - r); core[..., ax] = sg * (h - r)[ax]; d = c.copy(); d[..., (ax + 1) % 3] = np.where(np.abs(u) < .001, 0, np.sign(u) * np.tan(np.abs(u) * np.pi / 4)); d[..., (ax + 2) % 3] = np.where(np.abs(v) < .001, 0, np.sign(v) * np.tan(np.abs(v) * np.pi / 4)); p = core + unit(d) * r
            m = grid(p); F.append((m.f if sg > 0 else m.f[:, ::-1]) + sum(len(x) for x in V)); V.append(m.v)
    return Mesh(np.concatenate(V), np.concatenate(F), None, 50)
def basis(z, up=(0, 0, 1)): z = unit(np.array(z, float)); x = unit(np.cross(up, z)); return np.stack([x, np.cross(z, x), z], 1)
def slim(m, target, bend=2.2):
    """Fewer triangles. Outline and sharp lines stay point for point; normals are read off the original surface."""
    import pyfqmr, igl
    if len(m.f) <= target: return m
    d_ = np.minimum(np.minimum((m.n[:, 0] * m.n[:, 1]).sum(1), (m.n[:, 1] * m.n[:, 2]).sum(1)), (m.n[:, 2] * m.n[:, 0]).sum(1)); hot = np.zeros(m.f.max() + 1, bool); hot[m.f[d_ < np.cos(np.radians(bend))]] = True; hold = hot[m.f].any(1); hot[m.f[hold]] = True; hold = hot[m.f].any(1)  # rounded edges and tight folds keep every triangle
    if hold.any() and not hold.all(): return join(Mesh(m.v, m.f[hold], m.n[hold]), slim(Mesh(m.v, m.f[~hold], m.n[~hold]), max(target - hold.sum(), int((~hold).sum() * .12)), 400))
    key = np.c_[np.round(m.v[m.f.ravel()], 7), np.round(m.n.reshape(-1, 3), 2)]; _, i0, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); f0 = inv.reshape(-1, 3); u = m.v[m.f.ravel()][i0]; un = m.n.reshape(-1, 3)[i0]
    s = pyfqmr.Simplify(); s.setMesh(u, f0); s.simplify_mesh(target_count=int(target), aggressiveness=2, preserve_border=True, verbose=False); v, f, _ = s.getMesh(); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    _, I, C = igl.point_mesh_squared_distance(v.astype(float), u.astype(float), f0.astype(np.int64)); a, b, c = (u[f0[I, q]] for q in range(3)); ar = np.cross(b - a, c - a); d = (ar * ar).sum(1) + 1e-30; w = np.stack([(np.cross(b - C, c - C) * ar).sum(1) / d, (np.cross(c - C, a - C) * ar).sum(1) / d, (np.cross(a - C, b - C) * ar).sum(1) / d], 1); vn = unit((un[f0[I]] * w[..., None]).sum(1)); n = vn[f]
    fn = unit(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); T = cKDTree(u); dd, ii = T.query(v[f], k=6, distance_upper_bound=1e-6); un_ = np.vstack([un, [[0, 0, 0]]]); cand = un_[np.minimum(ii, len(un))]; sc = np.where(np.isfinite(dd), (cand * fn[:, None, None]).sum(-1), -9); best = sc.argmax(-1); on = np.isfinite(dd).any(-1); pick = np.take_along_axis(cand, best[..., None, None], 2)[:, :, 0]; n = np.where(on[..., None], pick, n); return Mesh(v, f, unit(n))
