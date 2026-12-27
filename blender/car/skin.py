"""One smooth outer skin through the measured lines (lines.py), left half, sharp only where the real car has a pressed crease.
Every line becomes mesh edges, so shut lines, lamp outlines and creases are exact. Saves .shots/car/skin.npz."""
import os, sys, time
import numpy as np, scipy.sparse as sp, triangle as tr, igl, robust_laplacian
from pypardiso import spsolve
from lines import L, S, PTS, arc
ROUND = dict(CREASE=.004, LOWC=.006, FLF=.006, FLR=.004, BCREASE=.006, LIDCR=.005, SPOIL=.004, CHEEK=.005)  # pressed creases with a real radius: helper lines this far on each side
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.shots', 'car'); os.makedirs(OUT, exist_ok=True)
CEN, SCL = np.array([0, 1.40, .62]), np.array([.9, 2.25, .62])
def disc(P):  # direction from the middle of the car -> flat disc (equal area about the side axis)
    d = (np.asarray(P) - CEN) / SCL; d = d / np.linalg.norm(d, axis=1)[:, None]; phi = np.arccos(np.clip(d[:, 0], -1, 1)); a = np.arctan2(d[:, 2], d[:, 1]); r = np.sqrt(2) * np.sin(phi / 2); return np.stack([r * np.cos(a), r * np.sin(a)], 1)
CL = ['c_chin', 'c_lip', 'c_grille', 'c_nose', 'c_hood', 'c_cowl', 'c_ws', 'c_roof', 'c_rg', 'c_deck', 'c_lid1', 'c_step', 'c_lid2', 'c_lid3', 'c_bum1', 'c_bum2', 'c_bum3', 'c_val']
RIM = [(k, 1) for k in CL] + [('VALB', -1), ('RBOT', -1), ('ARR', -1), ('SILLB', -1), ('ARF', -1), ('FBOT', -1), ('LIPB', 1)]

def pslg(to2d, step=None):  # all lines as one planar graph, welded where they meet
    V, E, tag = [], [], []; key = {}
    def vid(p, q):
        k = tuple(np.round(q, 7)); near = [key[k]] if k in key else []
        if near: return near[0]
        key[k] = len(V); V.append(p); return key[k]
    for name, P in L.items():
        q = to2d(P); ids = [vid(q[i], P[i]) for i in range(len(P))]
        for a, b in zip(ids, ids[1:]):
            if a != b: E.append((a, b)); tag.append(name)
    return np.array(V), np.array(E), tag, np.array([k for k in key])
def weld2(V, E, tag, P3, eps):  # merge line points closer than eps so no sliver triangles appear
    from scipy.spatial import cKDTree
    t = cKDTree(V); m = np.arange(len(V))
    for a, b in sorted(t.query_pairs(eps)):
        ra, rb = m[a], m[b]
        if ra != rb: m[m == max(ra, rb)] = min(ra, rb)
    E2 = [(m[a], m[b], n) for (a, b), n in zip(E, tag) if m[a] != m[b]]; used = sorted({x for a, b, _ in E2 for x in (a, b)}); ix = {u: i for i, u in enumerate(used)}
    seen, out, tg = {}, [], []
    for a, b, n in E2:
        k = (min(a, b), max(a, b))
        if k in seen: tg[seen[k]].add(n); continue
        seen[k] = len(out); out.append((ix[a], ix[b])); tg.append({n})
    return V[used], np.array(out), tg, P3[used]

def locate(V, F, q):  # barycentric coordinates of 2D points in a 2D mesh
    from trimesh.triangles import closest_point
    import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    A = np.c_[V, np.zeros(len(V))].astype(np.float32); sc = rs.EmbreeScene(); TriangleMesh(sc, A[F]); o = np.c_[q, np.ones(len(q))].astype(np.float32); d = np.tile(np.array([[0, 0, -1]], np.float32), (len(q), 1)); f = sc.run(o, d)
    bad = f < 0
    if bad.any():
        from scipy.spatial import cKDTree
        f[bad] = cKDTree(V[F].mean(1)).query(q[bad])[1]
    a, b, c = V[F[f, 0]], V[F[f, 1]], V[F[f, 2]]; v0, v1, v2 = b - a, c - a, q - a; D = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / D; w = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / D
    return f, np.stack([1 - u - w, u, w], 1)

