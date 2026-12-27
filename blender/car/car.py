"""Builds the whole outside of the car from the measured skin. Left half is modelled, the right is mirrored.
NODE[name] = list of (material, Mesh). Names and materials are the ones bench.html expects (loadBodyGLB)."""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
from shapes import *
from panels import load, label, corner_normals
from lines import L, D, FUEL, resample, spline, smooth, near, arc
K = load(); LAB, NAMES, _ = label(K); X, F = K['X'], K['f']; CN = corner_normals(K); ID = {n: l for l, n in NAMES.items()}
if CN[LAB == ID['roof']][:, 0, 2].mean() < 0: F = F[:, ::-1]; CN = -CN[:, ::-1]
NODE = {}
def put(node, mat, *ms, both=False):
    for m in ms:
        NODE.setdefault(node, []).append((mat, m))
        if both: NODE[node].append((mat, m.mirror()))
def lr(node, mat, *ms):  # left part and its mirrored twin on the right
    for m in ms: put(node + 'L', mat, m); put(node + 'R', mat, m.mirror())

# ── the skin as a height map to lay things on ──
class Skin:
    def __init__(s, X, F, CN): s.F, s.CN = F, CN; s.sc = rs.EmbreeScene(); TriangleMesh(s.sc, X[F].astype(np.float32))
    def hit(s, o, d):
        o = np.atleast_2d(np.asarray(o, float)); d = np.broadcast_to(unit(np.asarray(d, float)), o.shape); r = s.sc.run(o.astype(np.float32), d.astype(np.float32), output=1); i = r['primID']; u, v = r['u'][:, None], r['v'][:, None]; n = unit(s.CN[i, 0] * (1 - u - v) + s.CN[i, 1] * u + s.CN[i, 2] * v); return o + d * r['tfar'][:, None], n, i >= 0
# glass is one clean curve per pane: fit it over the pane and its black border, then leave the edge where it was
def pane(names, ax, deg, even, blend=.05):
    f = F[np.isin(LAB, [ID[n] for n in names])]; u = np.unique(f); P = X[u]; o = [i for i in range(3) if i != ax]; c0 = P[:, o].mean(0) * ((not even), 1); s0 = np.abs(P[:, o] - c0).max(0); q = (P[:, o] - c0) / s0; T_ = [(i, j) for i in range(deg + 1) for j in range(deg + 1) if i + j <= deg and not (even and i % 2)]; A_ = np.stack([q[:, 0] ** i * q[:, 1] ** j for i, j in T_], 1); fit = A_ @ np.linalg.lstsq(A_, P[:, ax], rcond=None)[0]; e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); k, n = np.unique(e, axis=0, return_counts=True); b = np.unique(k[n == 1]); b = b[np.abs(X[b, 0]) > 1e-6]; d = cKDTree(X[b]).query(P)[0]; w = np.clip(d / blend, 0, 1); w = w * w * (3 - 2 * w); r = fit - P[:, ax]; print('pane', names, 'fit moves the surface by %.1f mm rms, %.1f mm at most' % (1e3 * (r * r).mean() ** .5, 1e3 * abs(r).max())); X[u, ax] += r * w; return f
Fg = [pane(('ws', 'wsB'), 2, 4, True), pane(('rg', 'rgB'), 2, 4, True), pane(('glF', 'frF'), 0, 3, False, .02), pane(('glR', 'glQ', 'frR'), 0, 3, False, .02)]
for f_ in Fg:
    k_ = {tuple(t) for t in f_.tolist()}; w_ = np.array([tuple(t) in k_ for t in F.tolist()]); CN[w_] = normals(X, F[w_], 40)
SK = Skin(X, F, CN)
VN = np.zeros_like(X); np.add.at(VN, F.ravel(), CN.reshape(-1, 3)); VN = unit(VN); TREE = cKDTree(X)
def nrm(P): return VN[TREE.query(P)[1]]
def side(y, z): p, n, ok = SK.hit(np.stack([np.full(np.size(y), 3.), np.ravel(y), np.ravel(z)], 1), (-1, 0, 0)); return p, n
def frontal(x, z): p, n, ok = SK.hit(np.stack([np.ravel(x), np.full(np.size(x), -4.), np.ravel(z)], 1), (0, 1, 0)); return p, n
def back(x, z): p, n, ok = SK.hit(np.stack([np.abs(np.ravel(x)), np.full(np.size(x), 6.), np.ravel(z)], 1), (0, -1, 0)); p[:, 0] = np.ravel(x); n = n * np.stack([np.where(np.ravel(x) < 0, -1, 1), np.ones(np.size(x)), np.ones(np.size(x))], 1); return p, n
def top(x, y): p, n, ok = SK.hit(np.stack([np.ravel(x), np.ravel(y), np.full(np.size(x), 4.)], 1), (0, 0, -1)); return p, n

def finer(X, F, CN, LAB, VN, sel):  # halve every edge whose two ends are selected, neighbours stay joined
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel().reshape(3, -1).T; m = sel[u].all(1); idx = np.full(len(u), -1); idx[m] = len(X) + np.arange(m.sum()); A, B = X[u[m, 0]], X[u[m, 1]]; na, nb = VN[u[m, 0]], VN[u[m, 1]]; M = (A + B) / 2; M = M + .25 * (na * ((A - M) * na).sum(1)[:, None] + nb * ((B - M) * nb).sum(1)[:, None]); X2 = np.r_[X, M]; VN2 = np.r_[VN, unit(na + nb)]; f2, c2, l2 = [], [], []
    for q in np.flatnonzero((idx[inv] >= 0).any(1)):
        a, b, c = F[q]; na_, nb_, nc_ = CN[q]; ab, bc, ca = idx[inv[q]]; P = [(a, na_)] + ([(ab, unit(na_ + nb_))] if ab >= 0 else []) + [(b, nb_)] + ([(bc, unit(nb_ + nc_))] if bc >= 0 else []) + [(c, nc_)] + ([(ca, unit(nc_ + na_))] if ca >= 0 else [])
        if len(P) == 6: T = [(0, 1, 5), (1, 2, 3), (3, 4, 5), (1, 3, 5)]
        elif len(P) == 4: k = [i for i, p in enumerate(P) if p[0] >= len(X)][0]; T = [(k, (k + 1) % 4, (k + 2) % 4), (k, (k + 2) % 4, (k + 3) % 4)]
        else: k = [i for i, p in enumerate(P) if p[0] < len(X) and P[i - 1][0] >= len(X) and P[(i + 1) % 5][0] >= len(X)][0]; T = [(k, (k + 1) % 5, (k + 4) % 5), ((k + 1) % 5, (k + 2) % 5, (k + 4) % 5), ((k + 2) % 5, (k + 3) % 5, (k + 4) % 5)]
        for t in T: f2.append([P[i][0] for i in t]); c2.append([P[i][1] for i in t]); l2.append(LAB[q])
    keep = ~(idx[inv] >= 0).any(1); return X2, np.r_[F[keep], np.array(f2)], np.r_[CN[keep], np.array(c2)], np.r_[LAB[keep], np.array(l2)], VN2
