"""Head, valvetrain, timing drive, ignition and covers. Same axes as p_bottom, y measured from the head gasket."""
from kit import *
from reg import part

CX = [-132, -44, 44, 132]; CY, CZ = 78, 36


@part('head')
def head(P):
    P.view = dict(az=-28, el=34, cut='x')
    s = SDF(1.5, 5)
    s.box((0, 52, 0), (408, 104, 150), 6).box((0, 8, 0), (412, 16, 152), 3, k=3).ext(rect(424, 176, 14), 92, 106, 2, 'y', k=6)
    s.box((-196, 52, 0), (22, 108, 172), 5, k=5)
    for x in CX:
        s.cap([(x, 46, 40), (x, 58, 92)], 27, k=10).box((x, 58, 88), (72, 46, 12), 6, k=5); s.cap([(x, 46, -40), (x, 50, -88)], 22, k=10)
    s.box((0, 58, 86), (366, 42, 9), 4, k=4).box((0, 50, -84), (366, 60, 9), 4, k=4)
    for x in (-88, 0, 88):
        for z in (78, -78): s.box((x, 52, z), (9, 80, 14), 3, k=6)
    st = [(x + d, z) for x in (-88, 0, 88) for d, z in ((0, 88), (0, -88))] + [(-176, 88), (176, 88), (-176, -88), (176, -88)]
    for x, z in st: s.cyl((x, 58 if z > 0 else 34, z * .85), (x, 58 if z > 0 else 34, z), 10, k=5)
    ed = [(x, z) for x in (-200, -120, -40, 40, 120, 200) for z in (-80, 80)]
    for x, z in ed: s.cyl((x, 80, z), (x, 106, z), 10, k=5)
    # open top, cam tunnels and bearing towers
    s.cut('box', (6, 100, 0), (372, 92, 138), 8, k=4).cut('box', (-196, 60, 0), (12, 140, 140), 8)
    for x in (-170, -88, 0, 88, 170):
        for z in (-CZ, CZ): s.box((x, 66, z), (18, 30, 46), 3, k=4)
        s.cyl((x, 52, 0), (x, 62, 0), 12, k=6)
    for x in CX: s.cyl((x, 40, 0), (x, 92, 0), 17, rnd=1.5, k=5)
    for x in CX:
        for dx in (-19, 19):
            for z in (-CZ, CZ): s.cyl((x + dx, 50, z * 1.02), (x + dx, 60, z), 19, k=3)
    s.keep('box', (0, 53, 1), (430, 106, 187), .1)
    for z in (-CZ, CZ): s.cut('cyl', (-260, CY, z), (260, CY, z), 13.2, rnd=.2)
    for x in CX:
        s.cut('ball', (x, -6, 0), (40, 17, 38), k=1); s.cut('cyl', (x, -5, 0), (x, 120, 0), 7, rnd=.2); s.cut('cyl', (x, 36, 0), (x, 120, 0), 12.6, rnd=.4)
        for dx in (-19, 19):
            s.cut('cyl', (x + dx, 0, 14), (x + dx, 24, 24), 13.5, 11, rnd=.5); s.cut('cyl', (x + dx, 0, -14), (x + dx, 24, -24), 11.5, 9.5, rnd=.5)
            s.cut('cap', [(x + dx, 16, 20), (x + dx * .75, 34, 36), (x + dx * .2, 52, 58), (x, 57, 120)], [11, 13, 17, 17], k=2); s.cut('cap', [(x + dx, 16, -20), (x + dx * .75, 32, -36), (x + dx * .2, 45, -58), (x, 49, -120)], [9.5, 11, 14.5, 14.5], k=2)
            for z in (-CZ, CZ): s.cut('cyl', (x + dx, 48, z), (x + dx, 90, z), 15.6, rnd=.4)
        s.cut('box', (x, 57, 116), (52, 30, 80), 14); s.cut('box', (x, 49, -112), (40, 30, 70), 14)
    for x, z in st: s.cut('cyl', (x, 58 if z > 0 else 34, z * .8), (x, 58 if z > 0 else 34, z * 1.3), 4, rnd=.1)
    for x, z in ed: s.cut('cyl', (x, 84, z), (x, 130, z), 3, rnd=.1)
    P.add('Head casting', s.mesh(150000), 'castAlu', note='Aluminum. Air comes in through the front ports, exhaust leaves at the back, and coolant runs all through it. Overheating warps it.')
    cap = lambda: (SDF(.7, 3).box((0, 6, 0), (17, 13, 52), 3).cyl((-8.5, 0, 0), (8.5, 0, 0), 20, k=3).cyl((0, 0, 20), (0, 15, 20), 8, k=2).cyl((0, 0, -20), (0, 15, -20), 8, k=2).keep('box', (0, 20, 0), (60, 40, 90), .1).cut('cyl', (-20, 0, 0), (20, 0, 0), 13.2, rnd=.1).cut('cyl', (0, -5, 20), (0, 30, 20), 3.4, rnd=.1).cut('cyl', (0, -5, -20), (0, 30, -20), 3.4, rnd=.1).mesh(5000))
    c = cap(); pos = [(x, 81.5, z) for x in (-170, -88, 0, 88, 170) for z in (-CZ, CZ)]
    P.add('Camshaft caps (10)', at(c, pos), 'castAlu', ex=(0, 60, 0), note='Hold the camshafts down. Each cap goes back on its own spot, facing the same way.')
    P.add('Cap bolts (20)', at(bolt(6, 26, 'flange').up(), [(x, y + 15, z + d) for x, y, z in pos for d in (-20, 20)]), 'blackZinc', ex=(0, 110, 0), note='Loosened a little at a time from the ends inward, so the camshaft does not bend.')
    P.add('Head bolts (10)', at(bolt(10, 108, 'socket').up(), [(x, 60, z) for x in (-176, -88, 0, 88, 176) for z in (-56, 56)]), 'blackZinc', ex=(0, 190, 0), note='Clamp the head to the block through the gasket. Tightened in a set order and angle from the manual.')
    P.add('Spark plug tubes (4)', at(tube(14.6, 12.7, 70, 0, .5, 48).up(), [(x, 72, 0) for x in CX]), 'zinc', ex=(0, 150, 0), note='Keep oil out of the plug wells. Oil on a spark plug means the seal at the top of one leaked.')
    gs = uni(rect(404, 146, 8)).difference(uni(*[circ(41.6, x, 0, 72) for x in CX], *[circ(5.8, x, z) for x in (-176, -88, 0, 88, 176) for z in (-56, 56)], *[mov(rect(12, 5, 2.4), x + dx, z) for x in CX for dx in (-18, 18) for z in (-50, 50)]))
    P.add('Head gasket', [(ext(gs, 1.1, .2).up().t(0, -2.6, 0), 'steel'), (at(tube(43.4, 41.7, 1.5, 0, .3, 96).up(), [(x, -2.8, 0) for x in CX]), 'darkSteel')], ex=(0, -70, 0), note='Layered steel. It seals combustion, oil and coolant from each other. When it fails, coolant burns as white smoke.')


