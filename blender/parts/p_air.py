"""Intake, fuel, exhaust and cooling parts."""
from kit import *
from reg import part
CX = [-132, -44, 44, 132]


@part('intakeManifold')
def intakeManifold(P):
    P.view = dict(az=-24, el=22, cut='x')
    s = SDF(1.5, 5); py, pz = -112, 62
    s.cyl((-168, py, pz), (172, py, pz), 54, rnd=12)
    path = lambda x: spline([(x, 0, 4), (x, 14, 40), (x, 6, 92), (x, -38, 136), (x, -104, 152), (x, -170, 122), (x, -190, 66), (x, -164, 22)], 40)
    for x in CX:
        for dx in (-9, 9): s.cap(path(x + dx), 24, k=12)
        None
    for x in (-88, 0, 88): s.cap(path(x)[12:34] , 15, k=6)
    for x in CX: s.cap(path(x)[6:36] + np.array([0, 0, 0]) + (path(x)[6:36] - np.array([x, py, pz])) / np.linalg.norm(path(x)[6:36] - np.array([x, py, pz]), axis=1)[:, None] * 22.6, 2.6, k=2)
    fl = soft(uni(rect(346, 54, 18), *[circ(12, x, y) for x, y in ((-178, 14), (-88, -28), (0, 30), (88, -28), (178, 14))]), 10, 3); s.ext(fl, -8, 8, 2, 'z', k=3)
    for y in (18, -18): s.box((0, y, 14), (330, 4, 16), 1, k=2)
    for x in range(-150, 170, 25): s.box((x, 0, 12), (3.4, 44, 14), 1, k=2)
    s.cyl((160, py, pz), (206, py + 6, pz + 4), 36, rnd=2, k=8).box((206, py + 6, pz + 4), (14, 84, 84), 6, k=4).cap([(90, py + 40, pz - 40), (90, py + 92, pz - 46)], 9, k=5).cap([(196, py + 40, pz), (196, py + 70, pz + 26), (232, py + 74, pz + 30)], 9, k=4)
    s.box((-40, py + 52, pz + 8), (54, 20, 34), 5, k=5)
    for x in CX:
        s.cut('cap', path(x)[1:], 17, k=0)
        for dx in (-9, 9): s.cut('cap', path(x + dx)[:39], 18.4)
        s.cut('box', (x, 0, -10), (54, 36, 30), 14)
    s.cut('cyl', (-160, py, pz), (164, py, pz), 47, rnd=8).cut('cyl', (150, py, pz), (230, py + 6, pz + 4), 27, rnd=.3).cut('cap', [(196, py + 50, pz + 10), (196, py + 70, pz + 26), (240, py + 74, pz + 30)], 5.6)
    for x, y in ((-178, 14), (-88, -28), (0, 30), (88, -28), (178, 14)): s.cut('cyl', (x, y, -20), (x, y, 30), 4.6, rnd=.1)
    for a in (45, 135, 225, 315): s.cut('cyl', (190, py + 6 + 44 * sin(a), pz + 4 + 44 * cos(a)), (230, py + 6 + 44 * sin(a), pz + 4 + 44 * cos(a)), 3.4, rnd=.1)
    P.add('Manifold body', s.mesh(150000), 'nylonBlack', note='Two molded nylon halves welded together. Air enters at the throttle flange, settles in the drum, then runs through four long curved tubes to the head.')
    g = ext(rect(62, 43, 19).difference(rect(55, 36, 16)), 5, 1.4, -10.5); P.add('Port gaskets (4)', at(g, [(x, 0, 0) for x in CX]), 'greenSeal', ex=(0, 0, -46), note='Sit in grooves on the flange. A flat or torn one lets air sneak in: lean codes and a rough idle.')
    P.add('Throttle gasket', tube(33, 29.4, 4, 0, 1, 72).right().t(212, py + 6, pz + 4), 'greenSeal', ex=(42, 0, 0), note='Seals the throttle body.')
    P.add('Metal sleeves and bolts', join(*[bolt(8, 34).t(x, y, 9) for x, y in ((-178, 14), (-88, -28), (0, 30), (88, -28), (178, 14))]), 'zinc', ex=(0, 0, 90), note='Tightened evenly from the center out so the plastic flange is not warped.')
    P.add('Lower bracket', ext(soft(poly([(-20, 0), (20, 0), (26, -60), (12, -96), (-12, -96), (-26, -60)], 6), 0).difference(uni(circ(5, 0, -84), circ(5, 0, -12), rect(16, 26, 6, 0, -46))), 4, .8).t(-20, -160, 30), 'eCoat', ex=(0, -66, 0), note='Steadies the drum against the block.')


@part('throttle')
def throttle(P):
    P.view = dict(az=-36, el=20, cut='x')
    s = SDF(.75, 4); s.cyl((0, 0, -26), (0, 0, 40), 33, rnd=1.5).ext(soft(uni(circ(35), rect(84, 84, 12).intersection(circ(56, n=96))), 4), -30, -18, 1.5, 'z', k=4)
    s.box((52, 4, 2), (30, 86, 44), 8, k=6).cyl((0, -36, 2), (44, -36, 2), 19, rnd=3, k=6).box((26, 0, 2), (40, 34, 30), 6, k=6).cyl((-46, 0, 4), (-20, 0, 4), 12, k=6).rev([(30, 30), (35.4, 30), (35.4, 36), (30, 36)], (0, 0, 0), (0, 0, 1), 1, k=1)
    for x, y in ((-26, 30), (20, 32)): s.cap([(x, y, -20), (x * .9, y * .9, 20)], 5, k=4)
    s.cut('cyl', (0, 0, -60), (0, 0, 60), 27, rnd=.2)
    for a in (45, 135, 225, 315): s.cut('cyl', (44 * cos(a), 44 * sin(a), -50), (44 * cos(a), 44 * sin(a), 0), 3.6, rnd=.1)
    s.cut('box', (62, 4, 2), (20, 76, 34), 6); s.cut('cyl', (4, -36, 2), (70, -36, 2), 15, rnd=.3); s.cut('cyl', (-60, 0, 4), (60, 0, 4), 5.1, rnd=.1)
    P.add('Throttle body', s.mesh(60000), 'dieCast', note='Aluminum. All the air the engine breathes passes through this 54 mm bore. Carbon around the plate makes the idle hunt.')
    pl = cyl(26.8, 2, -1, .3, 96).rx(0); P.add('Throttle plate', [(pl.t(0, 0, 0).rx(6).t(0, 0, 4), 'brass'), (join(bolt(4, 5, 'pan').rx(6).t(-10, 0, 9), bolt(4, 5, 'pan').rx(6).t(10, 0, 9)), 'steel')], ex=(0, 0, 78), note='The butterfly. Closed at idle, edge-on at full throttle.')
    sh = cyl(5, 104, -46, .5, 32).right() - box(56, 20, 2.2, .2).rx(6); P.add('Shaft', sh.t(0, 0, 4), 'chrome', ex=(-70, 0, 0), note='Turns the plate.')
    P.add('Return springs', join(helix(8.4, 16, 4, 1.1).right().t(38, 0, 4), helix(8.4, 14, 3.5, 1.1).left().t(-18, 0, 4)), 'springBlack', ex=(0, 58, 0), note='Close the plate if power is lost, leaving just enough air to limp home.')
    P.add('Motor', [(cyl(14, 52, 0, 2, 64).right().t(8, -36, 2), 'zinc'), (gear(12, .9, 8, 0).right().t(66, -36, 2), 'brass')], ex=(0, -62, 0), note='A small electric motor moves the plate. No cable connects your foot to it.')
    P.add('Gears', [(gear(44, .9, 5, 2.6).right().t(61, -10, 2), 'natural'), (join(gear(15, .9, 6, 2.6).right().t(66, -10, 2)), 'natural'), ((gear(50, .7, 6, 5).right().t(68, 9 + 0, 2) & box(60, 40, 60, 1, 68, 20, 2)), 'natural')], ex=(48, 0, 0), note='Nylon reduction gears. A stripped tooth here throws throttle codes.')
    cv = SDF(.8, 3).box((78, 4, 2), (16, 92, 50), 7).cyl((78, -36, 2), (90, -36, 2), 17, k=4).box((86, 20, 2), (8, 40, 34), 4, k=3).cut('box', (68, 4, 2), (14, 80, 38), 5).mesh(16000); b, pn = plug(24, 13, 22, 3); f = lambda m: m.rx(90).t(82, -44, 6)
    P.add('Cover with position sensor', [(join(cv, b.rx(90).t(82, -40, 2)), 'blackPlastic'), (pn.rx(90).t(82, -40, 2), 'gold')], ex=(100, 0, 0), note='Holds two position sensors that check each other. If they disagree the car goes to reduced power.')
    P.add('Cover screws', join([bolt(4, 12, 'torx').right().t(86, y, z) for y, z in ((45, 20), (45, -16), (-20, 23), (-46, -18))]), 'zinc', ex=(140, 0, 0), note='')
    P.add('Mounting bolts (4)', polar(bolt(6, 46, 'flange').t(0, 0, -17), 4, 44, 45), 'zinc', ex=(0, 0, 120), note='')