# reflections: average the normals along each crease (never across it) and over the open panels, so the mesh does not show in the paint
from skin import ROUND
def calm():
    T = cKDTree(X); C = X[F].reshape(-1, 3); vi = F.ravel(); N0 = CN.reshape(-1, 3).copy(); allp = np.concatenate([resample(L[n], .004) for n in L if n in S_ALL]); dl = cKDTree(allp).query(X)[0]
    free = dl > .016; idx = np.flatnonzero(free); t = cKDTree(X[idx]); nb = t.query_ball_point(X[idx], .024); V0 = VN.copy(); out = V0.copy()
    for i, q in zip(idx, nb): q = idx[q]; q = q[(V0[q] @ V0[i]) > .94]; w = np.exp(-((X[q] - X[i]) ** 2).sum(1) / (2 * .010 ** 2)); out[i] = (w[:, None] * V0[q]).sum(0)
    out = unit(out); out[np.abs(X[:, 0]) < 1e-9, 0] = 0; out = unit(out); m = free[vi]; N0[m] = out[vi[m]]
    for n in ROUND:
        if n not in L: continue
        P = resample(L[n], .002); tp = cKDTree(P); d, k = tp.query(X); near_ = np.flatnonzero((d < .030) & (k > 0) & (k < len(P) - 1)); tg = unit(np.gradient(P, axis=0)); s = arc(P)[k]; sd = (np.cross(tg[k], VN) * (X - P[k])).sum(1); c_ = np.flatnonzero(np.isin(vi, near_)); u, inv = np.unique(np.c_[vi[c_], np.round(N0[c_], 3)], axis=0, return_inverse=True); inv = inv.ravel(); ui = u[:, 0].astype(int); un = np.zeros((len(u), 3)); np.add.at(un, inv, N0[c_]); un = unit(un); sg = np.sign(sd[ui]) * np.where(np.abs(sd[ui]) < .006, np.abs(sd[ui]) / .0012, 5 + np.log(np.maximum(np.abs(sd[ui]), .006) / .006) / .16); q = cKDTree(np.c_[s[ui] / .016, sg]); g = q.query_ball_point(q.data, 3.); r_ = np.stack([(np.exp(-((q.data[j] - q.data[i]) ** 2).sum(1) / 2)[:, None] * un[j]).sum(0) for i, j in enumerate(g)]); N0[c_] = unit(r_)[inv]
    return N0.reshape(-1, 3, 3)
from lines import S as S_ALL
X, F, CN, LAB, VN = finer(X, F, CN, LAB, VN, cKDTree(np.concatenate([resample(L[n], .004) for n in ROUND])).query(X)[0] < .026); CN = calm(); mid_ = np.abs(X[F][..., 0]) < 1e-9; CN[..., 0][mid_] = 0; CN = unit(CN)

# dished finger bowls behind the door handles, pressed into the door skin (mesh made finer there first)
BOWLS = ((1.404, .822), (2.418, .877)); inb = lambda P, k=1.: sum((((P[..., 1] - y) / (.066 * k)) ** 2 + ((P[..., 2] - z) / (.046 * k)) ** 2 < 1) & (P[..., 0] > .7) for y, z in BOWLS) > 0
for k_ in (1.45, 1.25, 1.12): X, F, CN, LAB, VN = finer(X, F, CN, LAB, VN, inb(X, k_))
for y, z in BOWLS:
    a_, b_, dp = .070, .049, .021; P = X.copy(); r2 = ((P[:, 1] - y) / a_) ** 2 + ((P[:, 2] - z) / b_) ** 2; m = (r2 < 1) & (P[:, 0] > .7); X[m] -= VN[m] * (dp * (1 - r2[m]) ** 2)[:, None]
    i, j = np.nonzero(m[F]); v = F[i, j]; g = 2 * dp * (1 - r2[v]) * 2; CN[i, j] = unit(CN[i, j] - np.stack([0 * g, g * (P[v, 1] - y) / a_ ** 2, g * (P[v, 2] - z) / b_ ** 2], 1))
TREE = cKDTree(X)

# ── panel edges: pulled back from the shut line, rolled over a small radius, then turned in ──
EDGE = {}  # directed boundary edge -> region on the other side
E_ = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); FI = np.tile(np.arange(len(F)), 3); OWN = {tuple(e): LAB[i] for e, i in zip(E_.tolist(), FI)}
def loops(name):
    f = F[LAB == ID[name]]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).tolist(); S = {tuple(x) for x in e}; b = {}
    for x, y in S:
        if (y, x) not in S: b.setdefault(x, []).append(y)
    out = []
    while b:
        s = next(iter(b)); o = [s]
        while True:
            n = b[o[-1]].pop(); 
            if not b[o[-1]]: del b[o[-1]]
            if n == s: break
            o.append(n)
            if n not in b: break
        out.append(np.array(o))
    return out
GLASS = {'ws', 'wsB', 'rg', 'rgB', 'glF', 'glR', 'glQ', 'frF', 'frR'}
def gap_to(name, other):  # half of the visible gap in metres
    if other is None: return 0.
    a = {name, other}
    if a <= {'side', 'roof'}: return .0018
    if a & {'ws', 'wsB', 'rg', 'rgB'} and not a <= GLASS: return .0016
    if a & {'frF', 'frR'} and 'side' in a: return .0010
    if a & {'glF', 'glR', 'glQ', 'twQ', 'twL'}: return .0002
    if 'grille' in a or 'vent' in a or 'refl' in a: return .0004
    if a & {'dam', 'valance'}: return .0006
    if a & {'lidS'}: return 0.
    return .0014
