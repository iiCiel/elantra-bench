"""Belt-driven accessories, electrical, fluids, transmission and sensors."""
from kit import *
from reg import part


def frame_half(front): # alternator end shield with cooling windows; axis z, open side toward -z for the front one
    b = lathe([(9, 40), (30, 40), (52, 34), (66, 22), (68, 14), (68, -12), (64, -12), (64, 12), (60, 19), (48, 28), (28, 33), (20, 33), (20, 22), (17.6, 22), (17.6, 36), (9, 36)], 1.4, 128)
    w = [ext(soft(poly([(26, -5.6), (54, -9.6), (54, 9.6), (26, 5.6)], 3), 0), 60, 0, 10).rz(a) for a in range(15, 375, 30)]; r = [box(30, 5, 21, 2).t(70, 0, 11).rz(a) for a in np.arange(0, 360, 12)]
    return b - w - r


@part('alternator')
def alternator(P):
    P.view = dict(az=-34, el=20, cut='x')
    f = frame_half(True); lug = SDF(.9, 4).ext(uni(hull((0, 62, 12), (0, 100, 15))), -8, 14, 2, 'z').cyl((0, 100, -12), (0, 100, 18), 15, k=2).ext(uni(hull((30, -58, 10), (44, -78, 13))), -8, 14, 2, 'z').cyl((44, -78, -40), (44, -78, 18), 13, k=2).cut('cyl', (0, 100, -40), (0, 100, 40), 5.4, rnd=.1).cut('cyl', (44, -78, -60), (44, -78, 40), 5.4, rnd=.1).cut('cyl', (0, 0, -60), (0, 0, 60), 65, rnd=.1).mesh(12000)
    P.add('Drive-end housing', join(f, lug).t(0, 0, 12), 'castAlu', ex=(0, 0, 70), note='Bolts to the block. The windows let cooling air through.')
    b = frame_half(False).ry(180); P.add('Rear housing', b.t(0, 0, -34), 'castAlu', ex=(0, 0, -120), note='')
    lam = join([tube(67.4, 50, 2.2, z, .2, 128) for z in np.arange(-26, 4, 2.5)]) ; teeth = polar(box(12, 2.6, 29, .4).t(46, 0, -11.5), 48)
    w = []
    for k in range(36):
        a = k * 10; w += [sweep(np.array([(R * cos(a + d), R * sin(a + d), z) for R, d, z in ((55, -13, s * 15 - 11), (58, -12, s * 20 - 11), (60, -6, s * 26 - 11), (57, 0, s * 29 - 11), (54, 6, s * 26 - 11), (52, 12, s * 20 - 11), (52, 13, s * 15 - 11))]), 2.1, 7) for s in (1, -1)]
    P.add('Stator', [(join(lam, teeth), 'steel'), (join(w), 'enamel')], ex=(0, 0, 0), note='Three sets of copper windings around a steel ring. The spinning magnet inside makes AC current in them. A burnt smell means these.')
    def claw(s):
        o = []
        for a in range(0, 360, 60): r = [[(R * cos(a + t * hw), R * sin(a + t * hw), z) for t, R in ((-1, ro), (-.3, ro), (.3, ro), (1, ro), (1, ri), (-1, ri))] for z, hw, ro, ri in ((-19, 21, 46, 34), (-12, 20, 48, 40), (10, 11, 48, 42.6), (15, 9, 47.4, 43.6))]; o.append(skin(r))
        m = join(union(*o, tube(38, 9, 9, -20, 1, 64), *[box(20, 26, 8, 2).t(36, 0, -15.8).rz(a) for a in range(0, 360, 60)])); return m if s > 0 else m.ry(180).rz(30)
    P.add('Rotor claws', join(claw(1), claw(-1)).t(0, 0, -11), 'castSteel', ex=(0, -150, 0), note='Two steel hands whose fingers interlock. They become alternating north and south magnets.')
    P.add('Field winding', [(join([torus(12 + k * 2.1 + 8, 1, 56).t(0, 0, -21 + i * 2.1) for k in range(8) for i in range(10)]), 'copper')], ex=(0, -150, 70), note='A small current here controls how strong the magnet is, and so the charging voltage.')
    P.add('Shaft and slip rings', [(join(cyl(8.6, 148, -76, 1, 40), thread(16, 16, 72, 1.5)), 'machined'), (join(tube(11, 8.6, 7, -70, .5, 48), tube(11, 8.6, 7, -60, .5, 48)), 'copper')], ex=(0, -150, -70), note='Brushes ride on the copper rings to feed the rotor.')
    fanb = lambda z: join(tube(46, 9, 1.4, z, .3, 64), [box(16, 1.4, 9, .3).rz(30).t(38, 0, z + (5 if z > 0 else -4)).rz(a) for a in range(0, 360, 36)]); P.add('Cooling fans', join(fanb(12), fanb(-34)), 'galv', ex=(0, -150, 130), note='')
    o, i, bl, cg, sl = bearing(47, 17, 14, 8); P.add('Front bearing', [((o + i).t(0, 0, 39), 'bearingSteel'), (bl.t(0, 0, 39), 'chrome'), (sl.t(0, 0, 39), 'rubber')], ex=(0, 0, 106), note='A dry one whines or growls with engine speed. Take the belt off and spin the pulley by hand to check.')
    hs = ext(soft(sg.Polygon([(56 * cos(t), 56 * sin(t)) for t in np.linspace(-120, 100, 40)] + [(26 * cos(t), 26 * sin(t)) for t in np.linspace(100, -120, 30)]), 2), 4, .8, -74); P.add('Rectifier', [(join(hs, hs.t(0, 0, 10), polar(box(20, 2, 8, .3).t(48, 0, -67), 40, 0, 0, only=[i for i in range(40) if not 12 <= i <= 26])), 'castAlu'), (join([cyl(6.4, 8, -80, .8, 32).t(41 * cos(a), 41 * sin(a), 0) for a in (-105, -65, -25, 15, 55, 88)]), 'blackZinc')], ex=(0, 0, -170), note='Six diodes turn AC into the DC the battery needs. One bad diode: weak charging and a whine in the radio.')
    P.add('Regulator and brushes', [(join(box(44, 26, 14, 3).t(-44, 24, -72), box(24, 18, 22, 2).t(-20, 6, -66)), 'blackPlastic'), (join(box(12, 5, 6, .5).t(-15, 0, -66.5), box(12, 5, 6, .5).t(-15, 0, -56.5)), 'graphite'), (box(36, 20, 4, 1).t(-44, 24, -81), 'castAlu')], ex=(-60, 0, -190), note='Carbon brushes wear down over years. The regulator holds about 14 volts.')
    P.add('Rear cover', lathe([(0, -92), (52, -92), (60, -86), (62, -62), (59, -62), (57, -84), (51, -89), (0, -89)], 1.4, 96) - [box(8, 34, 20, 3).t(30, 0, -90).rz(a) for a in range(0, 360, 45)], 'blackPlastic', ex=(0, 0, -230), note='')
    P.add('Output stud', join(thread(8, 28, -108, 1.25), nut(8, 7, True, 12).t(0, 0, -96)).t(38, 38, 0), 'copper', ex=(0, 0, -260), note='Thick cable to the battery. Always live: disconnect the battery first.')
    P.add('Pulley', [(lathe(pvrim(29, 6, 14, 27, 52) + [], .25, 72), 'blackPaint')], ex=(0, 0, 150), note='')
    P.add('Pulley nut', nut(16, 13, False, 24).t(0, 0, 78), 'zinc', ex=(0, 0, 184), note='')
    P.add('Through bolts (4)', polar(bolt(5, 78, 'flange').t(0, 0, 34), 4, 70, 20), 'zinc', ex=(0, 0, 210), note='Hold the two halves together.')