def duct(P): pass


@part('airbox')
def airbox(P):
    P.view = dict(az=-26, el=30, cut='z')
    lid = SDF(1.3, 6).box((0, 62, 0), (262, 66, 186), 16).box((20, 96, -8), (210, 26, 150), 12, k=10)
    for x in range(-96, 130, 25): lid.cap([(x, 108, -70), (x, 110, 40), (x, 92, 78)], 3, k=4)
    lid.cyl((-120, 70, 10), (-176, 74, 10), 42, rnd=2, k=8).rev([(41, 44), (45, 44), (45, 50), (41, 50)], (-120, 70, 10), (-1, .07, 0), 1, k=1).ext(rect(284, 208, 18), 30, 40, 2, 'y', k=3); lid.shell(3); lid.cut('box', (0, 20, 0), (400, 24, 400), .1).cut('cyl', (-110, 70, 10), (-200, 75, 10), 38, rnd=.2)
    for x in range(-110, 120, 20): lid.box((x, 48, 95.4), (3, 34, 5), 1, k=1)
    for y in (40, 54): lid.box((0, y, 95.4), (240, 3, 5), 1, k=1)
    lb = join(ext(rect(76, 34, 2), .6, .1), ); P.add('Lid', [(lid.mesh(100000), 'blackPlastic'), (lb.up().t(64, 110.6, 24).t(0, .6, 0), 'label'), (text('AIR FILTER', 9, .3).up().t(64, 112, 24), 'ink')], ex=(0, 96, 0), note='Two or more metal clips hold it. Lift it to swap the filter.')
    low = SDF(1.3, 6).box((0, -36, 0), (256, 126, 182), 18).ext(rect(284, 208, 18), 14, 27, 2, 'y', k=3); low.cap([(96, -50, 60), (150, -54, 96), (176, -60, 120)], 34, k=12)
    for x in range(-100, 120, 26): low.box((x, -36, 92), (3, 96, 6), 1.2, k=2)
    low.shell(3); low.cut('box', (0, 34, 0), (400, 18, 400), .1).cut('box', (0, 20, 0), (246, 30, 172), 14).cut('cap', [(150, -54, 96), (200, -66, 146)], 30.6)
    P.add('Lower housing', low.mesh(70000), 'blackPlastic', ex=(0, -30, 0), note='Air comes in here from behind the grille. Leaves and sand settle at the bottom.')
    airf(P, (0, 27, 0), (0, 36, 0))
    n = 11; z0 = -190; pr = []; r = 38
    b = bellows(41, 41, 120, 8, 5, 2.4, 12); P.add('Ribbed intake duct', b.left().t(-172, 74, 10), 'softRubber', ex=(-66, 40, 0), note='Flexes as the engine moves. Cracks hide between the ribs and let in unfiltered air.')
    P.add('Resonator', [(SDF(1.3, 6).box((-316, 70, 24), (72, 84, 120), 14).cyl((-316, 74, 10), (-368, 60, -10), 40, k=8).shell(3).cut('cyl', (-270, 74, 10), (-340, 74, 10), 37, rnd=.2).cut('cyl', (-330, 72, 6), (-400, 52, -22), 36, rnd=.2).mesh(36000), 'blackPlastic')], ex=(-150, 40, 0), note='Empty chamber that quiets the intake growl.')
    P.add('Hose clamps', join(wormclamp(43.4).left().t(-180, 74, 10), wormclamp(43.4).left().t(-284, 74, 10)), 'stainless', ex=(-66, 92, 0), note='')
    sn = SDF(1.3, 5).cap(spline([(168, -62, 126), (196, -74, 170), (170, -80, 214), (90, -80, 226), (-10, -78, 226)], 30), 34).box((-60, -78, 226), (130, 40, 74), 14, k=16).shell(2.6).cut('cap', [(150, -56, 100), (168, -62, 126)], 31).cut('box', (-130, -78, 226), (40, 34, 66), 10).mesh(40000)
    P.add('Cold air snorkel', sn, 'blackPlastic', ex=(40, -40, 80), note='Reaches forward for cool outside air.')
    cl = join(ext(poly([(-7, 0), (7, 0), (7, 34), (4, 40), (-4, 40), (-7, 34)], 2), 1.6, .3), torus(5, 1.2, 20).t(0, 38, 1)).rx(8); P.add('Lid clips', join([cl.t(x, 12, 104) for x in (-88, 88)], [cl.ry(180).t(x, 12, -104) for x in (-88, 88)]), 'stainless', ex=(0, 0, 60), note='Flip these open by hand.')


def airf(P, o, ex, solo=False):
    fr = rect(262, 186, 16); w = [(-64, 116), (64, 116)]; ins = uni(*[rect(116, 164, 6, x, 0) for x, _ in w])
    f = join(ext(fr.difference(ins), 7, 2, 0).up(), ext(rect(248, 172, 12).difference(uni(*[rect(114, 160, 6, x, 0) for x, _ in w])), 40, 1.4, 0).up().t(0, -40, 0))
    def pleat(x0, w_, d): # one folded sheet
        n = 26; X = np.linspace(-d / 2, d / 2, n * 2 + 1); top = [(x, 5 if i % 2 else -35) for i, x in enumerate(X)]; t = 1.3; bot = [(x, (3 if i % 2 else -37)) for i, x in enumerate(X)][::-1]
        return ext(sg.Polygon(top + bot).buffer(0), w_, 0, -w_ / 2).ry(90).t(x0, 0, 0)
    P.add('Filter paper' if solo else 'Air filter', [(join([pleat(x, 114, 160) for x, _ in w]).t(*o), 'paperWhite'), (f.t(*o), 'softRubber')], ex=ex, note='Pleated sheet, about 1 square meter unfolded.' if solo else 'Hold it up to a light: if you cannot see light through it, change it.')


@part('airfilter')
def airfilter(P):
    P.view = dict(az=32, el=36, cut='x')
    fr = rect(276, 196, 18); w = [(-62, 112), (62, 112)]
    f = join(ext(fr.difference(uni(*[rect(110, 156, 6, x, 0) for x, _ in w])), 8, 2.4, 0).up(), ext(rect(250, 172, 12).difference(uni(*[rect(112, 158, 6, x, 0) for x, _ in w])), 44, 1.4, 0).up().t(0, -44, 0), box(24, 9, 20, 3).t(-134, 4, 40), box(24, 9, 20, 3).t(-134, 4, -40))
    P.add('Rubber frame', f, 'softRubber', note='The soft edge is the seal. Run a finger around the housing first: dirt under it goes straight into the engine.')
    def sheet(x0):
        n = 24; X = np.linspace(-77.5, 77.5, n * 2 + 1); y = lambda i: 6 if i % 2 else -38; top = [(x, y(i)) for i, x in enumerate(X)]; bot = [(x, y(i) - 2.2) for i, x in enumerate(X)][::-1]; return ext(sg.Polygon(top + bot).buffer(0), 109, 0, -54.5).ry(90).t(x0, 0, 0)
    P.add('Pleated paper', join(sheet(-62), sheet(62)), 'paperWhite', ex=(0, 86, 0), note='Folded so a lot of area fits in a small box. Gray is normal; black, wet or full of leaves means replace. Every 30,000 miles, sooner in dust.')
    P.add('Glue beads', join([box(109, 1.8, 2, .4).t(x, z * 0 - 14, z).t(0, 0, 0) for x in (-62, 62) for z in (-52, -26, 0, 26, 52)]), 'natural', ex=(0, 44, 0), note='Keep the pleats evenly spaced.')