def panel(name, depth=.013, r=.0013, sink=0., target=None, wall='gap_black', mat='paint', bend=4., merge=()):
    ids = [ID[n] for n in (name,) + tuple(merge)]; m = np.isin(LAB, ids); f = F[m]; cn = CN[m]; used, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); v = X[used].copy(); vn = np.zeros_like(v); np.add.at(vn, f.ravel(), cn.reshape(-1, 3)); vn = unit(vn); mid = np.abs(X[used, 0]) < 1e-9; vn[mid, 0] = 0; vn = unit(vn)
    if target:  # thin out the smooth surface first, then put the rolled edge on
        s = slim(Mesh(v, f, cn), target, bend); T = cKDTree(v); d_, i_ = T.query(s.v); new = np.where(d_ < 1e-7, i_, -1); extra = np.flatnonzero(new < 0); new[extra] = len(v) + np.arange(len(extra)); f = new[s.f]; cn = s.n; v = np.r_[v, s.v[extra]]; vn2 = np.zeros((len(extra), 3)); vn = np.r_[vn, vn2]; q = f.ravel(); g_ = q >= len(vn) - len(extra); np.add.at(vn, q[g_], cn.reshape(-1, 3)[g_]); vn = unit(vn); used = np.r_[used, np.full(len(extra), -1)]; mid = np.abs(v[:, 0]) < 1e-9
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); S = {tuple(x) for x in e.tolist()}; be = [(a, b) for a, b in S if (b, a) not in S and not (mid[a] and mid[b])]
    if sink: v = v - vn * sink
    acc = np.zeros_like(v); g = np.zeros(len(v)); cnt = np.zeros(len(v)); lipv = np.zeros(len(v), bool)
    for a, b in be:
        o = OWN.get((used[b], used[a])); o = NAMES.get(o) if o is not None else None; t = unit(np.cross((vn[a] + vn[b]), v[b] - v[a])); w = gap_to(name, o)
        if sink > .003 and mat == 'glass': w = -.004  # side glass runs into the seal behind its frame
        for q in (a, b): acc[q] += t; g[q] = w if w < 0 else max(g[q], w); cnt[q] += 1
        if o is None: lipv[[a, b]] = True
    B = np.flatnonzero(cnt); t = unit(acc[B]); t[mid[B], 0] = 0; t = unit(t); miter = np.clip(np.linalg.norm(acc[B], axis=1) / cnt[B], .5, 1); n = vn[B]; P = v[B].copy(); gg = (g[B] / miter)[:, None]
    ring = [P + t * (gg + r), P + t * (gg + .29 * r) - n * .29 * r, P + t * gg - n * r, P + t * gg - n * depth]; rn = [n, unit(n - .45 * t), unit(.55 * n - t), -t]
    v[B] = ring[0]; k = {b: i for i, b in enumerate(B)}; nb = len(B); Q, QN, W, WN = [], [], [], []
    if mat != 'none':
        A = np.array([(k[a], k[b]) for a, b in be]); O = len(v); V = np.concatenate([v] + ring[1:3]); base = [B, O + np.arange(nb), O + nb + np.arange(nb)]; fs, ns = [f], [cn]
        for q in range(2):
            a0, b0, a1, b1 = base[q][A[:, 0]], base[q][A[:, 1]], base[q + 1][A[:, 0]], base[q + 1][A[:, 1]]; fs += [np.stack([a0, a1, b1], 1), np.stack([a0, b1, b0], 1)]; ns += [np.stack([rn[q][A[:, 0]], rn[q + 1][A[:, 0]], rn[q + 1][A[:, 1]]], 1), np.stack([rn[q][A[:, 0]], rn[q + 1][A[:, 1]], rn[q][A[:, 1]]], 1)]
        body = Mesh(V, np.concatenate(fs), np.concatenate(ns)); lipE = np.array([lipv[a] and lipv[b] for a, b in be])
        outs = [(mat, body)]
        for sel, wm in ((~lipE, wall), (lipE, mat)):
            if sel.any(): a, b = A[sel].T; vv = np.concatenate([ring[2], ring[3]]); outs.append((wm, Mesh(vv, np.concatenate([np.stack([a, a + nb, b + nb], 1), np.stack([a, b + nb, b], 1)]), np.concatenate([np.stack([rn[2][a], rn[2][a], rn[2][b]], 1), np.stack([rn[2][a], rn[2][b], rn[2][b]], 1)]))))
        return outs
def gutter(name, w=.013, d=.0125, mat='gap_black'):  # the dark channel behind a shut line: a strip of the skin itself, set in
    P = resample(L[name], .004); m = np.zeros(len(X), bool); m[TREE.query(P)[1]] = True; near_ = cKDTree(P).query(X)[0] < w; f = F[near_[F].all(1) | m[F].any(1)]; u, i = np.unique(f, return_inverse=True); v = X[u] - VN[u] * d; k_ = TREE.query(v)[1]; ok = ((v - X[k_]) * VN[k_]).sum(1) < -.62 * d; i = i.reshape(-1, 3); k = ok[i].all(1); return Mesh(v, i[k], VN[f[k]])
def ribbon(P, w, h, n=None, seg=6, ends=True):  # rounded strip lying on the skin
    P = np.asarray(P); n = nrm(P) if n is None else n; a = np.linspace(0, np.pi, seg + 1); return sweep(P, np.c_[np.cos(a) * w / 2, np.sin(a) * h], n, crease=50, caps=False)
def sheet(node, name, both=True, **k):
    for mat, m in panel(name, **k): put(node, mat, m, both=both)

def door_shell(d):  # the inner pressing: painted edges all round and a dark inner face, so an open door is a real box
    lp = max(loops(d), key=len); P = X[lp].copy(); n = VN[lp]; c0 = P.mean(0); k = np.array([1, .985, .985]); A = c0 + (P - c0) * np.array([1, .996, .996]) - n * .010; B_ = c0 + (P - c0) * k; B_[:, 0] = np.minimum(P[:, 0] - .012, .794); Ci = c0 + (P - c0) * np.array([1, .955, .95]); Ci[:, 0] = B_[:, 0] - .004
    m = grid(np.stack([A, B_], 1), close_u=True, crease=50); out = m.n.reshape(-1, 3) * (m.v[m.f].reshape(-1, 3) - c0) * (0, 1, 1); lr(d, 'paint_jamb', m if out.sum() > 0 else m.flip())
    m = grid(np.stack([B_, Ci], 1), close_u=True, crease=50); m = m if m.n[..., 0].mean() < 0 else m.flip(); lr(d, 'paint_jamb', m); m = fill(Ci, .06); lr(d, 'door_inner', m if m.n[..., 0].mean() < 0 else m.flip())
def channel(name, w=.022, d=.0125):  # the same behind the doors, as one clean strip
    P = resample(L[name], .02); n = nrm(P)
    for _ in range(12): n[1:-1] = unit(.25 * n[:-2] + .5 * n[1:-1] + .25 * n[2:])
    for _ in range(3): P[1:-1] = .25 * P[:-2] + .5 * P[1:-1] + .25 * P[2:]
    s = unit(np.cross(n, unit(np.gradient(P, axis=0)))); m = grid(np.stack([P - s * w - n * (d + .006), P - s * w * .6 - n * d, P + s * w * .6 - n * d, P + s * w - n * (d + .006)], 1))
    v = m.v.copy()
    for _ in range(4): k = TREE.query(v)[1]; v -= VN[k] * np.maximum(0, ((v - X[k]) * VN[k]).sum(1) + d * .8)[:, None]  # stays behind the skin where the panel folds over
    m = Mesh(v, m.f, None, 60); return m if (m.n.reshape(-1, 3) * n.mean(0)).sum() > 0 else m.flip()