@part('ac')
def ac(P):
    P.view = dict(az=30, el=20, cut='x')
    s = SDF(1, 5).cyl((0, 0, -14), (0, 0, 48), 60, 56, rnd=3).cyl((0, 0, 44), (0, 0, 66), 40, 34, rnd=2, k=8)
    for a in range(0, 360, 60): s.cap([(58 * cos(a), 58 * sin(a), -10), (55 * cos(a), 55 * sin(a), 46)], 7.4, k=4)
    for x, y in ((0, 74), (-58, -52), (58, -52)): s.cap([(x * .7, y * .7, 14), (x, y, 14)], 11, k=8).cyl((x, y, -8), (x, y, 40), 12, k=4)
    s.cut('cyl', (0, 0, -40), (0, 0, 40), 50, 47, rnd=3).cut('cyl', (0, 0, 20), (0, 0, 80), 15, rnd=.2)
    for x, y in ((0, 74), (-58, -52), (58, -52)): s.cut('cyl', (x, y, -20), (x, y, 60), 4.6, rnd=.1)
    P.add('Front housing', s.mesh(50000), 'castAlu', ex=(0, 0, 60), note='')
    cy = SDF(1, 3).cyl((0, 0, -72), (0, 0, -16), 60, rnd=2)
    for a in range(0, 360, 60): cy.cut('cyl', (34 * cos(a), 34 * sin(a), -90), (34 * cos(a), 34 * sin(a), 0), 15.4, rnd=.1)
    cy.cut('cyl', (0, 0, -90), (0, 0, 0), 11.4, rnd=.1); P.add('Cylinder block', cy.mesh(30000), 'castAlu', ex=(0, 0, 0), note='Six small cylinders around the shaft.')
    r = SDF(1, 5).cyl((0, 0, -122), (0, 0, -74), 57, 60, rnd=6)
    for a in range(0, 360, 60): r.cap([(56 * cos(a), 56 * sin(a), -116), (58 * cos(a), 58 * sin(a), -78)], 7, k=4)
    r.box((-14, 58, -98), (66, 30, 34), 5, k=8).cyl((-30, 60, -98), (-30, 86, -98), 14, k=3).cyl((8, 60, -98), (8, 82, -98), 11, k=3).cyl((50, -40, -100), (78, -62, -100), 13, k=6)
    for x, y in ((-62, -40), (0, -72)): r.cap([(x * .6, y * .6, -98), (x, y, -98)], 11, k=8).cyl((x, y, -116), (x, y, -80), 12, k=4).cut('cyl', (x, y, -140), (x, y, -60), 4.6, rnd=.1)
    r.cut('rev', [(18, -112), (30, -112), (30, -70), (18, -70)], (0, 0, 0), (0, 0, 1), 0).cut('rev', [(36, -112), (50, -112), (50, -70), (36, -70)], (0, 0, 0), (0, 0, 1), 0).cut('cyl', (-30, 100, -98), (-30, 50, -98), 9, rnd=.1).cut('cyl', (8, 100, -98), (8, 50, -98), 6.4, rnd=.1)
    P.add('Rear housing with ports', r.mesh(60000), 'castAlu', ex=(0, 0, -60), note='The bigger port sucks cool gas in, the smaller one sends hot high-pressure gas to the condenser.')
    P.add('Valve plate', ext(circ(56, n=96).difference(uni(ringn(circ(4), 6, 24), ringn(circ(3), 6, 43, 30), circ(4))), 2.4, .3, -75), 'stainless', ex=(0, 0, -30), note='Thin reed valves let gas in and out of each cylinder.')
    P.add('Shaft', join(cyl(8.6, 130, -56, .6, 40), splined(8.6, 14, 20, 72, .8), thread(8, 14, 86, 1.25)), 'chrome', ex=(0, -130, 0), note='')
    P.add('Swash plate', [(join(lathe([(12, -4.4), (44, -4.4), (44, 4.4), (12, 4.4)], .8, 96), lathe([(9, -10), (15, -10), (15, 10), (9, 10)], .6, 48)).rx(18).t(0, 0, 12), 'steel')], ex=(0, -130, 60), note='A tilted disc. As it spins it pushes the pistons back and forth. Changing the tilt changes the cooling.')
    ps = []; sh = []
    for a in range(0, 360, 60):
        x, y = 34 * cos(a), 34 * sin(a); dz = 12 + y * math.tan(math.radians(18)); ps.append(join(lathe([(0, -42), (15, -42), (15, -36), (14.2, -35.4), (14.2, -33.6), (15, -33), (15, -12), (0, -12)], .5, 40).t(x, y, dz - 6), box(14, 22, 30, 4).t(38 * cos(a), 38 * sin(a), dz - 2) - box(40, 40, 15, 4).t(x * .9, y * .9, dz))); sh += [(ball(6.4, 24) & box(20, 20, 5, 0, 0, 0, 2.5, b=0)).ry(0).t(x, y, dz + 4.6), (ball(6.4, 24) & box(20, 20, 5, 0, 0, 0, -2.5, b=0)).t(x, y, dz - 4.6)]
    P.add('Pistons (6)', join(ps), 'pistonAlu', ex=(0, -130, -70), note='Squeeze the refrigerant. When one breaks up, metal goes through the whole system.')
    P.add('Shoes', join(sh), 'chrome', ex=(0, -130, 110), note='Half balls that let the pistons slide on the tilted plate.')
    P.add('Pulley', lathe((pvrim(56, 6, 50, 27, 52)[1:-1] + [(29, 79), (29, 54), (33, 54), (33, 74), (50, 74), (50, 52)]), .3, 96), 'blackPaint', ex=(0, 0, 110), note='Spins all the time with the belt, even with the A/C off.')
    P.add('Clutch coil', [(lathe([(34.4, 55), (48.4, 55), (48.4, 71), (34.4, 71)], .8, 96), 'enamel'), (box(16, 12, 14, 2).t(0, 47, 58), 'blackPlastic')], ex=(0, 0, 84), note='An electromagnet. With power it grabs the clutch plate and the compressor starts. You hear the click.')
    o, i, bl, cg, sl = bearing(57, 30, 20, 11); P.add('Pulley bearing', [((o + i).t(0, 0, 66), 'bearingSteel'), (bl.t(0, 0, 66), 'chrome'), (sl.t(0, 0, 66), 'rubber')], ex=(0, 0, 146), note='If this squeals with the A/C off, the pulley bearing is going. It can seize and throw the belt.')
    P.add('Clutch plate', [(ext(circ(48, n=96).difference(uni(circ(8.8), *[mov(sg.LineString([(34 * cos(t), 34 * sin(t)) for t in np.linspace(-20, 20, 12)]).buffer(2), a=a) for a in (0, 90, 180, 270)])), 4, .8, 80), 'blackPaint'), (join(tube(15, 8.8, 14, 78, .8, 48), polar(cyl(4.4, 4, 84, 1, 24), 3, 26)), 'blackZinc')], ex=(0, 0, 184), note='')
    P.add('Clutch nut', nut(8, 7, True).t(0, 0, 92), 'zinc', ex=(0, 0, 214), note='')
    b, pn = plug(18, 13, 24, 2); P.add('Wiring connector', [(b.up().t(26, 82, 20), 'blackPlastic'), (join(ext(rect(16, 44, 3).difference(circ(3, 0, 14)), 2, .4).t(26, 66, 6), sweep(spline([(26, 84, 18), (18, 74, 34), (6, 58, 54)], 24), 2.4, 10)), 'blackZinc')], ex=(30, 50, 0), note='')


@part('aclines')
def aclines(P):
    P.view = dict(az=-20, el=22, nocut=True)
    def crimp(p, d, r): d = np.asarray(d, float); d /= np.linalg.norm(d); return lathe([(r - 1, 0), (r + 3, 0), (r + 3, 6), (r + 2, 8), (r + 3, 10), (r + 3, 18), (r + 2, 20), (r + 3, 22), (r + 3, 30), (r - 1, 30)], .6, 40).aim(p, np.add(p, d))
    s1 = bend([(-260, 60, 0), (-230, 120, 0), (-150, 150, 0), (-60, 150, 10)], 26); h1 = spline([(-60, 150, 10), (20, 140, 40), (90, 80, 70), (130, -10, 50), (150, -80, 20)], 70); s2 = bend([(150, -80, 20), (156, -120, 8), (180, -150, 0), (214, -150, 0)], 18)
    P.add('Suction line: metal ends', join(sweep(s1, 9.4, 28), sweep(s2, 9.4, 28)), 'castAlu', note='The fat line. Feels cold and sweaty when the A/C is working.')
    P.add('Suction line: rubber hose', sweep(h1, 13, 32), 'rubber', ex=(0, 0, 60), note='Flexes with the engine. An oily, dusty film means refrigerant is leaking.')
    t1 = bend([(-260, 20, 40), (-200, 60, 40), (-120, 74, 40)], 20); h2 = spline([(-120, 74, 40), (-50, 64, 70), (10, 10, 90), (40, -60, 70), (70, -110, 40)], 60); t2 = bend([(70, -110, 40), (90, -150, 30), (140, -190, 20), (200, -196, 10)], 16)
    P.add('Discharge line: metal ends', join(sweep(t1, 6.4, 24), sweep(t2, 6.4, 24)), 'castAlu', ex=(0, -60, 40), note='The thin line. Very hot and under high pressure.'); P.add('Discharge line: rubber hose', sweep(h2, 10, 28), 'rubber', ex=(0, -60, 100), note='')
    P.add('Crimped ferrules', join(crimp(h1[0], h1[1] - h1[0], 13).t(0, 0, 0), crimp(h1[-1], h1[-2] - h1[-1], 13), crimp(h2[0], h2[1] - h2[0], 10), crimp(h2[-1], h2[-2] - h2[-1], 10)), 'castAlu', ex=(0, 60, 0), note='Where hose meets pipe. The most common place to leak.')
    bl = lambda r: ext(soft(hull((0, 0, 16), (26, 0, 11)), 0).difference(circ(4.4, 26, 0)), 18, 1.6)
    P.add('Block fittings', join(bl(1).up().t(-262, 46, 0), bl(1).up().t(-262, 8, 40), bl(1).right().t(212, -150, 0), bl(1).right().t(198, -196, 10)), 'castAlu', ex=(0, 0, -40), note='Each has one bolt and a green O-ring.')
    P.add('O-rings', join(torus(10, 1.4, 32).up().t(-262, 42, 0), torus(7.4, 1.3, 32).up().t(-262, 4, 40), torus(10, 1.4, 32).right().t(232, -150, 0), torus(7.4, 1.3, 32).right().t(218, -196, 10)), 'greenSeal', ex=(0, -40, -40), note='Special rubber for refrigerant. Always replaced when a joint is opened.')
    v = lambda c: join(cyl(6, 26, 0, 1, 28)).up(); P.add('Service ports', [(join(v(0).t(-140, 156, 0), v(0).t(-150, 72, 40)), 'castAlu'), (join(cyl(10, 14, 22, 2, 32).up().t(-140, 156, 0)), 'blueSeal'), (cyl(8.6, 14, 22, 2, 32).up().t(-150, 72, 40), 'inkRed')], ex=(0, 110, 0), note='Blue cap is the low side, red is the high side. Only the low side is for a can of refrigerant.')
    P.add('Pressure sensor', [(join(ext(hexp(22), 9, 1), cyl(9, 16, 9, 1, 32)).up().t(100, -166, 26).rz(0), 'zinc'), (cyl(8, 18, 24, 1.4, 32).up().t(100, -166, 26), 'blackPlastic')], ex=(40, 50, 60), note='Shuts the compressor off when pressure is too low or too high.')
    P.add('Mounting clips', join([join(tube(12.6, 9.6, 14, -7, .6, 32).aim(p, q), ext(rect(12, 26, 2).difference(circ(3, 0, 6)), 2, .4).t(p[0], p[1] - 24, p[2])) for p, q in ((s1[-12], s1[-11]), (s2[6], s2[7]))]), 'blackPlastic', ex=(0, 30, 60), note='')