@part('valvecover')
def valvecover(P):
    P.view = dict(az=-22, el=44, cut='z')
    out = soft(poly([(-212, -98), (-212, 92), (-196, 104), (-146, 104), (-136, 92), (206, 92), (212, 84), (212, -84), (206, -92), (-120, -92), (-132, -104), (-206, -104)], 6), 6, 4)
    bp = [(-214, 60), (-214, -30), (-206, -106), (-122, -104), (-40, -96), (40, -96), (120, -96), (212, -92), (216, 0), (210, 94), (110, 96), (20, 96), (-70, 96), (-140, 106), (-206, 104)]
    fl = soft(uni(out, *[circ(11, x, y) for x, y in bp]), 7, 3)
    s = SDF(1.2, 5); s.ext(out.buffer(-3), 0, 34, 7, 'y').ext(rect(396, 62, 16, 4, 48), 20, 58, 12, 'y', k=8).ext(rect(396, 62, 16, 4, -46), 20, 54, 12, 'y', k=8).ext(rect(66, 180, 18, -176, 0), 10, 66, 10, 'y', k=8).ext(fl, 0, 9, 2, 'y', k=3)
    None
    s.cyl((-108, 40, 50), (-108, 68, 50), 35, rnd=3, k=6)
    for x in CX: s.cyl((x, 5, 0), (x, 45, 0), 23, rnd=3, k=6)
    for x in (-88, 0, 88): s.box((x, 46, -46), (7, 24, 58), 2.5, k=4)
    for x in (20, 70, 120, 170): s.box((x, 50, 48), (6, 24, 58), 2.5, k=4)
    for x, y in bp: s.cyl((x, 0, -y), (x, 16, -y), 10, k=3)
    s.box((160, 60, -52), (74, 18, 48), 6, k=5)
    for i in range(7): s.box((132 + i * 9.5, 70, -52), (3, 14, 46), 1.4, k=1)
    s.cap([(176, 62, -34), (206, 66, -30), (226, 66, -28)], 8, k=4); s.cyl((-60, 30, 24), (-60, 60, 24), 9, k=4).cyl((106, 30, -22), (106, 60, -22), 9, k=4)
    # hollow underside
    inn = SDF(1.2, 0)
    s.cut('ext', out.buffer(-8), -20, 24, 5, 'y', k=2).cut('ext', rect(386, 52, 12, 4, 48), 0, 52, 8, 'y', k=3).cut('ext', rect(386, 52, 12, 4, -46), 0, 48, 8, 'y', k=3)
    for x in CX: s.cyl((x, 0, 0), (x, 42, 0), 21, k=2)
    for x in CX: s.cut('cyl', (x, -10, 0), (x, 70, 0), 14.8, rnd=.2)
    s.cut('cyl', (-108, 20, 50), (-108, 90, 50), 27, rnd=.3).cut('cyl', (190, 64.5, -32), (236, 66.5, -27), 4.6, rnd=.2)
    for x, y in bp: s.cut('cyl', (x, -5, -y), (x, 30, -y), 3.6, rnd=.1)
    P.add('Valve cover', s.mesh(130000), 'blackPlastic', note='Glass-filled nylon. Covers the camshafts and carries the oil filler and the crankcase ventilation passages.')
    gk = sweep(np.array([(x, -1.6, -y) for x, y in np.array(out.buffer(-2).exterior.coords)[:-1][::2]]), rect(4, 3.6, 1), closed=True, up=(0, 1, 0))
    P.add('Cover gasket', gk, 'grayRubber', ex=(0, -52, 0), note='One long rubber seal in a groove. It hardens with heat, then oil seeps down the back of the engine.')
    P.add('Plug tube seals (4)', at(lathe([(13, 0), (19.4, 0), (19.4, 7), (16, 7), (14, 3.4), (13, 3.4)], .6, 64).up(), [(x, -4, 0) for x in CX]), 'silicone', ex=(0, -84, 0), note='Seal the spark plug wells. A bad one fills the well with oil and causes misfires.')
    bf = ext(soft(rect(330, 50, 8, 18, 0), 0).difference(uni(*[rect(14, 4, 1.8, x, 12) for x in range(-120, 170, 30)])), 1.6, .3).up()
    P.add('Oil baffles', join(bf.t(0, 20, 48), bf.t(0, 20, -46)), 'galv', ex=(0, -120, 0), note='Separate oil mist from the gases before the PCV valve pulls them away.')
    P.add('Cover bolts (15)', at(bolt(6, 26, 'flange').up(), [(x, 16, -y) for x, y in bp]), 'zincYellow', ex=(0, 56, 0), note='Small bolts, tightened in order from the middle out. Overtightening cracks the plastic.')
    P.add('Oil fill cap', [(lathe([(0, 82), (26, 82), (32, 79), (32, 69), (0, 69)], 1.2, 72).up().t(-108, 0, 50), 'blackPlastic'), (box(50, 11, 12, 4).up().t(-108, 86, 50), 'blackPlastic')], ex=(0, 100, 0), note='Quarter turn to remove.')


@part('fillcap')
def fillcap(P):
    P.view = dict(az=24, el=40, cut='z')
    kn = polar(cyl(1.5, 13, .5, .4, 14).t(34.4, 0, 0), 48)
    top = lathe([(0, 9), (30, 9), (30, 14), (33, 14), (35, 11), (35, 0), (32.6, 0), (32.6, 7), (0, 7)], .8, 128)
    bar = SDF(.6, 4).box((0, 15.4, 0), (62, 14, 13), 5).keep('cyl', (0, 0, 0), (0, 40, 0), 30.5, rnd=.1).mesh(8000)
    def arc(s, r, a0, step, size): return join([text(c, size, .5).t(0, r, 0).rz(a0 - i * step) for i, c in enumerate(s)])
    lab = join(arc("SEE OWNER'S MANUAL", 23.5, 60, 7.1, 4.4), text('SAE 5W-20', 5.8, .5).t(0, -14, 0)); 
    P.add('Cap', [(join(top, kn).up(), 'blackPlastic'), (bar, 'blackPlastic'), (lab.up().t(0, 9.2, 0), 'inkWhite')], note='Yours reads SAE 5W-20: that is the oil grade this engine wants.')
    P.add('O-ring', torus(21.6, 2.2, 96).up().t(0, -3, 0), 'rubber', ex=(0, -22, 0), note='If it flattens, oil mist leaks out around the filler. Cheap to replace.')
    st = tube(20.4, 17.6, 17, -17, .6, 96); lug = join([lathe([(19.8, -16), (24.6, -16), (24.6, -11), (19.8, -11)], .8, 96, a=44).rz(a) for a in (0, 120, 240)]); pl = cyl(26, 3, 3.9, .5, 96)
    P.add('Quarter-turn insert', [(join(st, lug, pl, tube(20.4, 17.6, 5, 0, .5, 96)).up(), 'natural')], ex=(0, -52, 0), note='Three lugs lock under the cover. Listen for the click.')