def tri(V, E, area, quality=28):
    r = tr.triangulate(dict(vertices=V, segments=E, segment_markers=np.arange(2, 2 + len(E))[:, None], holes=np.array([[9., 9.]])), f'pq{quality}a{area:.9f}eYY' if False else f'pq{quality}a{area:.9f}e')
    return r['vertices'], r['triangles'], r['edges'], r['edge_markers'].ravel()

SLIDE = ('REF_up', 'REF_lo', 'SPLIT_l', 'DF', 'DR', 'BUMPQ', 'LID_a', 'LID_b', 'LID_c', 'LID_d', 'ROOFD', 'GLF', 'GLR', 'GLQ', 'TWQ', 'TWL')  # gaps and outlines: they mark the surface but do not shape it
def solve(X, F, sharp, P, W, slide=None, bend=1., fair=1., rounds=3, log=True):
    """Least squares: bending + change of bending, plus pinned coordinates with their own accuracy (W = 1/sigma)."""
    n = len(X); mid = np.abs(X[:, 0]) < 1e-9; P0 = P.copy()
    # mirrored copy welded on the middle line
    mir = np.arange(n) + n; mir[mid] = np.arange(n)[mid]; used = np.unique(np.r_[np.arange(n), mir]); ren = -np.ones(2 * n, int); ren[used] = np.arange(len(used)); FF = np.concatenate([F, ren[mir[F]][:, ::-1]]); N = len(used); src = used % n; sgn = np.where(used >= n, -1., 1.)
    Ty = sp.csr_matrix((np.ones(N), (np.arange(N), src)), shape=(N, n)); Tx = sp.csr_matrix((np.where(mid[src], 0, sgn), (np.arange(N), src)), shape=(N, n))
    bnd = np.zeros(N, bool); e = np.sort(np.concatenate([FF[:, [0, 1]], FF[:, [1, 2]], FF[:, [2, 0]]]), 1); ue, cnt = np.unique(e, axis=0, return_counts=True); bnd[ue[cnt == 1].ravel()] = True
    soft = np.where(bnd, 0, 1 - sharp[src]); keep = sp.diags(soft); ft = (soft > .5)[FF].all(1)
    for it in range(rounds):
        XX = np.stack([Tx @ X[:, 0], Ty @ X[:, 1], Ty @ X[:, 2]], 1); C, M = robust_laplacian.mesh_laplacian(XX, FF, mollify_factor=1e-4); C = -C.tocsr(); M = np.maximum(M.diagonal(), 1e-7)
        H = keep @ sp.diags(1 / M) @ C; sub = FF[ft]; us, inv = np.unique(sub, return_inverse=True); K, _ = robust_laplacian.mesh_laplacian(XX[us], inv.reshape(-1, 3), mollify_factor=1e-4); K = K.tocoo(); K = sp.csr_matrix((K.data, (us[K.row], us[K.col])), shape=(N, N))
        Q = (H.T @ sp.diags(M * bend) @ H + fair * H.T @ K @ H)
        if slide is not None and it:
            n_ = igl.per_vertex_normals(XX, FF)[:n]; d_ = ((X - P0) * n_).sum(1)[:, None] * n_; P = np.where(slide[:, None], P0 + d_, P0)
        Y = X.copy()
        for ax, T in ((0, Tx), (1, Ty), (2, Ty)):
            A = (T.T @ Q @ T).tocsr(); w = W[:, ax] ** 2; A = A + sp.diags(w + 1e-9); b = w * P[:, ax] + 1e-9 * X[:, ax]; Y[:, ax] = spsolve(A.tocsr(), b)
        Y[mid, 0] = 0; d = np.abs(Y - X).max(); X = Y
        if log: print('   round', it, 'moved', round(d * 1000, 2), 'mm', flush=True)
    return X

