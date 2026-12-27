"""Bottom end: block, bedplate, pan, crank, pistons, rods, pulley, flexplate, oil pump, filter, dipstick.
Engine axes: x along the crank (timing end at -x), y up, z toward the front of the car. Crank centre at the origin."""
from kit import *
from reg import part

CX = [-132, -44, 44, 132]; DECK = 225; BORE = 40.5; MAIN = [-176, -88, 0, 88, 176]


def bellhouse(r=158): # transmission flange outline seen from +x: (u, y), u = -z
    pts = [(r * cos(a), r * sin(a) + 8) for a in range(-8, 189, 12)]
    return pts


@part('block')
def block(P):
    P.view = dict(az=-28, el=26, cut='x')
    s = SDF(1.6, 5)
    s.box((0, 112, 0), (404, 226, 116), 8).box((0, 60, 0), (404, 122, 150), 14, k=16).box((0, 12, 0), (404, 26, 178), 6, k=8)
    s.box((0, 219, 0), (404, 13, 140), 4, k=6)  # deck
    for x in CX: s.cyl((x, 60, 0), (x, 214, 0), 57, rnd=6, k=10)
    for x in MAIN[1:4]: # vertical ribs between cylinders, both sides
        for z in (62, -62): s.box((x, 118, z), (13, 170, 16), 4, k=8)
    for y in (88, 142): s.box((0, y, 0), (380, 9, 142), 3, k=6)
    # bellhousing flange and timing face
    bh = poly([(-150, -14), (-160, 40), (-140, 96), (-104, 138), (-58, 163), (0, 172), (58, 163), (104, 138), (140, 96), (160, 40), (150, -14)], 10)
    s.ext(bh, 188, 206, 2, 'x', k=5); s.cut('ext', poly([(-128, -40), (-134, 40), (-114, 86), (-60, 120), (0, 60), (60, 120), (114, 86), (134, 40), (128, -40)], 10), 198, 215, 1, 'x')
    for sy in (-1, 1): s.cap([(150, 100, sy * 62), (194, 118, sy * 112)], 9, k=12); s.cap([(120, 30, sy * 78), (194, 40, sy * 138)], 10, k=12)
    s.box((-198, 112, 0), (16, 226, 168), 5, k=6)
    for y in (14, 60, 108, 156, 206):
        for z in (-80, 80): s.cyl((-206, y, z), (-186, y, z), 9.5, k=5)
    for a in (8, 32, 58, 90, 122, 148, 172):
        z, y = -152 * cos(a), 152 * sin(a) + 12; s.cyl((186, y, z), (206, y, z), 12, k=5)
    # front (intake) side: oil filter pad, knock boss, oil pressure boss, alternator and AC lugs
    s.cyl((-120, 48, 60), (-120, 48, 104), 41, rnd=2, k=8).cyl((-44, 120, 50), (-44, 120, 82), 13, k=8).cyl((128, 58, 60), (128, 58, 94), 14, k=8).cyl((-150, 150, 60), (-150, 150, 98), 13, k=8).cyl((-60, 26, 70), (-60, 26, 108), 12, k=8).cyl((-176, 26, 70), (-176, 26, 108), 12, k=8).cap([(-120, 60, 80), (0, 30, 80), (150, 34, 78)], 8, k=8)
    s.cyl((60, 150, 50), (60, 150, 80), 11, k=8).cyl((150, 180, 50), (150, 180, 82), 12, k=8)
    # rear side: coolant outlet, breather box, mount lugs
    s.box((-70, 130, -72), (120, 62, 30), 6, k=8).cyl((110, 170, -50), (110, 170, -88), 24, k=8).cyl((60, 50, -70), (60, 50, -98), 13, k=8).cyl((-60, 50, -70), (-60, 50, -98), 13, k=8).cyl((150, 40, -70), (150, 40, -96), 12, k=8)
    s.box((22, 172, 58), (46, 26, 26), 2, k=5).box((104, 118, 60), (68, 24, 24), 2, k=5)
    # crankcase, bearing saddles
    for x in CX: s.cut('box', (x, 24, 0), (70, 120, 128), 12, k=6)
    s.cut('cyl', (-240, 0, 0), (240, 0, 0), 28.5, rnd=.2)
    for x in MAIN: s.cut('cyl', (x - 11, 0, 0), (x + 11, 0, 0), 30.5, rnd=.2)
    # bores and the open-deck water jacket
    for x in CX: s.cut('cyl', (x, 60, 0), (x, 240, 0), 43.6, rnd=.2)
    jac = uni(*[circ(54, x, 0, 64) for x in CX]).buffer(2).difference(uni(*[circ(47.5, x, 0, 64) for x in CX], rect(264, 40))); s.cut('ext', jac, 118, 240, 1, 'y')
    for x in (-178, -88, 0, 88, 178):
        for z in (-54, 54): s.cut('cyl', (x, 120, z), (x, 240, z), 5.2, rnd=.2)
    for x, z in ((-150, 60), (60, 62), (150, -61), (-22, -61)): s.cut('cyl', (x, 150, z), (x, 240, z), 6.5, rnd=.2)
    s.keep('box', (0, 113, 0), (420, 226, 400), .1)
    # machined holes
    for p, q, r in [((-120, 48, 70), (-120, 48, 120), 10.5), ((-44, 120, 60), (-44, 120, 100), 4.2), ((128, 58, 70), (128, 58, 110), 6), ((-150, 150, 80), (-150, 150, 110), 5), ((-60, 26, 80), (-60, 26, 120), 5), ((-176, 26, 80), (-176, 26, 120), 5), ((60, 150, 60), (60, 150, 90), 4.2), ((150, 180, 60), (150, 180, 90), 4.2), ((110, 170, -60), (110, 170, -100), 17), ((60, 50, -80), (60, 50, -110), 5), ((-60, 50, -80), (-60, 50, -110), 5)]: s.cut('cyl', p, q, r, rnd=.2)
    s.cut('ext', circ(33).difference(circ(19)), 99, 120, .5, 'z', at=(-120, 48, 0))
    for y in (14, 60, 108, 156, 206):
        for z in (-80, 80): s.cut('cyl', (-220, y, z), (-180, y, z), 4.3, rnd=.2)
    for a in (8, 32, 58, 90, 122, 148, 172): z, y = -152 * cos(a), 152 * sin(a) + 12; s.cut('cyl', (180, y, z), (220, y, z), 5.6, rnd=.2)
    body = s.mesh(120000)
    mark = join(text('2.0', 15, 1.4).t(22, 172, 70.6), text('G4NH', 15, 1.4).t(104, 118, 71.6))
    P.add('Block casting', [(join(body, mark), 'castAlu')], note='Aluminum. Holds the crankshaft below and the four cylinders above. The channel around the cylinders at the top carries coolant.')
    P.add('Cylinder liners (4)', at(lathe([(BORE, 62), (43.8, 62), (43.8, 224.6), (BORE, 224.6)], .5, 96).up(), [(x, 0, 0) for x in CX]), 'castIron', ex=(0, 190, 0), note='Cast-iron sleeves, 81 mm bore. The piston rings seal against these walls; scoring here means oil burning.')
    P.add('Upper main bearing shells (5)', at(lathe([(27.5, -10), (30.4, -10), (30.4, 10), (27.5, 10)], .3, 64, a=180).right(), [(x, 0, 0) for x in MAIN]), 'bearingSteel', ex=(0, -110, 0), note='Half shells the crank spins in, on a film of oil. No oil pressure means metal on metal here.')
    P.add('Core plugs', [(join([lathe([(0, 0), (15, 0), (15, 7), (13.4, 7), (13.4, 1.6), (0, 1.6)], .8, 40).back().t(x, 178, 63.5) for x in (-88, 0, 88)]), 'zinc')], ex=(0, 0, 90), note='Pressed-in steel cups that close the casting holes. An old one can weep coolant.')
    P.add('Dowel pins', join([tube(7.5, 5.4, 16, 0, .6).up().t(x, 216, z) for x, z in ((-178, 54), (178, -54))]), 'steel', ex=(0, 90, 0), note='Line the cylinder head up exactly.')