def camshaft(P, intake):
    P.view = dict(az=-24, el=22, cut='z')
    sh = [cyl(11.4, 372, -186, .6, 64).right()]
    for x in (-170, -88, 0, 88, 170): sh.append(cyl(13, 19, -9.5, .5, 72).right().t(x, 0, 0))
    lob = [];
    n = 72; a = np.arange(n) * 2 * pi / n; r = 16.2 + 8.4 * np.exp(-((np.angle(np.exp(1j * (a - pi / 2)))) / .52) ** 2 * 1.0); L = ext(sg.Polygon(np.stack([r * np.cos(a), r * np.sin(a)], 1)), 13, .5, -6.5).right()
    ph = dict(zip(CX, (0, 90, 270, 180)))
    for x in CX:
        for dx in (-19, 19): lob.append(L.rx(ph[x] + (110 if intake else 0)).t(x + dx, 0, 0))
    hexs = ext(hexp(26), 14, .8, -7).right().t(-109, 0, 0)
    bore = join(cyl(4, 420, -210, 0, 20).right())
    P.add('Camshaft', [(union(*sh, hexs) - bore, 'machined')], note=('Opens the eight intake valves.' if intake else 'Opens the eight exhaust valves.') + ' Turns once for every two turns of the crank. The polished bands run in oil under the caps.')
    P.add('Lobes (8)', join(lob) - cyl(11.3, 420, -210, 0, 48).right(), 'chrome', ex=(0, 60, 0), note='Each egg-shaped lobe pushes one valve open. A worn or scored lobe ticks and makes that cylinder weak.')
    P.add('Phaser nose', join(lathe([(0, 0), (21, 0), (21, 6), (15, 6), (15, 26), (0, 26)], .8, 72).left().t(-186, 0, 0), cyl(2.4, 9, 0, .5, 20).left().t(-192, 10, 0)), 'machined', ex=(-46, 0, 0), note='The CVVT phaser bolts here. The small dowel sets its position, and oil passes through to move it.')
    w = circ(25, n=120).difference(uni(*[sg.Polygon([(0, 0)] + [(40 * cos(t), 40 * sin(t)) for t in np.linspace(a0, a1, 12)]) for a0, a1 in ((20, 60), (110, 190), (240, 300))])).union(circ(18.5))
    P.add('Position target wheel', join(ext(w.difference(circ(8)), 8, .5)).right().t(186, 0, 0), 'forged', ex=(46, 0, 0), note='Uneven teeth the cam sensor reads, so the computer knows which cylinder is next.')
    P.add('End plug', lathe([(0, 0), (6, 0), (6, 7), (4.6, 7), (4.6, 1.4), (0, 1.4)], .3, 32).right().t(192, 0, 0), 'zinc', ex=(84, 0, 0), note='Closes the oil drilling.')


@part('camIn')
def camIn(P): camshaft(P, True)
@part('camEx')
def camEx(P): camshaft(P, False)


def valvetrain(P, name, hd, stem, L, note):
    P.variant(name); r = hd / 2
    v = lathe([(0, 0), (r - 1.2, 0), (r, 1), (r, 2.2), (r - 2, 4.2), (r * .55, 8), (stem / 2 + 1.4, 16), (stem / 2, 28), (stem / 2, L - 6), (stem / 2 - .5, L - 5.4), (stem / 2 - .5, L - 4), (stem / 2, L - 3.4), (stem / 2, L), (0, L)], .7, 96)
    U = lambda m: m.up(); y = L
    P.add('Valve', U(v), 'chrome' if hd > 30 else 'heatBlue', note=note)
    P.add('Valve seat', U(lathe([(r - 3.4, 2.4), (r + 2.4, 2.4), (r + 2.4, 9), (r - 4, 9), (r - 4, 6)], .3, 96)), 'castIron', ex=(0, 14, 0), note='Hard ring pressed into the head. The valve seals on its narrow angled face.')
    P.add('Valve guide', U(tube(5.4, stem / 2 + .04, 36, 28, .6, 48)), 'brass', ex=(0, 24, 0), note='Keeps the stem straight.')
    P.add('Stem seal', [(U(lathe([(stem / 2 + .1, 60), (6.6, 60), (6.6, 68), (4.6, 71), (stem / 2 + .1, 71)], .5, 48)), 'greenSeal'), (U(torus(4.7, .55, 48).t(0, 0, 69.4)), 'springBlack')], ex=(0, 34, 0), note='Lets just enough oil past to lubricate the stem. When it hardens you get blue smoke on startup.')
    P.add('Spring seat', U(tube(14, 6.8, 1.6, 57.4, .3, 64)), 'steel', ex=(0, 30, 0), note='Protects the soft aluminum head from the spring.')
    P.add('Valve spring', U(helix(10.8, y - 9 - 59, 6.2, 1.65, 12, 26, 1).t(0, 0, 59)), 'springBlack', ex=(0, 44, 0), note='Snaps the valve shut every time the lobe lets go.')
    P.add('Retainer', U(lathe([(3.6, y - 9), (11.4, y - 9), (13.2, y - 7.4), (13.2, y - 5.8), (8.6, y - 3), (4.9, y - 1.6)], .4, 64)), 'steel', ex=(0, 62, 0), note='The cap that holds the spring.')
    kp = lathe([(stem / 2 + .02, y - 8.6), (3.7, y - 8.6), (4.9, y - 1.8), (stem / 2 + .02, y - 1.8)], .2, 48, a=172); P.add('Keepers (2)', join(U(kp.t(0, .25, 0)), U(kp.rz(180).t(0, -.25, 0))), 'brass', ex=(0, 84, 0), note='Two tiny half collars wedge the retainer onto the stem. Easy to lose, impossible to run without.')
    P.add('Tappet', U(lathe([(0, y + 3.4), (15.4, y + 3.4), (15.4, y - 20), (14, y - 20), (14, y + .4), (4, y + .4), (4, y), (0, y)], .6, 96)), 'chrome', ex=(0, 108, 0), note='The bucket between lobe and valve. Its thickness sets the valve clearance.')


