"""Seats, dash, steering wheel, cabin fan and filter. z faces the person looking at it; for the dash that is the driver, so the driver's side is -x."""
from kit import *
from reg import part


def headrest(y, z, w=250, h=170):
    s = SDF(2, 12).box((0, y + h / 2, z), (w, h, 92), 40).box((0, y + h * .62, z + 16), (w * .8, h * .5, 70), 32, k=20); c = s.mesh(12000)
    st = join([sweep(bend([(x, y - 130, z - 8), (x, y + 30, z - 8)], 1), 6, 16) for x in (-72, 72)]); gd = join([join(cyl(12, 60, -52, 1, 28), lathe([(0, 8), (17, 8), (19, 14), (0, 17)], 1, 32)).up().t(x, y - 34, z - 8) for x in (-72, 72)]); return c, st, gd


def seam(p, r=1.5): return sweep(np.asarray(p, float), r, 8)


def stripes(m, step, ax=0, d=.9, w=5): # stitched channels pressed into a panel
    v = m.v.copy(); return m


@part('seats')
def seats(P):
    P.view = dict(az=32, el=16, cut='x', v=[{}, dict(az=26, el=18)])
    P.variant('Front seat'); tilt = 16
    def cush(ins=0):
        s = SDF(2.6, 20).box((0, 0, 0), (500 - 2 * ins, 118 - 2 * ins, 520 - 2 * ins), 44 - ins, rot=(-6, 0, 0))
        for x in (-1, 1): s.cap([(x * 214, 22, -200), (x * 220, 36, 60), (x * 206, 26, 228)], [40 - ins, 46 - ins, 40 - ins], k=26)
        return s.cap([(-160, 18, 232), (160, 18, 232)], 44 - ins, k=26)
    def back(ins=0):
        s = SDF(2.6, 20).ext(poly([(-236, 20), (236, 20), (244, 330), (196, 600), (110, 650), (-110, 650), (-196, 600), (-244, 330)], 60).buffer(-ins), -46 + ins, 46 - ins, 34 - ins)
        for x in (-1, 1): s.cap([(x * 196, 70, 34), (x * 208, 280, 58), (x * 172, 520, 34)], [40 - ins, 48 - ins, 36 - ins], k=30)
        return s.cap([(-70, 130, 22), (70, 130, 22)], 52 - ins, k=60)
    B = lambda m: m.rx(-tilt).t(0, 20, -226)
    def groove(s, bk):
        if bk:
            for x in (-1, 1): s.cut('cap', [(x * 142, 60, 56), (x * 150, 300, 64), (x * 118, 560, 54)], 5, k=5)
            s.cut('cap', [(-118, 560, 54), (0, 572, 50), (118, 560, 54)], 5, k=5)
        else:
            for x in (-1, 1): s.cut('cap', [(x * 152, 82, -210), (x * 158, 66, 40), (x * 150, 58, 190)], 5, k=5)
            s.cut('cap', [(-150, 58, 190), (0, 56, 196), (150, 58, 190)], 5, k=5)
        return s
    cc = groove(cush(), 0).shell(4.5).mesh(60000); bc = groove(back(), 1).shell(4.5).mesh(60000)
    P.add('Seat cushion cover', cc, 'fabric', ex=(0, 60, 260), note='Gray cloth. Hog rings hold it to the foam; vacuum first, then blot, never soak: there is wiring below.'); P.add('Cushion foam', cush(6).mesh(24000), 'yellowFoam', ex=(0, 30, 90), note='Sagging on the driver side is normal wear. Foam can be swapped by itself.')
    P.add('Backrest cover', B(bc), 'fabric', ex=(0, 90, 200), note='The side airbag opens through the outer seam. Never fit tight seat covers over it.'); P.add('Backrest foam', B(back(6).mesh(24000)), 'yellowFoam', ex=(0, 90, 40), note='')
    # centre panels, slightly proud, with fine stitched lines
    pc = lambda m: m; q = SDF(1.8, 6).ext(poly([(-138, -200), (138, -200), (142, 40), (134, 176), (-134, 176), (-142, 40)], 26), 0, 60, 6, 'y'); 
    cu = cush().mesh(50000); bk = back().mesh(50000)
    def panel(host, poly_, axis, off): # lay a thin panel on the cushion by projecting a grid
        from p_body import Drape
        D = Drape(host, axis); b = poly_.bounds; xs, ys = np.arange(b[0], b[2] + 1, 4.), np.arange(b[1], b[3] + 1, 4.); gx, gy = np.meshgrid(xs, ys, indexing='ij'); h = D(gx.ravel(), gy.ravel()).reshape(gx.shape)
        import scipy.ndimage as nd; h = nd.gaussian_filter(h, 3); wv = .5 + .5 * np.cos((gx + 9 * np.sin(gy / 42)) / 11 * np.pi); edge = np.clip(shapely.distance(shapely.boundary(poly_), shapely.points(gx, gy)) / 9, 0, 1); edge[~shapely.contains_xy(poly_, gx, gy)] = 0; h = h + off * np.sqrt(edge) - 1.3 * wv ** 6 * edge - (1 - edge) * 3
        n0, n1 = gx.shape; i, j = np.meshgrid(np.arange(n0 - 1), np.arange(n1 - 1), indexing='ij'); a = (i * n1 + j).ravel(); f = np.stack([a, a + n1, a + n1 + 1, a, a + n1 + 1, a + 1], 1).reshape(-1, 3); ins = shapely.contains_xy(poly_.buffer(3), gx.ravel(), gy.ravel()); f = f[ins[f].all(1)]
        v = np.stack([gx.ravel(), h.ravel(), gy.ravel()], 1) if axis == 1 else np.stack([gx.ravel(), gy.ravel(), h.ravel()], 1); u, k = np.unique(f, return_inverse=True); f = k.reshape(-1, 3); return M(v[u], f[:, ::-1] if axis == 1 else f)
    P.add('Cushion center panel', panel(cu, poly([(-140, -196), (140, -196), (146, 40), (138, 176), (-138, 176), (-146, 40)], 26), 1, 5), 'fabricInsert', ex=(0, 100, 300), note='The patterned insert.', open=True); P.add('Backrest center panel', B(panel(bk, poly([(-128, 74), (128, 74), (138, 300), (108, 548), (-108, 548), (-138, 300)], 30), 2, 5)), 'fabricInsert', ex=(0, 120, 270), note='', open=True)
    c, st, gd = headrest(700, 0); P.add('Headrest', [(B(c), 'fabric')], ex=(0, 260, 0), note='Set the middle of it level with your ears. It is there for your neck in a rear-end hit.'); P.add('Headrest posts and guides', [(B(st), 'chrome'), (B(gd), 'blackPlastic')], ex=(0, 170, 0), note='')
    fr = join([sweep(bend([(x * 214, 0, -14), (x * 218, 330, -14), (x * 170, 590, -14), (x * 60, 622, -14), (0, 622, -14)], 60), 12, 20, inner=2) for x in (-1, 1)] + [ext(soft(rect(60, 330, 24, 0, 160), 10).difference(uni(circ(14, 0, 110), circ(18, 0, 210))), 3, 1).ry(90).t(x * 224, 0, -4) for x in (-1, 1)] + [sweep(np.array([(-214, 60, -20), (214, 60, -20)]), 11, 20)])
    wr = join([sweep(np.array([(x + 6 * np.sin(t / 14.), t, -16) for t in np.arange(110., 520., 8)]), 1.8, 8) for x in (-90, -30, 30, 90)] + [sweep(np.array([(-212, y, -16), (212, y, -16)]), 2.2, 8) for y in (150, 250, 350, 450)]); P.add('Backrest frame', [(B(fr), 'eCoat'), (B(wr), 'galv')], ex=(0, 90, -150), note='Steel frame with a spring mat for your back.')
    cf = join([sweep(bend([(x * 206, -58, -230), (x * 206, -62, 225), (0, -52, 240)], 40), 13, 20, inner=2) for x in (-1, 1)] + [sweep(np.array([(-206, -58, -210), (206, -58, -210)]), 12, 20)] + [ext(soft(rect(420, 56, 14), 8), 3, 1).ry(90).t(x * 220, -64, 0) for x in (-1, 1)]); zg = join([sweep(np.array([(x + (12 if i % 2 else -12), -66 - 6 * np.sin(np.pi * i / 22), -200 + i * 19) for i in range(23)]), 2, 8) for x in (-120, -40, 40, 120)])
    P.add('Cushion frame and springs', [(cf, 'eCoat'), (zg, 'springBlack')], ex=(0, -70, 0), note='')
    rl = join([join(ext(rect(560, 4, 1), 34, .6).ry(90).t(x * 205 - 17, -152, 0), [box(4, 22, 560, .6).t(x * 205 + s * 15, -142, 0) for s in (-1, 1)], [box(40, 5, 40, 2).t(x * 205, -154, z) for z in (-290, 290)]) for x in (-1, 1)]); up = join([box(22, 26, 420, 3).t(x * 205, -130, 0) for x in (-1, 1)] + [ext(soft(poly([(-60, 0), (60, 0), (36, 56), (-36, 56)], 8), 4), 5, 1).ry(90).t(x * 214, -124, z) for x in (-1, 1) for z in (-140, 140)])
    P.add('Seat tracks', [(rl, 'galv'), (up, 'steel')], ex=(0, -160, 0), note='Four bolts hold the seat to the floor. If it rocks or clicks, start with these. A coin in the track stops it sliding.'); P.add('Track bolts (4)', join([bolt(10, 24).up().t(x * 205, -150, z) for x in (-205 / 205, 1) for z in (-292, 292)]), 'zinc', ex=(0, -110, 0), note='')
    P.add('Slide bar', sweep(bend([(-196, -132, 60), (-196, -134, 262), (196, -134, 262), (196, -132, 60)], 26), 6, 16), 'blackPaint', ex=(0, -150, 160), note='Lift to slide the seat.')
    P.add('Side trim and handles', [(SDF(2, 8).ext(poly([(-250, -128), (240, -120), (252, -70), (120, -36), (-170, -18), (-262, 10), (-276, -60)], 26), -7, 7, 5, 'x', at=(-262, 0, 0)).cut('ext', poly([(-240, -118), (230, -110), (240, -76), (116, -46), (-172, -28), (-252, 0), (-264, -56)], 20), 1, 20, 2, 'x', at=(-262, 0, 0)).mesh(12000), 'blackPlastic'), (join(SDF(1.2, 5).cap([(-280, -74, 120), (-284, -70, -20)], [13, 10]).mesh(3000), SDF(1.2, 5).cap([(-280, -46, -90), (-284, -34, -190)], [11, 9]).mesh(3000)), 'greyPlastic')], ex=(-160, -20, 0), note='Long lever: height. Short lever: backrest angle.')
    P.add('Belt buckle', [(join(SDF(1, 3).box((262, 40, -170), (28, 86, 44), 8, rot=(14, 0, 0)).cut('box', (262, 86, -158), (6, 30, 26), 1, rot=(14, 0, 0)).mesh(5000)), 'blackPlastic'), (box(20, 6, 24, 2).rx(14).t(262, 80, -146), 'redPlastic'), (ext(hull((0, -8, 12), (0, -130, 14)), 4, 1).ry(90).rx(14).t(260, 12, -178), 'zinc')], ex=(130, 0, 0), note='A bad switch or a coin in the slot keeps the seat belt light on.')
    P.add('Occupant sensor and wiring', [(ext(uni(rect(200, 180, 30), rect(24, 260, 6, 0, -80)), 1.4, .2).up().t(0, 40, -20), 'clearPlastic'), (join([sweep(spline([(140, -80, -120), (150, -120, -60), (120, -140, 40), (150, -146, 120)], 40), 5, 12)]), 'loom'), (plug(34, 18, 26, 6)[0].up().t(150, -150, 130), 'yellowPlastic')], ex=(0, -250, 80), note='Yellow plugs are airbag circuits. A loose one after moving the seat turns on the airbag light: battery off before touching it.')
    P.variant('Rear bench'); W = 1240
    def rc(ins=0): return SDF(4.5, 24).box((0, 0, 0), (W - 2 * ins, 130 - 2 * ins, 500 - 2 * ins), 50 - ins, rot=(-7, 0, 0)).cap([(-540, 10, 220), (540, 10, 220)], 50 - ins, k=30)
    g = rc(); 
    for x in (-215, 215): g.cut('cap', [(x, 96, -230), (x * 1.02, 74, 40), (x, 58, 236), (x, 10, 276)], 7, k=8)
    P.add('Cushion', [(g.mesh(50000), 'fabric')], ex=(0, 0, 200), note='Lifts off: pull up hard at each front corner to pop the clips. The fuel pump cover is underneath.')
    def rb(x0, x1): s = SDF(4.5, 26).box(((x0 + x1) / 2, 320, 0), (x1 - x0, 620, 110), 44); s.cap([(x0 + 60, 130, 26), (x1 - 60, 130, 26)], 46, k=60).cut('cap', [(x0 + 60, 520, 62), (x1 - 60, 520, 62)], 6, k=7); return s
    b6, b4 = rb(-W / 2, 150), rb(158, W / 2); b6.cut('cap', [(-215, 60, 70), (-215, 320, 60), (-215, 600, 56)], 7, k=8); R = lambda m: m.rx(-20).t(0, 30, -230)
    P.add('Backrest, 60 side', R(b6.mesh(36000)), 'fabric', ex=(-130, 60, 0), note='Folds down for long cargo.'); P.add('Backrest, 40 side', R(b4.mesh(26000)), 'fabric', ex=(130, 60, 0), note='')
    hs = [headrest(650, 0, 230 if x else 190, 120) for x in (-1, 0, 1)]; X = (-400, 0, 390); P.add('Headrests (3)', [(R(join([h[0].t(x, 0, 0) for h, x in zip(hs, X)])), 'fabric'), (R(join([h[1].t(x, 0, 0) for h, x in zip(hs, X)])), 'chrome'), (R(join([h[2].t(x, 0, 0) for h, x in zip(hs, X)])), 'blackPlastic')], ex=(0, 220, 0), note='')
    P.add('Seat pan wire and clips', join([sweep(bend([(-560, -74, -210), (-560, -76, 214), (560, -76, 214), (560, -74, -210), (-560, -74, -210)], 40), 5, 12)] + [sweep(np.array([(x, -74, -210), (x, -76, 214)]), 4, 10) for x in (-300, 0, 300)] + [box(40, 26, 24, 4).t(x, -88, 214) for x in (-420, 420)]), 'springBlack', ex=(0, -160, 0), note='The two front clips hold the cushion down.')
    bz = [(-250, 1), (-170, 1), (180, 1), (260, 1)]; P.add('Belt buckles', [(join([box(26, 70, 40, 7).t(x, 92, -196) for x, _ in bz]), 'blackPlastic'), (join([box(18, 5, 22, 2).t(x, 129, -196) for x, _ in bz]), 'redPlastic')], ex=(0, 90, 60), note='')
    P.add('Child seat anchors', join([sweep(bend([(x - 14, 50, -262), (x - 14, 56, -222), (x + 14, 56, -222), (x + 14, 50, -262)], 6), 3, 12) for x in (-500, -290, 290, 500)]), 'steel', ex=(0, 40, 120), note='LATCH bars hidden where the cushion meets the backrest, in the two outer seats.'); P.add('Fold latches', join([join(box(40, 60, 30, 5), cyl(7, 30, 0, 1, 20).ry(90).t(20 * s, 10, 0)).t(s * 622, 640, 0) for s in (-1, 1)]).rx(-20).t(0, 30, -230), 'zinc', ex=(0, 120, -120), note='')