@part('fuelrail')
def fuelrail(P):
    P.view = dict(az=-26, el=24, cut='z')
    r = join(cyl(9, 372, -186, 1.5, 48).right()); cups = join([lathe([(0, 2), (12, 2), (12, -20), (10, -20), (10, -4), (0, -4)], .6, 48).up().t(x, -8, 0) for x in CX]); br = [ext(soft(hull((0, 0, 12), (0, -44, 10)), 0).difference(circ(4.6, 0, -44)), 5, .8).t(x, 0, 6).rx(0) for x in (-88, 88)]
    P.add('Rail', [(join(r, cups, [box(14, 30, 26, 4).t(x, -14, 10) for x in (-88, 88)], br), 'steel')], note='A pipe that keeps fuel at steady pressure, about 50 psi, for all four injectors. Let the pressure off before opening it.')
    P.add('Pulsation damper', join(lathe([(0, 0), (15, 0), (18, 3), (18, 12), (20, 13), (20, 16), (18, 17), (15, 26), (0, 26)], .8, 64)).left().t(-184, 0, 0), 'zincYellow', ex=(-54, 0, 0), note='A spring diaphragm that smooths out the clicks of the injectors.')
    P.add('Quick-connect inlet', [(join(tube(7, 4, 34, 0, .5, 40), tube(9, 4, 4, 8, .6, 40)).right().t(184, 0, 0), 'steel'), (join(box(26, 24, 26, 5).t(222, 0, 0), sweep(spline([(232, 0, 0), (262, 0, 0), (286, -24, 0), (290, -70, 0)], 30), 6, 20)), 'blackPlastic'), (box(12, 28, 20, 3).t(222, 0, 0), 'yellowPlastic')], ex=(56, 0, 0), note='Squeeze the colored tab and pull. Fuel sprays if the pressure has not been released.')
    for i in range(1): injector(P, at, CX, -26)
    P.add('Rail bolts (2)', join([bolt(8, 26).t(x, -44, 11) for x in (-88, 88)]), 'zinc', ex=(0, 0, 60), note='')


def inj_body():
    st = lathe([(0, 0), (4, 0), (4, 14), (6.9, 15), (6.9, 26), (5.4, 27), (0, 27)], .5, 40).up().t(0, -70, 0); top = lathe([(0, 0), (6.6, 0), (6.6, 3), (5.2, 4), (5.2, 9), (7, 10), (7, 12.5), (0, 12.5)], .4, 40).up().t(0, -12.5, 0)
    b = SDF(.45, 2).cyl((0, -46, 0), (0, -12, 0), 8.6, rnd=1.6).cap([(0, -26, 4), (0, -18, 16)], 7, k=3).mesh(5000); p, pn = plug(16, 11, 16, 2, True, 1.4); f = lambda m: m.rx(-24).t(0, -17, 15)
    return st, top, join(b, f(p)), f(pn)


def injector(P, at_, xs, y):
    st, top, b, pn = inj_body(); pos = [(x, y + 12, 0) for x in xs]
    P.add('Injectors (4)', [(at(join(st, top), pos), 'stainless'), (at(b, pos), 'blackPlastic'), (at(pn, pos), 'gold'), (at(join(torus(6.6, 1.8, 32).up().t(0, -5, 0), torus(5, 1.6, 32).up().t(0, -61, 0)), pos), 'rubber')], ex=(0, -70, 0), note='Pushed into the rail cups with an O-ring at each end.')
    P.add('Retaining clips (4)', at(ext(rect(22, 16, 3).difference(uni(rect(13, 24, 2, 0, -6))), 1.4, .3).up().t(0, -8, 0), pos), 'stainless', ex=(0, -36, 36), note='Stop the injectors from twisting or blowing out.')


@part('injectors')
def injectors(P):
    P.view = dict(az=52, el=14, cut='x')
    U = lambda m: m.up()
    top = tube(6.6, 2.6, 13, 24, .5, 48) - lathe([(5.1, 27.5), (8, 27.5), (8, 33), (5.1, 33)], .4, 48)
    P.add('Fuel inlet tube', [(U(top), 'stainless'), (U(tube(4.4, 2.6, 36, -10, .3, 40)), 'stainless')], ex=(0, 40, 0), note='Fuel comes down through the middle.')
    P.add('Upper O-ring', U(torus(6.7, 1.9, 48).t(0, 0, 30.2)), 'rubber', ex=(0, 66, 0), note='Seals to the fuel rail. Oil it lightly before fitting. A nick here is a fuel leak.')
    P.add('Inlet screen', [(U(tube(2.4, 1.9, 9, 26, .2, 24)), 'natural')], ex=(0, 88, 0), note='Last filter before the needle.')
    s = SDF(.35, 2).cyl((0, -11, 0), (0, 25, 0), 8.8, rnd=1.6).cap([(0, 12, 4), (0, 21, 15)], 6.6, k=3)
    for y in (4, 8): s.rev([(8.4, y - 1), (9.4, y - 1), (9.4, y + 1), (8.4, y + 1)], (0, 0, 0), (0, 1, 0), .3, k=.5)
    s.cut('cyl', (0, -20, 0), (0, 40, 0), 4.5, rnd=.1).cut('cyl', (0, -20, 0), (0, 14, 0), 7.3, rnd=.2); p, pn = plug(17, 12, 18, 2, True, 1.5); f = lambda m: m.rx(-24).t(0, 21, 15)
    P.add('Molded body and connector', [(join(s.mesh(20000), f(p)), 'blackPlastic'), (f(pn), 'gold')], note='Two pins: constant 12 volts and a pulsed ground. You can feel it click with a screwdriver to your ear.')
    P.add('Solenoid coil', [(U(join([torus(5.4 + k * .72, .34, 32).t(0, 0, -7 + i * .72) for k in range(3) for i in range(26)])), 'copper'), (U(tube(5, 4.5, 21, -8.6, .2, 40)), 'natural')], ex=(44, 0, 0), note='Pulls the needle up for a few thousandths of a second each cycle.')
    P.add('Return spring', U(helix(1.8, 10, 7, .3, 8, 14).t(0, 0, 6)), 'steel', ex=(78, 14, 0), note='Closes the needle.')
    nd = lathe([(0, 6), (3.9, 6), (3.9, -4), (1.4, -5), (1.4, -34), (0, -36)], .2, 32); P.add('Needle', [(U(nd), 'chrome'), (ball(1.9, 24).t(0, -35.4, 0), 'chrome')], ex=(78, -8, 0), note='The ball end seals against the seat. Dirt here makes the injector drip: hard hot starts and a fuel smell.')
    P.add('Nozzle body', U(lathe([(4.6, -9), (7.2, -9), (7.2, -16), (5.2, -17), (5.2, -27), (6, -27.6), (6, -31), (5.2, -31.6), (5.2, -38), (2.4, -38), (2.4, -10), (4.6, -10)], .3, 56)), 'stainless', ex=(0, -30, 0), note='Holds the valve seat.')
    P.add('Spray plate', U(cyl(4.6, .6, -38.8, .1, 48) - polar(cyl(.35, 4, -40, 0, 10), 4, 1.1, 45)), 'chrome', ex=(0, -56, 0), note='Tiny laser-drilled holes aim the spray at the back of the intake valves.')
    P.add('Lower O-ring', U(torus(6, 1.6, 48).t(0, 0, -29.4)), 'greenSeal', ex=(0, -44, 0), note='Seals to the intake port. Leaks air when it hardens.')


@part('pcv')
def pcv(P):
    P.view = dict(az=-30, el=18, cut='z')
    R = lambda m: m.right()
    b = join(thread(20, 21, -33, 1.6, 48), lathe([(0, -36), (5, -36), (5, -32), (0, -32)], .5, 40), lathe([(0, -12.2), (11.4, -12.2), (11.4, -8), (0, -8)], .6, 48), ext(hexp(24), 13, 1, -8), cyl(11, 6, 4, .8, 48), lathe([(0, 9), (6.2, 9), (6.2, 30), (7.4, 31.5), (7.4, 34), (6, 38), (0, 38)], .6, 48))
    bore = join(cyl(3.6, 90, -40, 0, 24), cyl(7.4, 34, -28, 0, 32)); P.add('Valve body', R(b - bore), 'blackPlastic', note='Screws into the valve cover. Shake it: a good one rattles. No rattle means it is stuck.')
    P.add('O-ring', R(torus(11.2, 1.7, 64).t(0, 0, -10)), 'inkRed', ex=(-34, 0, 0), note='Seals the thread.')
    P.add('Plunger', R(lathe([(0, -20), (6.4, -20), (6.4, -17), (3, -15), (2.2, 0), (0, 2)], .4, 40)), 'chrome', ex=(-66, 0, 34), note='Floats on engine vacuum and meters how much crankcase gas goes back to the intake.')
    P.add('Spring', R(helix(5, 14, 5, .5, 8).t(0, 0, -14)), 'steel', ex=(-42, 0, 34), note='')
    P.add('Hose', sweep(spline([(14, 0, 0), (50, 0, 0), (84, 10, 0), (104, 40, 0), (112, 84, 4)], 60), 10.4, 32, inner=3.9), 'rubber', ex=(44, 0, 0), note='Carries oily vapor to the manifold. It goes soft and cracks from the inside.')
    P.add('Hose clamp', clampband(10.6, 9).right().t(27, 0, 0), 'zinc', ex=(44, 40, 0), note='Squeeze the ears with pliers to slide it.')