FREE = dict(CREASE=(1, 0), LOWC=(1, 1), FLF=(1, 1), FLR=(1, 0), BCREASE=(1, 0), CHEEK=(0, 1))
def fade(name, p, reach=.10):  # a crease that ends in the middle of a panel runs out softly
    s = np.ones(len(p)); a, b = FREE.get(name, (0, 0)); q = L[name]
    for on_, e in ((a, q[0]), (b, q[-1])):
        if on_: t = np.clip(np.linalg.norm(p - e, axis=1) / (reach if name != 'LOWC' else .25), 0, 1); s = np.minimum(s, t * t * (3 - 2 * t))
    return s
def build(size=.012, log=True):
    t0 = time.time(); V, E, tag, P3 = pslg(disc); V, E, tag, P3 = weld2(V, E, tag, P3, 6e-5)
    # 1. coarse skin in the disc
    v, f, e, m = tri(V, E, 2.5e-4, 20); n0 = len(V); X = np.zeros((len(v), 3)); d = np.linalg.norm((P3 - CEN) / SCL, axis=1)
    def undisc(q): r = np.linalg.norm(q, axis=1); phi = 2 * np.arcsin(np.clip(r / np.sqrt(2), 0, 1)); a = np.arctan2(q[:, 1], q[:, 0]); return np.stack([np.cos(phi), np.sin(phi) * np.cos(a), np.sin(phi) * np.sin(a)], 1)
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    rad = LinearNDInterpolator(V, d)(v); nn = NearestNDInterpolator(V, d)(v); rad = np.where(np.isnan(rad), nn, rad); X = undisc(v) * rad[:, None] * SCL + CEN; X[:n0] = P3; X[np.abs(X[:, 0]) < 2e-3, 0] = np.abs(X[np.abs(X[:, 0]) < 2e-3, 0])
    # 2. flatten it with little stretch, then mesh again evenly
    f = f.astype(np.int64); b = igl.boundary_loop(f); a3 = np.linalg.norm(np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]), axis=1).sum() / 2; a2 = np.abs((v[f[:, 1], 0] - v[f[:, 0], 0]) * (v[f[:, 2], 1] - v[f[:, 0], 1]) - (v[f[:, 1], 1] - v[f[:, 0], 1]) * (v[f[:, 2], 0] - v[f[:, 0], 0])).sum() / 2
    U = np.asfortranarray(v * np.sqrt(a3 / a2)); fo = lambda a, t: np.asfortranarray(np.asarray(a, t))
    data = igl.slim_precompute(fo(X, float), fo(f, np.int32), U, igl.MappingEnergyType.SYMMETRIC_DIRICHLET, np.zeros(0, np.int32), fo(np.zeros((0, 2)), float), 0.); U = np.array(igl.slim_solve(data, 40))
    if log: print('flat', round(time.time() - t0, 1), 's', len(v), 'area', round(a3, 3)); 
    J = []
    e1 = X[f[:, 1]] - X[f[:, 0]]; e2_ = X[f[:, 2]] - X[f[:, 0]]; l1 = np.linalg.norm(e1, axis=1); ax = e1 / l1[:, None]; px = (e2_ * ax).sum(1); py = np.linalg.norm(e2_ - px[:, None] * ax, axis=1); G = np.zeros((len(f), 2, 2)); G[:, 0, 0] = l1; G[:, 0, 1] = px; G[:, 1, 1] = np.maximum(py, 1e-9); Uu = np.stack([U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]]], 2); sv = np.linalg.svd(Uu @ np.linalg.inv(G), compute_uv=False)
    if log: print('stretch 1/50/99%', np.percentile(sv[:, 1], [.1, 1, 50]).round(2), np.percentile(sv[:, 0], [50, 99, 99.9]).round(2), 'flips', int((np.linalg.det(Uu) < 0).sum()))
    if os.environ.get('DBG'):
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; g, ax_ = plt.subplots(1, 2, figsize=(20, 11))
        for q_, a_ in ((v, ax_[0]), (U, ax_[1])):
            a_.triplot(q_[:, 0], q_[:, 1], f, lw=.15); 
            for (i_, j_), t_ in zip(E, tag): a_.plot(q_[[i_, j_], 0], q_[[i_, j_], 1], 'r', lw=.8)
            a_.set_aspect('equal')
        g.tight_layout(); g.savefig('/tmp/w/flat.png', dpi=80)
    U2 = U[:n0]; tg = [next(iter(t)) if len(t) == 1 else tuple(t) for t in tag]
    # helper lines beside the pressed creases
    U3, E3, X3, T3 = [U2], [E], [P3], list(tg); base = len(U2)
    for name, off in ROUND.items():
        P = L[name]; P = P[(fade(name, P) > .15)]; fi, bc = locate(v, f, disc(P)); q = (U[f[fi]] * bc[..., None]).sum(1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        for sd in (1, -1):
            c = q + nrm * off * sd; lo_ = 1 if name not in ('SPOIL', 'LIDCR') else 2; c = c[lo_:len(c) - 1]; U3.append(c); X3.append(np.full((len(c), 3), np.nan)); E3.append(np.stack([np.arange(len(c) - 1), np.arange(1, len(c))], 1) + base); T3 += ['r_' + name] * (len(c) - 1); base += len(c)
    W2, E2, tag2, Q3 = weld2(np.concatenate(U3), np.concatenate(E3), T3, np.concatenate(X3), size * .12)
    v2, f2, e2, m2 = tri(W2, E2, size ** 2 * .5, 28); n1 = len(W2)
    fi, bc = locate(U, f, v2); X2 = (X[f[fi]] * bc[..., None]).sum(1); known = ~np.isnan(Q3[:, 0]); X2[np.where(known)[0]] = Q3[known]
    f2 = f2.astype(np.int64)
    # who is on which line
    on = {}; sharp = np.zeros(len(v2))
    for (a, b), mk in zip(e2, m2):
        if mk >= 2:
            for t in tag2[mk - 2]:
                for name in (t if isinstance(t, tuple) else (t,)): on.setdefault(name, set()).update((int(a), int(b)))
    P = X2.copy(); Wt = np.zeros((len(v2), 3))
    for name, ids in on.items():
        if name.startswith('r_') or name in ('WSF', 'RGF'): continue
        ids = np.array(sorted(ids)); q = L[name]; s = np.array(S[name][1]) / 1000
        from scipy.spatial import cKDTree
        a, b = q[:-1], q[1:]; ab = b - a; t = np.clip(((X2[ids][:, None] - a) * ab).sum(2) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1); c = a + t[..., None] * ab; k = ((X2[ids][:, None] - c) ** 2).sum(2).argmin(1); c = c[np.arange(len(ids)), k]
        w = np.sqrt(size) / s; new = Wt[ids].max(1) < w.max(); P[ids[new]] = c[new]; Wt[ids] = np.maximum(Wt[ids], w); sharp[ids] = np.maximum(sharp[ids], fade(name, X2[ids]) if S[name][0] else 0)
    for name in CL: ids = np.array(sorted(on[name])); X2[ids, 0] = 0; P[ids, 0] = 0
    fp, bp = None, None
    q = np.array(PTS); r = disc(q[:, :3]); fi, bc = locate(v, f, r); qu = (U[f[fi]] * bc[..., None]).sum(1); from scipy.spatial import cKDTree; ids = cKDTree(v2).query(qu)[1]
    for i, p in zip(ids, q): P[i] = p[:3]; Wt[i] = np.maximum(Wt[i], np.sqrt(.15) / (p[3] / 1000) * (np.array([1, .05, .05]) if p[0] > .7 else np.array([.05, .05, 1])))
    slide = np.zeros(len(v2), bool)
    for nme in SLIDE: slide[sorted(on[nme])] = True
    for nme, ids in on.items():
        if nme not in SLIDE and not nme.startswith('r_') and nme not in ('MIDL', 'LOWV', 'RIDGE', 'WSF', 'RGF'): slide[sorted(ids)] = False
    if log: print('mesh', len(v2), 'points', len(f2), 'triangles', round(time.time() - t0, 1), 's', 'sharp', sharp.sum())
    return dict(v=v2, f=f2, X=X2, P=P, W=Wt, sharp=sharp, slide=slide, on=on, e=e2, m=m2, tag=tag2)
def corner_normals(k, soft=.0):  # one normal per triangle corner, not blended across the sharp lines
    X, F = k['X'], k['f']; n = len(X); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    se = {(min(a, b), max(a, b)) for (a, b), m in zip(k['e'].tolist(), k['m']) if m >= 2 and any(x in S and S[x][0] and x not in ROUND for t in k['tag'][m - 2] for x in (t if isinstance(t, tuple) else (t,)))}
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); fi = np.tile(np.arange(len(F)), 3); key = np.sort(E, 1); o = np.lexsort((key[:, 1], key[:, 0])); key, fi = key[o], fi[o]; pair = (key[1:] == key[:-1]).all(1); a, b, ed = fi[:-1][pair], fi[1:][pair], key[1:][pair]
    ok = np.array([tuple(x) not in se for x in ed.tolist()]); a, b, ed = a[ok], b[ok], ed[ok]
    cid = {}; corner = lambda f, v: f * 3 + (F[f] == v[:, None]).argmax(1)
    r = np.concatenate([corner(a, ed[:, 0]), corner(a, ed[:, 1])]); c = np.concatenate([corner(b, ed[:, 0]), corner(b, ed[:, 1])]); from scipy.sparse.csgraph import connected_components
    m, lab = connected_components(sp.coo_matrix((np.ones(len(r)), (r, c)), shape=(3 * len(F),) * 2), directed=False)
    P = X[F]; ang = np.stack([np.arccos(np.clip(((P[:, (i + 1) % 3] - P[:, i]) * (P[:, (i + 2) % 3] - P[:, i])).sum(1) / (np.linalg.norm(P[:, (i + 1) % 3] - P[:, i], axis=1) * np.linalg.norm(P[:, (i + 2) % 3] - P[:, i], axis=1) + 1e-15), -1, 1)) for i in range(3)], 1).ravel()
    u = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15); G = np.zeros((m, 3)); w = np.repeat(u, 3, 0) * ang[:, None]
    for i in range(3): G[:, i] = np.bincount(lab, w[:, i], m)
    mid = np.zeros(m, bool); mid[lab[np.abs(X[F.ravel(), 0]) < 1e-9]] = True; G[mid, 0] = 0
    G /= np.linalg.norm(G, axis=1)[:, None] + 1e-15; return G[lab].reshape(-1, 3, 3)
