"""Scale renders/side.png (ortho 5.3 m over 1600 px, centred y=1.40 m, z=1.0 m) to the blueprint
side view (173.1 px/m, front axle x=214.5, ground y=329.5) and write a side-by-side stack + 50% blend."""
import sys, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'side.png')
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'deep-work', 'round-1', 'side_vs_bp.png')
S, FX, GY = 173.1, 214.5, 329.5
r = Image.open(src).convert('RGB'); W, H = r.size; ppm = W / 5.3
k = S / ppm
r = r.resize((int(W * k), int(H * k)), Image.LANCZOS)
# render pixel of (y=0 axle, z=0 ground): x = W/2 + (0-1.40)*ppm, y = H/2 + 1.0*ppm
ax = (W / 2 - 1.40 * ppm) * k; gy = (H / 2 + 1.0 * ppm) * k
bp = Image.open(os.path.join(ROOT, '.refs', 'bp_2018_hyundai_elantra.jpg')).convert('RGB')
box = (40, 50, 880, 350)
bpc = bp.crop(box)
rc = r.crop((int(ax - (FX - box[0])), int(gy - (GY - box[1])), int(ax - (FX - box[0])) + bpc.width, int(gy - (GY - box[1])) + bpc.height))
Z = 2
bpc, rc = bpc.resize((bpc.width * Z, bpc.height * Z)), rc.resize((rc.width * Z, rc.height * Z))
stack = Image.new('RGB', (bpc.width, bpc.height * 3), 'white')
stack.paste(rc, (0, 0)); stack.paste(bpc, (0, bpc.height)); stack.paste(Image.blend(rc, bpc, 0.5), (0, bpc.height * 2))
stack.save(out); print('wrote', out)
