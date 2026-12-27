"""Feature lines of the real car, in metres: x to the driver's side, y back from the front axle, z up from the ground.
measured.json holds the lines traced in eight photos of 2017-18 Elantras (cameras solved together, about 5 mm error).
Lengthwise lines run along the view direction of most photos, so their x comes from the crosswise cuts and the scale drawing."""
import json, os
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = {k: np.array(v) for k, v in json.load(open(os.path.join(HERE, 'measured.json'))).items()}

def arc(P): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return s
def clean(P):  # drop samples that run back over the line
    P = np.asarray(P, float); keep = [0]
    for i in range(1, len(P)):
        if np.linalg.norm(P[i] - P[keep[-1]]) > 1e-4: keep.append(i)
    if keep[-1] != len(P) - 1: keep[-1] = len(P) - 1  # the ends always stay
    return P[keep]
def resample(P, step=.01, n=None):
    P = clean(P); s = arc(P); n = n or max(2, int(np.ceil(s[-1] / step)) + 1); u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1)
def spline(*pts, step=.01, tension=False):
    P = np.array(pts, float); s = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]
    f = (PchipInterpolator if tension else lambda a, b: CubicSpline(a, b, bc_type='natural'))(s, P); return resample(f(np.linspace(0, s[-1], 400)), step)
def poly(*pts, step=.01): return np.concatenate([resample(np.array([a, b]), step)[:-1] for a, b in zip(pts, pts[1:])] + [np.array([pts[-1]])])
def smooth(P, n=8, step=.01):  # least-squares spline through a measured line
    from scipy.interpolate import make_lsq_spline
    P = resample(P, n=160); s = arc(P); u = s / s[-1]; k = 3; t = np.r_[[0] * 4, np.linspace(0, 1, n + 2)[1:-1], [1] * 4]
    return resample(make_lsq_spline(u, P, t, k)(np.linspace(0, 1, 300)), step)
def snap(P, a=None, b=None, reach=.12):  # move the ends onto junctions, fading out over `reach`
    P = np.array(P); s = arc(P)
    if a is not None: d = np.array(a) - P[0]; P = P + d * np.clip(1 - s / reach, 0, 1)[:, None] ** 2
    if b is not None: d = np.array(b) - P[-1]; P = P + d * np.clip(1 - (s[-1] - s) / reach, 0, 1)[:, None] ** 2
    return P
def near(P, q): return P[np.linalg.norm(P - np.array(q), axis=1).argmin()]
def withx(P, xs):  # replace x by a profile over y
    P = np.array(P); y, x = np.array(xs).T; P[:, 0] = PchipInterpolator(y, x, extrapolate=True)(P[:, 1]); return P
def circ(yc, zc, r, a0, a1, xs, step=.01):
    a = np.radians(np.linspace(a0, a1, int(abs(np.radians(a1 - a0)) * r / step) + 2)); x = PchipInterpolator(*np.array(xs).T)(np.degrees(a)); return np.stack([x, yc - r * np.cos(a), zc + r * np.sin(a)], 1)

L = {}   # name -> points
S = {}   # name -> (sharp?, sigma x, y, z in mm)
def add(name, P, sharp=False, s=(3, 3, 3)): L[name] = np.array(P); S[name] = (sharp, s)

