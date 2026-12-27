"""Cuts the skin into the real panels along the measured shut lines. panels()[name] = (points, triangles, corner normals), left half."""
import os, pickle
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from skin import OUT, corner_normals
CUT = 'HL_up HL_lo HOODL GR_top GR_out VT_out VT_in CHIN BUMPF HOODS HOODB WS_side WS_low COWLS WS_top RG_side RG_top RG_lo DLO_up DLO_lo SPLIT_u SPLIT_l SILL DF DR TL_up TL_lo BUMPQ LID_a LID_b LID_c LID_d LIDSTEP LIDSTE2 REF_up REF_lo VAL ROOFD GLF GLR GLQ TWQ TWL WSF RGF'.split()
SEED = dict(hood=(.2, -.3, .92), bumperF=(.6, -.7, .55), lampF=(.7, -.55, .69), grille=(.1, -.86, .5), vent=(.78, -.56, .4), dam=(.1, -.87, .23), cowl=(.3, .15, .98), ws=(.2, .7, 1.22), wsB=(.6555, .64, 1.156), side=(.87, .2, .8), roof=(.2, 1.7, 1.43),
            glF=(.70, 1.0, 1.15), glR=(.68, 2.0, 1.15), glQ=(.69, 2.45, 1.15), frF=(.645, 1.63, 1.33), frR=(.68, 2.65, 1.18), doorF=(.87, 1.0, .7), doorR=(.87, 2.0, .7), rg=(.2, 2.9, 1.23), rgB=(.583, 2.85, 1.220), twQ=(.69, 3.43, .885), twL=(.48, 3.525, .876), lidT=(.2, 3.4, 1.1), lidF=(.2, 3.60, .85), lidS=(.1, 3.608, .9395), lampQ=(.8, 3.25, .94), lampL=(.45, 3.56, .915), bumperR=(.6, 3.6, .55), refl=(.65, 3.57, .491), valance=(.2, 3.68, .36))
def load(): return pickle.load(open(os.path.join(OUT, 'skin.pkl'), 'rb'))
def label(k):
    X, F = k['X'], k['f']; cut = {(min(a, b), max(a, b)) for (a, b), m in zip(k['e'].tolist(), k['m']) if m >= 2 and any(x in CUT for t in k['tag'][m - 2] for x in (t if isinstance(t, tuple) else (t,)))}
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); fi = np.tile(np.arange(len(F)), 3); o = np.lexsort((E[:, 1], E[:, 0])); E, fi = E[o], fi[o]; p = (E[1:] == E[:-1]).all(1); a, b, e = fi[:-1][p], fi[1:][p], E[1:][p]
    ok = np.array([tuple(x) not in cut for x in e.tolist()]); n, lab = connected_components(sp.coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), shape=(len(F),) * 2), directed=False)
    c = X[F].mean(1); names = {}; size = np.bincount(lab)
    for s, q in SEED.items():
        near = np.argsort(np.linalg.norm(c - np.array(q), axis=1))[:12]; l = lab[near[np.argmax(size[lab[near]])]] if s not in ('lidS', 'refl', 'cowl', 'wsB', 'rgB', 'frF', 'frR') else lab[near[0]]; names.setdefault(l, s)
    left = [(size[i], c[lab == i].mean(0).round(3).tolist()) for i in range(n) if i not in names]
    # leftovers join the neighbour they share the longest edge with
    return lab, names, left
def panels(k=None):
    k = k or load(); lab, names, left = label(k); N = corner_normals(k); out = {}
    for l, s in names.items(): m = lab == l; out[s] = (k['X'], k['f'][m], N[m])
    return out, left
if __name__ == '__main__':
    p, left = panels(); print({s: len(q[1]) for s, q in p.items()}); print('missing', set(SEED) - set(p)); print('left over', sorted(left, reverse=True)[:12])