@part('valves')
def valves(P):
    P.view = dict(az=26, el=14, cut='x')
    valvetrain(P, 'Intake valve', 33, 5.5, 93, 'One of eight. Lets the air and fuel in.')
    valvetrain(P, 'Exhaust valve', 28, 5.5, 94, 'One of eight. Glows hot under load. A burnt edge here gives a steady misfire.')


@part('phasers')
def phasers(P):
    P.view = dict(az=-34, el=24, cut='x')
    vane = lambda r0, r1, w, off=0: uni(circ(r0, n=96), *[mov(poly([(r0 - 3, -w), (r1, -w * 1.15), (r1, w * 1.15), (r0 - 3, w)]), a=a + off) for a in (45, 135, 225, 315)])
    cav = uni(circ(20.6, n=96), *[sg.Polygon([(0, 0)] + [(34 * cos(t), 34 * sin(t)) for t in np.linspace(a - 26, a + 26, 16)]) for a in (45, 135, 225, 315)])
    spk = sprocket(40, 8, 6.4, 33, 13, ringn(circ(3.4), 4, 41)); P.add('Housing and sprocket', [(join(ext(circ(45.5, n=128).difference(cav), 24, .8, -11), ), 'machined'), (spk, 'forged')], note='The chain turns this outer part.')
    P.add('Vane rotor', ext(vane(20, 33.6, 6).difference(uni(circ(8.4), ringn(circ(1.6), 4, 14.5, 0), mov(circ(3.7), 26 * cos(45), 26 * sin(45)))), 23.6, .5, -10.8), 'steel', ex=(0, 0, 60), note='Bolted to the camshaft. Oil pressure on either side of the vanes swings it, shifting the valve timing.')
    P.add('Vane tip seals (4)', polar(box(2, 2.4, 22, .5).t(33.4, 0, 1), 4, 0, 45), 'cageBrown', ex=(0, 0, 92), note='Keep oil from slipping past the vanes.')
    P.add('Lock pin', [(cyl(3.6, 13, -2, .5, 32).t(26 * cos(45), 26 * sin(45), 0), 'chrome'), (helix(2.4, 12, 6, .4, 8).t(26 * cos(45), 26 * sin(45), 11), 'springBlack')], ex=(0, 0, 118), note='Locks the phaser until oil pressure builds. When it wears you hear a 1 to 2 second rattle at cold start.')
    P.add('Front plate', ext(circ(45.4, n=128).difference(uni(circ(13), ringn(circ(2.9), 4, 40, 0))), 4, .6, 19.5), 'machined', ex=(0, 0, 150), note='Closes the oil chambers.')
    P.add('Plate screws (4)', polar(bolt(5, 26, 'torx').t(0, 0, 23.5), 4, 40, 0), 'blackZinc', ex=(0, 0, 182), note='Factory sealed. The phaser is replaced whole, not repaired.')
    P.add('Back plate', ext(circ(45.4, n=128).difference(circ(15.5)), 3.4, .5, -14.6), 'steel', ex=(0, 0, -46), note='Rides on the camshaft nose.')
    P.add('Center bolt', bolt(12, 52, 'flange').t(0, 0, 23.6), 'blackZinc', ex=(0, 0, 220), note='Holds the phaser to the camshaft. The camshaft must be held by its hex while loosening.')


@part('chain')
def chain(P):
    P.view = dict(az=-28, el=10, nocut=True)
    p = 8.0; rc, rs = p / (2 * math.sin(pi / 20)), p / (2 * math.sin(pi / 40)); C = [(0, 0, rc), (-54, 300, rs), (54, 300, rs)]
    H = unary_union([circ(r, x, y, 400) for x, y, r in C]).convex_hull.exterior; N = int(round(H.length / p / 2)) * 2; q = [np.array(H.interpolate(i / N, normalized=True).coords[0]) for i in range(N)]
    def link(w, ww, z, t): return ext(uni(circ(w, -p / 2, 0, 14), circ(w, p / 2, 0, 14), rect(p, ww)), t, 0, z)
    ip = join(link(3.5, 4.6, 2.6, 1.1), link(3.5, 4.6, -3.7, 1.1)); op = join(link(3.4, 4.4, 3.9, 1.1), link(3.4, 4.4, -5, 1.1)); ro = cyl(2.5, 5.2, -2.6, 0, 14); pn = cyl(1.3, 11.4, -5.7, .2, 10); I, O, Rr, Pn = [], [], [], []
    for i in range(N):
        a, b = q[i], q[(i + 1) % N]; m = (a + b) / 2; ang = math.degrees(math.atan2(*(b - a)[::-1])); (I if i % 2 else O).append((ip if i % 2 else op).rz(ang).t(*m, 0)); Rr.append(ro.t(*a, 0)); Pn.append(pn.t(*a, 0))
    P.add('Inner plates', join(I), 'steel', note='The chain has no fixed service interval, but dirty oil wears every one of these joints and the chain grows longer.')
    P.add('Outer plates', join(O), 'forged', ex=(0, 0, 40), note='Two or three are a different color on a new chain: they line up with marks on the sprockets.')
    P.add('Rollers', join(Rr), 'chrome', ex=(0, 0, -40), note='Roll into the sprocket teeth.')
    P.add('Pins', join(Pn), 'machined', ex=(0, 0, 80), note='Riveted through the outer plates.')
    P.add('Marked timing links', join([link(3.6, 4.8, 5, .5).rz(0).t(-54 + 0, 300 + rs, 0), link(3.6, 4.8, 5, .5).t(54, 300 + rs, 0), link(3.6, 4.8, 5, .5).t(0, -rc, 0)]), 'gold', ex=(0, 0, 110), note='Colored links that match the dots on the sprockets when timing is set.')
    P.add('Camshaft sprockets', join(*[sprocket(40, p, 5, 24, -2.5).t(x, 300, 0) for x in (-54, 54)]), 'castSteel', ex=(0, 50, -70), note='Part of the CVVT phasers.')
    P.add('Crank sprocket', sprocket(20, p, 5, 19, -2.5), 'castSteel', ex=(0, -40, -70), note='Half as many teeth, so the cams turn at half speed.')