# ── middle line of the car ──
HB, WT, RT, RB = .060, 1.050, 2.462, 3.236   # hood back edge, windshield top, rear glass top and bottom on the middle line
C = dict(
    chin=[(-.868, .205), (-.884, .222), (-.888, .245), (-.886, .262)],
    lip=[(-.886, .262), (-.888, .278), (-.878, .298), (-.872, .306)],
    grille=[(-.872, .306), (-.866, .37), (-.860, .45), (-.852, .54), (-.842, .61), (-.832, .647)],
    nose=[(-.832, .647), (-.834, .660), (-.824, .688), (-.802, .711), (-.778, .7265)],
    hood=[(-.778, .7265), (-.677, .784), (-.578, .829), (-.478, .864), (-.378, .893), (-.279, .917), (-.179, .938), (-.08, .958), (.02, .977), (HB, .984)],
    cowl=[(HB, .984), (.17, .975), (.262, .998)],
    ws=[(.262, .998), (.39, 1.070), (.518, 1.137), (.667, 1.207), (.817, 1.268), (.94, 1.313), (WT, 1.350)],
    roof=[(WT, 1.350), (1.15, 1.379), (1.285, 1.406), (1.414, 1.423), (1.56, 1.433), (1.693, 1.435), (1.80, 1.434), (1.95, 1.427), (2.112, 1.414), (2.311, 1.391), (RT, 1.368)],
    rg=[(RT, 1.368), (2.61, 1.331), (2.81, 1.272), (3.008, 1.203), (3.13, 1.156), (RB, 1.118)],
    deck=[(RB, 1.118), (3.32, 1.1055), (3.42, 1.099), (3.52, 1.097), (3.60, 1.098), (3.648, 1.0985)],
    lid1=[(3.648, 1.0985), (3.656, 1.088), (3.655, 1.06), (3.645, 1.02), (3.630, .975), (3.618, .943)],
    step=[(3.618, .943), (3.600, .9365)],
    lid2=[(3.600, .9365), (3.592, .90), (3.592, .86), (3.602, .81), (3.626, .762), (3.660, .720)],
    lid3=[(3.660, .720), (3.664, .700), (3.658, .661)],
    bum1=[(3.658, .661), (3.678, .655), (3.692, .645), (3.697, .627)],
    bum2=[(3.697, .627), (3.692, .58), (3.682, .53), (3.679, .508)],
    bum3=[(3.679, .508), (3.680, .47), (3.688, .43), (3.690, .407)],
    val=[(3.690, .407), (3.684, .38), (3.672, .345), (3.655, .315)])
for k, v in C.items(): add('c_' + k, spline(*[(0, y, z) for y, z in v], tension=k not in ('hood', 'roof', 'ws', 'rg', 'deck')), s=(.3, 6, 6) if k in ('lid3', 'bum1') else (.3, 1.5, 1.5))
c = lambda k, i: L['c_' + k][i]

# ── front ──
HLo, HLi = np.array([.853, -.200, .748]), np.array([.447, -.758, .665])
HLu = snap(smooth(RAW['HL_up'], 7), HLo, HLi); add('HL_up', HLu, s=(3, 3, 1.2))
HLl = snap(smooth(RAW['HL_lo'], 9), HLo, HLi); add('HL_lo', HLl, s=(3, 3, 1.2))
Jhl = near(HLu, (.76, -.432, .770)); Jnl = near(HLu, (.517, -.702, .689))
add('HOODL', spline(Jnl, (.496, -.717, .7045), (.43, -.741, .7165), (.28, -.763, .7235), (.14, -.774, .726), c('hood', 0), tension=True), s=(3, 3, 2))
GTc = np.array([.372, -.800, .650])
add('GR_top', spline(GTc, (.28, -.814, .6495), (.15, -.827, .648), c('nose', 0)), True, (3, 2, 2))
g = smooth(RAW['GR_out'], 14); add('GR_out', snap(g, GTc, c('grille', 0), .1), True, (2, 2, 2))
Jho = near(L['GR_out'], (.5, -.787, .56))
add('VT_out', snap(smooth(RAW['VT_out'], 12), (.684, -.652, .505), (.500, -.770, .268), .06), True, (3, 3, 2))
add('VT_in', snap(smooth(RAW['VT_in'], 12), (.684, -.652, .505), (.500, -.770, .268), .06), True, (3, 3, 2))
add('CHEEK', spline((.684, -.652, .505), (.63, -.713, .508), (.56, -.760, .510)), True, (3, 3, 2))
FBc = np.array([.462, -.772, .211])
add('FBOT', spline(FBc, (.56, -.697, .203), (.68, -.594, .200), (.77, -.487, .199), (.8245, -.395, .200)), s=(3, 3, 2))
add('CHIN', spline(FBc, (.435, -.800, .238), (.40, -.822, .251), (.28, -.853, .257), (.14, -.876, .260), c('lip', 0), tension=True), True, (3, 3, 2))
add('LIPB', spline(FBc, (.40, -.790, .206), (.28, -.830, .205), (.14, -.856, .205), c('chin', 0)), s=(3, 4, 3))
Rz, Ra = .297, .3755
xaF = [(-20, .834), (0, .856), (35, .880), (60, .892), (90, .896), (120, .892), (150, .880), (180, .864), (200, .855)]
aF = circ(0, Rz, Ra, -15.0, 193.5, xaF); aF[0] = L['FBOT'][-1]
Jaf = aF[-1].copy()
add('ARF', aF, s=(3, 2, 2))
Jbf = near(aF, (.9, -.10, .66)); add('BUMPF', spline(HLo, (.864, -.168, .7385), (.880, -.138, .722), Jbf), s=(4, 3, 3))
fl = np.concatenate([[(.838, .345, .60)], smooth(RAW['FLF'], 6)[2:]]); add('FLF', spline((.862, .325, .615), (.873, .235, .694), (.886, .101, .731), (.890, -.02, .736), (.887, -.13, .715), (.870, -.265, .640), (.843, -.385, .515), (.822, -.452, .385), (.812, -.470, .30)), True, (3, 3, 3))