@part('steeringWheel')
def steeringWheel(P):
    P.view = dict(az=20, el=14, cut='x', nofloor=1); R = 184
    a = np.linspace(0, 360, 181)[:-1]; prof = np.array([(14.5 * np.cos(t), 16.5 * np.sin(t) + 1.6 * np.sin(2 * t)) for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)])
    ring = [(R * sin(t), R * cos(t), 0) for t in a]
    rr = []
    for t in a: c = R * np.array([sin(t), cos(t), 0]); u = np.array([sin(t), cos(t), 0]); g = 1 + .1 * (np.exp(-((min(abs(t - 58), abs(t - 302))) / 13.) ** 2)); rr.append([c + u * p[0] * g + np.array([0, 0, p[1] * g]) for p in prof])
    P.add('Rim', skin(rr + [rr[0]]), 'leather', note='Wrapped over foam on a steel ring. Dish soap and water keep it from going shiny.')
    P.add('Rim steel core', torus(R, 5.2, 180, 20), 'steel', ex=(0, 0, -60), note='')
    s = SDF(1.3, 14)
    for A, w in ((86, 24), (-86, 24)): d = np.array([sin(A), cos(A), 0]); n = np.array([-d[1], d[0], 0]); s.cap([d * 60 + (0, 2, -26), d * 120 + (0, 0, -20), d * 172 + (0, 0, -4)], [26, 25, 15], k=14)
    s.cap([(0, -60, -28), (0, -120, -20), (0, -172, -4)], [30, 25, 14], k=16).cyl((0, 0, -62), (0, 0, -16), 80, 92, rnd=14, k=16); s.cut('cyl', (0, 0, -18), (0, 0, 60), 78, rnd=6, k=5); s.cut('cyl', (0, 0, -90), (0, 0, -30), 24, rnd=1)
    P.add('Back cover and spokes', s.mesh(40000), 'blackPlastic', ex=(0, 0, -110), note='')
    pd = [(-152, 26), (-84, 34), (-84, -40), (-134, -30), (-156, -6)]
    def pod(sx): p = soft(poly([(sx * x, y) for x, y in pd], 12), 0); return p
    tr = []
    for sx in (-1, 1): tr.append(ext(soft(poly([(sx * 160, -8), (sx * 138, -40), (sx * 92, -56), (sx * 44, -96), (sx * 24, -164), (sx * 13, -160), (sx * 30, -86), (sx * 84, -44), (sx * 132, -31), (sx * 152, -4)], 5), 0), 7, 2.4).t(0, 0, 0))
    P.add('Silver trim', join(tr), 'silverTrim', ex=(0, -10, 60), note='')
    P.add('Button pods', [(join([ext(pod(sx), 9, 2.4).t(0, 0, 0) for sx in (-1, 1)]), 'glossPlastic')], ex=(0, 0, 70), note='Left: volume, track and voice. Right: cruise and the trip screen.')
    bt = []; ic = []
    for sx in (-1, 1):
        for x, y, w, h in ((-132, 14, 26, 15), (-132, -12, 26, 15), (-102, 18, 22, 16), (-102, -2, 22, 14), (-102, -22, 22, 14)): bt.append(box(w, h, 5, 2.4).t(sx * x, y, 9.6))
    T = lambda s_, x, y, z=12.1, sz=6.4: text(s_, sz, .3, z, x, y); ic = [T('+', -132, 14), T('-', -132, -12, sz=9), T('MODE', -102, 18, sz=4.6), T('SEEK', -102, -2, sz=4.6), T('MUTE', -102, -22, sz=4.4), T('RES+', 132, 14, sz=5.4), T('SET-', 132, -12, sz=5.4), T('CRUISE', 102, 18, sz=4), T('CANCEL', 102, -2, sz=3.8), T('OK', 102, -22, sz=5.6)]
    P.add('Buttons', [(join(bt), 'blackPlastic'), (join(ic), 'whitePaint')], ex=(0, 0, 105), note='If several stop at once, suspect the clock spring, not the buttons.')
    b = SDF(1.2, 10).ext(soft(poly([(-82, 44), (-52, 66), (52, 66), (82, 44), (78, -34), (44, -78), (-44, -78), (-78, -34)], 20), 0), -14, 17, 12).ball((0, 0, 8), (70, 60, 16), k=16); bh = SDF(1.2, 8).ext(soft(poly([(-76, 40), (-49, 61), (49, 61), (76, 40), (72, -32), (41, -73), (-41, -73), (-72, -32)], 18), 0), -20, 12, 10); c = b.shell(3).cut('box', (0, 0, -20), (150, 130, 20), 8).mesh(30000)
    lg = ell(17, 9).difference(ell(14.4, 6.8)); P.add('Airbag cover', [(c, 'dashBlack')], ex=(0, 0, 170), note='Tears open along hidden lines. No stickers, no glued-on trim.'); P.add('Emblem', [(join(ext(lg, 2.4, .6), body_h()).t(0, 4, 24), 'chrome')], ex=(0, 0, 205), note='')
    P.add('Airbag, folded', [(SDF(1.4, 6).box((0, -2, -2), (118, 96, 18), 9).cap([(-50, 20, 8), (50, 20, 8)], 7, k=5).cap([(-50, 0, 9), (50, 0, 9)], 7, k=5).cap([(-46, -22, 8), (46, -22, 8)], 7, k=5).mesh(9000), 'whitePlastic')], ex=(0, 0, 130), note='Explosive device. Leave it alone: unplugging it wrong can set it off. This is dealer or trained-shop work.')
    P.add('Inflator', [(lathe([(0, -44), (33, -44), (35, -40), (35, -26), (46, -26), (46, -23), (35, -23), (35, -13), (32, -11), (0, -11)], 1.4, 72) - join([cyl(3, 10, -32, .1, 12).t(41, 0, 0).rz(i * 90 + 45) for i in range(4)]), 'zinc'), (plug(16, 10, 14, 2)[0].back().t(0, 0, -44), 'yellowPlastic')], ex=(0, 0, 90), note='')
    cs = join(lathe([(27, -92), (54, -92), (54, -74), (27, -74)], 1.4, 80), box(44, 26, 16, 3).t(0, -60, -84)); P.add('Clock spring', [(cs, 'blackPlastic'), (join([sweep(np.array([((30 + 5.5 * t / 360) * cos(t), (30 + 5.5 * t / 360) * sin(t), -72.6) for t in np.arange(0, 1300, 6.)]), rect(1, 1.2, .3)) ]), 'copper'), (plug(26, 12, 16, 6)[0].down().t(0, -72, -84), 'yellowPlastic')], ex=(0, 0, -190), note='A coiled ribbon that keeps the horn, buttons and airbag wired while the wheel turns. When it breaks: airbag light, dead horn.')
    hub = lathe([(11, -60), (26, -60), (26, -34), (58, -30), (58, -25), (11, -25)], 1.2, 72) - polar(cyl(6, 20, -40, .1, 20).t(43, 0, 0), 6); arms = join([sweep(np.array([(50 * sin(A), 50 * cos(A), -28), (120 * sin(A), 120 * cos(A), -16), (R * sin(A), R * cos(A), 0)]), 6.5, 16) for A in (86, -86, 172, 188)]); P.add('Steel hub and arms', [(hub, 'castAlu'), (arms, 'steel')], ex=(0, 0, -50), note='Mark the hub and shaft before pulling the wheel so it goes back straight.')
    P.add('Center nut', nut(14, 11, True, 22).t(0, 0, -25), 'zincYellow', ex=(0, 0, 40), note=''); P.add('Column shaft', join(gear(36, .5, 34, 0, .3, -59), cyl(9, 90, -148, 1, 40), thread(14, 24, -26)), 'steel', ex=(0, 0, -270), note='Wheel off-center while driving straight is an alignment job, not a reason to move the wheel on this shaft.')