@part('guides')
def guides(P):
    P.view = dict(az=-20, el=14, cut='z')
    g1 = spline([(-52, -150, 0), (-57, -70, 0), (-59, 10, 0), (-57, 90, 0), (-52, 160, 0)], 60)
    P.add('Fixed guide: slide face', ext(sg.LineString(g1[:, :2]).buffer(3, cap_style=2), 16, 1, -8), 'nylonBlack', note='Chain slides on this low-friction face. Deep grooves mean the chain is stretched.')
    bk = sg.LineString(g1[:, :2] + (-7, 0)).buffer(5, cap_style=2); P.add('Fixed guide: steel back', ext(soft(uni(bk, *[hull((-64, y, 6), (-80, y + d, 11)) for y, d in ((-110, 6), (118, -4))]), 5, 1).difference(uni(circ(4.6, -80, -104), circ(4.6, -80, 114))), 7, .6, -3.5), 'zinc', ex=(-34, 0, 0), note='Two bolts hold it to the block and head.')
    g2 = spline([(50, -150, 0), (63, -80, 0), (72, 0, 0), (68, 80, 0), (52, 158, 0)], 60)
    P.add('Tensioner arm: slide face', ext(sg.LineString(g2[:, :2]).buffer(2.6, cap_style=2), 16, 1, -8), 'cageBrown', ex=(0, 0, 0), note='The moving side. The tensioner pushes this against the chain.')
    a2 = sg.Polygon(np.concatenate([g2[:, :2] + (2, 0), np.array([(66, 164), (90, 96), (98, 10), (90, -70), (66, -156)])])); A = SDF(.9, 2).ext(a2.buffer(1), -7.5, 7.5, 1, 'z').cyl((58, 162, -9), (58, 162, 9), 12, k=3)
    for y0, y1 in ((-130, -84), (-78, -34), (-28, 18), (24, 70), (76, 118)): c = sg.Polygon([(100, y0), (100, y1), (62, y1), (62, y0)]).intersection(a2.buffer(-5)); [A.cut('ext', q.buffer(-1).buffer(1), zz, zz + 6, .6, 'z') for q in ([c] if c.geom_type == 'Polygon' else c.geoms) for zz in (3, -9) if q.area > 60]
    A.cut('cyl', (58, 162, -20), (58, 162, 20), 5.4, rnd=.1); P.add('Tensioner arm', A.mesh(26000), 'nylonBlack', ex=(40, 0, 0), note='Pivots on the bolt at the top.')
    T = SDF(.7, 3).cyl((104, -66, 0), (146, -66, 0), 15).ext(uni(hull((122, -38, 9), (126, -94, 9), (126, -66, 16))), -9, 4, 1.4, 'z', k=3).cut('cyl', (90, -66, 0), (136, -66, 0), 8.2, rnd=.2).cut('cyl', (122, -38, -20), (122, -38, 20), 4.4, rnd=.1).cut('cyl', (126, -94, -20), (126, -94, 20), 4.4, rnd=.1).mesh(22000)
    P.add('Hydraulic tensioner body', T, 'castAlu', ex=(96, 0, 0), note='Fed with engine oil. It keeps the chain tight as it wears.')
    P.add('Plunger', [(lathe([(0, 0), (6, 0), (8, 3), (8, 8), (8, 8)] + [q for i in range(8) for q in ((8, 10 + i * 2.6), (7.2, 10.4 + i * 2.6), (7.2, 12 + i * 2.6))] + [(8, 34), (0, 34)], 0, 48).right().t(95, -66, 0), 'chrome')], ex=(58, 0, 0), note='Pushes out one ratchet step at a time and cannot slide back.')
    P.add('Tensioner spring', helix(5.4, 34, 9, .75).right().t(104, -66, 0), 'springBlack', ex=(76, 0, 34), note='Holds tension before oil pressure arrives.')
    P.add('Bolts', join(bolt(8, 20).t(-80, -104, 3.5), bolt(8, 20).t(-80, 114, 3.5), bolt(8, 26).t(58, 162, 9), bolt(6, 20).t(122, -38, 4), bolt(6, 20).t(126, -94, 4)), 'zinc', ex=(0, 0, 70), note='')


@part('timingcover')
def timingcover(P):
    P.view = dict(az=-26, el=16, cut='x')
    out = poly([(-150, 250), (-120, 258), (112, 258), (140, 250), (146, 200), (120, 150), (98, 90), (104, 30), (132, -10), (138, -74), (118, -112), (-70, -116), (-104, -92), (-108, -40), (-92, 30), (-96, 100), (-122, 150), (-152, 196)], 14)
    bp = [(-146, 240), (-60, 250), (30, 250), (128, 244), (138, 190), (108, 134), (92, 70), (112, 12), (134, -40), (124, -98), (56, -108), (-20, -110), (-88, -98), (-102, -40), (-88, 34), (-98, 108), (-130, 158), (-150, 200)]
    fl = soft(uni(out, *[circ(12, x, y) for x, y in bp]), 8, 3)
    s = SDF(1.2, 5); s.ext(fl, 0, 13, 2, 'z').ext(out.buffer(-10), 0, 32, 8, 'z', k=8)
    s.cyl((0, 0, 10), (0, 0, 44), 42, rnd=3, k=10).cyl((-62, 196, 20), (-62, 196, 44), 48, rnd=6, k=10).cyl((66, 196, 20), (66, 196, 44), 48, rnd=6, k=10).cyl((78, 60, 10), (78, 60, 42), 17, k=8).cyl((-70, 70, 10), (-70, 70, 38), 15, k=8)
    for a in range(20, 170, 25): s.cap([(0, 0, 32), (150 * cos(a), 150 * sin(a), 32)], 3.4, k=5)
    for q in ([(-110, 120, 30), (100, 40, 30)], [(-90, 20, 30), (110, 150, 30)], [(2, 60, 32), (2, 236, 32)], [(-80, -60, 30), (90, -80, 30)], [(-110, 110, 32), (110, 110, 32)]): s.cap(q, 3.6, k=5)
    s.box((104, 212, 30), (56, 60, 40), 8, k=8)
    for x, y in bp: s.cyl((x, y, 0), (x, y, 20), 10.5, k=4)
    s.keep('box', (0, 80, 30), (400, 500, 60), .1); s.keep('ext', fl.buffer(.5), -5, 80, .5, 'z'); s.cut('ext', out.buffer(-17), -10, 25, 5, 'z', k=3).cut('cyl', (0, 0, -10), (0, 0, 60), 29, rnd=.2).cut('cyl', (0, 0, 36), (0, 0, 60), 34, rnd=.2)
    for x, y in bp: s.cut('cyl', (x, y, -10), (x, y, 40), 4.4, rnd=.1)
    for x, y in ((78, 60), (-70, 70)): s.cut('cyl', (x, y, 24), (x, y, 60), 5, rnd=.1)
    s.cut('cyl', (104, 212, 44), (104, 212, 60), 14, rnd=.1)
    P.add('Cover casting', s.mesh(130000), 'castAlu', note='Closes the timing chain at the passenger end. The engine has to be held up while this comes off.')
    P.add('Crank front seal', [(lathe([(20, 36), (34, 36), (34, 45), (28, 45), (24, 41), (20.6, 40)], .6, 96), 'rubber'), (tube(34.1, 31, 1.2, 44.4, .2, 96), 'steel')], ex=(0, 0, 60), note='The pulley turns in this lip. Oil slung around the pulley means it is worn.')
    P.add('Oil control valve cap', join(cyl(17, 5, 50, .8, 48), hexhead(17, 6, 55)).t(104, 212, 0), 'zinc', ex=(0, 0, 80), note='Service plug.')
    P.add('Cover bolts (18)', at(bolt(8, 34), [(x, y, 20) for x, y in bp]), 'zinc', ex=(0, 0, 110), note='Different lengths go in different holes. Lay them out in order as they come off.')
    P.add('Sealant bead', sweep(np.array([(x, y, -.8) for x, y in np.array(out.buffer(-6).exterior.coords)[:-1][::2]]), 1.7, 8, closed=True), 'silicone', ex=(0, 0, -50), note='Liquid gasket instead of a paper one. Both faces must be spotless before it goes on.')