@part('purge')
def purge(P):
    P.view = dict(az=-34, el=18, cut='z')
    U = lambda m: m.up()
    bd = lathe([(0, -8), (28, -8), (32, -5), (32, 2), (30, 5), (22, 9), (19, 12), (19, 44), (17.6, 46), (0, 46)], 1.2, 96); s = join(bd, ext(circ(25), 3, .8, 47), lathe([(0, 46), (5.6, 46), (5.6, 78), (7, 79.6), (7, 82), (5.4, 87), (0, 87)], .6, 40), lathe([(0, -8), (5.6, -8), (5.6, -34), (7, -35.6), (7, -38), (5.4, -43), (0, -43)], .6, 40), lathe([(0, -9), (30, -9), (30, -11), (0, -11)], .6, 96), box(5, 14, 26, 1).t(20, 0, 28))
    core = join(cyl(3.4, 140, -46, 0, 24), cyl(15, 34, 6, .5, 48)); p, pn = plug(20, 14, 26, 2); f = lambda m: m.ry(-90).t(-32, 28, 0)
    P.add('Housing', [(join(U(s - core), box(20, 17, 16, 4).t(-24, 28, 0), f(p), torus(9.6, 1.4, 32).ry(90).t(-34, 28, 0)), 'blackPlastic'), (f(pn), 'gold')], note='One port goes to the charcoal canister, the other to the intake manifold.')
    P.add('Coil', [(U(join([torus(9 + k * 1.3, .62, 40).t(0, 0, 13 + i * 1.3) for k in range(4) for i in range(18)])), 'copper'), (U(join(tube(8.2, 7.4, 26, 11.4, .2, 40), tube(14.6, 7.4, 1.4, 10.6, .3, 40), tube(14.6, 7.4, 1.4, 36.4, .3, 40))), 'natural')], ex=(64, 0, 0), note='Pulsed by the engine computer. The fast ticking you hear at idle is this working.')
    P.add('Armature with rubber tip', [(U(cyl(6.8, 20, 10, .5, 40)), 'steel'), (U(cyl(5, 3, 7, .8, 40)), 'rubber')], ex=(104, 0, 0), note='Lifts to let fuel vapor through. Stuck open: rough idle right after filling up.')
    P.add('Spring', U(helix(4.4, 12, 5, .5, 8).t(0, 0, 28)), 'springBlack', ex=(104, 34, 0), note='')
    P.add('Vapor hoses', join(sweep(spline([(0, 66, 0), (0, 96, 0), (14, 128, 0), (44, 142, 0)], 40), 9, 28, inner=3.2), sweep(spline([(0, -26, 0), (0, -56, 0), (-10, -86, 0), (-40, -100, 0)], 40), 9, 28, inner=3.2)), 'rubber', ex=(0, 0, 60), note='')


@part('exManifold')
def exManifold(P):
    P.view = dict(az=-28, el=22, cut='z')
    fl = soft(uni(*[circ(31, x, 0) for x in CX], rect(300, 30)), 10, 3); st = [(x, y) for x, y in ((-172, 0), (-88, 32), (-88, -32), (0, 32), (0, -32), (88, 32), (88, -32), (172, 0))]; fl = soft(uni(fl, *[circ(12, x, y) for x, y in st], *[rect(20, 60, 3, x, 0) for x in (-88, 0, 88)]), 8, 3)
    P.add('Head flange', ext(fl.difference(uni(*[circ(19.5, x, 0) for x in CX], *[circ(5, x, y) for x, y in st])), 11, 1), 'castSteel', ex=(0, 0, 0), note='Bolts to the back of the head. A crack or loose stud here ticks when cold and fades as the metal swells.')
    tubes = [spline([(x, 0, 8), (x, 0, 30), (x * .92, 26, 72), (x * .62, 34, 104), (x * .3 + 6, 0, 122), (14 + x * .1, -56, 118), (16 + x * .09, -96, 104)], 60) for x in CX]
    tubes = [np.array(spline([(x, 0, 8), (x, 4, 34), (x * .9, h, 66), (x * .55, h + 6, 96), (x * .22 + 8, h - 40, 112), (16 + x * .13, -84, 106 + (10 if i % 2 else -10))], 60)) for i, (x, h) in enumerate(zip(CX, (22, 40, 40, 22)))]
    P.add('Primary tubes (4)', join([sweep(t, 21, 36, inner=2) for t in tubes]), 'heatBlue', ex=(0, 0, 60), note='One per cylinder, close to the same length. The colors are from heat.')
    col = SDF(1, 6)
    for t in tubes: col.cap(t[-10:], 23.5, k=8)
    col.cyl((16, -84, 106), (16, -150, 100), 44, 50, rnd=2, k=16).cyl((16, -146, 100), (16, -166, 98), 50, k=4).cut('cyl', (16, -92, 105), (16, -190, 96), 40, 46, rnd=3)
    for t in tubes: col.cut('cap', t[-13:], 18)
    P.add('Collector', col.mesh(36000), 'exhaustSteel', ex=(0, -56, 76), note='The four tubes join here and feed straight into the catalytic converter.')
    P.add('Oxygen sensor bung', (tube(13, 8.6, 14, 0, .8, 48)).aim((16, -122, 146), (16, -110, 170)), 'steel', ex=(0, -30, 120), note='The upstream sensor screws in here.')
    P.add('Outlet flange', ext(soft(uni(circ(56), *[mov(circ(12, 62, 0), a=a) for a in (30, 150, 270)]), 8).difference(uni(circ(47), *[mov(circ(5.4, 62, 0), a=a) for a in (30, 150, 270)])), 10, 1).down().t(16, -162, 98), 'castSteel', ex=(0, -100, 76), note='')
    P.add('Gasket', ext(fl.buffer(-1).difference(uni(*[circ(20, x, 0) for x in CX], *[circ(5.6, x, y) for x, y in st])), 1.6, .3, -2), 'shieldAlu', ex=(0, 0, -44), note='Layered metal. Always new when the manifold comes off.')
    P.add('Studs and nuts (8)', join([join(thread(8, 34, -20, 1.25), nut(8, 8, True, 12).t(0, 0, 11)).t(x, y, 0) for x, y in st]), 'zincYellow', ex=((0, 0, 118)), note='Rust-seized studs snap. Soak them in penetrating oil the night before.')


@part('heatshield')
def heatshield(P):
    P.view = dict(az=22, el=28, cut='x')
    s = SDF(1.1, 8); s.box((0, 0, 0), (330, 60, 96), 22)
    for x in (-108, 0, 108): s.ball((x, 18, 6), (58, 36, 54), k=14)
    s.box((30, -58, 12), (190, 120, 84), 26, k=20)
    for x in (-54, 54): s.cut('cap', [(x, 60, -40), (x, 46, 40), (x, -30, 66)], 9, k=8)
    for y in (-34, -58, -82): s.cap([(-34, y, 54), (96, y, 54)], 4, k=5)
    s.shell(1.7); s.cut('box', (0, 0, -40), (500, 400, 60), .1).cut('box', (30, -130, 0), (300, 40, 200), .1)
    for x, y, z in ((-120, 40, 20), (120, 40, 20), (30, -20, 40)): pass
    for x, y in ((-132, 0), (132, 0), (30, -92)): s.cut('cyl', (x, y, 0), (x, y, 100), 6, rnd=.1)
    P.add('Shield', s.mesh(70000), 'shieldAlu', note='Two thin skins of aluminised steel with a gap between. Keeps manifold heat off wiring and hoses.')
    P.add('Bolts with spring washers', join([join(bolt(6, 16), tube(12, 3.4, 1.4, -1.6, .2, 40)).t(x, y, z) for x, y, z in ((-132, 0, 50), (132, 0, 50), (30, -92, 56))]), 'zincYellow', ex=(0, 0, 60), note='The holes rust out and the shield buzzes at certain RPM. A large washer or a stainless hose clamp fixes it.')
    P.add('Insulating pad', SDF(1.2, 8).box((0, 0, 0), (300, 40, 74), 18).box((30, -52, 8), (164, 96, 64), 20, k=16).cut('box', (0, 0, -30), (500, 400, 60), .1).mesh(9000).s(1, 1, .9), 'foam', ex=(0, 0, -60), note='')