def body_h(): return ext(sa.skew(uni(rect(2.6, 11, .6, -4.6, 0), rect(2.6, 11, .6, 4.6, 0), rect(9, 2.4, .6)), xs=18), 2.4, .5)


def knob(r, h): return join(lathe([(0, 0), (r, 0), (r - 1, h), (r - 3, h + 1.4), (0, h + 1.4)], 1, 64), polar(box(1.2, 1.6, h - 3, .3).t(r - .3, 0, h / 2), 40))


@part('dash')
def dash(P):
    P.view = dict(az=-14, el=20, cut='x'); W = 1400; dx = -370 # driver at -x
    top = SDF(4, 24).cap([(-650, 150, -120), (-370, 178, -110), (0, 160, -110), (650, 150, -120)], [70, 74, 66, 64]).ext(poly([(-690, -20), (690, -20), (700, 120), (660, 190), (-660, 190), (-700, 120)], 40), -330, -90, 30, k=30).cap([(-560, 188, -60), (-370, 206, -50), (-190, 188, -60)], [38, 48, 36], k=30)
    top.cut('box', (dx, 126, 0), (330, 120, 200), 40, k=8).cut('box', (0, 122, 0), (330, 126, 150), 22, k=6).cut('box', (0, 0, -200), (1180, 200, 190), 40)
    for x in (-600, 600): top.cut('box', (x, 98, -20), (130, 74, 130), 20, k=5)
    for i in range(24): top.cut('box', (-560 + i * 48.7, 236, -262), (34, 80, 9), 4)
    P.add('Dash top', top.mesh(90000), 'dashBlack', ex=(0, 170, -40), note='One big soft panel. Heater core, evaporator and beam all sit behind it, which is why those jobs take a day.')
    low = SDF(4, 20).ext(poly([(-690, -170), (-190, -170), (-180, 34), (-690, 40)], 34), -250, -76, 26).cap([(-660, 20, -96), (-200, 20, -96)], 30, k=20).cut('box', (dx, -50, -190), (420, 200, 180), 30).cut('box', (dx, 60, -60), (150, 150, 160), 50, k=8); P.add('Knee panel, driver side', low.mesh(26000), 'dashBlack', ex=(-60, -60, 90), note='Pops off for the fuse box, brake light switch and steering column. Interior fuses are behind a small door at the left end.')
    # trim line
    ln = lambda x0, x1, y: sweep(spline([(x0, y, -58), ((x0 + x1) / 2, y - 6, -44), (x1, y, -62)], 30), rect(5, 9, 2), up=(0, 1, 0)); P.add('Silver trim line', join(ln(190, 660, 44), ln(-660, -545, 44)), 'silverTrim', ex=(0, 60, 140), note='')
    # cluster
    hood_ = SDF(2, 10).box((dx, 124, -100), (300, 112, 60), 30).cut('box', (dx, 124, -56), (282, 96, 60), 24).mesh(12000); f = []; hd = []; tx = []; rg = []
    for x, lab, a1 in ((-82, [str(i) for i in range(8)], .28), (82, ['0', '20', '40', '60', '80', '100', '120', '140', '160'], .22)):
        c = np.array([dx + x, 122, -90]); f.append(cyl(46, 3, 0, .4, 80).t(*c)); rg.append(tube(47.5, 45, 6, 0, .8, 80).t(*c)); n = len(lab); A = [225 - 270 * i / (n - 1) for i in range(n)]
        for i, l in enumerate(lab): tx.append(text(l, 7.5 if n < 9 else 6, .3, 0, 0, 0).t(*(c + (32 * cos(A[i]), 32 * sin(A[i]) - 2.2, 3))))
        for j in range((n - 1) * 5 + 1): t = 225 - 270 * j / ((n - 1) * 5); tx.append(box(5 if j % 5 == 0 else 2.6, .8 if j % 5 else 1.4, .3, .1).t(41.4, 0, 0).rz(t).t(*(c + (0, 0, 3.1))))
        hd.append(join(ext(poly([(-8, -1.6), (36, -.5), (36, .5), (-8, 1.6)], .3), 1.2, .3).rz(225 - 270 * a1 * .35), cyl(6, 5, 0, 1, 32)).t(*(c + (0, 0, 5))))
    scr = box(62, 74, 2, 4).t(dx, 122, -88); st = join(text('P', 20, .4, 0, 0, 0).t(dx, 128, -86.8), text('72 F', 8, .4, 0, 0, 0).t(dx, 108, -86.8), text('A 214.6 mi', 6, .4, 0, 0, 0).t(dx, 95, -86.8)); P.add('Instrument cluster', [(hood_, 'blackPlastic'), (join(f), 'piano'), (join(rg), 'silverTrim'), (scr, 'screen'), (join(tx, st), 'screenText'), (join(hd), 'redSolid')], ex=(-40, 60, 150), note='Rev counter left, speed right, trip screen in the middle. One piece: the odometer lives in it, so a used one needs programming.')
    P.add('Cluster lens', [(box(272, 88, 2.4, 20).rx(-6).t(dx, 124, -66), 'pane')], ex=(-40, 60, 210), note='Scratches easily: microfiber only.')
    # centre stack
    bz = SDF(1.6, 6).box((0, 122, -84), (318, 116, 40), 16).cut('box', (0, 126, -56), (172, 100, 40), 6, k=2); 
    for x in (-126, 126): bz.cut('box', (x, 122, -70), (50, 98, 90), 10, k=3)
    P.add('Center bezel', [(bz.mesh(26000), 'piano'), (join([sweep(bend([(-160, 64, -62), (-164, 178, -62), (164, 178, -62), (160, 64, -62), (-160, 64, -62)], 12), 2.4, 10)]), 'silverTrim')], ex=(0, 50, 140), note='Clips off with a plastic trim tool to reach the radio.')
    ui = [text('Radio', 9, .4, 0, 0, 0).t(-44, 150, -72.6), text('Media', 9, .4, 0, 0, 0).t(0, 150, -72.6), text('Phone', 9, .4, 0, 0, 0).t(44, 150, -72.6), text('FM 88.1', 17, .4, 0, 0, 0).t(0, 120, -72.6), text('10:42', 8, .4, 0, 0, 0).t(0, 101, -72.6)]
    P.add('Touch screen and radio', [(box(168, 96, 8, 4).t(0, 126, -77), 'screen'), (join(ui), 'screenText'), (box(170, 100, 130, 4).t(0, 126, -150), 'zinc'), (join([plug(30, 14, 16, 8)[0].back().t(x, 126, -215) for x in (-45, 0, 45)]), 'greyPlastic')], ex=(0, 60, 230), note='7-inch screen. If it freezes, hold the power knob or pull its fuse for a minute before you think about replacing it.')
    vt = []; fr_ = []
    def vent(x, y, w, h, z=-66): fr_.append(ext(soft(rect(w, h, 10), 0).difference(rect(w - 8, h - 8, 7)), 10, 1.4).t(x, y, z)); vt.extend([box(w - 9, 1.8, 16, .6).rx(12).t(x, y - h / 2 + 11 + i * (h - 20) / 5, z - 6) for i in range(6)]); vt.extend([box(1.8, h - 9, 14, .5).t(x - w / 2 + 14 + i * (w - 28) / 4, y, z - 24) for i in range(5)]); fr_.append(box(8, 10, 8, 2).t(x, y, z + 4))
    vent(-126, 122, 52, 100); vent(126, 122, 52, 100); vent(-600, 98, 126, 70, -62); vent(600, 98, 126, 70, -62); P.add('Air vents', [(join(fr_), 'silverTrim'), (join(vt), 'blackPlastic')], ex=(0, 60, 190), note='Broken tabs are common. Each vent pulls straight out and is replaced whole.')
    hv = SDF(1.6, 6).box((0, 14, -76), (306, 78, 40), 14).mesh(8000); kn = [knob(24, 20).t(x, 14, -56) for x in (-116, 116)]; bs = [box(24, 15, 6, 2.4).t(x, y, -54) for x in (-62, -31, 0, 31, 62) for y in (28, 4)]; ht = [text(t_, 5, .3, 0, 0, 0).t(x, y - 1.6, -50.9) for (x, y), t_ in zip([(x, y) for y in (28, 4) for x in (-62, -31, 0, 31, 62)], ('A/C', 'AUTO', 'MODE', 'FRONT', 'REAR', 'OFF', 'RECIRC', 'FACE', 'FEET', 'DEF'))]
    P.add('Heater and AC controls', [(hv, 'piano'), (join(kn), 'silverTrim'), (join(bs), 'blackPlastic'), (join(ht), 'whitePaint')], ex=(0, -10, 170), note='Left knob temperature, right knob fan speed. Clicking behind here is usually a blend door motor.')
    # glovebox
    gb = SDF(2.6, 14).ext(poly([(220, -168), (652, -160), (660, 20), (226, 24)], 26), -100, -74, 12).mesh(12000); bin_ = SDF(2.6, 10).ext(poly([(250, -150), (620, -146), (610, 0), (256, 4)], 20), -300, -96, 16).cut('ext', poly([(256, -144), (614, -140), (604, 40), (262, 40)], 16), -294, -90, 12).mesh(12000)
    P.add('Glovebox', [(gb, 'dashBlack'), (bin_, 'dashGrey'), (box(96, 22, 10, 6).t(440, -4, -70), 'glossPlastic')], ex=(60, -70, 170), note='Squeeze the sides in and it drops all the way down. The cabin filter is right behind it.')
    # console and shifter
    cn = SDF(3.4, 18).ext(poly([(-120, -190), (120, -190), (118, -40), (-118, -40)], 30), -120, 330, 26).cap([(-104, -52, -60), (-108, -58, 320)], 20, k=16).cap([(104, -52, -60), (108, -58, 320)], 20, k=16).cut('box', (0, -60, -40), (170, 120, 100), 22, k=5).cut('ext', poly([(-106, -230), (106, -230), (104, -52), (-104, -52)], 24), -140, 330, 20)
    for x in (-44, 44): cn.cut('cyl', (x, -140, 220), (x, 0, 220), 37, rnd=5, k=5)
    cn.cut('box', (0, -20, 100), (130, 90, 150), 20, k=4); P.add('Center console', cn.mesh(50000), 'dashBlack', ex=(0, -140, 140), note='')
    cups = join([lathe([(0, -122), (36, -122), (37, -46), (41, -44), (41, -42), (34, -44), (33, -118), (0, -118)], 1.4, 60).up().t(x, 0, 220) for x in (-44, 44)]); P.add('Cup holders', cups, 'blackPlastic', ex=(0, -60, 190), note='')
    pl = SDF(1.6, 6).box((0, -44, 100), (124, 12, 144), 5).cut('box', (-6, -40, 100), (22, 30, 104), 9).mesh(8000); kb = SDF(1, 8).cap([(-6, 44, 92), (-6, 72, 90)], [21, 24]).box((-6, 66, 96), (44, 50, 56), 20, k=12).mesh(9000); bt = SDF(1.4, 6).cyl((-6, -40, 96), (-6, 40, 93), 13, 10, rnd=2).mesh(3000); lt = [text(c, 9, .4, 0, 0, 0).rx(-90).t(24, -37.4, 60 + i * 24 + 3) for i, c in enumerate('PRND')]
    P.add('Shifter', [(pl, 'piano'), (join(kb), 'leather'), (bt, 'silverTrim'), (join(lt), 'whitePaint'), (box(12, 9, 24, 3).t(-31, 66, 92), 'silverTrim')], ex=(0, 40, 210), note='Will not leave Park? Brake lights out too means the brake switch or its fuse.')
    # structure behind
    beam = join(sweep(np.array([(-690, 60, -235), (690, 60, -235)]), 25, 40, inner=2.4), [box(8, 110, 90, 3).t(s * 694, 60, -235) for s in (-1, 1)], [sweep(bend([(x, 50, -235), (x * 1.1, -60, -220), (x * 1.1, -190, -200)], 30), rect(34, 14, 4), up=(0, 0, 1)) for x in (-110, 110)], [box(90, 60, 70, 6).t(dx, 28, -210)]); P.add('Cross-car beam', beam, 'galv', ex=(0, 60, -220), note='Steel bar from door to door. It holds up the column and dash and is part of the crash structure.')
    ab = SDF(2, 8).box((440, 118, -210), (270, 80, 110), 14); P.add('Passenger airbag', [(ab.mesh(6000), 'zinc'), (SDF(2, 6).box((440, 156, -210), (250, 14, 100), 9).mesh(4000), 'whitePlastic'), (plug(22, 12, 16, 2)[0].back().t(440, 112, -266), 'yellowPlastic')], ex=(80, 110, -170), note='Under the dash top. Nothing should ever sit on this area.')
    dt = join([sweep(spline([(x * .2, 40, -262), (x * .6, 90, -270), (x, 98, -170), (x, 98, -84)], 40), rect(64, 40, 14), up=(0, 1, 0)) for x in (-600, 600)] + [sweep(spline([(x * .4, 40, -262), (x, 100, -250), (x, 122, -92)], 30), rect(46, 40, 12), up=(0, 1, 0)) for x in (-126, 126)]); P.add('Air ducts', dt, 'blackPlastic', ex=(0, 20, -140), note='')
    sh = SDF(2, 12).cyl((dx, 34, -120), (dx, 6, 46), 50, 44, rnd=10).box((dx, 24, -60), (120, 96, 120), 26, k=20).cut('cyl', (dx, 44, -180), (dx, 0, 80), 26).mesh(16000); sk = join([SDF(1.2, 6).cap([(dx + s * 40, 24, 8), (dx + s * 110, 34, 16), (dx + s * 176, 36, 20)], [9, 8, 9]).mesh(3500) for s in (-1, 1)]); P.add('Column cover and stalks', [(sh, 'blackPlastic'), (sk, 'dashBlack')], ex=(-60, 10, 230), note='Left stalk: lights and signals. Right stalk: wipers.')