@part('ocv')
def ocv(P):
    P.view = dict(az=-32, el=22, cut='z')
    # along x: nose at +x
    sl = tube(8.6, 4.6, 46, 22, .5, 64) - join([ext(rect(4.4, 9, 2), 40, 0, -20).ry(90).rx(a).t(0, 0, 0).ry(-90).t(0, 0, z) for z, a in ((30, 0), (30, 90), (40, 0), (40, 90), (50, 0), (50, 90), (59, 0), (59, 90))])
    sl = tube(8.6, 4.6, 46, 22, .5, 64) - join([box(40, 9, 4.2, 2).rz(a).t(0, 0, z) for z in (29, 38, 47, 56) for a in (0, 90)])
    for_ = None
    P.add('Spool sleeve', sl.right(), 'castAlu', ex=(52, 0, 0), note='Slots in this sleeve send oil to one side of the phaser or the other.')
    sp = lathe([(0, 24), (4.4, 24)] + [q for z in (32, 44, 54) for q in ((4.4, z - 4), (3, z - 3.4), (3, z + 3.4), (4.4, z + 4))] + [(4.4, 66), (0, 66)], .15, 48)
    P.add('Spool', sp.right(), 'chrome', ex=(110, 0, 0), note='Slides back and forth many times a second. Sludge makes it stick, and you get cam timing codes.')
    P.add('Return spring', helix(3.6, 14, 6, .5, 8).t(0, 0, 60).right(), 'springBlack', ex=(150, 0, 0), note='Pushes the spool back when power is off.')
    P.add('O-rings (2)', join(torus(9, 1.4, 48).t(0, 0, 20), torus(8.8, 1.1, 48).t(0, 0, 24.4)).right(), 'rubber', ex=(26, 0, 0), note='Replace whenever the valve comes out.')
    cn = tube(15.6, 9, 4, 14, .6, 72)
    P.add('Solenoid case', join(lathe([(9, -30), (16.4, -30), (16.4, 14), (15, 14), (15, -28), (9, -28)], .8, 96), cn).right(), 'blackPaint', ex=(0, 0, 0), note='The magnet housing.')
    cu = join([torus(13.2 - k * 1.5, .72, 56).t(0, 0, -24 + i * 1.5) for k in range(3) for i in range(24)]); P.add('Coil winding', [(cu.right(), 'copper'), (tube(9.4, 8.2, 38, -26, .3, 48).right(), 'beige')], ex=(0, 46, 0), note='The computer pulses this coil to move the spool.')
    P.add('Plunger', cyl(7.8, 24, -14, .8, 48).right(), 'steel', ex=(-34, 46, 0), note='Pulled by the coil.')
    b, pn = plug(17, 11, 22, 2); hs = [m.left().t(-34, 14, 0) for m in (b, pn)]
    P.add('Connector', [(join(hs[0], box(18, 15, 13, 3).t(-26, 14, 0), cyl(14, 6, -34, 1, 64).right()), 'blackPlastic'), (hs[1], 'gold')], ex=(-60, 0, 0), note='Two pins, power and ground from the engine computer.')
    br = ext(hull((0, 0, 17.5), (0, -30, 8)).difference(uni(circ(9.6), circ(3.6, 0, -30))), 2.4, .5, 18).right(); br2 = lathe([(16.5, -22), (18.2, -22), (18.2, 19), (16.5, 19)], .3, 96, a=66).rz(-123).right()
    P.add('Mounting bracket', [(join(br, br2), 'eCoat')], ex=(0, -30, 0), note='One bolt holds the whole valve.')