def honey(r, L, pitch=5, wall=.9):
    c = [rect(pitch - wall, pitch - wall, 0, i * pitch, j * pitch) for i in range(-int(r / pitch) - 1, int(r / pitch) + 2) for j in range(-int(r / pitch) - 1, int(r / pitch) + 2) if math.hypot(abs(i) * pitch + pitch / 2, abs(j) * pitch + pitch / 2) < r - .6]
    return ext(circ(r, n=96).difference(uni(*c)), L, 0)


@part('cat')
def cat(P):
    P.view = dict(az=-30, el=14, cut='x')
    U = lambda m: m.up()
    P.add('Shell', U(lathe([(47, 158), (49, 158), (50, 146), (62, 126), (64, 120), (64, -20), (62, -26), (34, -62), (30, -72), (30, -96), (28, -96), (28, -72), (32, -61), (60, -25), (62, -19), (62, 119), (60, 125), (48, 145)], 3, 128)), 'exhaustSteel', note='Stainless steel can, welded shut.')
    P.add('Upper honeycomb', U(honey(57, 72, 5).t(0, 0, 46)), 'honeycomb', ex=(0, 130, 0), note='Ceramic with thousands of tiny channels, coated with platinum, palladium and rhodium. It turns poisonous gas into CO2 and water.')
    P.add('Lower honeycomb', U(honey(57, 54, 5).t(0, 0, -16)), 'honeycomb', ex=(0, -160, 0), note='A misfire dumps raw fuel here and melts it. A broken one rattles when you tap the can.')
    P.add('Mat', U(join(tube(61.8, 57.2, 72, 46, 1.4, 96), tube(61.8, 57.2, 54, -16, 1.4, 96))), 'paperWhite', ex=(150, 0, 0), note='Swells with heat to hold the ceramic tight.')
    f = soft(uni(circ(50), *[mov(circ(12, 62, 0), a=a) for a in (30, 150, 270)]), 8).difference(uni(circ(47.4), *[mov(circ(5.4, 62, 0), a=a) for a in (30, 150, 270)])); P.add('Inlet flange', U(ext(f, 10, 1, 152)), 'castSteel', ex=(0, 60, 0), note='Bolts to the exhaust manifold.')
    f2 = soft(hull((0, 0, 40), (-52, 0, 12), (52, 0, 12)), 4).difference(uni(circ(28.4), circ(5.6, -52, 0), circ(5.6, 52, 0))); P.add('Outlet flange', U(ext(f2, 10, 1, -98)), 'castSteel', ex=(0, -60, 0), note='Front pipe bolts here with spring bolts and a round gasket.')
    P.add('Sensor bungs', join(tube(13, 8.6, 14, 0, .8, 48).aim((0, 138, 52), (0, 150, 74)), tube(13, 8.6, 14, 0, .8, 48).aim((0, -44, 44), (0, -52, 64))), 'steel', ex=(0, 0, 60), note='Oxygen sensors before and after. The computer compares them to grade the converter: that is code P0420.')
    P.add('Heat shield', U(lathe([(68, 112), (69.6, 112), (69.6, -14), (68, -14)] , .5, 96, a=200).rz(170)), 'shieldAlu', ex=((0, 0, 90)), note='')
    P.add('Support bracket', ext(soft(poly([(-30, 0), (30, 0), (24, -60), (10, -84), (-10, -84), (-24, -60)], 8), 0).difference(uni(circ(5.4, 0, -70), rect(22, 20, 6, 0, -34))), 5, 1).ry(180).t(0, 40, -62), 'eCoat', ex=(0, 0, -80), note='Ties it to the block so the manifold does not carry the weight.')


def oval(a, b): return ell(a, b, n=96)


@part('centerMuffler')
def centerMuffler(P):
    P.view = dict(az=-34, el=20, cut='y')
    R = lambda m: m.right(); o = oval(74, 48)
    sh = ext(o.difference(o.buffer(-1.6)), 300, .3, -150); P.add('Shell', R(sh.rz(90)), 'aluminized', note='Rolled steel. Hyundai bulletin 20-EM-001H is about leaks at the welds of this piece.')
    cap = ext(o.buffer(2.2).difference(circ(25.6)), 3, .8); P.add('End caps', R(join(cap.t(0, 0, -151), cap.t(0, 0, 148)).rz(90)), 'aluminized', ex=(0, 0, 0), note='Pressed on and seam welded. Water collects at the low edge and rusts it from inside.')
    P.add('Weld collars', R(join(tube(30, 25.4, 16, 150, 2, 64), tube(30, 25.4, 16, -166, 2, 64), torus(27, 2.6, 64).t(0, 0, 152), torus(27, 2.6, 64).t(0, 0, -152))), 'rusty', ex=(0, 60, 0), note='Where shell meets pipe. A pulsing puff-puff noise underneath comes from a crack here.')
    pt = tube(25.2, 23.6, 520, -260, .4, 64); hs = join([polar(cyl(2.4, 60, 0, 0, 10).right().t(0, 0, z), 12, 0, (k % 2) * 15) for k, z in enumerate(range(-130, 135, 11))]); P.add('Pipe with perforated section', R(pt - hs), 'exhaustSteel', ex=(0, -120, 0), note='Sound escapes through the holes while the gas goes straight through.')
    P.add('Glass wool packing', R((ext(o.buffer(-3).difference(circ(26.2)), 270, 2, -135)).rz(90)), 'paper', ex=(0, 120, 0), note='Soaks up the sound.')
    P.add('Hanger rod', sweep(bend([(-120, 40, 0), (-120, 74, 0), (-120, 74, 60)], 12), 5, 20), 'steel', ex=(0, 60, 40), note='Slides into a rubber hanger on the floor.')


@part('exhaustPipe')
def exhaustPipe(P):
    P.view = dict(az=-34, el=30, cut='y')
    # x along the car, rear at +x
    p1 = bend([(-900, -20, 0), (-520, -20, 0), (-300, 40, 30), (-40, 60, 30), (120, 0, 40), (300, 0, 40)], 70); P.add('Center pipe', sweep(p1, 25, 40, inner=1.8), 'rusty', note='Climbs over the rear axle. Surface rust is normal; flaking and holes are not.')
    br = np.linspace(-1080, -930, 90); rr = 30 + 1.6 * np.sin(np.arange(90) * 1.4); P.add('Flex section', [(sweep(np.stack([br, br * 0 - 20, br * 0], 1), rr, 40, inner=3), 'stainless'), (join(tube(33, 27, 14, 0, 1, 48).right().t(-1088, -20, 0), tube(33, 27, 14, 0, 1, 48).right().t(-936, -20, 0)), 'steel')], ex=(-120, 0, 0), note='Braided steel bellows. It lets the engine rock without cracking the pipe.')
    f = soft(hull((0, 0, 42), (-54, 0, 12), (54, 0, 12)), 4).difference(uni(circ(26), circ(5.6, -54, 0), circ(5.6, 54, 0))); P.add('Front flange and spring bolts', [(join(ext(f, 9, 1).right().t(-1150, -20, 0), tube(26, 24, 60, 0, .4, 48).right().t(-1146, -20, 0)), 'castSteel'), (join([join(bolt(10, 50, 'hex').left(), helix(9, 26, 4, 1.7).left().t(0, 0, 0)).t(-1152, -20, z) for z in (-54, 54)]), 'zincYellow')], ex=(-220, 0, 0), note='')
    o = oval(100, 66); R = lambda m: m.rz(90) # muffler lies across the car
    b = ext(o.difference(o.buffer(-1.6)), 420, .3, -210); cap = ext(o.buffer(3), 3.4, 1); mm = lambda m: m.t(400, -6, 0)
    P.add('Muffler shell', [(mm(join(b, cap.t(0, 0, -212), cap.t(0, 0, 208.6), *[ext(o.buffer(2.4).difference(o.buffer(-1)), 6, 2, z) for z in (-120, 0, 120)])), 'aluminized')], ex=(0, 60, 0), note='Sits across the back of the car.')
    P.add('Inner baffles and tubes', [(mm(join([ext(o.buffer(-2.4).difference(uni(circ(24, -30, 0), circ(24, 34, 10), ringn(circ(5), 8, 14))), 2, .4, z) for z in (-90, 60)], tube(23.4, 21.8, 300, -150, .3, 48).t(-30, 0, 0), tube(23.4, 21.8, 280, -110, .3, 48).t(34, 10, 0))), 'galv')], ex=(0, 220, 0), note='The gas makes a zigzag through chambers. Sound waves cancel along the way.')
    P.add('Tailpipe and tip', [(sweep(bend([(440, 0, 140), (520, 0, 170), (560, -20, 170), (640, -40, 170)], 40), 22, 40, inner=1.6), 'aluminized'), (lathe([(30, 0), (31.6, 0), (33, 90), (30, 92), (29, 88), (28.4, 4)], .8, 64).aim((590, -28, 170), (690, -54, 170)), 'chrome')], ex=(90, 0, 40), note='')
    hg = ext(soft(hull((0, -18, 15), (0, 18, 15)), 0).difference(uni(circ(5.4, 0, -18), circ(5.4, 0, 18), rect(16, 8, 3))), 26, 2, -13); pos = [(-430, 40, 60), (300, 96, 130), (480, 96, -150)]
    P.add('Rubber hangers', at(hg, pos), 'rubber', ex=(0, 90, 0), note='When one tears, the exhaust sags and bangs on bumps. Cheap fix.')
    P.add('Hanger rods', join([sweep(bend([(x, y - 18, z - 24), (x, y - 18, z + 20), (x + 10, y - 60, z + 20 if z < 100 else z - 20)], 10), 5, 16) for x, y, z in pos]), 'steel', ex=(0, 40, 0), note='')