@part('ladder')
def ladder(P):
    P.view = dict(az=-28, el=-24, cut='x', nofloor=True)
    s = SDF(1.3, 4); fl = rect(404, 184, 14); s.ext(fl, -11, 0, 1.5, 'y').box((0, -36, 0), (392, 72, 158), 12, k=5).ext(rect(404, 190, 16), -76, -65, 1.5, 'y', k=4)
    for x in CX: s.cut('box', (x, -36, 0), (69, 120, 136), 12, k=4)
    for x in MAIN: s.cyl((x - 12, 0, 0), (x + 12, 0, 0), 46, k=6)
    for x in (-88, 0, 88):
        for z in (84, -84): s.box((x, -38, z), (10, 62, 14), 3, k=5)
    for x in (-132, -44, 44, 132):
        for z in (81, -81): s.cut('box', (x, -38, z * 1.09), (58, 34, 12), 5, k=2)
    pts = [(x, z) for x in MAIN for z in (-44, 44)]; edge = [(x, z) for x in (-190, -132, -44, 44, 132, 190) for z in (-84, 84)]
    for x, z in pts: s.cyl((x, -70, z), (x, 0, z), 14, k=6)
    for x, z in edge: s.cyl((x, -76, z), (x, 0, z), 9.5, k=4)
    s.keep('box', (0, -40, 0), (420, 80, 220), .1); s.cut('cyl', (-240, 0, 0), (240, 0, 0), 28.5, rnd=.2)
    for x in MAIN: s.cut('cyl', (x - 11, 0, 0), (x + 11, 0, 0), 30.5, rnd=.2)
    for x, z in pts: s.cut('cyl', (x, -90, z), (x, 20, z), 5.6, rnd=.2)
    for x, z in edge: s.cut('cyl', (x, -90, z), (x, 20, z), 4.4, rnd=.2)
    P.add('Lower crankcase casting', s.mesh(80000), 'castAlu', note='Bolts under the block and holds the bottom half of all five main bearings in one stiff frame.')
    P.add('Lower main bearing shells (5)', at(lathe([(27.5, -10), (30.4, -10), (30.4, 10), (27.5, 10)], .3, 64, a=180).right().rx(180), [(x, 0, 0) for x in MAIN]), 'bearingSteel', ex=(0, 80, 0), note='These carry the full load of combustion. Low oil wears them first.')
    P.add('Main bolts (10)', at(bolt(11, 82, 'flange').down(), [(x, -70, z) for x, z in pts]), 'blackZinc', ex=(0, -110, 0), note='Stretch bolts. The service manual says which ones must be replaced after removal.')
    P.add('Perimeter bolts (12)', at(bolt(8, 60, 'flange').down(), [(x, -76, z) for x, z in edge]), 'zinc', ex=(0, -70, 0), note='Clamp the outer edge, sealed with liquid gasket.')