# ── painted panels ──
sheet('hood', 'hood', target=6000); sheet('body', 'bumperF', target=6500); sheet('body', 'side', target=11000); sheet('body', 'roof', target=2500, depth=.008); sheet('body', 'bumperR', target=7000)
sheet('trunk', 'lidT', target=3000); sheet('trunk', 'lidF', target=2500, depth=.004); sheet('trunk', 'lidS', target=None, depth=.001)
for d, fr, gl in (('doorF', 'frF', ('glF',)), ('doorR', 'frR', ('glR', 'glQ'))):
    for mat, m in panel(d, target=9000, bend=2.2): lr(d, mat, m)
    door_shell(d)
    for mat, m in panel(fr, mat='trim_black', depth=.030, r=.0012, sink=-.0006, wall='trim_black'): lr(d, mat, m)
    for g in gl:
        for mat, m in panel(g, mat='glass', depth=.002, r=.0005, sink=.0035, target=700, wall='trim_black'): lr(d, mat, m)
sheet('body', 'dam', mat='plastic_black', wall='plastic_black', depth=.02); sheet('body', 'valance', mat='plastic_black', wall='plastic_black', depth=.02); sheet('body', 'cowl', mat='cowl_black', wall='cowl_black', sink=.006, target=900)
sheet('body', 'refl', mat='reflector_red', depth=.004, r=.0012, sink=.0012)
for a, b, s in (('ws', 'wsB', 1600), ('rg', 'rgB', 1300)): sheet('glass', a, mat='glass', depth=.004, r=.0008, target=s, merge=(b,), wall='trim_black'); FR = F[LAB == ID[b]]; u_, i_ = np.unique(FR, return_inverse=True); put('glass', 'trim_black', slim(Mesh(X[u_] - VN[u_] * .0025, i_.reshape(-1, 3), VN[FR]), 900), both=True)
for n in 'HOODL BUMPF HOODS BUMPQ ROOFD COWLS'.split(): put('body', 'gap_black', gutter(n), both=True)
for n in 'DF DR SILL SPLIT_l SPLIT_u'.split(): put('body', 'gap_black', channel(n), both=True)
for n in ('SPLIT_l', 'SPLIT_u'): put('body', 'paint_jamb' if n == 'SPLIT_l' else 'trim_black', channel(n, .055, .017), both=True)  # the middle pillar
for n in 'LID_a LID_b LID_d'.split(): put('body', 'gap_black', gutter(n, .013, .014), both=True)
# door frame edge against the body, and the thin seam between front and rear window trims
fp, fn = side(FUEL[:, 1], FUEL[:, 2]); fp = fp[:-1]; fn = fn[:-1]; put('body', 'trim_black', grid(np.stack([fp + unit(fp - fp.mean(0)) * a + fn * h for a, h in ((-.0017, .0003), (-.0009, .0008), (.0009, .0008), (.0017, .0003))], 1), close_u=True))
# louvres in the cowl
for x0, x1 in ((.06, .26), (.34, .54)):
    for y in (.165, .185, .205): xs = np.linspace(x0, x1, 12); p, n = top(xs, y + .10 * xs ** 2); put('body', 'plastic_black', ribbon(p - n * .004, .008, .004, n), both=True)

# ── front: grille, bars, chrome frame, ducts ──
def inner(name, fn, mat, node='body', step=None, both=True, crease=60, target=1500):  # copy of a skin region pushed inwards
    f = F[LAB == ID[name]]; u, i = np.unique(f, return_inverse=True); v = X[u]; f = i.reshape(-1, 3); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); b = np.unique(q[c == 1]); b = b[np.abs(v[b, 0]) > 1e-6]; d = cKDTree(v[b]).query(v)[0]; m = Mesh(fn(v, d, VN[u]), f, None, crease); m = slim(m, target) if target else m; put(node, mat, m, both=both); return m
ez = lambda d, w: np.clip(d / w, 0, 1) ** 2 * (3 - 2 * np.clip(d / w, 0, 1))
inner('grille', lambda v, d, n: v + np.array([0, .034, 0]) * ez(d, .006)[:, None], 'grille_black')
GI = snapi = resample(np.array(smooth(np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'measured.json')))['GR_in']), 13)), .008)
gw = lambda z: float(np.interp(z, *(lambda s: (s[:, 2][::-1], s[:, 0][::-1]))(GI[(GI[:, 0] > .30) & (np.arange(len(GI)) >= GI[:, 0].argmax())])) if z < GI[GI[:, 0].argmax(), 2] else np.interp(z, GI[:GI[:, 0].argmax() + 1, 2][::-1], GI[:GI[:, 0].argmax() + 1, 0][::-1]))
for a, b in zip(D['bars'], D['bars2']):
    p = np.array(a + b); c = np.polyfit(np.abs(p[:, 0]), p[:, 2], [2], full=False) if False else np.linalg.lstsq(np.c_[np.ones(len(p)), p[:, 0] ** 2, p[:, 0] ** 4], p[:, 2], rcond=None)[0]; h = lambda x: c[0] + c[1] * x ** 2 + c[2] * x ** 4
    w = gw(h(.42)); w = gw(h(w)) + .009; x = np.linspace(-w, w, 61); y = np.interp(np.abs(x), *(lambda q, _: (q, frontal(q, h(q))[0][:, 1]))(np.linspace(0, w - .012, 30), 0)); P = np.stack([x, y, h(np.abs(x))], 1)
    s = lambda pts: np.array(pts) * .001  # section: back is +, up is +
    put('body', 'chrome_satin', sweep(P[::-1], s([(3, -5), (-1, -4.2), (-2.6, -1.5), (-1.4, 1.6), (4, 4.6), (16, 6.2), (16, 3), (6, -4)])[::-1] * (1, 1), (0, 0, 1), crease=40))
    put('body', 'graphite', sweep((P + (0, .010, .0165))[::-1], s([(2, -3.6), (-1, -1.4), (0, 2), (6, 4.4), (16, 5), (16, 0)])[::-1], (0, 0, 1), crease=40))