# ── hood, windshield ──
HR = np.array([.728, .234, .972]); WL, WTc = np.array([.694, .334, .969]), np.array([.574, 1.082, 1.3345])
add('HOODS', spline(HR, (.741, .185, .930), (.7455, .115, .897), (.744, 0, .868), (.741, -.15, .838), (.742, -.30, .808), (.7485, -.395, .785), Jhl), s=(2, 4, 2))
add('HOODB', spline(HR, (.62, .135, .9755), (.45, .090, .980), (.24, .066, .983), c('hood', -1)), True, (4, 3, 2))
add('RIDGE', spline((.405, -.752, .7195), (.445, -.66, .771), (.488, -.56, .816), (.531, -.45, .853), (.580, -.32, .886), (.629, -.18, .916), (.671, -.05, .939), (.704, .08, .957), (.725, .20, .969)), s=(6, 6, 2.5))
add('WS_side', spline(WL, *RAW['WS_side'][[8, 16, 24, 32]], WTc), s=(3, 3, 2))
add('WS_low', spline(WL, (.60, .296, .980), (.40, .272, .992), (.2, .264, .997), c('ws', 0)), True, (4, 4, 3))
add('COWLS', poly(HR, WL), True, s=(4, 4, 4))
add('WS_top', spline(WTc, (.45, 1.066, 1.3415), (.25, 1.054, 1.348), c('ws', -1)), s=(4, 4, 2))

# ── roof ──
RGt, RGl = np.array([.560, 2.482, 1.338]), np.array([.612, 3.140, 1.125])
add('ROOFD', spline(WTc, (.563, 1.20, 1.367), (.553, 1.40, 1.396), (.546, 1.65, 1.4085), (.545, 1.90, 1.402), (.549, 2.20, 1.377), RGt), s=(4, 6, 2.5))
add('RG_side', spline(RGt, *RAW['RG_side'][[8, 16, 24, 32]], RGl), s=(3, 3, 2))
add('RG_top', spline(RGt, (.44, 2.470, 1.348), (.22, 2.463, 1.361), c('rg', 0)), s=(4, 4, 2))
add('RG_lo', spline(RGl, (.505, 3.165, 1.123), (.35, 3.196, 1.121), (.17, 3.224, 1.119), c('deck', 0)), True, (4, 4, 2))

# ── side windows, doors ──
DA, DB = np.array([.757, .402, .967]), np.array([.686, 2.708, 1.176])
up = smooth(RAW['DLO_up'], 9); add('DLO_up', snap(up, DA, DB, .25), s=(4, 4, 2))
JM = np.array([.7625, 1.591, 1.0135])
lo = resample(np.concatenate([[DA], [(.767, .478, .9545)], smooth(RAW['DLO_lo'], 9)[14:]])); lo = snap(lo, DA, DB, .1)
lo = withx(lo, [(.40, .757), (.478, .767), (.8, .7735), (1.2, .7705), (1.591, .7625), (2.0, .7485), (2.3, .7325), (2.55, .709), (2.708, .686)]); add('DLO_lo', lo, True, (3, 4, 2))
JM = near(lo, JM); JF = near(lo, (.767, .478, .9545))
Jt = near(L['DLO_up'], (.625, 1.655, 1.361)); add('SPLIT_u', spline(Jt, (.655, 1.643, 1.286), (.686, 1.632, 1.216), (.713, 1.620, 1.149), (.739, 1.605, 1.078), JM), s=(3, 3, 3))
sill = np.stack([np.zeros(200), np.linspace(.385, 2.13, 200), np.interp(np.linspace(.385, 2.13, 200), [.385, .663, 1.005, 1.394, 1.816, 2.13], [.268, .2705, .2755, .2815, .288, .2935])], 1)
xsill = [(.38, .858), (.6, .853), (1.0, .8505), (1.6, .8475), (2.13, .846), (2.3, .85)]
sill = withx(sill, xsill); Js = near(sill, (.85, 1.578, .285)); Jd = near(sill, (.853, .481, .269)); Jr = sill[-1]
Ja = near(aF, (.858, .375, .268)); add('SILL', snap(resample(sill), Ja, None, .05), True, (3, 6, 2))
Js, Jd = near(L['SILL'], Js), near(L['SILL'], Jd)
add('SPLIT_l', snap(smooth(RAW['SPLIT_l'], 7), JM, Js, .1), s=(3, 3, 3))
add('DF', snap(smooth(RAW['DF'], 6), JF, Jd, .1), s=(3, 3, 3))
add('DR', snap(smooth(RAW['DR'], 9), DB, Jr, .12), s=(3, 3, 3))
aR = circ(2.7015, Rz, Ra, -11.5, 194.0, [(-20, .846), (0, .872), (30, .889), (60, .896), (90, .894), (120, .890), (150, .880), (180, .870), (200, .862)]); add('ARR', aR, s=(3, 2, 2))
add('SILLB', spline(Jaf, (.843, .55, .207), (.840, 1.0, .205), (.838, 1.6, .204), (.840, 2.1, .207), aR[0]), s=(3, 6, 3))