@part('oilpan')
def oilpan(P):
    P.view = dict(az=-32, el=-30, cut='z', nofloor=True)
    # stamped steel: shallow at the timing end, deep sump toward the transmission
    out = soft(uni(rect(300, 150, 20, 40), rect(190, 120, 24, -110)), 18, 6)
    holes = [(-198, 40), (-198, -40), (-150, 72), (-150, -72), (-85, 74), (-85, -74), (-22, 88), (-22, -88), (45, 90), (45, -90), (110, 90), (110, -90), (172, 88), (172, -88), (203, 40), (203, -40)]
    fl = soft(uni(out.buffer(11), *[circ(11, x, z) for x, z in holes]), 6, 3)
    s = SDF(1.3, 3); s.ext(out, -28, 0, 3, 'y').ext(soft(rect(232, 142, 26, 78, 0), 0), -104, 0, 14, 'y', k=18).ext(rect(120, 100, 26, -100, 0), -44, 0, 10, 'y', k=14)
    for x in (30, 78, 126): s.cut('cap', [(x, -108, -56), (x, -108, 56)], 7, k=7)
    s.cut('cap', [(182, -96, 0), (206, -96, 0)], 1, k=1); s.shell(2.2); s.cut('box', (0, 3, 0), (500, 8, 300), .1)
    shell = s.mesh(60000); flange = ext(fl.difference(uni(out.buffer(-2.4), *[circ(4.3, x, z) for x, z in holes])), 2.4, .5, -2.4).up()
    P.add('Oil pan', [(join(shell, flange), 'blackPaint')], note='Pressed steel, painted black. The deep end is the sump: the oil pump drinks from here.')
    boss = lathe([(10, 0), (17, 0), (17, 7), (10, 7)], .8, 40).right().t(190.6, -84, 0)
    P.add('Drain boss', boss, 'steel', ex=(30, 0, 0), note='Welded threaded boss for the drain plug.')
    b = join(bolt(14, 16, 'flange', hs=17)).right().t(200, -84, 0)
    P.add('Drain plug', b, 'zinc', ex=(90, 0, 0), note='17 mm head. Use a new washer at every oil change.')
    P.add('Drain washer', washer(14, 23, 2).right().t(197.8, -84, 0), 'castAlu', ex=(62, 0, 0), note='Soft washer that crushes to seal.')
    P.add('Baffle plate', ext(soft(rect(200, 118, 16, 78), 0).difference(uni(circ(28, 60, 0), *[rect(9, 26, 4, x, z) for x in (0, 30, 100, 130, 160) for z in (-36, 0, 36)])), 1.6, .4).up().t(0, -34, 0), 'galv', ex=(0, 110, 0), note='Stops the oil from sloshing away from the pickup in corners.')
    P.add('Pan bolts (16)', at(bolt(6, 14, 'flange').down(), [(x, -2.6, -z) for x, z in holes]), 'zinc', ex=(0, -90, 0), note='The seal is a bead of liquid gasket, not a paper gasket.')


@part('drainplug')
def drainplug(P):
    P.view = dict(az=38, el=20, cut='x')
    P.add('Drain plug', join(lathe([(0, 0), (12.4, 0), (12.4, 2.6), (9, 4), (0, 4)], .4, 64), hexhead(17, 9, 3), thread(14, 13, -14, 1.5, 48), cyl(6, 2, -1.5), text('M14', 4, .3, 12)), 'zinc', note='M14 x 1.5 thread, 17 mm head. Snug it down: the threads in the pan are soft and strip easily.')
    P.add('Crush washer', [(tube(11.7, 7.2, 1.5, -1.6, .3, 80), 'castAlu'), (join(tube(11.6, 7.3, .35, -.2, .1, 80), tube(11.6, 7.3, .35, -1.95, .1, 80)), 'inkBlue')], ex=(0, 0, -26), note='Part 21513-23001. It squashes once to seal, so fit a new one every time.')


@part('crank')
def crank(P):
    P.view = dict(az=-24, el=20, cut='z')
    th = [0, 180, 180, 0]; m = []; steel = []
    for x in MAIN: steel.append(cyl(27.5, 24, -12, 1.5, 80).right().t(x, 0, 0))
    for x, a in zip(CX, th):
        d = 1 if a == 0 else -1; pin = cyl(23.5, 25, -12.5, 1.5, 72).right().t(x, 48.5 * d, 0); steel.append(pin)
        web = uni(hull((0, 48.5, 30), (0, 0, 38)), poly([(-44, 0), (-66, -26), (-62, -52), (-36, -72), (0, -78), (36, -72), (62, -52), (66, -26), (44, 0)], 9)); web = soft(web, 8, 3)
        for s in (-1, 1): # web outline seen along x
            w = ext(web, 17, 2.2, -8.5).right(); w = w if d > 0 else w.rx(180); m.append(w.t(x + s * 21.5, 0, 0)); steel.append(cyl(30, 2.4, -1.2, .6, 64).right().t(x + s * 12.2, 48.5 * d, 0)); steel.append(cyl(34, 2.4, -1.2, .6, 64).right().t(x + s * 31.2, 0, 0))
    holes = join([cyl(3, 80, -40, 0, 20).t(x, 0, 0) for x in MAIN[1:4]] + [cyl(3, 80, -40, 0, 20).t(x, 48.5 * (1 if a == 0 else -1), 0) for x, a in zip(CX, th)])
    bal = join([cyl(7, 14, -7, .3, 32).t(0, 0, 0).rx(90).t(x + s * 21.5, -74 * (1 if a == 0 else -1), z) for x, a in zip(CX, th) for s in (-1, 1) for z in (-22, 22)])
    P.add('Crankshaft', [(union(*m) - bal, 'castSteel'), (union(*steel) - holes, 'machined')], note='One forged piece. The shiny journals ride on oil; the small holes feed oil to the rod bearings. 97 mm stroke.')
    P.add('Nose', [(join(cyl(19, 74, -262, 1.5, 64).right(), box(30, 5, 5, 1).t(-236, 19, 0)), 'machined')], ex=(-60, 0, 0), note='The chain sprocket, oil pump sprocket and crank pulley slide on here, locked by the key.')
    P.add('Timing chain sprocket', join(sprocket(20, 8, 9, 19.2), tube(24, 19.2, 18, -9, .6)).right().t(-200, 0, 0), 'forged', ex=(-110, 0, 0), note='Turns the timing chain, which drives both camshafts at half crank speed.')
    P.add('Oil pump sprocket', join(sprocket(22, 6.35, 7, 19.2), tube(23, 19.2, 12, -3, .6)).right().t(-218, 0, 0), 'forged', ex=(-150, 0, 0), note='Drives the oil pump by its own small chain.')
    P.add('Rear flange', (ext(circ(41, n=96).difference(uni(circ(13), ringn(circ(4.6), 7, 31))), 14, 1.2)).right().t(188, 0, 0), 'machined', ex=(56, 0, 0), note='The flexplate bolts here at the transmission end.')
    slots = None
    rel = ext(circ(66, n=180).difference(uni(circ(38), ringn(rect(9, 4, .6), 60, 62.5).difference(rect(30, 8, 0, 64, 0)), ringn(circ(3.6), 4, 47))), 2.4, .2).right().t(180, 0, 0)
    P.add('Crank position tone ring', rel, 'galv', ex=(28, 0, 0), note='58 slots and one gap. The crank sensor counts them to know exactly where the pistons are.')