go = resample(L['GR_out'], .008); u = np.linspace(0, 1, 90); so, si = arc(go) / arc(go)[-1], arc(GI) / arc(GI)[-1]
# match outer and inner corners so the band keeps its shape round the hexagon
ko, ki = [0, so[go[:, 0].argmax()], so[np.linalg.norm(go - (.336, -.832, .309), axis=1).argmin()], 1], [0, si[GI[:, 0].argmax()], si[np.linalg.norm(GI - (.322, -.848, .327), axis=1).argmin()], 1]
A = np.stack([np.interp(u, so, go[:, i]) for i in range(3)], 1); q = np.interp(u, ko, ki); B = np.stack([np.interp(q, si, GI[:, i]) for i in range(3)], 1); A[-1, 0] = B[-1, 0] = 0; B[:, 1] = np.minimum(B[:, 1], A[:, 1] + .004)
fw = np.array([0, -1., 0]); rows = [A + fw * -.004, A + fw * .002, A * .82 + B * .18 + fw * .0068, A * .5 + B * .5 + fw * .0085, A * .2 + B * .8 + fw * .0060, B + fw * .001, B + fw * -.022]; m = grid(np.stack(rows, 1)); m = m if m.n[..., 1].mean() < 0 else m.flip(); put('body', 'chrome_frame', m, both=True)
x = np.linspace(-L['GR_top'][0, 0], L['GR_top'][0, 0], 60); p = np.stack([x, np.interp(np.abs(x), L['GR_top'][::-1, 0], L['GR_top'][::-1, 1]), np.interp(np.abs(x), L['GR_top'][::-1, 0], L['GR_top'][::-1, 2])], 1); put('body', 'plastic_black', sweep((p + (0, .012, -.006))[::-1], np.array([(-.006, -.004), (-.008, .004), (.012, .006), (.02, -.006)])[::-1], (0, 0, 1)))
inner('vent', lambda v, d, n: v - n * (.030 * ez(d, .010))[:, None], 'plastic_black')
vo, vi = L['VT_out'], L['VT_in']
for z in np.linspace(.318, .478, 6):
    a = vo[np.argsort(np.abs(vo[:, 2] - z) + 9 * (vo[:, 0] < .72))[0]]; b = vi[np.argsort(np.abs(vi[:, 2] - z) + 9 * (vi[:, 0] < .66))[0]]; n = nrm((a + b)[None] / 2)[0]; P = np.linspace(a + (b - a) * .02, a + (b - a) * .62, 8) - n * .010; put('body', 'trim_black', sweep(P, np.array([(-.0018, -.012), (-.0014, .004), (0, .006), (.0014, .004), (.0018, -.012)]), n), both=True)

# ── lamps: glass on the skin, everything else really sits behind it ──
IN = unit(np.array([-.55, .82, -.08])); FWD = unit(np.array([.10, -.99, .02]))
def lens(node, name, mat, d=0., **k): sheet(node, name, mat=mat, depth=.004, r=.001, sink=d, **k)
inner('lampF', lambda v, d, n: v + IN * (.004 + .072 * ez(d, .040))[:, None], 'lamp_housing', 'lights'); lens('lights', 'lampF', 'lens_clear')
def on(name): return np.array(D[name])
def rs_(P, n): return resample(P, n=n)
def strip(A, B, depth, bulge, mat, node='lights', n=70, side=.008):  # light guide between two traced edges
    A, B = rs_(A, n) + IN * depth, rs_(B, n) + IN * depth; v = [A + IN * side] + [A * (1 - t) + B * t - IN * bulge * np.sin(np.pi * t) ** .7 for t in (0, .08, .25, .5, .75, .92, 1)] + [B + IN * side]; m = grid(np.stack(v, 1)); put(node, mat, m if (m.n.reshape(-1, 3) @ IN).mean() < 0 else m.flip(), both=True)
jo = np.concatenate([on('HL_jout')[:-1], spline((.591, -.720, .608), (.560, -.733, .614), (.520, -.744, .634), (.462, -.757, .662))]); ji = np.concatenate([on('HL_jin')[:-1], spline((.597, -.710, .6215), (.568, -.724, .628), (.524, -.738, .645), (.478, -.753, .662))]); strip(smooth(jo, 12), smooth(ji, 12), .006, .004, 'swept_trim')
am = fill(on('HL_amber'), .004, None); r = am.v @ unit(np.array([.2, .55, .8])); am = Mesh(am.v + IN * (.007 + .0022 * np.abs((r / .009) % 1 - .5) * 2)[:, None], am.f, None, 20); put('lights', 'lamp_amber', am if (am.n.reshape(-1, 3) @ IN).mean() < 0 else am.flip(), both=True)
def recess(p, rad, clear=.005):  # further in until the whole ring clears the cover
    e1 = unit(np.cross(FWD, (0, 0, 1.))); e2 = np.cross(FWD, e1); a = np.linspace(0, 2 * np.pi, 24); ring = rad * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2) + FWD * .012
    for d in np.arange(.01, .12, .002):
        q = p + IN * d + ring; k = TREE.query(q)[1]
        if (((q - X[k]) * VN[k]).sum(1) < -clear).all(): return p + IN * d, d
pc, pd_ = recess(on('HL_proj')[0], .0385); print('projector sits %.0f mm behind the cover' % (pd_ * 1e3))
put('lights', 'chrome', lathe([(-.022, .036), (.006, .0375), (.0095, .0362), (.0105, .0338), (.007, .0322), (-.004, .0305), (-.020, .030)][::-1], 56, FWD, pc), both=True); put('lights', 'graphite', lathe([(-.024, .0365), (-.024, .044), (-.034, .046)], 48, FWD, pc), both=True)
put('lights', 'glass_projector', lathe([(-.012 + .017 * np.cos(a), .0302 * np.sin(a)) for a in np.linspace(np.pi / 2, 0, 12)], 48, FWD, pc), both=True); put('lights', 'low_beam', lathe([(-.006, .012), (.0055, .0001)], 24, FWD, pc), both=True)
def facets(P, nu, nv, depth, tilt, mat, seedv=0):  # mirror tiles between four corners
    P = np.array(P); rng = np.random.default_rng(3 + seedv); U = np.linspace(0, 1, nu + 1); V = np.linspace(0, 1, nv + 1); q = lambda u, v: (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v
    for i in range(nu):
        for j in range(nv):
            c = [q(U[i], V[j]), q(U[i + 1], V[j]), q(U[i + 1], V[j + 1]), q(U[i], V[j + 1])]; bow = 1 - ((i + .5) / nu * 2 - 1) ** 2; h = [depth + .018 * bow + tilt * rng.random() for _ in range(4)]; g = np.array([[c[0] + IN * h[0], c[3] + IN * h[1]], [c[1] + IN * h[2], c[2] + IN * h[3]]]); m = grid(g); put('lights', mat, m if (m.n.reshape(-1, 3) @ IN).mean() < 0 else m.flip(), both=True)
facets(on('HL_f1'), 7, 2, .014, .0012, 'reflector_flutes'); facets(on('HL_f2'), 3, 1, .012, .001, 'reflector_flutes', 1)
tn = on('HL_turn'); facets([tn[0], tn[1], tn[3], tn[4]], 9, 1, .014, .001, 'reflector_flutes', 2)
put('lights', 'marker_core', lathe([(-.004, .006), (.004, .005), (.006, .0001)], 16, unit(np.array([.8, -.5, .1])), on('HL_amber')[:-1].mean(0) + IN * .006), both=True)
for nme in ('HL_up', 'HL_lo'): P = resample(L[nme], .012); put('lights', 'trim_black', ribbon(P - nrm(P) * .0012, .0085, .0012), both=True)

RIN = unit(np.array([-.25, -.95, -.03]))
for reg, win, node in (('lampQ', 'twQ', 'lights'), ('lampL', 'twL', 'trunk')):
    inner(reg, lambda v, d, n: v - n * (.003 + .026 * ez(d, .022))[:, None], 'lamp_tail_inner', node); sheet(node, reg, mat='lamp_tail', depth=.005, r=.0012); sheet(node, win, mat='lens_clear', depth=.002, r=.0004)
    def flute(v, d, n): s = v @ unit(np.array([.75, -.65, 0])); return v - n * (.007 + .0016 * np.abs((s / .0085) % 1 - .5) * 2)[:, None]
    f = F[LAB == ID[win]]; P = fill(resample(L['TWQ' if win == 'twQ' else 'TWL'], .004), .0032); n = nrm(P.v); s_ = P.v @ unit(np.array([.75, -.65, 0])); m = Mesh(P.v - n * .007, P.f, unit(n + np.outer(.42 * np.sin(s_ * 2 * np.pi / .0125), unit(np.array([.75, -.65, 0]))))[P.f]); put(node, 'reverse_lamp', m if (m.n.reshape(-1, 3) * nrm(m.v[m.f].reshape(-1, 3))).sum(1).mean() > 0 else m.flip(), both=True)
# red light guides: closed loops standing in the housing, laid out from the photos as (|x| along the lamp, height)
TU, TD = resample(L['TL_up'], .004), resample(L['TL_lo'], .004); us, ds = arc(TU) / arc(TU)[-1], arc(TD) / arc(TD)[-1]
def tl(u, v):  # u: 0 at the front tip to 1 at the inner tip, v: 0 bottom edge to 1 top edge
    u, v = np.broadcast_arrays(np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(v, float))); a = np.stack([np.interp(u, us, TU[:, i]) for i in range(3)], 1); b = np.stack([np.interp(u, ds, TD[:, i]) for i in range(3)], 1); q = b + (a - b) * v[:, None]; k = TREE.query(q)[1]; n = VN[k]; return q + n * ((X[k] - q) * n).sum(1)[:, None], n
