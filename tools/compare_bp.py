"""Overlay our orthographic silhouettes (tools/silhouette.py, 200 px/m) on the-blueprints.com
2017 Elantra four-view (.refs/bp_2018_hyundai_elantra.jpg) and print profile differences.
Blueprint scale from its wheels: front axle x=214.5, rear axle x=682 (2.70 m) -> 173.1 px/m, ground y=329.5.
Usage: python tools/compare_bp.py <dir with sil_*.png>  -> writes overlay_side.png, overlay_top.png, profile.txt"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
D = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bp = np.asarray(Image.open(os.path.join(ROOT, '.refs', 'bp_2018_hyundai_elantra.jpg')).convert('RGB')).astype(int)
R, G, B = bp[..., 0], bp[..., 1], bp[..., 2]
car = ((R > 110) & (G < 90) & (B < 90)) | (bp.sum(2) < 330)
S = 173.1; FX, GY = 214.5, 329.5
PX = 200
out = []

def env_bp(x0, x1, y0, y1):
    top = {}; bot = {}
    for x in range(x0, x1):
        ys = np.where(car[y0:y1, x])[0]
        if len(ys): top[x] = ys.min() + y0; bot[x] = ys.max() + y0
    return top, bot

# ---- side: blueprint metres  y_m = (x - FX)/S (rearwards), h = (GY - y)/S
bt, bb = env_bp(55, 870, 60, 340)
sil = np.asarray(Image.open(os.path.join(D, 'sil_side.png')))[..., 3] > 128
H, W = sil.shape
# silhouette.py side cam: centre y=1.35 m, z=0.75 m, nose on the left
def our_side(ym):
    c = int(round(W / 2 + (ym - 1.35) * PX))
    if c < 0 or c >= W: return None
    ys = np.where(sil[:, c])[0]
    if not len(ys): return None
    return 0.75 + (H / 2 - ys.min()) / PX, 0.75 + (H / 2 - ys.max()) / PX
cols = np.where(sil.any(0))[0]
o_front = 1.35 + (cols.min() - W / 2) / PX; o_rear = 1.35 + (cols.max() - W / 2) / PX
bxs = sorted(bt); b_front = (bxs[0] - FX) / S; b_rear = (bxs[-1] - FX) / S
out.append('SIDE  nose / tail (m from front axle): ours %.3f / %.3f   blueprint %.3f / %.3f   Hyundai spec -0.880 / 3.690' % (o_front, o_rear, b_front, b_rear))
out.append('  y(m)   top bp  top ours  diff(mm)   | bottom bp  bottom ours')
for ym in np.arange(-0.85, 3.70, 0.15):
    x = int(round(FX + ym * S))
    o = our_side(ym)
    if x in bt and o:
        tb = (GY - bt[x]) / S; lb = (GY - bb[x]) / S
        out.append('  %5.2f   %.3f   %.3f   %+5.0f      |  %.3f   %.3f' % (ym, tb, o[0], (o[0] - tb) * 1000, lb, o[1]))
# overlay image on the blueprint crop, upscaled 2x
crop = Image.open(os.path.join(ROOT, '.refs', 'bp_2018_hyundai_elantra.jpg')).convert('RGB').crop((40, 50, 880, 350))
crop = Image.blend(crop, Image.new('RGB', crop.size, 'white'), 0.45).resize((crop.width * 2, crop.height * 2))
d = ImageDraw.Draw(crop)
pts_t = []; pts_b = []
for c in cols:
    ym = 1.35 + (c - W / 2) / PX
    ys = np.where(sil[:, c])[0]
    zt = 0.75 + (H / 2 - ys.min()) / PX; zb = 0.75 + (H / 2 - ys.max()) / PX
    X = (FX + ym * S - 40) * 2
    pts_t.append((X, (GY - zt * S - 50) * 2)); pts_b.append((X, (GY - zb * S - 50) * 2))
d.line(pts_t, fill=(0, 90, 255), width=3); d.line(pts_b, fill=(0, 90, 255), width=3)
for xa in (FX, FX + 2.7 * S):
    d.line([((xa - 40) * 2, 0), ((xa - 40) * 2, crop.height)], fill=(0, 160, 0), width=1)
d.text((10, 10), 'blue = our model silhouette (same scale), red = blueprint. Green = axles', fill=(0, 0, 0))
crop.save(os.path.join(D, 'overlay_side.png'))

# ---- top: blueprint top view y range 440..820, centre line found from body width at the B-pillar
tt, tb = env_bp(55, 870, 440, 830)
silt = np.asarray(Image.open(os.path.join(D, 'sil_top.png')))[..., 3] > 128
Ht, Wt = silt.shape
FXt = FX + 3  # top view sits 3 px right of the side view (nose at 70 vs 67)
xb = int(FXt + 1.3 * S); cy = (tt[xb] + tb[xb]) / 2
out.append('TOP   half width (m)  y(m)  blueprint  ours  diff(mm)')
# silhouette.py top cam: rotated 90 deg, nose on the left, centre y=1.35
def our_top(ym):
    c = int(round(Wt / 2 + (ym - 1.35) * PX))
    if c < 0 or c >= Wt: return None
    ys = np.where(silt[:, c])[0]
    return (ys.max() - ys.min()) / 2 / PX if len(ys) else None
for ym in np.arange(-0.85, 3.70, 0.25):
    x = int(round(FXt + ym * S)); o = our_top(ym)
    if x in tt and o:
        hb = (tb[x] - tt[x]) / 2 / S
        out.append('        %5.2f   %.3f   %.3f   %+5.0f' % (ym, hb, o, (o - hb) * 1000))
crop = Image.open(os.path.join(ROOT, '.refs', 'bp_2018_hyundai_elantra.jpg')).convert('RGB').crop((40, 430, 880, 830))
crop = Image.blend(crop, Image.new('RGB', crop.size, 'white'), 0.45).resize((crop.width * 2, crop.height * 2))
d = ImageDraw.Draw(crop); pa = []; pb = []
for c in np.where(silt.any(0))[0]:
    ym = 1.35 + (c - Wt / 2) / PX; ys = np.where(silt[:, c])[0]
    X = (FXt + ym * S - 40) * 2
    pa.append((X, (cy - (Ht / 2 - ys.min()) / PX * S - 430) * 2)); pb.append((X, (cy + (ys.max() - Ht / 2) / PX * S - 430) * 2))
d.line(pa, fill=(0, 90, 255), width=3); d.line(pb, fill=(0, 90, 255), width=3)
crop.save(os.path.join(D, 'overlay_top.png'))
txt = '\n'.join(out); print(txt)
open(os.path.join(D, 'profile.txt'), 'w').write(txt + '\n')