@part('pistons')
def pistons(P):
    P.view = dict(az=30, el=24, cut='x')
    R = 40.4; g = [(27.4, 1.3), (22.2, 1.3), (16.2, 2.2)]; p = [(0, 0), (0, 0)]
    pr = [(0, 33), (R - .5, 33)]
    for z, w in g: pr += [(R - .35, z + w), (R - 3.6, z + w), (R - 3.6, z), (R - .25, z)]
    pr += [(R - .1, 8), (R, -4), (R - .15, -20), (0, -20)]
    s = lathe(pr, .15, 128)
    inner = SDF(.9, 3).cyl((0, 0, -40), (0, 0, 26), 33.5, 31, rnd=7).cut('box', (0, 0, 0), (28, 90, 26), 6, k=6).cut('cyl', (0, -60, 0), (0, 60, 0), 16, k=5).cut('box', (0, 0, 30), (90, 90, 6), .1).mesh(14000)
    inner = SDF(.9, 3).cyl((0, 0, -40), (0, 0, 26), 33.5, 31, rnd=7).cut('cyl', (0, -60, 0), (0, -13.5, 0), 17, k=4).cut('cyl', (0, 13.5, 0), (0, 60, 0), 17, k=4).cut('box', (0, -30, 20), (24, 33, 30), 3, k=4).cut('box', (0, 30, 20), (24, 33, 30), 3, k=4).mesh(14000)
    side = SDF(1, 2).box((0, 48, -12), (62, 26, 48), 7).box((0, -48, -12), (62, 26, 48), 7).mesh(5000)
    relief = join([cyl(17.5, 8, 0, .4, 48).rx(sx * 0).ry(0).rx(-sy * 9).t(sx * 17.5, sy * 19, 30.6) for sx in (-1, 1) for sy in (-1, 1)]); dish = SDF(.8, 0).ball((0, 0, 48), (27, 27, 17.5)).mesh(5000)
    body = s - inner - side - relief - dish - cyl(10.02, 100, -50, 0, 48).up() - polar(cyl(1.6, 60, 0, 0, 14).right().t(0, 0, 17.4), 10, 0, 18)
    coat = (lathe([(R - .02, -18), (R + .1, -18), (R + .1, 7), (R - .02, 7)], .05, 128) & join(box(120, 44, 23, 4, 0, 0, -5.6).ry(0)))
    up = lambda m: m.up(); P.add('Piston', [(up(body), 'pistonAlu'), (up(coat), 'graphite')], note='81 mm aluminum. The four shallow pockets clear the valves; the dark patch is a low-friction coating.')
    ring = lambda ro, w, z, c, wd=1.2: lathe([(ro - w, z), (ro, z), (ro, z + wd), (ro - w, z + wd)], .15, 128, a=357).rz(c)
    P.add('Top compression ring', up(ring(40.5, 3, 27.45, 20)), 'chrome', ex=(0, 88, 0), note='Seals combustion pressure. The gap closes up when hot.')
    P.add('Second ring', up(ring(40.5, 3.1, 22.25, 200)), 'castIron', ex=(0, 68, 0), note='Backs up the top ring and scrapes oil down.')
    P.add('Oil ring rails (2)', up(join(ring(40.5, 2.4, 17.9, 90, .45), ring(40.5, 2.4, 16.25, 270, .45))), 'chrome', ex=(0, 48, 0), note='Thin steel rails. When these stick or wear, the engine burns oil.')
    a = np.linspace(0, 2 * pi, 720); exp = sweep(np.stack([(38.9 + .5 * np.sin(a * 60)) * np.cos(a), 17.3 + .55 * np.sign(np.sin(a * 60 + .5)) * np.abs(np.sin(a * 60 + .5)) ** .4, (38.9 + .5 * np.sin(a * 60)) * np.sin(a)], 1)[:-1], .22, 6, closed=True)
    P.add('Oil ring expander', exp, 'copper', ex=(0, 34, 0), note='The springy spacer that pushes the rails against the cylinder.')
    pin = tube(10, 6, 56, -28, .8, 64); P.add('Piston pin', pin, 'chrome', ex=(0, 0, 92), note='Joins the piston to the connecting rod.')
    c = lathe([(9.3, -.6), (10.6, -.6), (10.6, .6), (9.3, .6)], .4, 48, a=320); P.add('Circlips (2)', join(c.t(0, 0, 29.4), c.t(0, 0, -29.4)), 'springBlack', ex=(0, -46, 0), note='Keep the pin from sliding out.')