@part('blower')
def blower(P):
    P.view = dict(az=30, el=24, cut='x')
    # axis up (y). fan hangs from the motor plate at the bottom
    n = 43; bl = unary_union([sa.rotate(poly([(65, 0), (68, 3.4), (73, 5.6), (78, 5.4), (78, 6.8), (72.6, 7.2), (67, 4.8), (64, 1)], .3), i * 360 / n, origin=(0, 0)) for i in range(n)])
    fan = join(ext(bl, 62, .2, 8), tube(79, 65, 3, 69, .6, 120), tube(80, 64, 3, 6, .6, 120), lathe([(9, 50), (14, 50), (20, 46), (40, 24), (62, 9), (66, 8), (66, 5), (60, 5.6), (38, 20), (17, 40), (12, 34), (9, 34)], .8, 96)).up(); P.add('Fan (squirrel cage)', fan, 'blackPlastic', ex=(0, 110, 0), note='Leaves in here cause the ticking or flutter. A missing blade makes the whole dash buzz.')
    mot = join(lathe([(0, -56), (30, -56), (33, -53), (33, 2), (30, 5), (12, 5), (12, 9), (0, 9)], 1, 72), polar(box(7, 1.2, 16, .4).t(29.6, 0, -40), 6)).up(); P.add('Motor', [(mot, 'zinc'), (cyl(4, 52, 6, .6, 28).up(), 'steel')], ex=(0, 0, 0), note='A squeal, mostly on cold mornings, is a dry bearing. The motor and fan are sold as one unit.')
    P.add('Fan clip', ext(circ(10).difference(uni(circ(3.8), rect(4, 20, .5, 0, 8))), 1.6, .3, 51).up(), 'springBlack', ex=(0, 150, 0), note='')
    fl = SDF(1.3, 6).cyl((0, -3, 0), (0, 3, 0), 94, rnd=1.4).cyl((0, -46, 0), (0, 0, 0), 38, 41, rnd=3, k=8)
    for a in (30, 150, 270): c = np.array([100 * cos(a), 0, 100 * sin(a)]); fl.cyl(c + (0, -3, 0), c + (0, 3, 0), 11, rnd=1.4, k=8); fl.cut('cyl', c + (0, -9, 0), c + (0, 9, 0), 3)
    for a in range(0, 360, 45): fl.box((63 * cos(a), -7, 63 * sin(a)), (46, 12, 3), 1.2, rot=(0, -a, 0), k=3)
    fl.cut('cyl', (0, -60, 0), (0, 10, 0), 34, rnd=.5).cap([(38, -30, 0), (74, -10, 0)], 6, k=6); P.add('Mounting plate', fl.mesh(36000), 'blackPlastic', ex=(0, -70, 0), note='Three screws from below, then the whole motor drops into your hand.')
    P.add('Screws (3)', join([bolt(4.5, 16, 'pan').up().t(100 * cos(a), -4, 100 * sin(a)) for a in (30, 150, 270)]), 'zinc', ex=(0, -130, 0), note=''); P.add('Rubber mount', tube(37.4, 33.2, 8, -44, 1, 72).up(), 'rubber', ex=(0, -35, 0), note='')
    pb, pp = plug(26, 14, 20, 2); P.add('Connector', [(pb.down().t(66, -8, 0), 'whitePlastic'), (pp.down().t(66, -8, 0), 'brass')], ex=(40, -80, 0), note='Look for brown, melted plastic here: it means high current from a worn motor.')
    # scroll housing
    th = np.linspace(0, 330, 90); sc = [((92 + 58 * t / 330) * cos(t), (92 + 58 * t / 330) * sin(t)) for t in th]; e = sc[-1]; d = np.array([-sin(330), cos(330)]); d0 = np.array(sc[0]); scr = sg.Polygon(sc + [tuple(np.array(e) + d * 150), tuple(np.array(e) + d * 150 - np.array([cos(330), sin(330)]) * 86), (92, 6)]).buffer(0)
    H = SDF(1.7, 6).ext(scr.buffer(3), 6, 92, 5, 'y').cut('ext', scr.buffer(-.2), 9, 89, 3, 'y').cut('cyl', (0, -10, 0), (0, 20, 0), 90, rnd=.4).cut('cyl', (0, 80, 0), (0, 110, 0), 62, rnd=1, k=4)
    c = np.array(e) + d * 150 - np.array([cos(330), sin(330)]) * 43; H.cut('box', (c[0], 49, -c[1]), (60, 74, 78), 4, rot=(0, 330, 0)); P.add('Scroll housing', H.mesh(50000), 'ghostPlastic', ex=(0, 190, 0), note='Spiral case under the passenger dash that turns the fan\'s spin into flow. It stays in the car.')
    rs = SDF(1, 3).box((-70, 70, 128), (74, 40, 10), 4)
    for i in range(9): rs.box((-98 + i * 7, 70, 112), (2, 30, 24), .8, k=1.4)
    P.add('Speed control (resistor)', [(rs.mesh(9000), 'castAlu'), (plug(30, 14, 18, 4)[0].t(-70, 70, 134), 'blackPlastic')], ex=(-60, 170, 110), note='Fan works only on high, or only on some speeds: this part. The fan\'s own air cools it, so a clogged cabin filter can cook it.')