@part('waterpump')
def waterpump(P):
    P.view = dict(az=-30, el=18, cut='x')
    # outline from the real part and its gasket: volute on the right, inlet pocket on the left
    out = soft(uni(circ(46, n=96), poly([(-20, 40), (-70, 34), (-108, -2), (-104, -26), (-86, -38), (-40, -44)], 10)), 10, 6); bp = [(-20, 52), (-62, 44), (-112, 10), (-100, -36), (-30, -50), (40, -36), (34, 42)]; fl = soft(uni(out, *[circ(10.5, x, y) for x, y in bp]), 7, 3)
    s = SDF(.8, 4).ext(fl, 0, 9, 1.4, 'z').ext(out.buffer(-5), 0, 20, 4, 'z', k=5).cyl((0, 0, 10), (0, 0, 44), 24, 19, k=8)
    for a in (20, 90, 160, 230, 300): s.cap([(0, 0, 32), (40 * cos(a), 40 * sin(a), 14)], 3.4, k=4)
    for x, y in bp: s.cyl((x, y, 0), (x, y, 14), 9, k=3)
    s.keep('box', (0, 0, 40), (300, 300, 80), .1).cut('ext', out.buffer(-10), -10, 13, 3, 'z', k=2).cut('cyl', (0, 0, -10), (0, 0, 60), 15, rnd=.1).cap([(0, -24, 34), (0, -30, 24)], 4, k=2).cut('cyl', (0, -40, 34), (0, 0, 30), 2, rnd=.1)
    for x, y in bp: s.cut('cyl', (x, y, -10), (x, y, 40), 4.4, rnd=.1)
    P.add('Pump housing', s.mesh(60000), 'castAlu', note='Bolts to the block at the passenger end. The tiny weep hole under the shaft drips coolant when the seal inside fails.')
    imp = [ext(circ(33, n=96).difference(circ(5.8)), 2.2, .5, -8)]; imp += [ext(sg.LineString([(9 * cos(a) - 0, 9 * sin(a)), (22 * cos(a + 18), 22 * sin(a + 18)), (32.4 * cos(a + 46), 32.4 * sin(a + 46))]).buffer(1.3), 13, .4, -20.6) for a in range(0, 360, 60)]
    P.add('Impeller', join(*imp, tube(9, 5.8, 14, -20, .5, 40)), 'stainless', ex=(0, 0, -60), note='Six curved blades throw coolant around the engine. If it slips on the shaft the engine overheats with no leak.')
    P.add('Mechanical seal', [(lathe([(6.4, -4), (14.6, -4), (14.6, 5), (6.4, 5)], .8, 56), 'stainless'), (tube(10.4, 6.4, 4, -7.6, .3, 48), 'ceramic')], ex=(0, 0, -26), note='A spinning ceramic face against carbon. Dirty or old coolant wears it.')
    o, i, bl, cg, sl = bearing(30, 13, 30, 9); P.add('Shaft bearing', [(join(tube(15, 13, 30, 7, .4, 64)), 'bearingSteel'), (join([ball(2.6, 14).t(9.6 * cos(a), 9.6 * sin(a), z) for a in range(0, 360, 40) for z in (14, 30)]), 'chrome'), (join(tube(14.8, 7, 1.2, 7.4, .2, 48), tube(14.8, 7, 1.2, 35.4, .2, 48)), 'rubber')], ex=(0, 0, 66), note='A whine from the belt side that changes with RPM is often this bearing.')
    P.add('Shaft', cyl(6.4, 84, -20, .6, 40), 'chrome', ex=(0, 0, 36), note='')
    P.add('Pulley flange', ext(circ(38, n=96).difference(uni(circ(6), ringn(circ(4.2), 4, 27, 45))), 5, .8, 54).t(0, 0, 0) + lathe([(6, 52), (16, 52), (16, 64), (6, 64)], .8, 64), 'machined', ex=(0, 0, 96), note='')
    P.add('Pulley', lathe(pvrim(58, 6, 52, 27, 40) + [(52, 62), (14, 62), (14, 59), (49, 59), (49, 40)], .3, 96) - ext(uni(ringn(circ(4.4), 4, 27, 45), ringn(circ(6), 4, 40, 0)), 60, 0, 30), 'blackPaint', ex=(0, 0, 146), note='Driven by the accessory belt.')
    P.add('Pulley bolts (4)', polar(bolt(8, 16).t(0, 0, 62), 4, 27, 45), 'zinc', ex=(0, 0, 186), note='Crack these loose before taking the belt off: the belt holds the pulley still.')
    P.add('Gasket', ext(fl.buffer(-1).difference(uni(out.buffer(-9), *[circ(4.6, x, y) for x, y in bp])), 1.4, .3, -1.8), 'blueSeal', ex=(0, 0, -92), note='Comes with the new pump.')


@part('thermostat')
def thermostat(P):
    P.view = dict(az=-32, el=22, cut='z')
    hs = [(0, 42), (38, -24), (-38, -24)]; fl = soft(uni(circ(35), *[circ(10.5, x, y) for x, y in hs]), 9, 3)
    s = SDF(.8, 4).ext(fl, 0, 11, 1.6, 'x').cyl((8, 0, 0), (34, 0, 0), 32, 27, rnd=3, k=4).cap([(24, 0, 0), (48, 6, 0), (66, 34, 0), (70, 74, 0)], 20, k=8).rev([(17, 60), (20.6, 60), (21.6, 64), (17, 68)], (66.5, 14, 0), (.05, 1, 0), .4, k=1)
    s.cut('cyl', (-5, 0, 0), (24, 0, 0), 26.4, rnd=2).cut('cap', [(18, 0, 0), (48, 6, 0), (66, 34, 0), (72, 100, 0)], 15.4, k=3)
    for z, y in hs: s.cut('cyl', (-10, y, -z), (30, y, -z), 4.4, rnd=.1)
    P.add('Housing cover', s.mesh(46000), 'castAlu', note='The lower radiator hose slides on here. Drain some coolant first or it pours out.')
    L = lambda m: m.right()
    P.add('Rubber seal', L(lathe([(25, -4), (29.6, -4), (29.6, 1.6), (25, 1.6), (25, .2), (27.6, .2), (27.6, -2.6), (25, -2.6)], .3, 96)), 'rubber', ex=(-34, 0, 0), note='Wraps the edge of the thermostat.')
    P.add('Valve plate', L(join(lathe([(21, -2.2), (27.4, -2.2), (27.4, -.4), (21, -.4)], .4, 96), lathe([(4.6, -2.6), (20, -2.6), (21.4, -1), (20, .6), (12, 3), (4.6, 3)], .6, 96))), 'stainless', ex=(-62, 0, 0), note='Opens as the coolant reaches about 180 °F. Stuck closed: fast overheating. Stuck open: weak heat and code P0128.')
    fr = [sweep(np.array([(23, 0, -1), (22, 0, 10), (12, 0, 20), (5, 0, 21)]), rect(9, 1.8, .5), up=(0, 1, 0)).rz(a) for a in (0, 180)]; fr2 = [sweep(np.array([(23, 0, -2), (22, 0, -12), (16, 0, -30), (7, 0, -32)]), rect(9, 1.8, .5), up=(0, 1, 0)).rz(a) for a in (90, 270)]
    P.add('Frame', L(join(fr, fr2, tube(7, 4.4, 2, 20, .3, 32), tube(9, 6.6, 2, -33, .3, 32))), 'stainless', ex=(-62, 0, 48), note='')
    P.add('Wax capsule', L(join(lathe([(0, -44), (6.2, -44), (6.2, -8), (4.4, -5), (4.4, 2), (0, 2)], .8, 48), cyl(1.9, 22, 0, .3, 24))), 'brass', ex=(-100, 0, 0), note='Full of wax that swells when hot and pushes the valve open. No electricity involved.')
    P.add('Main spring', L(helix(14, 28, 3.4, 1.4, 10, 26, .75, 9.4).rx(180).t(0, 0, -2.4)), 'stainless', ex=(-134, 0, 0), note='Closes the valve as it cools.')
    P.add('Bypass disc', L(join(lathe([(0, -47), (13, -47), (13, -45.4), (0, -45.4)], .4, 64), helix(7, 9, 2, .8).t(0, 0, -45))), 'stainless', ex=(-160, 0, 0), note='')
    P.add('Bolts (3)', join([bolt(8, 30).right().t(11, y, -z) for z, y in hs]), 'zinc', ex=(50, 0, 0), note='')