def loop(u0, u1, v0, v1, node, w=.0075, d=.010, lean=.02):
    c = np.array([(u0 + lean, v0), (u1 - lean * .4, v0), (u1, v1), (u0, v1)]); P = np.concatenate([np.linspace(c[i], c[(i + 1) % 4], 14)[:-1] for i in range(4)])
    for _ in range(3): P = .25 * np.roll(P, 1, 0) + .5 * P + .25 * np.roll(P, -1, 0)
    q, n = tl(P[:, 0], P[:, 1]); q = np.concatenate([q, q[:1]]); n = np.concatenate([n, n[:1]]); a = np.linspace(0, np.pi, 6); m = sweep(q - n * d, np.c_[np.cos(a) * w / 2, np.sin(a) * w * .7], n, 50, False); put(node, 'lamp_tail_led', m, both=True)
    return
    uu, vv = np.meshgrid(np.linspace(u0 + .03, u1 - .03, 12), np.linspace(v0 + .08, v1 - .08, 5), indexing='ij'); q, n = tl(uu.ravel(), vv.ravel()); q = (q - n * (d + .006 + .003 * ((np.arange(60) % 5 + np.arange(60) // 5) % 2))[:, None]).reshape(12, 5, 3); m = grid(q, crease=5); put(node, 'lamp_tail_led', m if (m.n.reshape(-1, 3) * nrm(m.v[m.f].reshape(-1, 3))).sum(1).mean() > 0 else m.flip(), both=True)
for u0, u1, v0, v1, nd in ((.36, .60, .50, .80, 'lights'), (.665, .775, .46, .76, 'trunk'), (.80, .885, .46, .72, 'trunk')):  # soft reflector pads behind the red lens
    uu, vv = np.meshgrid(np.linspace(u0, u1, 14), np.linspace(v0, v1, 8), indexing='ij'); q, n = tl(uu.ravel(), vv.ravel()); e_ = np.minimum(np.minimum(uu - u0, u1 - uu) / .03, np.minimum(vv - v0, v1 - vv) / .10).clip(0, 1).ravel(); m = grid((q - n * (.024 - .010 * e_)[:, None]).reshape(14, 8, 3), crease=80); put(nd, 'lamp_tail_pad', m if (m.n.reshape(-1, 3) * nrm(m.v[m.f].reshape(-1, 3))).sum(1).mean() > 0 else m.flip(), both=True)
gu = np.array([(.125, .52), (.17, .62), (.23, .70), (.285, .70), (.315, .60), (.345, .43)]); gu = np.stack([np.interp(np.linspace(0, 5, 50), range(6), gu[:, i]) for i in range(2)], 1)
for _ in range(4): gu[1:-1] = .25 * gu[:-2] + .5 * gu[1:-1] + .25 * gu[2:]
q, n = tl(gu[:, 0], gu[:, 1]); put('lights', 'lamp_tail_led', sweep(q - n * .009, np.array([(.0035, 0), (.0025, .0025), (-.0025, .0025), (-.0035, 0)]), n), both=True)
gl_ = np.stack([np.linspace(.125, .345, 30), np.linspace(.50, .43, 30) - .05 * np.sin(np.linspace(0, np.pi, 30))], 1); q, n = tl(gl_[:, 0], gl_[:, 1]); put('lights', 'lamp_tail_pad', sweep(q - n * .011, np.array([(.0025, 0), (.002, .002), (-.002, .002), (-.0025, 0)]), n), both=True)

# ── badges, plate, letters ──
def oval(r, th, k=64): a = np.linspace(0, 2 * np.pi, k, endpoint=False); return np.stack([r * np.cos(a), r * .545 * np.sin(a)], 1)
HA = [(-.37, .4), (-.56, .35), (-.73, .28), (-.85, .19), (-.91, .10), (-.924, 0), (-.901, -.086), (-.835, -.17), (-.716, -.258), (-.7, -.26), (-.68, -.24), (-.59, -.046), (-.48, .15), (-.33, .37), (-.33, .4)]
HB_ = [(-.19, .26), (-.205, .19), (-.197, .12), (-.16, .071), (-.102, .056), (-.026, .06), (.18, .125), (.36, .20), (.5, .30), (.51, .335), (.49, .36), (.30, .404), (.12, .427), (-.016, .431), (-.08, .42), (-.132, .38)]
def solid(shape, h, bevel, mat_xy):  # shapely shape -> plate with bevelled rim; mat_xy maps (x, y, h) to the car
    from shapely.geometry import Polygon; out = []
    for g in getattr(shape, 'geoms', [shape]):
        top_ = g.buffer(-bevel, join_style=2)
        for t in getattr(top_, 'geoms', [top_]):
            if t.is_empty: continue
            rings = [t.exterior] + list(t.interiors); V, S, H = [], [], []
            for r in rings: c = np.array(r.coords)[:-1]; o = len(V); V += c.tolist(); S += [(o + i, o + (i + 1) % len(c)) for i in range(len(c))]
            for r in t.interiors: H.append(Polygon(r).representative_point().coords[0])
            d = dict(vertices=np.array(V), segments=np.array(S)); d.update(dict(holes=np.array(H)) if H else {}); q = tr.triangulate(d, 'p'); v = q['vertices']; out.append(Mesh(mat_xy(np.c_[v, np.full(len(v), h)]), q['triangles']))
        for r in [g.exterior] + list(g.interiors):
            c = np.array(r.coords)[:-1]; b = top_.boundary; w = np.array([b.interpolate(b.project(__import__('shapely').Point(p))).coords[0] for p in c]) if not top_.is_empty else c; m = grid(np.stack([mat_xy(np.c_[c, np.zeros(len(c))]), mat_xy(np.c_[c, np.full(len(c), h - bevel * .8)]), mat_xy(np.c_[w, np.full(len(c), h)])], 1), close_u=True, crease=40); out.append(m)
    return out
def badge(node, at, right, n, r):
    from shapely.geometry import Polygon; from shapely.affinity import scale
    def soft(c):
        c = np.array(c)
        for _ in range(2): c = np.concatenate([np.stack([.75 * c + .25 * np.roll(c, -1, 0), .25 * c + .75 * np.roll(c, -1, 0)], 1).reshape(-1, 2)])
        return Polygon(c)
    R = np.stack([right, np.cross(n, right), n], 1); f = lambda p: (np.c_[p[:, :2], p[:, 2] - .10 * (p[:, 0] ** 2 + p[:, 1] ** 2) / r] @ R.T) + at
    a, b = soft(HA), soft(HB_); mark = Polygon(oval(1, 1))
    for h in (a, b, scale(a, -1, -1, origin=(0, 0)), scale(b, -1, -1, origin=(0, 0))): mark = mark.difference(h)
    mark = scale(mark, r, r, origin=(0, 0)); plate = scale(Polygon(oval(1.03, 1)), r, r, origin=(0, 0))
    for sh, h, bv, mt in ((plate, .0022, .0008, 'trim_black'), (mark, .0062, .0016, 'chrome')):
        for m in solid(sh, h, bv, f):
            c = m.v[m.f].mean(1); put(node, mt, m)
def outward(ms, d): return [m if (m.n.reshape(-1, 3) @ d).mean() > 0 else m.flip() for m in ms]
p, n = frontal([0.], [.566]); badge('body', p[0] + (0, -.016, 0), np.array([1., 0, 0]), unit(np.array([0, -1, .12])), .075)
p, n = back([0.], [1.006]); badge('trunk', p[0], np.array([-1., 0, 0]), n[0], .071)
def text(s, h):  # the lettering outline, from the system font through matplotlib
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; from shapely.geometry import Polygon; from shapely.ops import unary_union; x = 0; out = []
    for ch in s:
        t = TextPath((0, 0), ch, size=1, prop=FontProperties(family='DejaVu Sans', weight='normal')); P = [Polygon(q) for q in t.to_polygons() if len(q) > 3]; P.sort(key=lambda q: -q.area); g = P[0]
        for q in P[1:]: g = g.difference(q) if g.contains(q.representative_point()) else g.union(q)
        b = g.bounds; out.append(__import__('shapely.affinity', fromlist=['x']).translate(g, x - b[0], 0)); x += (b[2] - b[0]) * 1.0 + .16
    return out, x - .16
gl, wd = text('ELANTRA', 1)
for g in gl:
    def f(p): u = p[:, 0] + .20 * p[:, 1]; x = .503 - .187 * u / wd; z = .7725 + .0212 * p[:, 1] / .73; q, n = back(x, z); return q + n * p[:, 2:3]
    from shapely.affinity import affine_transform
    g = g.buffer(.022, join_style=2).simplify(.004)
    for sh in getattr(g, 'geoms', [g]):
        from shapely.geometry import Polygon
        c = lambda r: np.array(r.coords)[:-1]; T = tr.triangulate(dict(vertices=np.concatenate([c(sh.exterior)] + [c(i) for i in sh.interiors]), segments=np.concatenate([(lambda k, o: np.stack([np.arange(k), (np.arange(k) + 1) % k], 1) + o)(len(c(r)), o) for r, o in zip([sh.exterior] + list(sh.interiors), np.cumsum([0] + [len(c(r)) for r in [sh.exterior] + list(sh.interiors)][:-1]))]), **({'holes': np.array([Polygon(i).representative_point().coords[0] for i in sh.interiors])} if sh.interiors else {})), 'p'); v = T['vertices']; m = Mesh(f(np.c_[v, np.full(len(v), .0028)]), T['triangles']); put('trunk', 'chrome', *outward([m], np.array([0, 1., 0])))
        for r in [sh.exterior] + list(sh.interiors): m = grid(np.stack([f(np.c_[c(r), np.zeros(len(c(r)))]), f(np.c_[c(r), np.full(len(c(r)), .0028)])], 1), close_u=True, crease=20); m = m if (np.cross(*(m.v[m.f][:, 1:] - m.v[m.f][:, :1]).transpose(1, 0, 2)).sum() is not None) else m; put('trunk', 'chrome', m)
ph, pn = back(np.zeros(2), np.array([.785, .925])); up = unit(ph[1] - ph[0]); nn = unit(np.cross(np.array([1., 0, 0]), up)); nn = nn if nn[1] > 0 else -nn; c = np.array([0, ph[:, 1].max() + .006, .853]); R = np.stack([np.array([-1., 0, 0]), up, nn], 1)
put('trunk', 'trim_black', rbox((.318, .165, .008), .003).turned(R, c)); put('trunk', 'plate', grid(np.array([[c + R @ (x, y, .0052) for y in (-.076, .076)] for x in (-.1525, .1525)])))
for x in (-.09, .09): put('trunk', 'chrome', lathe([(0, .005), (.002, .0045), (.003, .0001)], 14, nn, c + R @ np.array([x, .066, .005])))
# plate lamp bar just under the step
xs = np.linspace(-.27, .27, 40); p, n = back(xs, np.full(40, .9345)); put('trunk', 'trim_black', sweep(p + (0, .002, 0), np.array([(-.004, -.006), (-.004, .005), (.004, .005), (.004, -.006)]), n))

# ── handles ──
def handle(y0, y1, z0, z1, node):
    s = .5 - .5 * np.cos(np.linspace(0, np.pi, 41)); s = .5 * s + .5 * np.linspace(0, 1, 41); y = y0 + (y1 - y0) * s; z = z0 + (z1 - z0) * s; p, n = side(y, z); a = np.linspace(0, 1, 41); p0, n0 = side(np.array([y0, (y0 + y1) / 2, y1]), np.array([z0, (z0 + z1) / 2, z1])); base = p0[0] + (p0[2] - p0[0]) * s[:, None]; nb = unit(n0.mean(0)); arch = np.sin(np.pi * np.clip(s, 0, 1)) ** .55; C = base + nb * (.004 + .030 * arch)[:, None]
    hh = .0168 * np.clip(np.minimum(s, 1 - s) / .10, 0, 1) ** .5 * (1 - .12 * s) + .0005; th = .0075 * np.clip(np.minimum(s, 1 - s) / .06, 0, 1) ** .5 + .0005; k = np.linspace(0, 2 * np.pi, 20, endpoint=False); sq = lambda v: np.sign(v) * np.abs(v) ** .72; sec = np.stack([np.stack([sq(np.cos(k)) * h, sq(np.sin(k)) * t], 1) for h, t in zip(hh, th)]); m = sweep(C, sec, nb, 60)
    lr(node, 'paint', m)
    for q in (.07, .93): f = np.array([np.interp(q, s, base[:, i]) for i in range(3)]); lr(node, 'paint', lathe([(-.004, .0155), (.010, .0145), (.022, .011)], 20, nb, f))
def cap(y, z, h): q, n = side(np.array([y]), np.array([z])); return q[0], n[0]
handle(1.268, 1.528, .8165, .8285, 'doorF'); handle(2.288, 2.550, .8755, .8885, 'doorR')
p, n = side([1.500], [.8265]); 
# ── mirrors ──
u = np.linspace(0, 1, 26); xm = .822 + .216 * u; e = lambda *k: np.interp(u, *zip(*k)); zt = e((0, 1.076), (.10, 1.097), (.2, 1.101), (.45, 1.100), (.7, 1.088), (.88, 1.066), (1, 1.038)); zb = e((0, 1.002), (.10, .981), (.22, .975), (.5, .973), (.75, .981), (.9, .999), (1, 1.022)); yf = e((0, .612), (.12, .590), (.4, .580), (.7, .594), (.88, .628), (1, .690)); yr = e((0, .738), (.5, .746), (.9, .748), (1, .742))
def soft1(a):
    for _ in range(2): a = np.r_[a[0], .25 * a[:-2] + .5 * a[1:-1] + .25 * a[2:], a[-1]]
    return a
zt, zb, yf, yr = map(soft1, (zt, zb, yf, yr)); k = np.linspace(-np.pi / 2, np.pi / 2, 25); zc, hz = (zt + zb) / 2, (zt - zb) / 2; sq = lambda v, p: np.sign(v) * np.abs(v) ** p
G = np.stack([np.stack([np.full(25, x), yr_ - (yr_ - yf_) * np.cos(k) ** .62, c + h * sq(np.sin(k), .80)], 1) for x, yf_, yr_, c, h in zip(xm, yf, yr, zc, hz)]); split = zb + (zt - zb) * .30
m = grid(G); m = m if (m.n.reshape(-1, 3)[:, 1]).mean() < 0 else m.flip(); low = np.isin(m.f, np.concatenate([np.arange(26) * 25 + q for q in range(8)])).all(1); lr('doorF', 'paint', Mesh(m.v, m.f[~low], m.n[~low])); lr('doorF', 'plastic_black', Mesh(m.v, m.f[low], m.n[low]))
ln = lambda a, b: np.linspace(a, b, 8)[1:-1]; rim = np.concatenate([G[:, 0], ln(G[-1, 0], G[-1, -1]), G[::-1, -1], ln(G[0, -1], G[0, 0])]); c = rim.mean(0); inr = c + (rim - c) * .93; lr('doorF', 'plastic_black', grid(np.stack([rim, rim + (0, .006, 0), inr + (0, .006, 0), inr - (0, .004, 0)], 1), close_u=True))
gm = fill(inr - (0, .004, 0), .02); gm = Mesh(gm.v, gm.f, np.broadcast_to(unit(np.array([-.12, 1., .02])), gm.n.shape).copy() * np.sign((gm.n.reshape(-1, 3)[:, 1]).mean())); lr('doorF', 'mirror_glass', *outward([gm], np.array([0, 1., 0]))); lr('doorF', 'plastic_black', fill(G[0], .03) if (fill(G[0], .03).n.reshape(-1, 3)[:, 0]).mean() < 0 else fill(G[0], .03).flip())
arm = np.array([(.772, .640, .992), (.795, .640, .990), (.820, .645, .994), (.850, .655, 1.004)]); k = np.linspace(0, 2 * np.pi, 18, endpoint=False); lr('doorF', 'plastic_black', sweep(spline(*arm, step=.008), np.stack([np.cos(k) * .046, np.sin(k) * .0135], 1), (0, 0, 1), 60))
# black sail plate that carries the mirror, in the front corner of the door frame
# ── shark-fin aerial ──
s = np.linspace(0, 1, 22); y = 2.352 + .168 * s; p, n = top(np.zeros(22), y); hgt = np.interp(s, [0, .25, .6, .88, 1], [0, .012, .036, .056, .050]); wdt = np.interp(s, [0, .15, .6, 1], [.004, .020, .031, .030]); k = np.linspace(-1, 1, 17)
G = np.stack([np.stack([w * np.sign(k) * (1 - (1 - np.abs(k)) ** 2.2), y_ + .010 * (1 - np.abs(k)) ** 2 * s_, z_ - .002 + h * (1 - np.abs(k) ** 1.0) ** .85], 1) for w, y_, z_, h, s_ in zip(wdt, y, p[:, 2], hgt, s)]); m = grid(G, crease=60); m = m if m.n.reshape(-1, 3)[:, 2].mean() > 0 else m.flip(); put('body', 'paint', m, *outward([fill(G[-1], .03)], np.array([0, 1., 0])))

# ── wheel wells: arch liner plus the inner wall of the house, so nothing shows through the spokes ──
for nme, yc in (('ARF', 0.), ('ARR', 2.7015)):
    P = resample(L[nme], .03); d = P - (0, yc, .297); d[:, 0] = 0; d = unit(d); at_ = lambda x, r: np.array([0, yc, .297]) + d * r + (x, 0, 0); R0 = np.linalg.norm(P[:, 1:] - (yc, .297), axis=1)[:, None]
    rows = [P - (.004, 0, 0) - d * .001, P - (.03, 0, 0) + d * .004, at_(.70, R0 + .006), at_(.655, R0 + .002), at_(.636, R0 - .010), at_(.630, R0 - .03), at_(.629, R0 - .13), at_(.629, R0 - .24)]; m = grid(np.stack(rows, 1), crease=50); c = m.v[m.f].mean(1); want = np.where((np.arange(len(m.f)) >= 0)[:, None], np.array([0, yc, .297]) - c, 0); want[:, 0] = .5; fnn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]); m = m if (fnn * want).sum() > 0 else m.flip(); put('body', 'wheelwell_liner', m, both=True)
if __name__ == '__main__': print({k: (len(v), sum(len(m.f) for _, m in v)) for k, v in NODE.items()})