# ── lines pressed into the side ──
TLf, TLi = np.array([.788, 3.008, .953]), np.array([.285, 3.590, .941])
add('CREASE', spline((.876, .205, .772), (.866, .45, .8065), (.8595, .80, .8385), (.8545, 1.20, .8685), (.8495, 1.563, .8915), (.8425, 1.95, .915), (.834, 2.30, .934), (.824, 2.65, .948), (.808, 2.85, .952), TLf), True, (2.5, 8, 2))
add('LOWC', spline((.876, .60, .368), (.879, .90, .384), (.8795, 1.25, .400), (.8785, 1.60, .413), (.877, 1.95, .421), (.876, 2.14, .424)), True, (2.5, 8, 3))
add('MIDL', spline((.8735, .50, .60), (.8785, .85, .612), (.8825, 1.25, .625), (.8845, 1.65, .637), (.8855, 2.05, .648), (.886, 2.28, .654)), s=(3, 15, 30))
add('LOWV', spline((.868, .60, .432), (.8645, .90, .452), (.8625, 1.25, .470), (.8620, 1.60, .482), (.8635, 1.95, .488), (.868, 2.12, .488)), s=(3, 8, 6))

# ── rear ──
add('TL_up', snap(smooth(RAW['TL_up'], 9), TLf, TLi, .08), s=(2.5, 2.5, 1.2))
add('TL_lo', snap(smooth(RAW['TL_lo'], 12), TLf, TLi, .08), s=(2.5, 2.5, 1.2))
Jq = near(L['TL_lo'], (.822, 3.175, .865)); Jqa = near(aR, (.86, 2.95, .58))
add('BUMPQ', spline(Jq, (.836, 3.115, .796), (.853, 3.03, .685), Jqa), s=(4, 2, 2))
SPc = np.array([.628, 3.452, 1.050]); Jl1 = near(L['TL_up'], (.624, 3.475, .990)); Jl2 = near(L['TL_lo'], (.572, 3.515, .850))
lidb = c('lid3', -1)
add('LID_a', spline(RGl, (.624, 3.22, 1.100), (.634, 3.33, 1.074), (.636, 3.41, 1.058), SPc, tension=True), s=(4, 4, 3))
add('LID_b', spline(SPc, (.633, 3.463, 1.022), Jl1), s=(2, 3, 2))
add('LID_c', spline(Jl1, (.606, 3.487, .930), Jl2), s=(2, 3, 2))
add('LID_d', spline(Jl2, (.548, 3.548, .770), (.522, 3.575, .712), (.485, 3.598, .680), (.42, 3.617, .666), (.28, 3.643, .662), (.14, 3.655, .661), lidb, tension=True), s=(2, 3, 1.2))
add('SPOIL', spline(SPc, (.55, 3.528, 1.071), (.40, 3.592, 1.0855), (.20, 3.636, 1.0955), c('lid1', 0)), True, (3, 3, 2))
JS2 = near(L['TL_up'], TLi)
add('LIDSTEP', spline(TLi, (.20, 3.603, .942), (.10, 3.614, .943), c('step', 0)), True, (3, 3, 2))
Jst = near(L['TL_lo'], (.300, 3.590, .925)); add('LIDSTE2', spline(Jst, (.25, 3.584, .9335), (.10, 3.597, .936), c('step', -1)), True, (3, 3, 2))
Jcr = near(L['LID_d'], (.525, 3.57, .717)); add('LIDCR', spline(Jcr, (.45, 3.597, .7175), (.25, 3.638, .719), c('lid2', -1)), True, (3, 3, 2))
add('BCREASE', spline((.800, 3.36, .765), (.735, 3.475, .708), (.655, 3.560, .668), (.53, 3.622, .642), (.36, 3.669, .632), (.18, 3.691, .628), c('bum1', -1)), True, (3, 3, 2))
FE = np.array([.45, 3.634, .513]); add('FLR', spline((.8735, 2.455, .680), (.879, 2.52, .710), (.886, 2.60, .734), (.889, 2.72, .744), (.886, 2.85, .730), (.879, 2.98, .690), (.867, 3.10, .620), (.852, 3.20, .547), (.836, 3.29, .518), (.795, 3.40, .5145), (.70, 3.530, .5155), (.58, 3.603, .515), FE, (.2, 3.670, .511), c('bum2', -1)), True, (3, 3, 2))
JR1, JR2 = np.array([.815, 3.398, .4985]), np.array([.445, 3.637, .488])
add('REF_up', spline(JR1, (.74, 3.492, .5025), (.65, 3.565, .5035), (.56, 3.610, .5035), (.48, 3.632, .5015), JR2, tension=True), s=(3, 3, 2))
add('REF_lo', spline(JR1, (.79, 3.445, .484), (.70, 3.538, .479), (.58, 3.606, .478), (.49, 3.632, .4795), JR2, tension=True), s=(3, 3, 2))
VA = np.array([.774, 3.442, .266])
add('VAL', spline(VA, (.735, 3.500, .315), (.675, 3.554, .364), (.58, 3.606, .3895), (.40, 3.655, .4015), (.2, 3.682, .4055), c('val', 0)), True, (3, 3, 2))
add('RBOT', spline(aR[-1], (.858, 3.17, .226), (.838, 3.30, .243), VA), s=(3, 5, 3))
add('VALB', spline(VA, (.66, 3.520, .283), (.45, 3.590, .300), (.22, 3.637, .312), c('val', -1)), s=(4, 5, 3))
FUEL = np.stack([np.full(65, .83), 2.796 + .083 * np.cos(np.linspace(0, 2 * np.pi, 65)), .887 + .083 * np.sin(np.linspace(0, 2 * np.pi, 65))], 1)  # filler door, laid on the finished skin