def core(w, h, d, tp, zig, tt=2): # radiator core: flat tubes and folded fins, rows along y
    n = int(h / tp); tp = h / n; tb = join([box(w, tt, d, .4, 0, -h / 2 + (i + .5) * tp, 0, b=0) for i in range(n)])
    k = int(w / zig); X = np.linspace(-w / 2, w / 2, k * 2 + 1); a = tp / 2 - tt / 2; t = .55
    top = [(x, a if i % 2 else -a) for i, x in enumerate(X)]; pts = top + [(x, y - (t if y > 0 else -t) * 0 - t) for x, y in top][::-1]; one = ext(sg.Polygon(pts), d * .96, 0, -d * .48)
    return tb, join([one.t(0, -h / 2 + (i + 1) * tp, 0) for i in range(n - 1)])


@part('radiator')
def radiator(P):
    P.view = dict(az=24, el=14, cut='x')
    W, H = 610, 372; tb, fn = core(W, H, 16, 9.4, 9.5)
    P.add('Core tubes', tb, 'castAlu', note='Hot coolant flows across inside these flat tubes.')
    P.add('Cooling fins', fn, 'shieldAlu', ex=(0, 0, 90), note='Folded paper-thin aluminum. Air passing through takes the heat away. Bent fins and packed bugs hurt cooling.')
    def tank(sx):
        s = SDF(1.4, 4); x = sx * (W / 2 + 24); s.box((x, 0, 0), (42, H + 18, 44), 9)
        for y in range(-160, 170, 40): s.box((x + sx * 4, y, 0), (40, 4, 50), 1.4, k=2)
        for y in (H / 2 + 14, -H / 2 - 14): s.cyl((x, y - 8, 0), (x, y + 8, 0), 7, k=4)
        if sx < 0: s.cap([(x, 132, 10), (x, 132, -52)], 19, k=6).rev([(17, 0), (20.6, 0), (20.6, 5), (17, 5)], (x, 132, -46), (0, 0, -1), 1, k=1)
        else: s.cap([(x, -140, 10), (x, -140, -52)], 19, k=6)
        if sx < 0: s.cyl((x, H / 2, 0), (x, H / 2 + 40, 0), 21, rnd=2, k=5).cap([(x, H / 2 + 24, 0), (x - 34, H / 2 + 26, 0)], 5, k=3)
        s.cut('box', (x - sx * 8, 0, 0), (44, H + 4, 36), 6)
        s.cut('cyl', (x, 132 if sx < 0 else -140, 10), (x, 132 if sx < 0 else -140, -80), 15.4, rnd=.2)
        if sx < 0: s.cut('cyl', (x, H / 2 - 20, 0), (x, H / 2 + 60, 0), 15, rnd=.2)
        return s.mesh(34000)
    P.add('Inlet tank', tank(-1), 'blackPlastic', ex=(-90, 0, 0), note='Plastic tank with the upper hose neck and the cap. Old tanks crack along the seam.')
    P.add('Outlet tank', tank(1), 'blackPlastic', ex=(90, 0, 0), note='Cooled coolant leaves by the lower hose.')
    def hd(sx): x = sx * (W / 2 + 2); return join(box(3, H + 16, 48, 1, x, 0, 0), [box(9, 6, 3, .8).t(x + sx * 6, y, z) for y in range(-180, 184, 12) for z in (-24, 24)])
    P.add('Crimped headers', join(hd(1), hd(-1)), 'shieldAlu', ex=(0, 0, -70), note='Little metal tabs folded over the plastic tanks, with a rubber seal inside.')
    P.add('Side plates', join(box(W, 8, 22, 1.4, 0, H / 2 + 2, 0), box(W, 8, 22, 1.4, 0, -H / 2 - 2, 0)), 'castAlu', ex=(0, 60, 0), note='')
    cx, cy = -W / 2 - 24, H / 2 + 40; c = [(lathe([(0, 0), (30, 0), (32, 2), (32, 10), (29, 12), (0, 12)], 1, 72).up() + box(76, 9, 16, 4).t(0, 5, 0), 'zinc'), (tube(25, 9, .5, 12.2, .1, 64).up(), 'labelYellow'), (lathe([(0, 0), (15, 0), (15, -3), (11, -5), (11, -20), (0, -20)], .6, 48).up(), 'brass')]
    P.add('Pressure cap', [(m.t(cx, cy, 0), mt) for m, mt in c], ex=(0, 76, 0), note='Holds pressure so coolant boils later. Never open it hot: it sprays scalding coolant.')
    P.add('Drain plug', join(cyl(7, 14, 0, .8, 32), box(22, 6, 8, 2).t(0, 0, 16)).t(W / 2 + 24, -160, 20), 'natural', ex=(0, 0, 60), note='Quarter-turn plastic tap at the bottom.')
    P.add('Rubber mounts (4)', at(tube(13, 7, 12, -6, 2, 32).up(), [(sx * (W / 2 + 24), sy * (H / 2 + 20), 0) for sx, sy in ((1, 1), (1, -1), (-1, -1))]), 'rubber', ex=(0, -60, 0), note='')


@part('condenser')
def condenser(P):
    P.view = dict(az=24, el=14, cut='x')
    W, H = 600, 340; tb, fn = core(W, H, 13, 8.2, 9)
    P.add('Core tubes', tb, 'castAlu', note='Hot, high-pressure refrigerant turns from gas to liquid in here.')
    P.add('Cooling fins', fn, 'shieldAlu', ex=(0, 0, 80), note='First thing behind the grille, so stones hit it. An oily patch marks a leak.')
    P.add('Header pipes', join(cyl(11, H + 16, 0, 1.4, 40).up().t(-W / 2 - 8, -H / 2 - 8, 0), cyl(11, H + 16, 0, 1.4, 40).up().t(W / 2 + 8, -H / 2 - 8, 0)), 'castAlu', ex=(0, 0, -50), note='')
    P.add('Receiver drier', [(lathe([(0, 0), (16, 0), (18, 3), (18, H - 26), (16, H - 22), (0, H - 22)], 1, 48).up().t(-W / 2 - 42, -H / 2 + 6, 0), 'castAlu'), (join(box(26, 14, 14, 2).t(-W / 2 - 24, -120, 0), box(26, 14, 14, 2).t(-W / 2 - 24, 100, 0)), 'castAlu'), (hexhead(14, 10).down().t(-W / 2 - 42, -H / 2 + 8, 0), 'zinc')], ex=(-70, 0, 0), note='Holds drying beads that soak up moisture. Replaced whenever the system has been open.')
    P.add('Inlet and outlet pipes', [(join(sweep(bend([(W / 2 + 14, 150, 0), (W / 2 + 46, 150, 0), (W / 2 + 46, 110, 0), (W / 2 + 60, 70, 0)], 14), 8, 24), sweep(bend([(W / 2 + 14, -60, 0), (W / 2 + 36, -60, 0), (W / 2 + 36, -20, 0)], 12), 5.5, 20), ext(hull((0, 0, 14), (22, 0, 9)).difference(circ(4, 22, 0)), 16, 1).up().t(W / 2 + 58, 56, 0), ext(hull((0, 0, 11), (18, 0, 8)).difference(circ(3.4, 18, 0)), 14, 1).up().t(W / 2 + 36, -20, 0)), 'castAlu')], ex=(56, 0, 0), note='Sealed system: a shop must recover the refrigerant before these are opened.')
    P.add('Mounting brackets', join([ext(soft(hull((0, 0, 11), (24 * sx, 0, 9)), 0).difference(circ(4.4, 24 * sx, 0)), 4, .8).t(sx * (W / 2 + 6), y, 8) for sx in (-1, 1) for y in (H / 2, -H / 2)]), 'galv', ex=(0, 50, 0), note='')
    P.add('Side plates', join(box(W, 5, 16, 1, 0, H / 2 + 2, 0), box(W, 5, 16, 1, 0, -H / 2 - 2, 0)), 'castAlu', ex=(0, 40, 0), note='')