@part('rods')
def rods(P):
    P.view = dict(az=24, el=16, cut='z')
    L = 145.8; s = SDF(.55, 6)
    s.cyl((0, 0, -10), (0, 0, 10), 32, rnd=1).cyl((0, L, -10.5), (0, L, 10.5), 15.5, rnd=1).ext(poly([(-15, 24), (-9.4, L - 12), (9.4, L - 12), (15, 24)]), -7.5, 7.5, 1.5, 'z', k=9)
    for sx in (-1, 1): s.cyl((sx * 34, -17, 0), (sx * 34, 17, 0), 8.8, rnd=1.5, k=7)
    for z in (-1, 1): s.cut('ext', poly([(-9, 45), (-5, L - 25), (5, L - 25), (9, 45)], 3), z * 6 - 3.6, z * 6 + 3.6, 1.2, 'z', k=1.5)
    s.cut('cyl', (0, 0, -20), (0, 0, 20), 25.1, rnd=.1).cut('cyl', (0, L, -20), (0, L, 20), 11.6, rnd=.1)
    for sx in (-1, 1): s.cut('cyl', (sx * 34, -40, 0), (sx * 34, 40, 0), 4.6, rnd=.1)
    full = s.mesh(60000); cutb = box(200, 100, 60, 1, 0, -50, 0, b=0); face = join(tube(31, 25.1, .5, 9.7, .1, 96), tube(31, 25.1, .5, -10.2, .1, 96)); fc = face & cutb; fr = face - cutb; sm = join(tube(15, 11.6, .5, 10.2, .1, 64), tube(15, 11.6, .5, -10.7, .1, 64)).t(0, L, 0)
    P.add('Connecting rod', [(full - cutb, 'forged'), (join(fr, sm), 'machined')], note='Forged steel. Carries every combustion push from the piston to the crank.')
    P.add('Rod cap', [(full & cutb, 'forged'), (fc, 'machined')], ex=(0, -46, 0), note='Made with its own rod by snapping one piece in two, so caps never swap between rods.')
    P.add('Rod bolts (2)', at(bolt(9, 40, 'hex', hs=11).down(), [(34, -17, 0), (-34, -17, 0)]), 'blackZinc', ex=(0, -96, 0), note='Stretch bolts. One failing here is how a rod goes through the block.')
    sh = lathe([(23.6, -9.4), (25.05, -9.4), (25.05, 9.4), (23.6, 9.4)], .2, 96, a=180); tang = box(4, 1.4, 5, .4)
    P.add('Upper bearing shell', join(sh, tang.t(24.6, .9, -5)), 'bearingSteel', ex=(0, 0, 46), note='A spun or worn shell gives the deep knock that rises with RPM.')
    P.add('Lower bearing shell', join(sh.rz(180), tang.t(-24.6, -.9, -5)), 'bearingSteel', ex=(0, -22, 46), note='Thin steel with a soft face. It lives on oil film alone.')
    P.add('Small-end bushing', tube(11.55, 10.05, 20.6, -10.3, .4, 64).t(0, L, 0), 'brass', ex=(0, 0, 50), note='Bronze bushing the piston pin turns in.')


@part('crankpulley')
def crankpulley(P):
    P.view = dict(az=-32, el=16, cut='x')
    P.add('Outer ring (belt track)', lathe(pvrim(74, 6, 64.5, 27, -14), .25, 144), 'blackPaint', ex=(0, 0, 0), note='Six grooves for the drive belt. It is glued to the hub through rubber, not bolted.')
    P.add('Rubber damper ring', tube(64.4, 60.6, 24, -12.5, .6, 128), 'rubber', ex=(0, 0, 38), note='Soaks up crank vibration. If it cracks or the outer ring slips, the belt wobbles and squeals.')
    disc = circ(58).difference(uni(*[mov(hull((36, -9, 8.5), (44, 7, 11)), a=a) for a in (20, 110, 200, 290)]))
    hub = union(lathe([(20, -12), (60.5, -12), (60.5, 11), (56, 11), (54, 0), (20, 0)], .8, 128) - ext(uni(*[mov(hull((36, -9, 8.5), (43, 7, 9.5)), a=a) for a in (20, 110, 200, 290)]), 60, 0, -30), tube(31, 19, 34, -20, .8, 96)) - box(6, 7, 80, .5, 0, 20.5, 0)
    P.add('Hub', [(hub, 'blackPaint'), (tube(29.4, 19.1, .8, 13.6, .2, 96) - box(6, 7, 80, .5, 0, 20.5, 0), 'machined')], ex=(0, 0, 76), note='Slides on the crank nose. The slot fits the key so it can only go on one way.')
    P.add('Washer', tube(24, 8.3, 6, 14.6, .8, 64), 'blackZinc', ex=(0, 0, 112), note='Thick washer that spreads the bolt load.')
    P.add('Pulley bolt', bolt(16, 46, 'hex', hs=22).t(0, 0, 20.7), 'blackZinc', ex=(0, 0, 156), note='Very tight. A holding tool is needed, and the manual gives the torque.')