PUL = dict(crank=(0, 0, 74), ac=(190, 30, 57), wp=(-6, 178, 59), alt=(170, 210, 30.5), tens=(104, 122, 34))


@part('belt')
def belt(P):
    P.view = dict(az=-18, el=12, nocut=True)
    h = unary_union([circ(r + 1.4, x, y, 200) for x, y, r in (PUL['crank'], PUL['ac'], PUL['alt'], PUL['wp'])]).convex_hull; tx, ty, tr = -84, 92, 34
    path = h.difference(circ(tr + 2.6, tx, ty, 120)); path = path.buffer(-27, quad_segs=24).buffer(27, quad_segs=24).buffer(24, quad_segs=24).buffer(-24, quad_segs=24)
    if path.geom_type != 'Polygon': path = max(path.geoms, key=lambda g: g.area)
    L = path.exterior; n = 520; pts = np.array([(*L.interpolate(i / n, normalized=True).coords[0], 0) for i in range(n)]); 
    w = 6 * 3.56; pr = [(2.0, -w / 2), (2.0, w / 2)]
    for i in range(6)[::-1]: pr += [(0, -w / 2 + (i + 1) * 3.56 - .1), (-2.6, -w / 2 + (i + .5) * 3.56 + .5), (-2.6, -w / 2 + (i + .5) * 3.56 - .5), (0, -w / 2 + i * 3.56 + .1)]
    c = path.centroid; T = np.roll(pts, -1, 0) - np.roll(pts, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([T[:, 1], -T[:, 0], T[:, 0] * 0], 1); s = 1 if (N[0] @ (pts[0] - np.array([c.x, c.y, 0]))) > 0 else -1; q = np.array(pr)
    rings = [pts[i] + N[i] * s * q[:, :1] + np.array([0, 0, 1.]) * q[:, 1:] for i in range(n)]; P.add('Drive belt', skin(rings, caps=False, closed=True), 'rubber', note='Six small V ribs grip the pulleys. Look for cracks across the ribs, missing chunks and a shiny glaze.')
    P.add('Printed marking', join([box(9, .3, 14, 1).rz(math.degrees(math.atan2(T[i][1], T[i][0]))).t(*(pts[i] + N[i] * s * 2.1)) for i in (30, 200, 400)]), 'labelYellow', ex=(0, 0, 0), note='Size code is on the back. 6PK means six ribs; the number after it is the length in millimeters.')
    def pul(x, y, r, lab): return join(lathe(pvrim(r, 6, r - 7, 26, -13) if lab != 'T' else [(r - 6, -13), (r, -13), (r, 13), (r - 6, 13)], .3, 80), ext(circ(r - 6.6, n=80).difference(uni(circ(8), ringn(circ(min(11, r * .16)), 5, r * .55) if r > 40 else circ(8))), 5, .8, -8), tube(15, 8, 14, -9, .8, 40)).t(x, y, 0)
    P.add('Crank pulley', pul(*PUL['crank'], ''), 'darkSteel', ex=(0, 0, -70), note='Drives everything else.'); P.add('A/C compressor pulley', pul(*PUL['ac'], ''), 'darkSteel', ex=(0, 0, -70), note=''); P.add('Alternator pulley', pul(*PUL['alt'], ''), 'darkSteel', ex=(0, 0, -70), note='Smallest pulley, so it slips and squeals first.'); P.add('Water pump pulley', pul(*PUL['wp'], ''), 'darkSteel', ex=(0, 0, -70), note=''); P.add('Tensioner pulley', pul(tx, ty, tr, 'T'), 'blackPlastic', ex=(0, 0, -70), note='Smooth, because it pushes on the flat back of the belt. Take a photo of the routing before removal.')


def idler(P, x, y, z, ex, label='Pulley'):
    P.add(label, lathe([(20.4, -9), (24, -9), (24, -2.4), (32, -2.4), (32, -12.5), (36, -12.5), (36, 12.5), (32, 12.5), (32, 2.4), (24, 2.4), (24, 9), (20.4, 9)], .7, 112).t(x, y, z), 'blackPlastic', ex=ex, note='Rides on the back of the belt. Spin it by hand: it should be silent and smooth.')
    o, i, b, c, s = bearing(40.6, 17, 15, 8); P.add('Bearing', [((o + i).t(x, y, z), 'bearingSteel'), (b.t(x, y, z), 'chrome'), (s.t(x, y, z), 'rubber')], ex=(ex[0], ex[1], ex[2] + 34), note='Chirps or rumbles when the grease is gone.')
    P.add('Dust cap and bolt', join(lathe([(5.4, 8), (19, 8), (17, 11), (5.4, 11)], .6, 56), bolt(10, 40, 'flange').t(0, 0, 11)).t(x, y, z), 'zinc', ex=(ex[0], ex[1], ex[2] + 66), note='')


@part('tensioner')
def tensioner(P):
    P.view = dict(az=-28, el=20, cut='x')
    P.variant('Belt tensioner')
    s = SDF(1, 5).cyl((0, 0, -46), (0, 0, 2), 38, rnd=4).ext(soft(hull((0, 0, 26), (0, 66, 14)), 0), -44, -24, 3, 'z', k=6).cap([(-34, -10, -34), (-52, -34, -34)], 11, k=8).cyl((-52, -34, -46), (-52, -34, -20), 13, k=4).cut('cyl', (0, 0, -38), (0, 0, 20), 31, rnd=1).cut('cyl', (0, 66, -60), (0, 66, 0), 5.6, rnd=.1).cut('cyl', (-52, -34, -60), (-52, -34, 0), 5.6, rnd=.1)
    P.add('Base', s.mesh(40000), 'castAlu', note='Bolts to the engine.')
    N = 90; th = np.linspace(0, 2 * pi * 4.4, N * 3); P.add('Torsion spring', sweep(np.stack([26 * np.cos(th), 26 * np.sin(th), np.interp(th, [0, th[-1]], [-34, -6])], 1), rect(5.2, 5.2, 1), up=(0, 0, 1)), 'springBlack', ex=(0, 0, 50), note='Keeps steady force on the belt as it stretches and the engine revs.')
    P.add('Damper bushing', tube(30.6, 27, 9, -14, .6, 80), 'cageBrown', ex=(0, 0, 80), note='Worn out, it lets the arm bounce: you see the belt flutter.')
    a = SDF(1, 5).cyl((0, 0, -2), (0, 0, 14), 36, rnd=3).cap([(0, 0, 6), (52, -40, 6)], [18, 15], k=10).cyl((58, -45, -2), (58, -45, 16), 17, rnd=2, k=6).box((16, 24, 12), (18, 18, 14), 2, k=3).cut('cyl', (0, 0, -20), (0, 0, 40), 8, rnd=.1).cut('cyl', (58, -45, -20), (58, -45, 40), 5, rnd=.1)
    P.add('Arm', a.mesh(24000), 'castAlu', ex=(0, 0, 110), note='Put a wrench on the square boss and swing the arm to slacken the belt.')
    P.add('Pivot bolt', join(bolt(12, 56, 'hex').t(0, 0, 15), washer(12, 30, 3).t(0, 0, 13)), 'zinc', ex=(0, 0, 160), note=''); idler(P, 58, -45, 31, (0, 0, 160))
    P.variant('Idler pulley'); idler(P, 0, 0, 0, (0, 0, 0)); P.add('Spacer', tube(13, 5.3, 12, -21, .8, 48), 'castAlu', ex=(0, 0, -36), note='Lines the pulley up with the belt.')


@part('starter')
def starter(P):
    P.view = dict(az=-34, el=20, cut='x')
    # axis z: nose at +z
    n = SDF(.9, 4).rev([(0, 96), (10, 96), (16, 88), (30, 58), (36, 44), (38, 20), (38, 0), (0, 0)], rnd=1).ext(soft(uni(circ(39), hull((0, 0, 30), (-46, 34, 12)), hull((0, 0, 30), (46, -34, 12))), 6), 34, 46, 2, 'z', k=4).cyl((0, 58, -4), (0, 58, 24), 27, rnd=2, k=8).box((0, 34, 10), (40, 40, 26), 6, k=8)
    for a in (60, 120, 180, 240, 300, 0): n.cap([(12 * cos(a), 12 * sin(a), 90), (36 * cos(a), 36 * sin(a), 48)], 2.6, k=4)
    n.cut('rev', [(0, 80), (10, 80), (24, 56), (31, 40), (32, -10), (0, -10)]).cut('box', (0, -34, 60), (40, 40, 40), 8).cut('cyl', (0, 58, -20), (0, 58, 16), 22, rnd=.2).cut('box', (0, 34, 10), (20, 50, 14), 2)
    for x, y in ((-46, 34), (46, -34)): n.cut('cyl', (x, y, 20), (x, y, 60), 5.6, rnd=.1)
    P.add('Nose housing', n.mesh(56000), 'dieCast', ex=(0, 0, 60), note='Bolts to the bellhousing. The gap at the bottom lets the pinion reach the ring gear.')
    P.add('Motor case', tube(36, 32.6, 86, -88, .8, 96), 'blackPaint', note='')
    P.add('Magnets (6)', polar(lathe([(27, -76), (32.4, -76), (32.4, -14), (27, -14)], .6, 72, a=46), 6), 'magnet', ex=(0, -110, 0), note='Glued inside the case. A hard knock can crack them loose and jam the motor.')
    am = polar(ext(poly([(8, -2), (20, -2.2), (25, -6), (25.8, -4), (25.8, 4), (25, 6), (20, 2.2), (8, 2)]), 48, .3, -70), 14); wd = join([sweep(np.array([(23 * cos(a), 23 * sin(a), z0), (23 * cos(a + 12), 23 * sin(a + 12), z0 + s * 8), (19 * cos(a + 38), 19 * sin(a + 38), z0 + s * 10), (17 * cos(a + 60), 17 * sin(a + 60), z0)]), 1.7, 6) for a in np.arange(0, 360, 360 / 14) for z0, s in ((-22, 1), (-70, -1))])
    P.add('Armature', [(join(am, cyl(10, 48, -70, .3, 40)), 'steel'), (wd, 'copper'), (cyl(5.4, 104, -96, .6, 32), 'machined'), (polar(box(5, 3.4, 16, .4).t(13.4, 0, -84), 22), 'copper')], ex=(0, -110, 90), note='The spinning part. The copper bars at the end are the commutator.')
    P.add('Brushes and holder', [(ext(circ(31, n=64).difference(circ(17)), 3, .6, -96), 'cageBrown'), (polar(box(10, 8, 10, .6).t(21, 0, -86), 4, 0, 45), 'graphite'), (polar(helix(3, 7, 4, .5, 6).right().t(25, 0, -86), 4, 0, 45), 'copper')], ex=(0, 0, -50), note='When the brushes wear short you get one click and no crank. A tap on the case sometimes gives one more start.')
    P.add('End cap', lathe([(0, -106), (22, -106), (34, -100), (36, -92), (36, -88), (33, -88), (32, -97), (20, -102), (0, -102)], 1, 80), 'galv', ex=(0, 0, -90), note=''); P.add('Through bolts (2)', join(bolt(5, 96, 'flange').back().t(27, 12, -103), bolt(5, 96, 'flange').back().t(-27, -12, -103)), 'zinc', ex=(0, 0, -130), note='')
    P.add('Planetary gears', [((join([gear(11, 1.4, 9, 2.6, .3, 4).t(15.4, 0, 0).rz(a) for a in (0, 120, 240)] + [gear(11, 1.4, 9, 0, .3, 4)]), 'forged')), (ext(circ(31, n=96).difference(sg.Polygon([((23.4 + 1.4 * math.cos(t * 33)) * math.cos(t), (23.4 + 1.4 * math.cos(t * 33)) * math.sin(t)) for t in np.linspace(0, 2 * pi, 400)[:-1]])), 11, .4, 3), 'natural')], ex=(0, -110, 180), note='Slow the fast little motor down and multiply its pull.')
    P.add('One-way clutch and pinion', [(join(cyl(22, 14, 18, 1, 64), cyl(14, 10, 32, 1, 48), cyl(6, 50, 16, .5, 32)), 'steel'), (gear(10, 2.12, 18, 0, .8, 42), 'forged')], ex=(0, 0, 140), note='Slides out to bite the flexplate, then freewheels the moment the engine fires.')
    y = 58; P.add('Solenoid', [(tube(26, 22.6, 62, -66, .8, 80).t(0, y, 0), 'zinc'), (join([torus(14 + k * 2, .95, 48).t(0, y, -56 + i * 2) for k in range(4) for i in range(22)]), 'enamel')], ex=(0, 96, 0), note='Two jobs: pushes the pinion out and closes the big switch that feeds the motor.')
    P.add('Solenoid plunger', [(cyl(12, 40, -30, .6, 48).t(0, y, 0), 'steel'), (helix(17, 26, 4, 1.4).t(0, y, -2), 'springBlack')], ex=(0, 96, 80), note='')
    P.add('Shift fork', ext(soft(uni(rect(9, 62, 4, 0, 32), circ(9, 0, 34)), 1).difference(circ(3, 0, 34)), 8, 1).ry(90).t(-4, 0, 14), 'cageBrown', ex=(-60, 40, 60), note='Plastic lever between plunger and pinion.')
    P.add('Terminal cap', [(join(cyl(25, 12, -78, 2, 64), box(30, 24, 12, 3).t(0, 0, -78)).t(0, y, 0), 'blackPlastic'), (join([join(thread(8, 22, -104, 1.25), nut(8, 6, True, 12).t(0, 0, -90)).t(x, yy, 0) for x, yy in ((-11, y + 6), (11, y + 6))]), 'copper')], ex=(0, 96, -60), note='Thick cable from the battery on one stud, the motor feed on the other. A loose nut here acts just like a dead starter.')


@part('battery')
def battery(P):
    P.view = dict(az=-28, el=28, cut='z')
    W, H, D = 242, 160, 175
    c = SDF(1.4, 3).box((0, H / 2, 0), (W, H, D), 7)
    for x in range(-96, 100, 24): c.box((x, 66, D / 2), (4, 96, 4), 1, k=1).box((x, 66, -D / 2), (4, 96, 4), 1, k=1)
    c.box((0, 6, 0), (W + 8, 12, D + 14), 3, k=2).cut('box', (0, H / 2 + 12, 0), (W - 7, H, D - 7), 4)
    for i in range(1, 6): c.box((-W / 2 + W * i / 6, H / 2, 0), (2.4, H - 8, D - 3), .5, k=0)
    P.add('Case', c.mesh(60000), 'blackPlastic', note='Six cells in one box, about 2.1 volts each.')
    pl, sp, gr = [], [], []; cw = (W - 24) / 6
    for i in range(6):
        cx = -W / 2 + W * (i + .5) / 6
        for k in range(9): x = cx - cw / 2 + 4 + k * (cw - 8) / 8; (pl if k % 2 else gr).append(box(1.9, 108, 150, .5, x, 68, 0)); sp.append(box(.7, 114, 156, .2, x + (cw - 8) / 16, 68, 0)) if k < 8 else None
    P.add('Positive plates', join(pl), 'rusty', ex=(0, 190, 0), note='Lead dioxide paste on a lead grid. Heat and age shed this paste.'); P.add('Negative plates', join(gr), 'lead', ex=(0, 190, 0), note='Spongy lead. Leaving the battery flat grows hard sulfate on both plates.'); P.add('Separators', join(sp), 'paperWhite', ex=(0, 190, 110), note='Keep the plates from touching.')
    P.add('Cell straps', join([join(box(cw - 6, 6, 10, 1, -W / 2 + W * (i + .5) / 6, 127, z), box(6, 14, 12, 1, -W / 2 + W * (i + .5) / 6 + cw / 2 * (1 if i % 2 else -1) * .8, 134, z)) for i in range(6) for z in (-50, 50)]), 'lead', ex=(0, 260, 0), note='Join the six cells in a row to make 12.6 volts.')
    P.add('Acid', box(W - 8, 116, D - 8, 3, 0, 66, 0), 'electrolyte', ex=(0, 0, -240), note='Sulfuric acid and water. It burns skin and eyes, and charging gives off hydrogen: no sparks.')
    l = SDF(1.2, 3).ext(rect(W + 4, D + 4, 8), H - 2, H + 16, 3, 'y').ext(rect(W - 26, D - 60, 6, 0, -14), H + 10, H + 28, 3, 'y', k=2).cut('box', (0, H + 24, 58), (90, 20, 20), 5)
    for x in range(-90, 100, 36): l.rev([(0, 0), (9, 0), (9, 3), (0, 3)], (x, H + 27, 14), (0, 1, 0), .5, k=1)
    P.add('Lid', l.mesh(30000), 'blackPlastic', ex=(0, 340, 0), note='Sealed: you never add water to this one.')
    P.add('Terminals', [(join([lathe([(0, H + 8), (15, H + 8), (15, H + 14), (r + .8, H + 15), (r - .3, H + 33), (0, H + 33)], .5, 40).up().t(x, 0, 60) for x, r in ((-88, 8.9), (88, 8))]), 'lead')], ex=(0, 390, 0), note='Positive is the fatter post. Take the negative off first and put it back last.')
    P.add('Red terminal cover', SDF(1, 3).box((-88, H + 32, 56), (46, 34, 46), 7).shell(2.4).cut('box', (-88, H + 10, 56), (60, 20, 60), .1).mesh(6000), 'redPlastic', ex=(-40, 430, 0), note='')
    lb = ext(rect(120, 62, 4), .5, .1); P.add('Label', [(lb.up().t(20, H + 28, -34), 'label'), (join(text('12V', 20, .3).t(-22, 12, .5), text('MAINTENANCE FREE', 8, .3).t(0, -8, .5), text('CHECK SIZE ON YOUR OLD ONE', 5, .3).t(0, -20, .5)).up().t(20, H + 28, -34), 'ink')], ex=(0, 420, -40), note='Match the group size and cold cranking amps printed on the battery that came out.')
    P.add('Hold-down', join(SDF(1, 2).box((0, 18, D / 2 + 14), (50, 26, 20), 4).cut('cyl', (0, 0, D / 2 + 16), (0, 60, D / 2 + 16), 5, rnd=.1).mesh(3000), bolt(8, 44).up().t(0, 31, D / 2 + 16)), 'zinc', ex=(0, 0, 60), note='A loose battery shakes itself to death.')


@part('fusebox')
def fusebox(P):
    P.view = dict(az=-24, el=42, cut='x')
    s = SDF(1.3, 5).box((0, -10, 0), (176, 100, 236), 12).box((-70, -26, 100), (60, 66, 60), 10, k=8).ext(rect(188, 248, 14), 32, 40, 2, 'y', k=3); s.shell(2.8).cut('box', (0, 46, 0), (166, 26, 226), 9)
    P.add('Lower box', s.mesh(50000), 'blackPlastic', note='Bolted to the inner fender beside the battery.')
    P.add('Fuse board', [(join(ext(rect(160, 220, 8), 6, 1, 0).up().t(0, 24, 0), [box(9, 9, 22, 1).t(-60 + (i % 9) * 15, 30, -86 + (i // 9) * 27) for i in range(27)], [box(32, 8, 30, 2).t(-52 + (i % 4) * 35, 30, 24 + (i // 4) * 36) for i in range(8)]), 'blackPlastic')], ex=(0, 60, 0), note='')
    cols = [('redPlastic', 10), ('bluePlastic', 15), ('yellowPlastic', 20), ('clearPlastic', 25), ('greenPlastic', 30), ('cageBrown', 7.5)]; ord_ = [0, 1, 0, 2, 3, 0, 5, 1, 2, 4, 0, 1, 3, 0, 2, 1, 5, 0, 1, 4, 2, 0, 0, 1, 2, 3, 0]
    fz = lambda: join(box(4, 12, 19, 1).t(0, 6, 0), box(5, 5, 20, 1).t(0, 11, 0)); pr = {}; bl = []
    for i, c in enumerate(ord_): x, z = -60 + (i % 9) * 15, -86 + (i // 9) * 27; pr.setdefault(cols[c][0], []).append(fz().t(x, 32, z)); bl.append(join(box(.8, 12, 5, .1).t(x, 28, z - 5.5), box(.8, 12, 5, .1).t(x, 28, z + 5.5)))
    P.add('Blade fuses', [(join(v), k) for k, v in pr.items()] + [(join(bl), 'zinc')], ex=(0, 130, 0), note='Color tells the amps: red 10, blue 15, yellow 20, clear 25, green 30. Never fit a bigger one: the wire burns instead.')
    rl = lambda h: join(box(28, h, 26, 2).t(0, h / 2, 0), box(30, 3, 28, 1).t(0, 1.5, 0)); P.add('Relays', [(join([rl(24 if i < 4 else 30).t(-52 + (i % 4) * 35, 34, 24 + (i // 4) * 36) for i in range(8)]), 'darkGrey'), (join([box(20, .5, 14, .5).t(-52 + (i % 4) * 35, (58.2 if i < 4 else 64.2), 24 + (i // 4) * 36) for i in range(8)]), 'label')], ex=(0, 180, 0), note='Electric switches for the starter, fan, horn and fuel pump. Two of the same type can be swapped to test one.')
    P.add('Main fuse and battery stud', [(join(box(38, 14, 20, 2).t(58, 40, -96 + 0), ), 'clearPlastic'), (join(bolt(8, 20).up().t(74, 46, -96), box(56, 2.4, 12, .5).t(58, 34, -96)), 'copper')], ex=(30, 130, -40), note='Protects the whole car. Disconnect the battery before touching it.')
    P.add('Fuse puller', join(box(8, 26, 4, 1).t(-3, 0, 0), box(8, 26, 4, 1).t(-3, 0, 9), box(8, 5, 13, 1).t(-3, 12, 4.5)).t(82, 44, -40), 'yellowPlastic', ex=(60, 150, 0), note='Clipped inside. Use it instead of pliers.')
    l = SDF(1.3, 6).ext(rect(184, 244, 16), 40, 88, 8, 'y').ext(rect(150, 200, 14, 4, 6), 82, 94, 4, 'y', k=6).shell(2.6).cut('box', (0, 38, 0), (300, 12, 300), .1); P.add('Lid', [(l.mesh(40000), 'blackPlastic')], ex=(0, 270, 0), note='The fuse map is printed on the inside. Trust it over anything online.')
    P.add('Lid clips', join([box(26, 34, 6, 2).t(x, 44, z) for x, z in ((-40, 128), (50, 128), (0, -128))]), 'blackPlastic', ex=(0, 270, 40), note='')
    cs = ['wireRed', 'wireBlue', 'wireYellow', 'wireGreen', 'wireWhite', 'wireBrown', 'wireBlack']; w = {c: [] for c in cs}
    for i in range(42): a = i * 2.4; r = 2.4 * math.sqrt(i); w[cs[i % 7]].append(sweep(spline([(-60 + (i % 7) * 18, -30, 40 + (i // 7) * 8), (-50 + r * math.cos(a), -70, 108 + r * math.sin(a) * .7), (-70 + r * math.cos(a), -100, 150 + r * math.sin(a)), (-90 + r * math.cos(a), -130, 190 + r * math.sin(a))], 24), 1.5, 6))
    P.add('Wiring', [(join(v), k) for k, v in w.items()] + [(sweep(spline([(-66, -92, 140), (-76, -108, 162), (-86, -122, 180)], 16), 19, 24), 'tape')], ex=(-20, -80, 40), note='')


@part('brakefluid')
def brakefluid(P):
    P.view = dict(az=-30, el=22, cut='z')
    t = SDF(.9, 6).ext(poly([(-66, 0), (62, 0), (66, 30), (58, 74), (-20, 78), (-60, 66)], 10), -32, 32, 8, 'z').cyl((32, 70, 0), (32, 98, 0), 24, k=5).cyl((-34, 4, 0), (-34, -14, 0), 11, k=4).cyl((26, 4, 0), (26, -14, 0), 11, k=4); t.cap([(-60, 38, 31), (60, 38, 31)], 1.4, k=1).cap([(-60, 38, -31), (60, 38, -31)], 1.4, k=1).shell(2.2).cut('cyl', (32, 80, 0), (32, 120, 0), 20, rnd=.1)
    mk = join(text('MAX', 7, .5).t(-34, 58, 32.4), text('MIN', 7, .5).t(-34, 22, 32.4), box(24, 1.2, .8, .2, -8, 58, 32.4), box(24, 1.2, .8, .2, -8, 22, 32.4)); P.add('Reservoir', [(t.mesh(40000), 'tank'), (mk, 'ink')], ex=(0, 60, 0), note='Level drops slowly as the pads wear. A fast drop is a leak: do not drive.')
    P.add('Brake fluid', SDF(1, 6).ext(poly([(-61, 4), (57, 4), (61, 30), (54, 56), (-57, 56)], 8), -28, 28, 6, 'z').mesh(5000), 'brakeFluid', ex=(0, 60, 90), note='Straw colored when fresh, dark when old. It soaks up water from the air and strips paint.')
    P.add('Cap', [(join(lathe([(0, 98), (29, 98), (31, 100), (31, 112), (28, 116), (0, 116)], 1, 72), polar(cyl(2, 13, 100, .6, 12).t(30, 0, 0), 18)).up().t(32, 0, 0), 'blackPlastic'), (text('CLEAN BEFORE OPENING', 3.6, .4).up().t(32, 116.2, 0), 'yellowPlastic')], ex=(0, 116, 0), note='Use only the DOT type printed here. Wipe around it before opening.')
    P.add('Level float and sensor', [(cyl(13, 7, 0, 1.4, 40).up().t(-26, 44, 0), 'natural'), (join(cyl(8, 34, -10, 1, 28).up().t(-26, 66, 0), box(16, 18, 12, 2).t(-26, 92, 0)), 'blackPlastic')], ex=(-40, 130, 0), note='Turns on the red brake light when fluid is low.')
    P.add('Rubber grommets (2)', join([lathe([(8, -20), (13, -20), (13, -14), (11.4, -12), (13, -9), (13, -5), (8, -5)], .8, 48).up().t(x, 0, 0) for x in (-34, 26)]), 'rubber', ex=(0, 20, 0), note='The reservoir just pushes into these.')
    m = SDF(.9, 4).cyl((-92, -36, 0), (72, -36, 0), 19, rnd=3).box((58, -36, 0), (10, 40, 92), 8, k=5)
    for x in (-34, 26): m.cyl((x, -34, 0), (x, -10, 0), 16, k=4).cut('cyl', (x, -20, 0), (x, 0, 0), 11.6, rnd=.1)
    for x in (-60, 4): m.cyl((x, -36, 10), (x, -36, 34), 10, k=4).cut('cyl', (x, -36, 20), (x, -36, 44), 5, rnd=.1)
    for z in (-37, 37): m.cut('cyl', (40, -36, z), (80, -36, z), 4.6, rnd=.1)
    m.cut('cyl', (-84, -36, 0), (90, -36, 0), 11, rnd=.2); P.add('Master cylinder', m.mesh(40000), 'castAlu', ex=(0, -20, 0), note='Your foot pushes this. Two separate halves, so one leak still leaves you half the brakes.')
    cp = lambda x: lathe([(0, x), (10.6, x), (10.6, x + 6), (7, x + 7), (7, x + 24), (10.6, x + 25), (10.6, x + 31), (0, x + 31)], .5, 48).right().t(0, -36, 0); P.add('Pistons', join(cp(-44), cp(22)), 'pistonAlu', ex=(70, -90, 0), note=''); P.add('Seals', join([torus(10, 1.4, 48).right().t(x, -36, 0) for x in (-40, -14, 26, 52)]), 'rubber', ex=(70, -130, 0), note='When these leak inside, the pedal sinks slowly while you hold it at a light.'); P.add('Return springs', join(helix(7, 32, 6, 1).right().t(-80, -36, 0), helix(7, 30, 6, 1).right().t(-10, -36, 0)), 'springBlack', ex=(-60, -90, 0), note='')
    P.add('Brake pipes', join([join(sweep(bend([(x, -36, 28), (x, -36, 58), (x, -80, 74), (x - 40, -110, 74)], 14), 2.4, 12), hexhead(11, 12).t(x, -36, 30)) for x in (-60, 4)]), 'zinc', ex=(0, 0, 60), note='Go to the ABS unit, then to each wheel.')


@part('washer')
def washer_(P):
    P.view = dict(az=-28, el=16, cut='z')
    s = SDF(1.4, 10).box((0, 0, 0), (170, 190, 92), 20).box((-50, 90, -4), (90, 70, 70), 18, k=20).cap(spline([(30, 80, 0), (44, 130, 0), (62, 190, 0), (74, 250, 0)], 20), 22, k=12).rev([(18, 0), (32, 26), (32, 32), (18, 32)], (74, 246, 0), (.18, 1, 0), 2, k=4)
    for y in (-60, -10, 40): s.cap([(-84, y, 46), (84, y, 46)], 2, k=2)
    for x, y in ((-96, 60), (96, -20), (-96, -60)): s.box((x, y, 0), (30, 26, 12), 4, k=5)
    s.shell(2.6)
    for x, y in ((-104, 60), (104, -20), (-104, -60)): s.cut('cyl', (x, y, -20), (x, y, 20), 5, rnd=.1)
    s.cut('cyl', (70, 236, 0), (82, 300, 0), 21, rnd=.1); P.add('Tank', s.mesh(60000), 'tank', note='Hides behind the front bumper on the passenger side. Only the neck shows under the hood.')
    P.add('Washer fluid', SDF(1.6, 10).box((0, -6, 0), (160, 172, 84), 16).mesh(5000), 'washerFluid', ex=(-210, 0, 0), note='Use a mix rated for freezing. Plain water splits the tank and pump in an Ohio winter. Never coolant.')
    P.add('Blue cap', [(join(lathe([(0, 0), (30, 0), (34, 4), (34, 10), (30, 13), (0, 13)], 1.4, 72), box(46, 10, 14, 4).t(0, 0, 18)).up().rz(-10).t(80, 280, 0), 'bluePlastic'), (text('WASHER FLUID ONLY', 4.4, .4).up().t(0, 13.2, 20).rz(-10).t(80, 280, 0), 'inkWhite')], ex=(16, 70, 0), note='')
    P.add('Neck strainer', lathe([(14, 0), (16, 0), (16, -34), (0, -34), (0, -32), (14, -32)], .5, 48).up().rz(-10).t(78, 274, 0) - [box(60, 3, 60, 1).rz(-10).t(76 - k * 1.2, 262 - k * 7, 0) for k in range(3)], 'whitePlastic', ex=(14, 40, 0), note='')
    P.add('Pump', [(join(cyl(14, 50, -20, 2, 56), cyl(11, 12, 28, 1, 40)).up().t(-60, -70, 66), 'blackPlastic'), (join(cyl(4.6, 22, 0, .6, 24).back().t(-60, -84, 60)), 'blackPlastic')], ex=(0, -20, 70), note='You can hear it buzz when you pull the stalk. Buzz but no spray: blocked nozzle or a loose hose.')
    P.add('Seal grommet', torus(6, 3, 40).t(-60, -84, 47), 'rubber', ex=(0, -20, 34), note='The pump pushes into this. It leaks when it dries out.')
    P.add('Hose', sweep(spline([(-46, -84, 66), (-10, -92, 80), (60, -70, 84), (110, 20, 60), (120, 120, 30), (110, 230, 10)], 80), 4.4, 16, inner=1.6), 'rubber', ex=(40, 0, 60), note='')


@part('trans')
def trans(P):
    P.view = dict(az=36, el=22, cut='z')
    # x along the shafts: bellhousing opens toward -x (engine side)
    s = SDF(1.9, 8)
    bh = poly([(-150, -110), (-176, -20), (-160, 80), (-110, 140), (-30, 168), (60, 164), (130, 124), (168, 50), (170, -40), (140, -110), (60, -160), (-60, -160)], 26)
    s.ext(bh, -8, 14, 3, 'x').cyl((8, 0, 0), (96, 0, 0), 158, 128, rnd=8, k=10).cyl((90, 0, 0), (290, 0, 0), 122, 112, rnd=12, k=12).cyl((280, 0, 0), (318, 0, 0), 96, 84, rnd=10, k=12).cyl((60, -96, -112), (190, -96, -112), 74, 62, rnd=10, k=24).cyl((180, -96, -112), (212, -96, -112), 46, k=8).box((190, 20, 104), (190, 190, 50), 18, k=16)
    for a in range(0, 360, 24): s.cap([(12, 164 * sin(a), 164 * cos(a)), (92, 132 * sin(a), 132 * cos(a))], 6, k=8)
    for x in (130, 190, 250): s.rev([(108, -5), (127 - (x - 130) * .06, -5), (127 - (x - 130) * .06, 5), (108, 5)], (x, 0, 0), (1, 0, 0), 2, k=5)
    for a in range(20, 170, 30): s.cap([(100, 124 * sin(a), 124 * cos(a)), (286, 114 * sin(a), 114 * cos(a))], 4.6, k=6)
    bp = np.array(bh.buffer(-2).exterior.coords); ln = bh.buffer(-1).exterior; bpos = [np.array(ln.interpolate(i / 13, normalized=True).coords[0]) for i in range(13)]
    for u, y in bpos: s.cyl((-8, y, -u), (22, y, -u), 14, k=5)
    s.box((170, 128, -30), (90, 40, 90), 10, k=12).box((250, -100, 30), (60, 60, 60), 12, k=14)
    s.cut('ext', bh.buffer(-17), -30, 13, 4, 'x', k=4).cut('cyl', (4, 0, 0), (84, 0, 0), 147, 66, rnd=2).cut('cyl', (76, 0, 0), (292, 0, 0), 105, 99, rnd=6).cut('cyl', (0, -96, -112), (240, -96, -112), 30, rnd=.3).cut('box', (190, 20, 124), (166, 166, 40), 12).keep('box', (170, 0, 0), (360, 500, 700), .1)
    for u, y in bpos: s.cut('cyl', (-20, y, -u), (40, y, -u), 5.6, rnd=.1)
    P.add('Transmission case', s.mesh(150000), 'castAlu', note='Holds about seven quarts of SP-IV fluid. The open bell bolts to the engine.')
    tc = lathe([(24, 2), (60, 0), (100, 6), (124, 26), (128, 44), (124, 58), (100, 74), (56, 80), (30, 80), (30, 96), (22, 96), (22, 74), (24, 60)], 4, 144); P.add('Torque converter', [(tc.right().t(-26, 0, 0), 'steel'), (join(cyl(26, 10, -6, 2, 48), [join(thread(10, 16, -14, 1.5), cyl(13, 6, 2, 1, 32)).t(112 * cos(a), 112 * sin(a), 0) for a in (0, 120, 240)]).right().t(-26, 0, 0), 'zinc')], ex=(-200, 0, 0), note='A fluid coupling between engine and gearbox: it lets the car stop in gear without stalling. It comes out with the transmission.')
    P.add('Input shaft', join(splined(13, 60, 24, 0, 1.4), cyl(15, 210, 50, 1, 48)).right().t(20, 0, 0), 'machined', ex=(0, 230, 0), note='')
    def cpack(x, ro, ri, n, e, nm, note):
        P.add(nm, [(join([ext(circ(ro, n=96).difference(circ(ri + 5)).union(ringn(rect(7, 9, 1), 12, ro + 1)), 1.8, .2, i * 5) for i in range(n)]).right().t(x, 0, 0), 'steel'), (join([ext(circ(ro - 3, n=96).difference(circ(ri)), 2, .2, i * 5 + 2.4) for i in range(n - 1)]).right().t(x, 0, 0), 'clutch')], ex=e, note=note)
    cpack(112, 92, 66, 5, (-60, 230, 0), 'Clutch pack', 'Friction and steel discs squeezed by fluid pressure. Burnt ones make the fluid dark and smelly, and the shifts slip.')
    cpack(238, 86, 62, 5, (110, 230, 0), 'Brake pack', 'Same idea, but it holds a gear still against the case.')
    def pset(x, e, nm, note):
        rg = ext(circ(74, n=120).difference(sg.Polygon([((60 + 1.9 * math.cos(t * 66)) * math.cos(t), (60 + 1.9 * math.cos(t * 66)) * math.sin(t)) for t in np.linspace(0, 2 * pi, 660)[:-1]])), 22, .5); P.add(nm, [(rg.right().t(x, 0, 0), 'forged'), (join([gear(18, 1.85, 20, 4, .5, 1).t(43, 0, 0).rz(a) for a in (0, 90, 180, 270)], gear(28, 1.85, 24, 14, .5, -1)).right().t(x, 0, 0), 'machined'), (join(ext(circ(56, n=80).difference(uni(circ(28), ringn(circ(7), 4, 40, 45))), 3.4, .5, -5), polar(cyl(4, 32, -6, .5, 24).t(43, 0, 0), 4)).right().t(x, 0, 0), 'steel')], ex=e, note=note)
    pset(142, (0, 0, 260), 'Planetary gear set 1', 'Hold one part and drive another to get different ratios. Three sets give six forward gears.'); pset(174, (50, 0, 260), 'Planetary gear set 2', ''); pset(206, (100, 0, 260), 'Planetary gear set 3', '')
    dc = SDF(1.2, 5).cyl((70, -96, -112), (170, -96, -112), 42, rnd=8).cyl((60, -96, -112), (190, -96, -112), 26, k=6).cut('box', (120, -96, -112), (44, 120, 46), 10).cut('cyl', (0, -96, -112), (300, -96, -112), 15, rnd=.1).mesh(12000); P.add('Differential', [(dc, 'castIron'), (gear(62, 2.0, 24, 40, .6, 78).right().t(0, -96, -112), 'forged'), (join([gear(12, 3, 12, 0, .8, -6).rx(90).t(120, -96 + s * 22, -112) for s in (-1, 1)], [gear(14, 3, 12, 0, .8, 0).right().t(120 + s * 18 - 6, -96, -112) for s in (-1, 1)]), 'machined')], ex=(0, -190, -160), note='Splits the drive between the two front wheels and lets them turn at different speeds in corners.')
    vb = SDF(1.3, 3).box((190, 20, 116), (158, 160, 22), 5)
    for i in range(6): vb.cap([(124, -48 + i * 24, 126), (260, -48 + i * 24, 126)], 5, k=2)
    P.add('Valve body', [(vb.mesh(16000), 'castAlu'), (join([join(cyl(10, 30, 0, 1, 32), cyl(12, 4, 28, .6, 32)).t(134 + (i % 4) * 38, 84 if i < 4 else -50, 128) for i in range(8)]), 'zinc'), (join([box(12, 10, 9, 1.5).t(134 + (i % 4) * 38, 84 if i < 4 else -50, 164) for i in range(8)]), 'blackPlastic')], ex=(0, 0, 130), note='The brain in the middle: electric valves send fluid to the right clutch. Dirty fluid makes them stick and shifts go harsh.')
    P.add('Valve body cover', SDF(1.3, 5).box((190, 20, 150), (188, 188, 44), 14).shell(2.4).cut('box', (190, 20, 126), (240, 240, 16), .1).mesh(16000), 'blackPaint', ex=(0, 0, 220), note='')
    P.add('Shift lever and switch', [(join(ext(soft(uni(circ(16), hull((0, 0, 9), (0, 62, 8))), 6).difference(uni(circ(6), circ(4, 0, 62))), 6, 1)).up().t(180, 164, -30), 'zinc'), (box(74, 18, 60, 7).t(180, 154, -30), 'blackPlastic')], ex=(0, 110, 0), note='The cable from the shifter moves this. The switch tells the car which gear is chosen: no start in P often means this.')
    P.add('Output seals', join([lathe([(26, 0), (40, 0), (40, 9), (32, 9), (28, 5)], .8, 64).right().t(x, -96, -112) for x in (213, )]), 'rubber', ex=(60, 0, -60), note='The CV axles slide in here. Drips at the inner end of an axle come from this seal.')


@part('rollRod')
def rollRod(P):
    P.view = dict(az=-26, el=24, cut='z')
    s = SDF(.9, 5).cyl((-104, 0, -26), (-104, 0, 26), 33, rnd=2).ext(poly([(-84, -24), (-84, 24), (40, 17), (74, 26), (74, -26), (40, -17)]), -17, 17, 3, 'z', k=8)
    for x0, x1 in ((-66, -40), (-34, -12), (-6, 14), (20, 38)):
        for z in (-1, 1): s.cut('box', ((x0 + x1) / 2, 0, z * 14), (x1 - x0, 24, 20), 4, k=1)
    s.cyl((62, 0, 0), (76, 0, 0), 26, 32, rnd=2, k=6).cut('cyl', (-104, 0, -50), (-104, 0, 50), 25, rnd=.1); P.add('Aluminum arm', s.mesh(50000), 'castAlu', note='Dog-bone shape. One end on the subframe, the other on the engine.')
    P.add('Small bushing', [(join(tube(24.8, 11, 40, -20, 2, 72)).t(-104, 0, 0) - [cyl(4, 60, -30, 0, 16).s(1, 2, 1).t(-104 + 17 * cos(a), 17 * sin(a), 0) for a in (0, 180)], 'rubber'), (tube(11, 6.2, 52, -26, .8, 48).t(-104, 0, 0), 'steel')], ex=(0, 0, 70), note='')
    P.add('Big rubber cushion', SDF(.9, 5).cyl((72, 0, 0), (98, 0, 0), 32, 36, rnd=5).cyl((108, 0, 0), (132, 0, 0), 34, 24, rnd=6).cyl((90, 0, 0), (120, 0, 0), 16, k=4).cut('cyl', (60, 0, 0), (140, 0, 0), 9, rnd=.1).mesh(20000), 'rubber', ex=(56, 0, 0), note='Takes the hit every time you press the gas or brake. When it splits, the engine rocks and you hear a clunk shifting into Drive.')
    br = SDF(.9, 4).ext(soft(uni(circ(40), hull((0, 46, 13), (0, -46, 13))), 6).difference(circ(17)), 98, 108, 2, 'x'); 
    for z in (-46, 46): br.cyl((88, 0, z), (118, 0, z), 14, k=4).cut('cyl', (70, 0, z), (140, 0, z), 5.8, rnd=.1)
    P.add('Bracket plate', br.mesh(16000), 'castAlu', ex=(96, 0, 0), note='')
    P.add('Bolts', join(bolt(12, 74, 'flange').t(-104, 0, 27), bolt(12, 80, 'flange').right().t(134, 0, 0), bolt(10, 40, 'flange').right().t(118, 0, 46), bolt(10, 40, 'flange').right().t(118, 0, -46)), 'zinc', ex=((0, 0, 130)), note='Bolt-on from underneath. Usually the first engine mount to wear out.')


# ───────── sensors ─────────
@part('knock')
def knock(P):
    P.view = dict(az=-28, el=26, cut='z')
    U = lambda m: m.up()
    P.add('Sensor body', [(U(join(lathe([(8.6, 0), (13, 0), (14.6, 2), (14.6, 18), (13, 20), (8.6, 20)], .8, 72))) + SDF(.6, 3).cap([(8, 10, 0), (30, 12, 0)], 8).cut('cyl', (0, -5, 0), (0, 30, 0), 13, rnd=.1).mesh(4000), 'blackPlastic'), (U(tube(8.7, 5.4, 22, -1, .4, 48)), 'machined')], note='A microphone for metal. It hears pinging in the cylinders and the computer backs off the spark timing.')
    P.add('Piezo crystal', U(tube(12.4, 9, 4, 6, .3, 56)), 'ceramic', ex=(0, 34, 0), note='Makes a tiny voltage when squeezed by vibration.'); P.add('Weight ring', U(tube(12.4, 9, 6, 11, .4, 56)), 'steel', ex=(0, 52, 0), note='Presses on the crystal as the block shakes.')
    P.add('Bolt', U(bolt(8, 36)).t(0, 21, 0), 'zinc', ex=(0, 90, 0), note='Tightness matters here: too loose or too tight and it hears wrong.')
    cb = spline([(32, 12, 0), (70, 14, 10), (100, -10, 40), (70, -34, 70), (10, -30, 74), (-40, -14, 60)], 70); P.add('Cable', sweep(cb, 4, 16), 'softRubber', ex=(30, 0, 0), note=''); b, pn = plug(18, 13, 26, 2); f = lambda m: m.left().t(-40, -14, 60); P.add('Connector', [(join(f(b), cyl(7, 14, 0, 1, 24).right().t(-44, -14, 60)), 'blackPlastic'), (f(pn), 'gold')], ex=(-30, 0, 0), note='')


def tipsensor(P, L, note, flag, pins=3, tip='blackPlastic', note2=''):
    U = lambda m: m.up(); r = 8.8
    b, pn = plug(22, 14, 24, pins); f = lambda m: m.rx(-28).t(0, 14, 10)
    s = SDF(.55, 3).cyl((0, 0, 0), (0, 14, 0), 12.6, rnd=1.4).ext(soft(hull((0, 0, 13), (-24, 0, 9)), 0), 0, 7, 1, 'y', k=2).cap([(0, 8, 2), (0, 15, 12)], 9.5, k=4).cut('cyl', (-24, -5, 0), (-24, 20, 0), 5, rnd=.1).mesh(12000)
    P.add('Sensor body', [(join(s, U(lathe([(0, -L), (r, -L), (r, -9.6), (r - 1.5, -9.6), (r - 1.5, -5.6), (r, -5.6), (r, 1), (0, 1)], .5, 56)), f(b)), 'blackPlastic'), (f(pn), 'gold')], note=note)
    P.add('Metal bolt sleeve', U(tube(4.95, 3.4, 8, -.4, .3, 32)).t(-24, 0, 0), 'brass', ex=(0, 24, 0), note='Stops the plastic ear from cracking.')
    P.add('O-ring', U(torus(r - .4, 1.5, 48).t(0, 0, -7.6)), 'silicone', ex=(0, -L - 16, 0), note='A small oil leak at a sensor is usually just this ring.')
    P.add('Hall chip and magnet', [(box(7, 6, 2, .4).t(0, -L + 5, 0), 'ink'), (box(6, 6, 6, .5).t(0, -L + 12, 0), 'magnet'), (join([box(.7, 28, .5, .1).t(x, -L + 22, 0) for x in (-2, 0, 2)]), 'copper')], ex=(44, 0, 0), note='Senses metal teeth passing the tip without touching them.')
    P.add('Bolt', U(bolt(6, 18)).t(-24, 7, 0), 'zinc', ex=(0, 46, 0), note='One bolt and it pulls out.')
    P.add('Toothed wheel it reads', [(ext(flag, 5, .5, -2.5).t(0, -L - 1.4, 0), 'steel')], ex=(0, -54, 0), note=note2)


@part('ckp')
def ckp(P):
    P.view = dict(az=30, el=20, cut='z')
    w = sg.Polygon([(R * math.sin(t), -64 + R * math.cos(t)) for t, R in [(t, 64 if (t * 58 / (2 * pi)) % 1 < .5 else 59) for t in np.linspace(-.55, .55, 260)]] + [(40 * math.sin(t), -64 + 40 * math.cos(t)) for t in np.linspace(.55, -.55, 30)]).buffer(0)
    w = uni(w); tipsensor(P, 30, 'Watches the crankshaft. If it dies the engine cranks but never starts, because there is no spark or fuel timing.', max(w.geoms, key=lambda g: g.area) if w.geom_type != 'Polygon' else w, note2='A slice of the crank tone ring, 58 slots around.')


@part('cmp')
def cmp_(P):
    P.view = dict(az=30, el=20, cut='z')
    w = sg.Polygon([(R * math.sin(t), -30 + R * math.cos(t)) for t, R in [(t, 30 if abs(t) < .5 or t > 1.1 else 23) for t in np.linspace(-1.4, 1.4, 160)]] + [(12 * math.sin(t), -30 + 12 * math.cos(t)) for t in np.linspace(1.4, -1.4, 40)]).buffer(0)
    tipsensor(P, 24, 'Two of these, one per camshaft, tell the computer which stroke each cylinder is on.', w, note2='A slice of the wheel on the end of the camshaft.')


@part('map')
def map_(P):
    P.view = dict(az=-34, el=30, cut='x')
    s = SDF(.55, 3).ext(rect(30, 34, 3), 0, 12, 1.4, 'y').ext(soft(hull((0, 14, 10), (0, 28, 9)), 0), 0, 9, 1.4, 'y', k=2).cyl((0, 10, 2), (0, 24, 2), 9.4, 8.4, rnd=1, k=2).cut('cyl', (0, -5, -28), (0, 30, -28), 5, rnd=.1).cut('box', (0, 3, 0), (22, 9, 24), 1)
    s.rev([(7, 16), (12, 16), (12, 19), (7, 19)], (0, 0, 2), (0, 1, 0), 0, op=1, k=0); b, pn = plug(26, 14, 26, 4); f = lambda m: m.t(0, 7, 17)
    P.add('Sensor body', [(join(s.mesh(16000), f(b)), 'blackPlastic'), (f(pn), 'gold')], note='Sits on the intake manifold and measures the air pressure inside, so the computer can work out how much fuel to add.')
    P.add('Temperature tip', lathe([(0, 22), (4, 22), (4, 34), (3, 38), (1.4, 40), (0, 40)], .8, 32).up().t(0, 0, 2), 'blackPlastic', ex=(0, 26, 0), note='Pokes into the airflow and reads the intake air temperature.')
    P.add('O-ring', torus(8.4, 1.5, 48).up().t(0, 17.4, 2), 'greenSeal', ex=(0, 14, 0), note='A leak here is a vacuum leak.'); P.add('Bolt sleeve', tube(4.9, 3.4, 10, -.4, .3, 32).up().t(0, 0, -28), 'zinc', ex=(0, 20, -10), note='')
    P.add('Pressure chip', [(box(20, 1.4, 22, .6).t(0, 2.6, 0), 'pcb'), (box(8, 2, 8, .5).t(0, 4, 0), 'ink'), (join([box(1, .5, 5, .1).t(x, 3.6, 8) for x in (-6, -2, 2, 6)]), 'gold')], ex=(0, -28, 0), note='A thin silicon skin that bends with pressure.'); P.add('Bottom cover', box(24, 1.6, 26, 1).t(0, -.4, 0), 'blackPlastic', ex=(0, -46, 0), note='')
    P.add('Bolt', bolt(6, 18).up().t(0, 9.6, -28), 'zinc', ex=(0, 44, -10), note='')


@part('ect')
def ect(P):
    P.view = dict(az=-28, el=18, cut='z')
    R = lambda m: m.right(); b, pn = plug(22, 15, 28, 2); 
    hexb = join(hexhead(19, 11, 2), thread(12, 14, -12, 1.5, 48), cyl(11, 4, -.6, .6, 48), lathe([(0, -44), (2, -44), (3.6, -42), (3.6, -11), (0, -11)], .5, 40)); P.add('Brass body', R(hexb - cyl(2.6, 48, -41.5, .4, 28)), 'brass', note='The thin tip sits right in the coolant.')
    P.add('Connector', [(join(R(b.t(0, 0, 20)), R(cyl(8.4, 10, 12, 1, 40))), 'blackPlastic'), (R(pn.t(0, 0, 20)), 'gold')], ex=(46, 0, 0), note='')
    P.add('Thermistor', [(ball(2, 20).t(-39, 0, 0), 'ink'), (join([sweep(np.array([(-38, y, 0), (-20, y, 0), (14, y * 2.4, 0)]), .4, 8) for y in (-1, 1)]), 'copper')], ex=(0, 0, 40), note='A bead whose resistance falls as it heats up. If it reads wrong you get hard cold starts or a fan that never stops.')
    P.add('Sealing washer', R(tube(10.6, 6.2, 1.6, -2.2, .3, 56)), 'copper', ex=(-36, 0, 0), note='')


@part('ops')
def ops(P):
    P.view = dict(az=24, el=18, cut='x')
    U = lambda m: m.up(); b = join(ext(hexp(24), 15, 1.4, 0), thread(10, 13, -13, 1, 48), cyl(11, 3, 14.6, .6, 48)); P.add('Steel body', U(b - lathe([(0, 2), (9, 2), (9, 20), (0, 20)], .4, 48) - cyl(1.6, 40, -20, 0, 20)), 'blackZinc', note='Oil pressure pushes up through the small hole.')
    P.add('Thread sealant', U(tube(5.05, 4.7, 7, -9, .2, 48)), 'inkRed', ex=(0, -26, 0), note='Pre-coated. No tape needed.'); P.add('Diaphragm', U(cyl(8.8, .7, 3, .2, 48)), 'rubber', ex=(0, 44, 0), note='When this tears, oil comes out of the connector.')
    P.add('Contact and spring', [(U(join(cyl(6.6, 1, 6, .2, 40), helix(4, 9, 4, .5, 8).t(0, 0, 7))), 'copper')], ex=(0, 62, 0), note='With no pressure the contacts touch and the red oil light comes on.')
    P.add('Plastic top', [(U(join(lathe([(5.6, 15), (10.6, 15), (10.6, 21), (9.4, 22), (9.4, 42), (7.4, 42), (7.4, 24), (5.6, 22)], .5, 56), polar(box(1.6, 4, 16, .4).t(9.6, 0, 31), 4))), 'darkGrey'), (U(cyl(1.6, 22, 18, .5, 20)), 'gold')], ex=(0, 88, 0), note='One wire, one pin.')


def o2(P, up):
    P.view = dict(az=-30, el=18, cut='z')
    R = lambda m: m.right()
    P.add('Steel body', R(join(hexhead(22, 12, 0), thread(18, 11, -11.6, 1.5, 64), lathe([(0, 11.6), (9.4, 11.6), (9.4, 13), (0, 13)], .3, 56)) - cyl(6, 60, -30, 0, 40)), 'stainless', note='M18 thread. Use an O2 sensor socket and penetrating oil on a warm engine.')
    tip = lathe([(5.2, -11), (6.4, -11), (6.4, -28), (4.4, -30), (0, -30), (0, -29), (4, -29), (5.2, -27.4)], .3, 56) - polar(box(12, 2.2, 5, .8).t(6, 0, -19), 6) - polar(cyl(1, 6, -32, 0, 12), 4, 2.6); P.add('Protective tip', R(tip), 'heatBlue', ex=(-40, 0, 0), note='Slots let exhaust in and keep water drops off the hot ceramic.')
    P.add('Zirconia element with heater' if up else 'Ceramic thimble with heater', [(R(join(box(4.4, 1.8, 70, .4).t(0, 0, 6)) if up else lathe([(0, -26), (3, -26), (4, -23), (4, 6), (5.4, 7), (5.4, 12), (0, 12)], .5, 40)), 'ceramic'), (R(box(3.2, .3, 14, .1).t(0, 1, -20) if up else tube(4.1, 3.9, 12, -20, .05, 40)), 'graphite')], ex=(0, 0, 50), note='Makes a voltage from the oxygen difference between exhaust and outside air. The heater gets it working within seconds.')
    P.add('Shell', R(lathe([(7.6, 12.6), (8.6, 12.6), (8.6, 40), (7.4, 43), (7.4, 60), (6.4, 60), (6.4, 42), (7.6, 39)], .5, 56)), 'exhaustSteel', ex=(44, 0, 0), note='Straw and blue colors come from heat.'); P.add('Rubber plug', R(cyl(6.3, 12, 50, .8, 40)), 'silicone', ex=(70, 0, 0), note='')
    n = 5 if up else 4; cols = ['wireWhite', 'wireRed', 'wireBlack', 'wireYellow', 'wireBlue'] if up else ['wireWhite', 'wireWhite', 'wireBlack', 'grayRubber']; L = [(58, 0, 0), (100, 4, 0), (150, -20, 20), (180, -70, 30), (150, -110, 20), (90, -116, 0), (40, -100, -10)]; C = {}
    for i in range(n): a = i * 2 * pi / n; o = np.array([0, 1.9 * math.cos(a), 1.9 * math.sin(a)]); C.setdefault(cols[i], []).append(sweep(spline(np.array(L, float) + o, 80), 1.2, 7))
    P.add('Wires', [(join(v), k) for k, v in C.items()], ex=(100, 0, 0), note='Two feed the heater, the rest carry the reading.'); mid = spline(np.array(L, float), 80)[14:70]; P.add('Heat sleeve', sweep(mid, 4.6, 20, inner=.8), 'tape', ex=(100, 0, 40), note='Keep it clipped away from the exhaust.')
    b, pn = plug(26 if up else 24, 18, 30, 3 if up else 2); f = lambda m: m.left().t(38, -100, -10); P.add('Connector', [(join(f(b), box(20, 24, 30, 4).t(38, -100, -10)), 'blackPlastic' if up else 'greyPlastic'), (f(pn), 'gold')], ex=(60, -20, 0), note='')
    P.add('Gasket', R(tube(13.6, 9.2, 2, -2.2, .5, 56)), 'stainless', ex=(-18, 0, 0), note='')


@part('o2up')
def o2up(P): o2(P, True)
@part('o2down')
def o2down(P): o2(P, False)