@part('fan')
def fan(P):
    P.view = dict(az=-24, el=12, cut='x')
    fx, R = -50, 198
    s = SDF(1.6, 5); s.box((0, 0, 0), (660, 430, 26), 14).cyl((fx, 0, -30), (fx, 0, 34), R + 10, rnd=2, k=10).cut('box', (0, 0, -16), (640, 412, 34), 10).cut('cyl', (fx, 0, -60), (fx, 0, 70), R + 4, rnd=.3)
    for a in range(0, 360, 12): s.box((fx + (R + 9) * cos(a), (R + 9) * sin(a), 20), (3, 3, 26), 1, k=2)
    for x, y in ((-344, 120), (-344, -120), (344, 120), (344, -120)): s.box((x, y, 0), (36, 26, 12), 4, k=4); s.cut('cyl', (x, y, -20), (x, y, 20), 5, rnd=.1)
    for a in range(12, 372, 36): s.cap([(fx + 58 * cos(a), 58 * sin(a), 30), (fx + (R + 6) * cos(a + 14), (R + 6) * sin(a + 14), 28)], 5, k=5)
    s.cyl((fx, 0, 20), (fx, 0, 40), 64, rnd=2, k=4).cut('cyl', (fx, 0, 10), (fx, 0, 34), 52, rnd=.3).cut('cyl', (fx, 0, 10), (fx, 0, 70), 42, rnd=.3)
    for y in (-150, 0, 150): s.box((250, y, 14), (120, 5, 10), 1.4, k=3)
    P.add('Shroud', s.mesh(110000), 'blackPlastic', note='Makes the fan pull air through the whole radiator, not just the middle.')
    def blade():
        rs = np.linspace(54, 190, 14); out = []
        for i, r in enumerate(rs):
            t = i / 13; sw = 30 * math.sin(t * pi) - 26 * t; w = 26 + 34 * math.sin(min(1, t * 1.25) * pi / 2); tw = math.radians(38 - 20 * t); th = 3.6 - 1.4 * t; q = []
            for u, v in [(-.5, 0), (-.3, 1), (0, 1.3), (.3, 1), (.5, 0), (.3, -.35), (0, 0), (-.3, -.35)]: c = u * w * 2; h = v * th; a_ = (c * math.cos(tw) - h * math.sin(tw)) / r + math.radians(sw); q.append((r * math.cos(a_), r * math.sin(a_), c * math.sin(tw) * .55 + h * math.cos(tw)))
            out.append(q)
        return skin(out)
    hub = lathe([(8, 14), (50, 14), (56, 8), (56, -22), (53, -22), (53, 6), (8, 10)], 1.6, 96); P.add('Fan', join(hub, polar(blade(), 9), [box(4, 40, 8, 1).t(0, 30, 2).rz(a) for a in range(0, 360, 40)]).t(fx, 0, -8), 'nylonBlack', ex=(0, 0, -110), note='Nine swept blades. A cracked or missing blade shakes at idle with the A/C on.')
    b, pn = plug(24, 16, 26, 3); P.add('Motor', [(join(cyl(46, 40, -8, 4, 80), cyl(38, 8, 32, 2, 64)).t(fx, 0, 0), 'zinc'), (cyl(5, 34, -34, .6, 24).t(fx, 0, 0), 'steel'), (b.t(fx, -70, 26), 'blackPlastic')], ex=(0, 0, 110), note='Check its fuse and relay first. If 12 volts reach it and it does not spin, the motor is dead.')
    P.add('Motor screws (3)', polar(bolt(6, 14, 'pan').t(0, 0, 40.4), 3, 50, 30).t(fx, 0, 0), 'zinc', ex=(0, 0, 170), note='')
    P.add('Fan nut', nut(6, 7, True, 10).back().t(fx, 0, -26), 'zinc', ex=(0, 0, -160), note='')
    P.add('Wiring', join([sweep(spline([(fx - 6 + i * 4, -80, 44), (fx + 20, -120, 46), (fx + 90, -170, 40), (fx + 160, -196, 34)], 40) + (0, i * 3, 0), 1.7, 8) for i in range(3)]), 'wireBlack', ex=(0, -40, 60), note='')


@part('hoses')
def hoses(P):
    P.view = dict(az=20, el=20, cut='z')
    def one(name, pts, r, n1, n2, note):
        P.variant(name); p = spline(pts, 110); P.add('Hose', sweep(p, r, 40, inner=4.2), 'rubber', note=note)
        P.add('Fabric layer', sweep(p[3:-3], r - 1.6, 40, inner=.8), 'paper', ex=(0, 0, 60), note='Woven cord inside the rubber. When it lets go the hose bulges, then bursts.')
        a, b = p[4], p[-5]; ta, tb = p[8] - p[0], p[-1] - p[-9]
        P.add(n1, clampband(r + .3, 11).aim(a, a + ta), 'zinc', ex=tuple(-46 * ta / np.linalg.norm(ta)), note='Spring clamp. Squeeze the ears with pliers and slide it back along the hose.'); P.add(n2, clampband(r + .3, 11).aim(b, b + tb), 'zinc', ex=tuple(46 * tb / np.linalg.norm(tb)), note='Crusty white or green deposits here mean a slow leak.')
    one('Upper hose', [(-210, 40, 0), (-150, 36, 0), (-90, 0, 10), (-20, -46, 26), (60, -40, 30), (120, 4, 14), (190, 26, 0)], 21, 'Radiator clamp', 'Engine clamp', 'Hot coolant leaves the engine for the radiator here. Squeeze it cold: it should feel firm, not mushy or crunchy.')
    one('Lower hose', [(-220, -60, 0), (-150, -66, 0), (-86, -40, 10), (-50, 20, 40), (20, 50, 50), (90, 20, 30), (120, -40, 0), (190, -60, 0)], 20, 'Radiator clamp', 'Thermostat clamp', 'Brings cooled coolant back to the thermostat housing.')


@part('reservoir')
def reservoir(P):
    P.view = dict(az=-28, el=16, cut='z')
    s = SDF(1.1, 10).box((0, 40, 0), (96, 150, 66), 16).box((14, -78, 0), (74, 130, 58), 14, k=18).cyl((-20, 110, 0), (-20, 146, 0), 21, rnd=1, k=6).ext(rect(112, 80, 18), -12, -7, 1, 'y', k=1)
    for y in range(-120, 100, 36): s.cap([(-30, y, 32), (40, y, 32)], 1.4, k=2) if y not in (-12,) else None
    s.cap([(48, -128, 0), (66, -128, 0), (70, -112, 0)], 6, k=3); s.shell(2.6).cut('cyl', (-20, 100, 0), (-20, 180, 0), 18, rnd=.2)
    m = s.mesh(60000); mk = join(text('F', 11, .8).t(-34, 42, 33.6), text('L', 11, .8).t(-34, 2, 33.6), box(26, 1.8, 1, .3, -8, 42, 33.6), box(26, 1.8, 1, .3, -8, 2, 33.6))
    P.add('Tank', [(m, 'tank'), (mk, 'ink')], note='Clips to the fan shroud. Check the level cold, between F and L.')
    P.add('Coolant', SDF(1.3, 10).box((0, 40, 0), (88, 142, 58), 13).box((14, -78, 0), (66, 122, 50), 11, k=18).cut('box', (0, 120, 0), (200, 180, 200), .1).mesh(12000), 'coolant', ex=(130, 0, 0), note='Green or blue-green Hyundai phosphate type, mixed 50/50 with distilled water. If the level keeps dropping, there is a leak.')
    P.add('Cap', [(join(lathe([(0, 0), (24, 0), (26, 2), (26, 10), (23, 13), (0, 13)], 1.2, 72).up().t(-20, 146, 0), box(30, 5, 16, 2).t(14, 152, 0), polar(cyl(1.4, 9, 2, .3, 10).t(25.6, 0, 0), 28).up().t(-20, 146, 0)), 'blackPlastic'), (tube(17.4, 14.6, 16, -15, .5, 48).up().t(-20, 146, 0), 'blackPlastic')], ex=(0, 60, 0), note='Safe to open cold. This is where you add coolant, not at the radiator cap.')
    P.add('Overflow hose', sweep(spline([(70, -118, 0), (74, -84, 10), (92, -20, 30), (96, 70, 30), (60, 150, 10), (-10, 190, 0)], 80), 6, 20, inner=2.4), 'rubber', ex=(60, 0, 40), note='Coolant pushed out by heat comes here, and gets sucked back as the engine cools.')