@part('flexplate')
def flexplate(P):
    P.view = dict(az=28, el=14, cut='x')
    prof = [(16, 0), (54, 0), (62, 5), (92, 5), (99, 1), (128, 1), (128, 3.6), (100, 3.6), (93, 7.6), (61, 7.6), (53, 2.6), (16, 2.6)]
    h = ext(uni(ringn(circ(4.7), 7, 31), ringn(circ(8.5), 6, 112, 15), ringn(circ(4.4), 3, 112, 0), ringn(circ(13), 6, 77, 30)), 40, 0, -20)
    P.add('Flexplate', lathe(prof, .8, 180) - h, 'zincYellow', note='Thin steel so it can flex a little. It joins the crank to the torque converter; a crack here ticks or knocks at idle.')
    P.add('Ring gear', gear(124, 2.12, 9.5, 126.5, .5, -3), 'forged', ex=(0, 0, 40), note='The starter pinion bites these teeth. Chipped teeth make a grinding start.')
    P.add('Weld beads', join([sweep(np.array([(127.5 * cos(a), 127.5 * sin(a), 4.4) for a in np.linspace(c - 7, c + 7, 24)]), 1.7, 8) for c in (0, 60, 120, 180, 240, 300)]), 'steel', ex=(0, 0, 20), note='Hold the ring gear to the plate.')
    P.add('Reinforcing plate', tube(42, 16, 3, 2.7, .6, 96) - ext(ringn(circ(4.7), 7, 31), 40, 0, -20), 'steel', ex=(0, 0, 74), note='Spreads the load of the crank bolts.')
    P.add('Crank bolts (7)', polar(bolt(9, 20, 'torx').t(0, 0, 5.8), 7, 31), 'blackZinc', ex=(0, 0, 112), note='Hold the plate to the crank.')
    P.add('Converter bolts (3)', polar(bolt(8, 14, 'flange').back().t(0, 0, .6), 3, 112), 'zinc', ex=(0, 0, -50), note='Reached through a hole in the bellhousing when the transmission comes out.')


@part('oilpump')
def oilpump(P):
    P.view = dict(az=-24, el=18, cut='x')
    s = SDF(.8, 3)
    s.box((8, 6, 0), (112, 78, 44), 10).box((-52, 8, -2), (56, 36, 38), 12, k=8).cyl((10, -20, -20), (10, -20, 24), 25, k=5).box((60, -12, -4), (36, 60, 26), 6, k=6)
    ears = [(-84, 34), (-62, -30), (88, 26), (86, -48)]
    for x, y in ears: s.cyl((x, y, -20), (x, y, 14), 12, k=8); s.cap([(x, y, -6), (x * .4, y * .3, -6)], 8, k=6)
    sc = [(-24, 34), (54, 36), (62, -2), (-38, -16), (46, -36)]
    for x, y in sc: s.cyl((x, y, 10), (x, y, 26), 9, k=3)
    for a in range(5): s.cap([(10, -14, 22), (10 + 44 * cos(28 + a * 32), -14 + 44 * sin(28 + a * 32), 21)], 2.6, k=3)
    s.cut('cyl', (10, -20, -14), (10, -20, 16), 24, rnd=.3)
    for x, y in ears: s.cut('cyl', (x, y, -40), (x, y, 40), 5, rnd=.1)
    s.cut('cyl', (-90, 10, -2), (-30, 10, -2), 9, rnd=.3); s.cut('cyl', (30, 60, -6), (30, 20, -6), 14, rnd=.3); s.cut('box', (74, -14, 8), (24, 34, 14), 4, k=2)
    P.add('Pump body', s.mesh(60000), 'castAlu', note='Bolts under the crankcase. Everything the engine needs to live is pushed through here.')
    pol = lambda n, r, e: np.array([((r + e * math.cos(n * t)) * math.cos(t), (r + e * math.cos(n * t)) * math.sin(t)) for t in np.linspace(0, 2 * pi, 180, endpoint=False)])
    P.add('Outer rotor', ext(circ(23.8, n=96).difference(sg.Polygon(pol(7, 15.4, 2.7))), 22, .4, -11).t(10, -20, 1), 'machined', ex=(0, 0, 62), note='Turns inside the body. The pockets between the rotors shrink and squeeze the oil out.')
    P.add('Inner rotor', ext(sg.Polygon(pol(6, 12.4, 2.5)).difference(circ(6.2)), 21.6, .4, -10.8).t(10, -21.5, 1), 'machined', ex=(0, 0, 92), note='Driven by the shaft, one lobe fewer than the outer rotor.')
    P.add('Drive shaft', cyl(6.1, 62, -20, .6, 40).t(10, -20, 0), 'chrome', ex=(0, 0, -60), note='Carries the sprocket.')
    spk = sprocket(25, 6.35, 6.5, 6.2, 32, ringn(circ(3.3), 5, 14)); P.add('Drive sprocket', spk.t(10, -20, 0), 'forged', ex=(0, 0, 124), note='A small chain from the crank turns it.')
    P.add('Sprocket bolt', bolt(8, 16, 'flange').t(10, -20, 38.6), 'zinc', ex=(0, 0, 152), note='Holds the sprocket on.')
    P.add('Cover bolts (5)', at(bolt(6, 24, 'torx'), [(x, y, 26) for x, y in sc]), 'blackZinc', ex=(0, 0, 40), note='Close the pump halves.')
    cone = SDF(.8, 2).cyl((30, 36, -8), (34, 104, -16), 14, 24, rnd=1).cyl((34, 98, -16), (34.6, 110, -17), 37, rnd=2, k=5).cut('cyl', (30, 20, -7), (34, 101, -16), 11, 21, rnd=.5).cut('cyl', (34, 106, -16.4), (35, 116, -17), 33, rnd=.5).mesh(16000)
    grid = join(*[box(66, 1.6, 2, .3).ry(0).rz(0).up().ry(a).t(0, 0, 0) for a in range(0, 180, 30)], torus(18, .9).up()).rx(-6.5).t(34.4, 107.5, -16.6)
    P.add('Pickup and strainer', [(cone, 'nylonBlack'), (grid, 'nylonBlack')], ex=(0, 66, 0), note='Sits in the bottom of the pan. Sludge on this screen starves the engine of oil.')
    P.add('Pressure relief valve', [(cyl(8.6, 24, 0, .6).left().t(-34, 10, -2), 'machined'), (helix(6, 30, 6, .9).left().t(-58, 10, -2), 'springBlack'), (join(hexhead(17, 6).left().t(-84, 10, -2)), 'zinc')], ex=(-66, 0, 0), note='Opens when pressure gets too high, so the filter and seals survive a cold start.')