if __name__ == '__main__':
    import pickle
    k = build(float(sys.argv[1]) if len(sys.argv) > 1 else .012)
    X = solve(k['X'], k['f'], k['sharp'], k['P'], k['W'], k['slide'], bend=float(os.environ.get('BEND', 1)), fair=float(os.environ.get('FAIR', .004)), rounds=7)
    # round the pressed creases: pull the ridge onto the chord between its two helper lines
    nb = [set() for _ in X]
    for a, b, c in k['f'].tolist(): nb[a] |= {b, c}; nb[b] |= {a, c}; nb[c] |= {a, b}
    Z = X.copy()
    for name in ROUND:
        on = k['on'][name]
        for i in on:
            q = [j for j in nb[i] if j not in on]
            if len(q) > 1 and k['sharp'][i] > 0: Z[i] = X[i] + .5 * k['sharp'][i] * (X[q].mean(0) - X[i] - ((X[q].mean(0) - X[i]) @ (t := (X[max(nb[i] & on, default=i)] - X[min(nb[i] & on, default=i)]) / (np.linalg.norm(X[max(nb[i] & on, default=i)] - X[min(nb[i] & on, default=i)]) + 1e-9))) * t)
    X = Z; X[np.abs(k['X'][:, 0]) < 1e-9, 0] = 0
    k['X'] = X; print('line error mm', {n: round(float(np.median(np.linalg.norm((X - k['P'])[list(i)], axis=1)) * 1000), 1) for n, i in k['on'].items() if np.median(np.linalg.norm((X - k['P'])[list(i)], axis=1)) > .0025}); pickle.dump(k, open(os.path.join(OUT, 'skin.pkl'), 'wb'))