@part('sparkplugs')
def sparkplugs(P):
    P.view = dict(az=20, el=10, cut='x')
    U = lambda m: m.up()
    th = [(4.6, 0), (5.2, 0)]; n = 21; pit = 26.5 / n
    for i in range(n): th += [(6, .3 + (i + .5) * pit), (5.3, .3 + (i + 1) * pit)]
    sh = lathe(th + [(6, 27), (6, 28.4), (9.4, 28.4), (9.4, 31), (8.2, 32), (8.2, 35.5), (10.6, 35.5), (10.6, 46), (8.4, 47.6), (8.4, 50.6), (7.4, 51.6), (6.3, 51.6), (6.3, 30), (4.9, 26), (4.6, 6)], .15, 72); hx = lathe([(0, 35), (9, 35), (10.4, 36.4), (10.4, 45), (9, 46.4), (0, 46.4)], 0, 72)
    shell = (sh & join(cyl(9.9, 37, -1, 0, 72), ext(hexp(16), 12, .3, 35.4), cyl(9, 8, 46, 0, 72)))
    P.add('Metal shell', U(shell), 'zinc', note='Takes a 16 mm plug socket. Threads into the head by hand first: cross-threading ruins the head.')
    ins = lathe([(1.5, -2.6), (2, -2.6), (3.2, 4), (4.4, 18), (4.6, 24), (6.2, 30), (6.2, 50), (5.9, 53), (5.3, 54), (5.1, 85), (4.6, 87), (2.3, 87), (2.3, 30), (1.5, 24)], .4, 96)
    lab = join(text('SILZKR8E8G', 3.3, .16).rz(90), text('IRIDIUM', 3.3, .16).rz(90).t(-4.6, 0, 0)).warp(lambda v: np.stack([(5.24 + v[:, 2]) * np.sin(v[:, 0] / 5.24), v[:, 1] + 70, (5.24 + v[:, 2]) * np.cos(v[:, 0] / 5.24)], 1))
    P.add('Ceramic insulator', [(U(ins), 'ceramic'), (lab, 'inkBlue')], ex=(0, 48, 0), note='Keeps the high voltage inside. A hairline crack or a dark track down it causes a misfire.')
    P.add('Terminal', U(lathe([(0, 87), (4.4, 87), (4.4, 91), (3.3, 92.4), (3.3, 94), (4.5, 95.6), (4.5, 98), (3.6, 99.6), (0, 99.6)], .5, 48)), 'darkSteel', ex=(0, 84, 0), note='The coil boot clicks onto this.')
    P.add('Resistor and conductor', [(U(cyl(2.2, 22, 44, .2, 32)), 'graphite'), (U(join(cyl(2.2, 22, 66, .2, 32), cyl(1.6, 30, 14, .2, 32))), 'copper')], ex=(34, 30, 0), note='Quiets radio noise from the spark.')
    P.add('Iridium center electrode', U(lathe([(0, -4.6), (.3, -4.6), (.3, -3.4), (1.2, -2.2), (1.3, 14), (0, 14)], .05, 32)), 'chrome', ex=(0, -16, 0), note='A 0.6 mm tip. Fine wire sparks easily and lasts to about 105,000 miles.')
    P.add('Ground electrode', sweep(np.array([(4.9, .6, 0), (5.1, -2.4, 0), (4.8, -4.4, 0), (3.9, -5.9, 0), (2.4, -6.3, 0), (-.9, -6.3, 0)]), rect(2.6, 1.4, .3), up=(0, 0, 1)), 'steel', ex=(0, -30, 0), note='The gap to the center tip is 0.8 mm (0.032 in). It comes set from the factory.')
    P.add('Crush gasket', U(lathe([(6.2, 27), (9.2, 27), (9.2, 28.4), (6.2, 28.4)], .5, 64)), 'steel', ex=(0, -46, 0), note='Seals combustion. It squashes flat when the plug is tightened.')


@part('coils')
def coils(P):
    P.view = dict(az=36, el=20, cut='z')
    s = SDF(.6, 2).ext(poly([(-19, -21), (20, -21), (24, -14), (24, 14), (20, 21), (-19, 21), (-23, 14), (-23, -14)], 4), 0, 22, 1.4, 'y').ext(poly([(-15, -16), (15, -16), (18, 0), (15, 16), (-15, 16)], 3), 21, 26, 1.2, 'y', k=1).cyl((0, 2, 0), (0, -14, 0), 18.5, 16, k=2).cap([(-20, 10, 0), (-36, 10, 0)], 8, k=3).cyl((-36, 2, 0), (-36, 18, 0), 10, k=2)
    s.cut('cyl', (-36, -5, 0), (-36, 30, 0), 5.2, rnd=.1); b, pn = plug(20, 13, 22, 3); b, pn = (m.right().t(22, 11, 0) for m in (b, pn))
    P.add('Coil head', [(join(s.mesh(16000), b), 'blackPlastic'), (pn, 'gold'), (tube(5.1, 3.6, 17, 1.5, .3, 32).up().t(-36, 0, 0), 'brass')], note='Three pins: power, ground and the trigger from the engine computer. One bolt holds it.')
    P.add('Housing tube', lathe([(12.6, -14), (14.8, -14), (14.8, -92), (12.6, -92)], .5, 72).up(), 'glossPlastic', ex=(0, -34, 0), note='Sits down in the plug well.')
    sec = join([lathe([(9.4, z), (11.4, z), (11.4, z + 4.6), (9.4, z + 4.6)], .3, 48) for z in range(-88, -18, 6)])
    P.add('Secondary winding', [(sec.up(), 'enamel')], ex=(46, -34, 0), note='Thousands of turns of hair-thin wire. Heat cracks the insulation here, and the coil misfires when hot.')
    P.add('Primary winding', join([torus(7.2, .5, 40).t(0, 0, -86 + i * 1.06) for i in range(66)]).up(), 'copper', ex=(78, -34, 0), note='A few hundred turns fed with 12 volts.')
    P.add('Iron core', cyl(5.6, 74, -89, .4, 40).up(), 'forged', ex=(108, -34, 0), note='Concentrates the magnetic field.')
    P.add('Rubber boot', lathe([(5, -148), (8.4, -148), (9.4, -146), (9.4, -108), (12, -100), (15.6, -98), (15.6, -88), (12, -88), (12, -94), (5.4, -100)], .8, 72).up(), 'rubber', ex=(0, -84, 0), note='Seals onto the spark plug. A white line down the inside is spark leaking to the head.')
    P.add('Contact spring', helix(3.4, 40, 14, .5, 8).t(0, 0, -138).up(), 'steel', ex=(0, -84, 46), note='Carries the spark to the plug.')
    P.add('Hold-down bolt', bolt(6, 26).up().t(-36, 18.6, 0), 'zinc', ex=(0, 44, 0), note='Small bolt into the valve cover. Snug only.')