@part('cabinFilter')
def cabinFilter(P):
    P.view = dict(az=28, el=34, cut='x'); W, D, Hh = 236, 204, 22; n = 34; p = W / n
    zz = [(-W / 2 + i * p / 2, (Hh / 2 - 1.4) * (1 if i % 2 else -1)) for i in range(2 * n + 1)]; ln = sg.LineString(zz).buffer(.55, join_style=1); P.add('Pleated paper', ext(ln, D - 6, .1, -(D - 6) / 2), 'paperWhite', note='Hold it to a light: gray and full of leaves means change it. About every 15,000 miles.')
    P.add('Frame', [(join([box(W + 6, Hh, 2.6, .8).t(0, 0, s * (D / 2 - 1)) for s in (-1, 1)], [box(2.6, Hh, D, .8).t(s * (W / 2 + 1.6), 0, 0) for s in (-1, 1)]), 'cardboard')], ex=(0, -46, 0), note='')
    P.add('Foam edge seal', join([box(W + 10, 7, 4, 1.6).t(0, Hh / 2 - 3, s * (D / 2 + 2)) for s in (-1, 1)]), 'foam', ex=(0, 34, 0), note='Stops air sneaking around the filter.')
    ar = poly([(-4, 0), (4, 0), (4, -9), (9, -9), (0, -18), (-9, -9), (-4, -9)], .4); P.add('Airflow arrow', join(ext(sa.translate(ar, 70, 9), .3, .05), text('AIR FLOW', 11, .3, 0, 0, -4)).t(0, 0, D / 2 + .5), 'print', ex=(0, 0, 40), note='The new filter\'s arrow must point the same way as the old one: down, toward the fan.')
    dr = SDF(1.3, 4).box((0, 0, D / 2 + 26), (W + 30, Hh + 16, 8), 4).cut('box', (0, 0, D / 2 + 20), (W + 18, Hh + 6, 8), 3)
    for x in (-1, 1): dr.box((x * (W / 2 + 18), 0, D / 2 + 26), (18, 20, 10), 4, k=3).box((x * (W / 2 + 22), 0, D / 2 + 14), (4, 14, 22), 1.4, k=2)
    for x in range(-90, 91, 30): dr.box((x, 0, D / 2 + 30.5), (3, Hh + 6, 4), 1.2, k=1.5)
    P.add('Filter door', dr.mesh(16000), 'blackPlastic', ex=(0, 0, 130), note='Behind the glovebox. Pinch both tabs and pull. No tools.')
    hs = SDF(1.8, 5).box((0, 0, -8), (W + 34, Hh + 20, D + 44), 7).cut('box', (0, 0, 10), (W + 12, Hh + 5, D + 60), 3).cut('box', (0, 20, -4), (W - 16, 40, D - 20), 8).cut('box', (0, -20, -4), (W - 16, 40, D - 20), 8)
    for x in (-60, 0, 60): hs.box((x, -Hh / 2 - 6, -4), (3, 6, D), 1, k=2)
    P.add('Filter slot in the heater box', hs.mesh(30000), 'ghostPlastic', ex=(0, -110, -40), note='Stays in the car. Vacuum it out while the filter is off.')