@part('oilfilter')
def oilfilter(P):
    P.view = dict(az=36, el=-14, cut='x', nofloor=True)
    H = 85; R = 38; f = lambda m: m
    can = lathe([(0, H), (24, H), (R - 1, H - 7), (R, H - 12), (R, 5), (R + 1.6, 2), (R + 1.6, 0), (R - .6, 0), (R - .6, 4), (R - 1, H - 12), (24, H - 1.2), (0, H - 1.2)], 1.6, 96)
    fl = None
    P.add('Can', [(can.up().rx(180), 'filterBlue'), (join(text('OIL FILTER', 9, .3).t(0, 6, 0), text('26300-35505', 5, .3).t(0, -4, 0)).warp(lambda v: np.stack([(R + .1 + v[:, 2]) * np.sin(v[:, 0] / R), v[:, 1] - 45, (R + .1 + v[:, 2]) * np.cos(v[:, 0] / R)], 1)), 'inkWhite')], ex=(0, -110, 0), note='Thin steel shell. Turn it by hand until the gasket touches, then the extra turn printed on the filter.')
    flip = lambda m: m.up().rx(180)
    bp = lathe([(10, -2), (30, -2), (33, 1), (R - 1, 1), (R - 1, 3.4), (10, 3.4)], .7, 96) - ext(ringn(circ(4), 8, 20), 20, 0, -10)
    P.add('Base plate', [(flip(bp), 'zinc'), (flip(tube(11.4, 9.4, 11, -2, .5, 48) - thread(20, 20, -5, 1.5, 48)), 'zinc')], ex=(0, 40, 0), note='Dirty oil enters by the ring of holes, clean oil leaves by the threaded center.')
    P.add('Sealing gasket', flip(lathe([(30, -5.4), (35, -5.4), (35, .6), (30, .6)], 1, 96)), 'rubber', ex=(0, 78, 0), note='Wipe new oil on it. Check the old one came off with the old filter: two gaskets means a big leak.')
    P.add('Anti-drainback valve', flip(lathe([(11, 6), (30, 4.4), (30, 6), (13, 9), (13, 13), (11, 13)], .4, 72)), 'silicone', ex=(0, 8, 0), note='A rubber flap that keeps the filter full overnight, so the engine is not dry at startup.')
    n = 54; a = np.arange(n * 2) * pi / n; z = sg.Polygon(np.stack([np.where(np.arange(n * 2) % 2, 32.6, 18) * np.cos(a), np.where(np.arange(n * 2) % 2, 32.6, 18) * np.sin(a)], 1)); el = z.difference(sg.Polygon(np.stack([np.where(np.arange(n * 2) % 2, 31, 16.4) * np.cos(a), np.where(np.arange(n * 2) % 2, 31, 16.4) * np.sin(a)], 1)))
    P.add('Filter paper', flip(ext(el, 52, 0, 15)), 'paper', ex=(0, -36, 0), note='Pleated so a big sheet fits in a small can. Catches grit and metal bigger than a few hundredths of a millimeter.')
    P.add('End caps', flip(join(tube(33.5, 13, 1.2, 14, .3, 72), lathe([(0, 67), (33.5, 67), (33.5, 68.2), (0, 68.2)], .3, 72))), 'galv', ex=(0, -36, 0), note='Glued to both ends of the paper.')
    ct = tube(14.6, 13.6, 52, 15, .2, 64) - join([polar(cyl(2, 40, 0, 0, 10).right().t(0, 0, z), 10, 0, (k % 2) * 18) for k, z in enumerate(range(21, 64, 7))])
    P.add('Center tube', flip(ct), 'galv', ex=(0, -84 + 48, 60), note='Perforated steel that stops the paper collapsing.')
    P.add('Bypass valve and spring', [(flip(lathe([(0, 69), (12, 69), (12, 72), (7, 72), (7, 76), (0, 76)], .5, 48)), 'cageBrown'), (flip(helix(9.5, 14, 2.6, 1).t(0, 0, 70)), 'springBlack')], ex=(0, -84, 0), note='If the paper clogs, this opens: dirty oil is better than no oil.')


@part('dipstick')
def dipstick(P):
    P.view = dict(az=20, el=16, nocut=True)
    path = spline([(0, 0, 0), (0, -120, 0), (4, -240, 0), (22, -360, 4), (50, -455, 8)], 80)
    h = SDF(.6, 4).cap(spline([(-26, 34, 0), (-18, 44, 0), (0, 47, 0), (18, 44, 0), (26, 34, 0)], 24), 6.5).cap([(0, 44, 0), (0, 14, 0)], 6).cyl((0, 16, 0), (0, 4, 0), 9.5, 7.5, rnd=1.2, k=3).cyl((0, 4, 0), (0, -10, 0), 5.4, 4.4, k=2).mesh(14000)
    P.add('Handle', [(h, 'yellowPlastic'), (text('ENGINE', 5, .5).t(0, 44.6, 6.2), 'ink')], ex=(0, 40, 0), note='Pull it with the engine off for a few minutes and the car level.')
    P.add('O-ring', join(torus(5.4, 1.3, 32).up().t(0, -2, 0), torus(5, 1.3, 32).up().t(0, -6.5, 0)), 'rubber', ex=(0, 18, 0), note='Seals the tube. A loose dipstick lets air in past the airflow reading.')
    blade = ext(rect(4.6, 74, 1.4), .9, .15, -.45).rz(17).t(62, -490, 8); marks = join([ext(uni(rect(4.4, .9)), 1.2, 0, -.6).rz(17).t(62 + d * -.29, -490 - d * -.957, 8) for d in (-14, 12)], text('F', 4, .3).rz(17).t(65, -475.5, 8.5), text('L', 4, .3).rz(17).t(58.5, -503, 8.5))
    P.add('Blade', [(join(sweep(path, 1.25, 12), blade), 'stainless'), (marks, 'ink')], note='Oil should sit between L and F. On this engine family, check it every few fill-ups.')
    tb = SDF(.7, 1).cap(spline([(0, -9, 0), (0, -120, 0), (4, -240, 0), (22, -350, 4)], 40), 5.4).cyl((0, -8, 0), (0, -20, 0), 8.6, 5.6, rnd=1, k=2).cut('cap', spline([(0, 0, 0), (0, -120, 0), (4, -240, 0), (22, -352, 4)], 40), 4.2).mesh(20000)
    P.add('Guide tube', [(tb, 'zinc'), (join(ext(hull((0, 0, 9), (24, 0, 8)).difference(uni(circ(5.4), circ(3.4, 24, 0))), 2.4, .4).t(0, -150, 0).rx(0)), 'zinc')], ex=(0, 0, -46), note='Leads the blade down into the pan.')