# ── outlines that lie on the finished skin (details.json, picked in the photos): glass, clear lamp windows, black glass borders ──
D = json.load(open(os.path.join(HERE, 'details.json')))
def ring(P, r=.012):  # closed outline with rounded corners
    from shapely.geometry import Polygon
    P = np.array(P); c = P.mean(0); u, s, vt = np.linalg.svd(P - c); q = (P - c) @ vt.T; pg = Polygon(q[:, :2]).buffer(-r).buffer(r); b = np.array(pg.exterior.coords); from scipy.interpolate import griddata
    h = griddata(q[:, :2], q[:, 2], b, 'linear'); n = griddata(q[:, :2], q[:, 2], b, 'nearest'); return resample(np.c_[b, np.where(np.isnan(h), n, h)] @ vt + c, .01)
for n_, r_ in (('GLF', .010), ('GLR', .010), ('GLQ', .010), ('TWQ', .004), ('TWL', .004)): add(n_, ring(D[n_], r_))
for n_, c_ in (('WSF', 'c_ws'), ('RGF', 'c_rg')): q_ = resample(np.array(D[n_]), .012); q_[0], q_[-1] = near(L[c_], q_[0]), near(L[c_], q_[-1]); add(n_, q_)

# loose points that shape a panel between the lines: x, y, z, sigma in mm
PTS = [(.858, 1.0, .245, 3), (.855, 1.8, .245, 3),
       (.30, 1.70, 1.4285, 2), (.45, 1.70, 1.419, 2), (.30, 1.30, 1.4015, 2), (.30, 2.20, 1.3985, 2),
       (.30, .75, 1.234, 3), (.30, 2.85, 1.252, 3), (.30, -.30, .909, 2), (.30, 0, .969, 2), (.30, -.55, .834, 2.5), (.15, 3.45, 1.0975, 2), (.40, 3.40, 1.094, 2.5)]