@part('enginecover')
def enginecover(P):
    P.view = dict(az=12, el=48, cut='x')
    # traced from his own engine bay photo: wide flat top, front corners cut back, oil cap well at the back left, square dipstick well in the middle
    out = poly([(-262, -118), (-250, -150), (-196, -178), (222, -178), (270, -140), (278, -60), (274, 150), (258, 172), (-196, 172), (-216, 156), (-222, 60), (-252, 20)], 16)
    s = SDF(1.6, 6); s.ext(out, 0, 40, 10, 'y').ext(poly([(-246, -110), (-236, -138), (-190, -160), (216, -160), (252, -130), (258, -56), (254, 140), (242, 156), (-184, 156), (-200, 142), (-206, 52), (-236, 14)], 16), 30, 58, 12, 'y', k=8)
    for x0, x1 in ((-150, -128), (190, 204)): s.cut('cap', [(x0, 61, 190), (x1, 61, -30), (x1 - 6, 61, -190)], 3.4, k=4)  # styling lines front to back
    s.cut('cap', [(-190, 61, -146), (240, 61, -146)], 2.6, k=3)
    s.cut('cyl', (-142, 24, -82), (-142, 64, -82), 44, 60, rnd=1, k=7); s.cut('box', (52, 52, 0), (104, 52, 112), 12, k=8)
    s.shell(3); s.cut('box', (0, -10, 0), (800, 26, 600), .1)
    s.cut('cyl', (-142, -20, -82), (-142, 40, -82), 39, rnd=.2); s.cut('box', (52, 10, 0), (84, 60, 92), 10)
    s.rev([(39, 6), (43, 6), (43, 34), (39, 34)], (-142, 0, -82), (0, 1, 0), 1, k=3)
    P.add('Cover', [(s.mesh(90000), 'blackPlastic'), (text('DOHC 16V', 30, 1).up().t(10, 57.6, 112), 'silverTrim')], note='Only trim and noise control. Pull it straight up: there are no bolts. The round well is for the oil cap, the square one for the dipstick.')
    pts = [(-200, 120), (214, 126), (226, -120), (-40, -140)]
    P.add('Rubber grommets (4)', at(lathe([(5, 0), (10, 0), (10, 4), (7.4, 5), (7.4, 9), (11.5, 10), (11.5, 16), (5, 16)], .6, 40).up(), [(x, 8, z) for x, z in pts]), 'rubber', ex=(0, -56, 0), note='Grip the ball studs. When they harden, the cover rattles.')
    P.add('Ball studs (4)', at(lathe([(0, -26), (4.4, -26), (4.4, -6), (9, -6), (9, -3), (3.6, -2), (3.6, 6), (5.6, 9), (5.6, 11), (3, 14), (0, 14)], .4, 32).up(), [(x, 6, z) for x, z in pts]), 'zinc', ex=(0, -112, 0), note='Screwed into the valve cover and intake manifold.')
    P.add('Foam pad', ext(poly([(-120, 130), (200, 130), (214, 40), (200, -120), (-70, -120), (-80, 20)], 18).difference(rect(108, 116, 12, 52, 0)), 14, 2).up().t(0, 20, 0), 'foam', ex=(0, -170, 0), note='Quiets injector and valve tick.')


@part('harness')
def harness(P):
    P.view = dict(az=16, el=38, nocut=True)
    trunk = spline([(-230, 10, 10), (-150, 26, 0), (-60, 30, -6), (40, 30, -4), (130, 26, 6), (210, 6, 30), (270, -30, 40)], 140)
    rib = 10 + .9 * np.sign(np.sin(np.arange(len(trunk)) * 1.9)); P.add('Main loom', sweep(trunk, rib, 24), 'loom', note='Split plastic tube that protects the wires. Mice love the wires inside; look for chewed spots.')
    coilp = []; injp = []; wires = {'wireRed': [], 'wireBlue': [], 'wireYellow': [], 'wireBlack': []}; ks = list(wires)
    def branch(p0, p1, p2, end, n, tgt, w=18, h=12, rot=None):
        b, _ = socket(w, h, 24, n); b = rot(b) if rot else b.down(); tgt.append(b.t(*end)); P0 = np.array([p0, p1, p2, end], float)
        for i in range(n): d = (i - (n - 1) / 2) * 2.6; wires[ks[(i + len(tgt)) % 4]].append(sweep(spline(P0 + np.array([d, 0, 0]) * np.array([[.2], [.6], [1], [1]]), 30), 1.05, 7))
        return sweep(spline(P0[:3], 24), 4.6, 12)
    lo = []
    for i, x in enumerate((-150, -62, 26, 114)): lo.append(branch((x, 28, -4), (x + 6, 40, -34), (x + 14, 38, -58), (x + 16, 16, -72), 3, coilp, 20, 13)); lo.append(branch((x + 30, 28, 0), (x + 34, 24, 34), (x + 38, 4, 56), (x + 38, -20, 62), 2, injp, 16, 12))
    sen = []; lo.append(branch((-226, 10, 10), (-262, -6, 6), (-286, -40, 0), (-290, -74, 0), 3, sen, 20, 13)); lo.append(branch((-200, 18, 6), (-226, 6, 46), (-236, -26, 66), (-238, -58, 70), 2, sen, 16, 12)); lo.append(branch((200, 8, 28), (214, 0, 70), (210, -26, 96), (208, -56, 100), 5, sen, 26, 14))
    P.add('Branch tubes', join(lo), 'loom', ex=(0, -30, 0), note='Each branch leaves the loom right where its part sits.')
    P.add('Coil connectors (4)', join(coilp), 'greyPlastic', ex=(0, 10, -60), note='Press the tab, then pull the plug body. Never pull on the wires.')
    P.add('Injector connectors (4)', join(injp), 'blackPlastic', ex=(0, -20, 60), note='Two wires each: steady power and a pulsed ground.')
    P.add('Sensor connectors', join(sen), 'darkGrey', ex=(0, -70, 0), note='Cam sensors, oil control valves and the throttle body.')
    for k, c in (('wireRed', 'Power wires'), ('wireBlue', 'Signal wires'), ('wireYellow', 'Trigger wires'), ('wireBlack', 'Ground wires')): P.add(c, join(wires[k]), k, note={'wireRed': 'Battery or ignition voltage.', 'wireBlue': 'Sensor readings going back to the computer.', 'wireYellow': 'Pulses from the computer to coils and injectors.', 'wireBlack': 'Grounds. A corroded one causes strange problems in several places at once.'}[k])
    P.add('Tape wraps', join([sweep(trunk[i:i + 7], 11.8, 24) for i in (12, 32, 58, 84, 108)]), 'tape', ex=(0, 36, 0), note='Cloth tape at every branch.')
    P.add('Mounting clips', join([join(box(16, 26, 8, 3), lathe([(0, 0), (3, 0), (3, 8), (6, 9), (1.5, 18), (0, 18)], .3, 20).up().rx(180).t(0, -13, 0)).t(x, y - 8, z) for x, y, z in trunk[[22, 48, 72, 98]]]), 'natural', ex=(0, -56, 0), note='Push-in clips. Squeeze the barbs from behind to release.')
    b = join(box(70, 36, 40, 6), box(80, 14, 46, 4).t(0, 8, 0)); P.add('Main engine connector', b.rz(-28).t(292, -46, 46), 'greyPlastic', ex=(50, -10, 0), note='Joins the engine harness to the car. Lift the lever fully before pulling.')