@part('mounts')
def mounts(P):
    P.view = dict(az=22, el=24, cut='x')
    P.variant('Engine mount')
    s = SDF(1.1, 5)
    s.box((0, 0, 0), (128, 74, 86), 10).ext(poly([(-128, -30), (-120, 4), (-62, 30), (62, 30), (120, 4), (128, -30), (110, -40), (-110, -40)], 8), -20, 30, 5, 'z', k=8)
    s.cap([(0, 26, -30), (4, 118, -50)], [18, 12], k=16).cyl((4, 128, -50 - 14), (4, 128, -50 + 14), 18, rnd=2, k=8).ext(poly([(-24, 20), (-13, 116), (19, 116), (24, 20)]), -58, -38, 3, 'z', k=8)
    s.cut('box', (0, -4, 34), (92, 46, 60), 9).cut('box', (0, 26, 8), (88, 40, 44), 6).cut('ext', poly([(-11, 36), (-6, 104), (12, 104), (12, 36)], 4), -44, -30, 1, 'z', k=2)
    for sx in (-1, 1): s.cyl((sx * 106, -18, -22), (sx * 106, -18, 34), 14, k=6); s.cut('box', (sx * 84, -14, 32), (22, 26, 10), 3, k=2)
    for sx in (-1, 1): s.cut('cyl', (sx * 106, -18, -40), (sx * 106, -18, 50), 6.6, rnd=.2)
    s.cut('cyl', (4, 128, -80), (4, 128, -20), 6.6, rnd=.2)
    P.add('Aluminum housing', s.mesh(70000), 'dieCast', note='Bolts to the inner fender on the passenger side.')
    r = SDF(1, 4).box((0, -4, 14), (90, 44, 46), 8).cut('box', (0, -4, 40), (66, 26, 14), 7, k=3).box((0, -4, 34), (56, 18, 14), 6, k=3).cut('box', (0, -4, 42), (42, 8, 14), 3, k=2).mesh(20000)
    P.add('Rubber block', r, 'rubber', ex=(0, 0, 84), note='Holds the engine and soaks up vibration. When it tears or sags you feel buzz at idle and a clunk into gear.')
    P.add('Inner core', [(box(58, 24, 40, 5, 0, 14, 4), 'dieCast'), (thread(10, 40, 24, 1.25).up().t(0, 0, 4), 'zinc')], ex=(0, 78, 30), note='The engine bracket bolts to this core, so the engine hangs in rubber.')
    P.add('Mounting bolts (3)', join(at(bolt(12, 60, 'flange'), [(-106, -18, 34), (106, -18, 34)]), bolt(12, 50, 'flange').t(4, 128, -36)), 'zinc', ex=(0, 0, 130), note='Support the engine with a jack and wood block before these come out.')
    P.variant('Transmission mount')
    bx = SDF(1, 2).box((0, 0, 0), (118, 92, 96), 14).shell(3.2).cut('box', (0, 0, 60), (110, 84, 60), 12).cut('box', (0, 46, 10), (62, 40, 40), 8).cut('box', (0, -20, -48), (46, 20, 20), 8).mesh(24000)
    wing = join(ext(poly([(-50, -44), (-138, -24), (-138, 12), (-50, 34)], 8).difference(circ(6.6, -120, -4)), 4, .6, -46), ext(poly([(50, -44), (132, -30), (140, 14), (50, 40)], 8).difference(circ(6.6, 118, -4)), 4, .6, -47), box(4, 50, 30, 1).t(-84, 0, -33), box(4, 50, 30, 1).t(88, 0, -33), ext(poly([(-134, -30), (-50, -48), (-50, -44), (-134, -26)]), 26, .4, -46), ext(poly([(132, -34), (50, -48), (50, -44), (132, -30)]), 26, .4, -46))
    P.add('Steel bracket', [(join(bx, wing), 'eCoat')], note='Welded steel box, bolted to the body on the driver side above the transmission.')
    rb = SDF(1, 5).box((0, 6, 6), (108, 58, 40), 8).cut('cyl', (-32, 0, -40), (-32, 0, 60), 12, k=4).cut('cyl', (32, 0, -40), (32, 0, 60), 12, k=4).cut('box', (0, -24, 6), (60, 16, 60), 6, k=3).mesh(16000)
    P.add('Rubber', rb, 'rubber', ex=(0, 0, 80), note='Cracks across this web let the transmission drop and clunk.')
    P.add('Core with bolt holes', union(box(34, 70, 26, 4, 0, 34, 8)) - at(cyl(5.4, 60, -30, 0, 28), [(0, 58, 8), (0, 40, 8)]), 'castSteel', ex=(0, 70, 60), note='Two bolts tie it to the transmission bracket.')
