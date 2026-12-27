"""Brakes, suspension, steering, axles, wheels, fuel tank and lines."""
from kit import *
from reg import part


def brake(P, F):
    """One corner, outboard toward +z. Rotor centre at the origin."""
    P.view = dict(az=34, el=18, cut='x'); R = 140 if F else 131; T = 13 if F else 5; hub = 33.6
    hz = 40 if F else 44; hat = 73 if F else 72
    hr = [(hub, hz - 6), (hat - 4, hz - 6), (hat - 7, hz - 9), (hat - 7, T + 1)]
    fn = None
    out = lathe([(hub, hz), (hat - 3, hz), (hat, hz - 3), (hat, T), (hat - 8, T), (hat - 8, hz - 7), (hub, hz - 7)], 1.4, 128) - ext(uni(ringn(circ(6.6), 5, 57.15, 90), ringn(circ(4.2), 2, 57.15, 54)), 40, 0, hz - 20)
    if F:
        ring = lambda a, b: lathe([(74, a), (R, a), (R, b), (74, b)], .6, 160); vn = polar(ext(sg.LineString([(80, 0), (104, 3), (R - 2, 12)]).buffer(2.4, cap_style=2), 12, 0, -6), 40)
        rot = [(join(lathe([(74, 5.6), (R, 5.6), (R, 12), (74, 12)], .4, 160), lathe([(80, -12), (R, -12), (R, -5.6), (80, -5.6)], .4, 160), vn), 'castIron'), (join(tube(R - 1.5, 85, .8, 12, .2, 160), tube(R - 1.5, 85, .8, -12.8, .2, 160)), 'machined')]
    else: rot = [(lathe([(66, 4.2), (R, 4.2), (R, -4.2), (66, -4.2)], .6, 160), 'castIron'), (join(tube(R - 1.5, 88, .8, 4.2, .2, 160), tube(R - 1.5, 88, .8, -5, .2, 160)), 'machined')]
    P.add('Rotor', [(out, 'castIron')] + rot, ex=(0, 0, 30), note=('Vented: the vanes between the two faces pump cooling air.' if F else 'Solid disc, smaller than the front.') + ' Deep grooves, blue heat spots or a pulsing pedal mean it is done. The minimum thickness is stamped on it.')
    k = 1 if F else .88; cy = R - 34; pz = T + (10 if F else 9)
    pad = soft(poly([(-62 * k, cy + 22), (-66 * k, cy - 4), (-54 * k, cy - 28), (54 * k, cy - 28), (66 * k, cy - 4), (62 * k, cy + 22)], 6), 3); pad = pad
    lin = soft(pad.buffer(-5).difference(rect(3.4, 90, 0, 0, cy)), 0); pl = uni(pad, rect(150 * k, 13, 3, 0, cy + 2))
    for s, nm, e in ((1, 'Outer', 84), (-1, 'Inner', -34)):
        f = lambda m: m if s > 0 else m.ry(180)
        P.add(f'{nm} pad', [(f(ext(lin, pz - T - .4, 1.2, T + .8)), 'friction'), (f(ext(pl, 5.4, .7, pz + .4)), 'blackPaint'), (f(ext(pad.buffer(-6), 1, .2, pz + 5.8)), 'stainless')] + ([(f(ext(rect(6, 26, 1), 1.4, .3)).t(-58 * k * s, cy - 14, 0).t(0, 0, s * (T + 6)), 'stainless')] if s < 0 else []), ex=(0, 0, e), note='Friction block glued to a steel plate. New is about 10 mm; replace under about 3 mm.' + (' The small steel tab is the squealer: it touches the rotor when the pad is worn.' if s < 0 else ''))
    s = SDF(1.1, 6); by = cy; zb = -pz - 6
    s.cyl((0, by, zb - (46 if F else 60)), (0, by, zb - 2), 35 if F else 27, rnd=4).box((0, R + 15, (zb + pz) / 2 - 2), (128 * k, 19, abs(zb) + pz + 38), 7, k=10)
    for sx in (-1, 1): s.box((sx * 34 * k, by + 14, pz + 14), (42 * k, 76, 15), 6, k=8).cap([(sx * 24, by, zb - 22), (sx * 86 * k, by + 6, zb - 14)], [13, 10], k=8).cyl((sx * 86 * k, by + 6, zb - 22), (sx * 86 * k, by + 6, zb - 6), 12, k=5)
    s.cap([(0, by + 24, zb - 26), (0, R + 14, zb - 6)], 14, k=8).cyl((-22, by + 20, zb - 34), (-34, by + 44, zb - 34), 8, k=4)
    s.cut('cyl', (0, 0, -T - 3), (0, 0, T + 3), R + 5, rnd=1).cut('box', (0, by - 6, 0), (140 * k, 62, 2 * pz + 13), 3).cut('box', (0, R + 16, 0), (44 * k, 40, 2 * pz - 4), 6, k=2).cut('cyl', (0, by, zb - (38 if F else 40)), (0, by, 0), 27.4 if F else 19.4, rnd=.3).cut('box', (0, by - 22, pz + 14), (24, 60, 40), 8)
    for sx in (-1, 1): s.cut('cyl', (sx * 86 * k, by + 6, zb - 60), (sx * 86 * k, by + 6, zb + 20), 4.6, rnd=.1)
    P.add('Caliper', s.mesh(60000), 'castAluDark', ex=(0, 110, 0), note='Squeezes both pads on the rotor. It floats: the piston pushes one pad and pulls the other.')
    rp = 27 if F else 19; P.add('Piston', lathe([(0, zb - (30 if F else 34)), (rp, zb - (30 if F else 34)), (rp, zb - 5), (rp - 2, zb - 4), (rp - 2, zb), (rp - 5, zb), (rp - 5, zb - 24), (0, zb - 24)], 1, 96).t(0, by, 0), 'chrome', ex=(0, 110, 70), note=('Press it back in with a C-clamp for new pads.' if F else 'This one screws in: turn it clockwise with a wind-back tool while pushing. A clamp will break it.') )
    P.add('Piston seal and dust boot', [(torus(rp + .6, 1.7, 80).t(0, by, zb - 20), 'silicone'), (lathe([(rp, zb - 5), (rp + 5, zb - 5), (rp + 6, zb - 2), (rp + 1, zb + .4), (rp, zb - 1)], .6, 80).t(0, by, 0), 'rubber')], ex=(0, 110, 110), note='The square seal flexes to pull the piston back a hair when you let go of the pedal. A torn boot lets rust in and the caliper sticks.')
    b = SDF(1.1, 5); q = R + 9
    for sx in (-1, 1):
        x = sx * 88 * k; yb = math.sqrt(max(0, q * q - x * x)) + 4; b.cap([(x, yb, -pz - 12), (x, yb, pz + 10)], 10, k=4).cap([(x, yb, -pz - 12), (sx * 84 * k, by - 18, -pz - 14), (sx * 66 * k, by - 58, -pz - 18)], [11, 10, 12], k=5).cyl((sx * 66 * k, by - 58, -pz - 28), (sx * 66 * k, by - 58, -pz - 8), 13, k=4).cap([(x, yb, pz + 10), (sx * 78 * k, by - 30, pz + 13)], [10, 7], k=4).box((sx * 78 * k, by + 4, -pz), (12, 36, 14), 2, k=3).box((sx * 78 * k, by + 4, pz), (12, 36, 14), 2, k=3)
    b.cap([(-78 * k, by - 32, pz + 13), (78 * k, by - 32, pz + 13)], 7, k=4).cap([(-66 * k, by - 44, -pz - 16), (66 * k, by - 44, -pz - 16)], 8, k=6); b.cut('cyl', (0, 0, -T - 2.6), (0, 0, T + 2.6), R + 3.4, rnd=.5)
    for sx in (-1, 1): b.cut('cyl', (sx * 66 * k, by - 58, -90), (sx * 66 * k, by - 58, 0), 6, rnd=.1)
    P.add('Bracket', b.mesh(40000), 'castIron', ex=((0, -70, -60)), note='Bolted solidly to the ' + ('knuckle' if F else 'rear axle') + '. The pads slide in its notches: clean and lightly grease them.')
    P.add('Slide pins and boots', [(join([cyl(5.4, 44, -22, 1, 32).t(sx * 86 * k, by + 6, zb + 16) for sx in (-1, 1)]), 'chrome'), (join([bellows(8.6, 8.6, 20, 3, 2, 1.4, 4).t(sx * 86 * k, by + 6, zb - 5) for sx in (-1, 1)]), 'rubber'), (join([bolt(8, 14, 'flange').back().t(sx * 86 * k, by + 6, zb - 23) for sx in (-1, 1)]), 'zinc')], ex=(0, 60, -120), note='Must slide by hand. A seized pin wears one pad to metal while the other looks new.')
    P.add('Pad clips', join([join(ext(poly([(0, 0), (18, 0), (18, 2), (2, 2), (2, 30), (18, 30), (18, 32), (0, 32)]), 16, .2, -8)).s(sx, 1, 1).t(sx * 60 * k + sx * 12 * k, by - 12, zz) for sx in (-1, 1) for zz in (-pz - 2, pz + 2)]), 'stainless', ex=(0, -40, 120), note='Springy steel that stops rattles. New ones come with good pads.')
    P.add('Bleeder and hose fitting', [(join(thread(8, 12, 0, 1.25), hexhead(9, 7, 12), cyl(3, 9, 18, .6, 20)).aim((-32, by + 40, zb - 34), (-52, by + 80, zb - 34)), 'zinc'), (cyl(6, 14, 0, 2, 24).aim((-44, by + 64, zb - 34), (-52, by + 80, zb - 34)), 'rubber'), (join(cyl(10, 12, 0, 1.6, 40), hexhead(14, 7, 12)).back().t(22, by - 4, zb - (44 if F else 58)), 'zinc'), (sweep(spline([(22, by - 4, zb - (50 if F else 64)), (60, by + 10, zb - 66), (110, by + 60, zb - 70), (130, by + 130, zb - 60)], 50), 5.6, 20), 'rubber')], ex=(0, 110, -90), note='Bleed air out here. Old hoses crack where they bend.')
    if not F:
        P.add('Parking brake lever', [(join(ext(soft(uni(circ(15), hull((0, 0, 11), (54, 30, 11))), 6).difference(uni(circ(5), circ(5, 54, 30))), 5, 1).t(0, by, zb - 68), cyl(10, 14, zb - 72, 1, 32).t(0, by, 0)), 'zinc'), (helix(15, 14, 3, 1.6).t(0, by, zb - 86), 'zinc')], ex=(0, 110, -140), note='The handbrake cable pulls this and winds the piston out. A stuck one drags and cooks the wheel.')
    sh = circ(R + 6, n=128).difference(uni(circ(46), rect(170 * k, 120, 14, 0, R - 6))); P.add('Dust shield', join(ext(soft(sh, 4), 1.6, .4, -T - 24), tube(R + 6, R + 4, 8, -T - 24, .5, 128) - box(178 * k, 130, 60, 14, 0, R - 2, -T - 20)), 'galv', ex=(0, 0, -150), note='Thin splash guard. If it is bent it scrapes the rotor and squeals: just bend it back.')


@part('brakesF')
def brakesF(P): brake(P, True)
@part('brakesR')
def brakesR(P): brake(P, False)


@part('struts')
def struts(P):
    P.view = dict(az=-24, el=12, cut='x')
    U = lambda m: m.up()
    tb = tube(26, 23.6, 250, -300, 1, 72); br = SDF(1, 3)
    for sx in (-1, 1): br.box((sx * 17, -262, 34), (5, 116, 62), 2, k=2)
    br.box((0, -262, 4), (52, 116, 10), 3, k=6).cut('cyl', (0, -320, 0), (0, -200, 0), 24, rnd=.1)
    for y in (-296, -238): br.cut('cyl', (-40, y, 44), (40, y, 44), 7, rnd=.1)
    P.add('Strut body', [(join(U(tb), U(lathe([(0, -300), (24, -300), (24, -296), (0, -296)], .5, 64)), br.mesh(14000)), 'blackPaint'), (join(ext(soft(uni(circ(12), rect(24, 30, 3, 0, -14)), 2).difference(circ(5.4)), 5, 1).ry(90).t(24, -110, 0).rx(0), ext(rect(30, 26, 4).difference(circ(5, 0, 2)), 4, .8).t(0, -180, 26)), 'eCoat')], note='Bolts to the steering knuckle at the bottom. Oil running down it means the shock is finished.')
    st = SDF(1.2, 4).cyl((0, -46, 0), (0, -28, 0), 62, 78, rnd=4).cut('cyl', (0, -40, 0), (0, 0, 0), 58, 76, rnd=2).cyl((0, -58, 0), (0, -30, 0), 32, k=8).cut('cyl', (0, -80, 0), (0, 20, 0), 26, rnd=.1).cut('cap', [(40, -60, 30), (40, 0, 30)], 9).mesh(20000); P.add('Lower spring seat', st, 'blackPaint', ex=(0, -30, 60), note='Rust can eat this through and drop the spring onto the tire.')
    P.add('Coil spring', U(helix(66, 268, 5.6, 6.6, 14, 34, .8, 60).t(0, 0, -36)), 'springBlack', ex=(0, 60, 0), note='Holds the car up. Under huge load: never take the top nut off without a spring compressor.')
    P.add('Damper rod', U(join(cyl(11, 330, -112, .6, 48), thread(12, 26, 218, 1.25, 28))), 'chrome', ex=(130, 0, 0), note='Must be mirror smooth or it cuts the seal.')
    P.add('Piston and valves', [(U(lathe([(6, -130), (15.4, -130), (15.4, -112), (6, -112)], .8, 56) - polar(cyl(1.8, 40, -140, 0, 12), 6, 11)), 'steel'), (U(tube(15.8, 14.6, 12, -127, .4, 56)), 'cageBrown'), (U(nut(12, 8).t(0, 0, -139)), 'zinc')], ex=(130, -60, 0), note='Oil is forced through tiny holes: that is what stops the bouncing.')
    P.add('Inner tube', U(tube(17.6, 16, 176, -290, .3, 56)), 'galv', ex=(-120, -60, 0), note=''); P.add('Oil', U(cyl(15.6, 150, -288, .4, 48)), 'brakeFluid', ex=(-190, -60, 0), note='')
    P.add('Dust boot', U(bellows(27, 25, 190, 11, 6, 1.6, 10).t(0, 0, 10)), 'rubber', ex=(0, 60, 130), note='Keeps grit off the rod.')
    P.add('Bump stop', U(lathe([(11.6, 130), (22, 130), (19, 146), (23, 156), (19, 168), (24, 180), (24, 206), (11.6, 206)], 3, 56)), 'foam', ex=(130, 60, 0), note='Foam cushion for big hits.')
    P.add('Upper spring seat and bearing', [(U(lathe([(24, 226), (68, 226), (74, 220), (76, 226), (70, 236), (30, 240), (24, 238)], 1.6, 96)), 'blackPlastic'), (join([ball(3, 14).t(46 * cos(a), 243, 46 * sin(a)) for a in range(0, 360, 15)]), 'chrome'), (U(tube(54, 38, 3, 245, .8, 80)), 'steel')], ex=(0, 100, 0), note='Lets the spring turn with the steering. A worn one twangs or clunks when you turn the wheel parked.')
    m = SDF(1.1, 6).ext(soft(uni(circ(60), ringn(circ(16), 3, 58, 30)), 14), 248, 256, 2, 'y').cyl((0, 250, 0), (0, 280, 0), 40, 30, rnd=4, k=10).cut('cyl', (0, 240, 0), (0, 272, 0), 32, 22, rnd=1).cut('cyl', (0, 240, 0), (0, 300, 0), 14, rnd=.1); P.add('Strut mount', [(m.mesh(24000), 'blackPaint'), (U(lathe([(12.4, 246), (30, 248), (21, 271), (13.6, 278), (12.4, 278)], 2, 64)), 'rubber'), (join([thread(10, 26, 0, 1.25).up().t(58 * cos(a), 255, 58 * sin(a)) for a in (30, 150, 270)]), 'zinc')], ex=(0, 150, 0), note='Rubber and steel plate that bolts under the hood edge. Clunks over bumps when the rubber tears.')
    P.add('Top nuts', U(join(nut(12, 11, True, 19).t(0, 0, 232 + 14), [nut(10, 8, True, 14).t(58 * cos(a), -58 * sin(a), 258) for a in (30, 150, 270)])), 'zinc', ex=(0, 200, 0), note='Three small nuts free the strut. Leave the big center nut alone.')


@part('swayBar')
def swayBar(P):
    P.view = dict(az=-24, el=30, nocut=True)
    p = bend([(-500, 6, 170), (-486, 0, 120), (-430, 0, 20), (-300, 0, 0), (-250, 16, -20), (0, 20, -26), (250, 16, -20), (300, 0, 0), (430, 0, 20), (486, 0, 120), (500, 6, 170)], 60); P.add('Bar', [(sweep(p, 11, 28), 'eCoat'), (join([ext(soft(hull((0, 0, 17), (0, -24, 10)), 0).difference(circ(5.4)), 8, 2, -4).ry(90).t(sx * 501, 8, 184) for sx in (-1, 1)]), 'eCoat')], note='A spring steel bar. In a turn it twists and lifts the inside wheel to keep the car flat.')
    bu = SDF(.9, 3).box((0, 0, 0), (44, 40, 36), 10).box((0, -12, 0), (44, 20, 46), 4, k=3).cut('cyl', (-40, 0, 0), (40, 0, 0), 11, rnd=.1).cut('box', (0, 0, 20), (60, 1.6, 40), .1).mesh(9000); P.add('Rubber bushings (2)', join(bu.t(-276, 8, -10), bu.t(276, 8, -10)), 'rubber', ex=(0, 0, 60), note='Slit so they slip on. Dry ones creak over speed bumps.')
    c = SDF(.9, 3).box((0, 4, 0), (40, 44, 44), 13).cut('box', (0, -2, 0), (60, 44, 37), 10).cut('box', (0, -40, 0), (80, 60, 100), .1).mesh(4000); ear = ext(uni(rect(40, 26, 4, 0, 32), rect(40, 26, 4, 0, -32)).difference(uni(circ(5.4, 0, 34), circ(5.4, 0, -34))), 4, .8).up().t(0, -12, 0); P.add('Clamps', join([join(c, ear).t(x, 8, -10) for x in (-276, 276)]), 'zinc', ex=(0, 50, 60), note='Two bolts each into the subframe.')
    P.add('Clamp bolts', join([bolt(10, 34).up().t(x, 0, -10 + z) for x in (-276, 276) for z in (-34, 34)]), 'zinc', ex=(0, 100, 60), note='')
    def link(sx):
        x = sx * 516; rod = cyl(5.4, 230, 0, .4, 24).up().t(x, 14, 190); hs = [lathe([(0, -10), (15, -10), (17, -6), (17, 8), (13, 12), (0, 12)], 2, 48).right() if sx > 0 else lathe([(0, -10), (15, -10), (17, -6), (17, 8), (13, 12), (0, 12)], 2, 48).left()]; h = hs[0]; d = 1 if sx < 0 else -1
        bt = lambda y: (lathe([(6.4, 0), (15, 0), (16, 4), (13, 9), (9, 13), (6.4, 15)], 1.4, 40).ry(90 * d)).t(x + d * 10, y, 190); sd = lambda y: join(cyl(6, 14, 0, .4, 24), thread(10, 20, 14, 1.25)).ry(90 * d).t(x + d * 16, y, 190); return join(rod, h.t(x, 10, 190), h.t(x, 248, 190)), join(bt(10), bt(248)), join(sd(10), sd(248)), join([nut(10, 8, True, 14).ry(90 * d).t(x + d * 36, y, 190) for y in (10, 248)])
    L, Rr = link(-1), link(1); P.add('End links (2)', [(join(L[0], Rr[0]), 'eCoat'), (join(L[2], Rr[2]), 'zinc')], ex=(0, 60, 90), note='Short rods with a ball joint at each end, joining the bar to the struts. The usual cause of a rattle over small bumps. Cheap.')
    P.add('Ball joint boots', join(L[1], Rr[1]), 'rubber', ex=(0, 60, 130), note='Once torn, the joint dries out and starts to knock.'); P.add('Nuts', join(L[3], Rr[3]), 'zinc', ex=(0, 60, 170), note='Hold the stud with a hex key while turning the nut.')


@part('controlArms')
def controlArms(P):
    P.view = dict(az=24, el=40, cut='y')
    # left arm seen from above: ball joint outboard (+x), front bushing at top left, rear bushing at the bottom
    pl = [(150, 6), (120, 42), (40, 62), (-60, 66), (-130, 84), (-140, 44), (-70, 14), (-40, -40), (-66, -150), (-60, -196), (-10, -206), (16, -176), (12, -90), (60, -30), (130, -22)]
    o = poly(pl, 22); s = SDF(1.3, 6).ext(o, -17, 17, 6, 'z').cut('ext', o.buffer(-11), 3, 40, 5, 'z', k=3).cut('ext', o.buffer(-11), -40, -13, 5, 'z', k=3)
    s.box((-10, 38, 8), (120, 5, 20), 2, k=4).cyl((-10, 10, -13), (-10, 10, 16), 17, k=5).cut('cyl', (-10, 10, -30), (-10, 10, 30), 11, rnd=.1).cut('cyl', (70, 14, -30), (70, 14, 30), 10, rnd=.1).cut('cyl', (-22, -96, -30), (-22, -96, 30), 9, rnd=.1)
    s.cyl((-136, 64, 0), (-136, 64, 0.1), 1).cap([(-110, 64, 0), (-134, 64, 0)], 16, k=8); f = lambda m: m.up()
    s.cyl((-34, -186, -20), (-34, -186, 20), 37, k=5).cut('cyl', (-34, -186, -50), (-34, -186, 50), 33, rnd=.1); s.cyl((-138, 34, 0), (-138, 94, 0), 23, rnd=1, k=5).cut('cyl', (-138, 0, 0), (-138, 130, 0), 20, rnd=.1)
    P.add('Pressed steel arm', f(s.mesh(70000)), 'eCoat', note='Two stampings welded together. Holds the bottom of the wheel in place. Look for rust and bends after a pothole hit.')
    P.add('Front bushing', [(f(join(tube(19.8, 9, 56, -28, 2, 56)).rx(90).t(-138, 64, 0)), 'rubber'), (f(tube(9, 6, 66, -33, .6, 40).rx(90).t(-138, 64, 0)), 'steel')], ex=(-70, 0, 0), note='')
    rb = SDF(1, 5).cyl((0, 0, -22), (0, 0, 22), 32.8, rnd=3).cut('rev', [(18, 6), (28, 6), (28, 40), (18, 40)], (0, 0, 0), (0, 0, 1), 2, k=3).cut('rev', [(18, -40), (28, -40), (28, -8), (18, -8)], (0, 0, 0), (0, 0, 1), 2, k=3).cut('cyl', (0, 0, -40), (0, 0, 40), 11.6, rnd=.1).mesh(12000); P.add('Rear bushing', [(f(rb.t(-34, -186, 0)), 'rubber'), (f(tube(11.6, 7, 60, -30, .8, 48).t(-34, -186, 0)), 'steel')], ex=(0, 70, 60), note='Big soft one. When it cracks, the car clunks as you brake and wanders on the highway.')
    bj = SDF(.9, 4).ext(uni(hull((186, 0, 24), (128, 26, 15), (128, -18, 15))), -8, 8, 2.4, 'z').cyl((186, 0, -16), (186, 0, 16), 25, rnd=3, k=6)
    for y in (26, -18): bj.cyl((130, y, -12), (130, y, 12), 14, k=3).cut('cyl', (130, y, -40), (130, y, 40), 5.4, rnd=.1)
    bj.cut('ball', (186, 0, 2), 16.4).cut('cyl', (186, 0, 4), (186, 0, 40), 13, 16, rnd=.1); P.add('Ball joint housing', f(bj.mesh(24000)), 'castAlu', ex=(60, 0, 0), note='Lets the wheel steer and move up and down at once.')
    P.add('Ball stud', [(f(ball(15.6, 40).t(186, 0, 2)), 'chrome'), (f(join(lathe([(0, 10), (9, 12), (10, 26), (8.4, 58), (0, 58)], 1, 40), thread(12, 20, 57, 1.25)).t(186, 0, 0)), 'zinc')], ex=(60, 60, 0), note='Play here feels like a clunk over bumps. If it pulls apart the wheel folds under: replace it as soon as it is loose.')
    P.add('Rubber boot', f(lathe([(23, 14), (25.6, 15), (24, 24), (15, 34), (10.4, 38), (9.4, 36), (13, 31), (21, 22)], 1.6, 56).t(186, 0, 0)), 'rubber', ex=(60, 100, 0), note='Full of grease. Torn means the joint is next.'); P.add('Castle nut and bolts', f(join(nut(12, 12, False, 19).t(186, 0, 59), [join(bolt(10, 34).t(130, y, 12)) for y in (26, -18)])), 'zinc', ex=(60, 150, 0), note='')


@part('subframe')
def subframe(P):
    P.view = dict(az=20, el=48, nocut=False, cut='y')
    # seen from above like the real part: rear cross member on top, front frame below. polygon (x, -z)
    m = poly([(-430, 230), (-360, 190), (-200, 205), (200, 205), (360, 190), (430, 230), (440, 170), (380, 120), (340, 60), (330, -20), (250, -10), (140, 30), (0, 44), (-140, 30), (-250, -10), (-330, -20), (-340, 60), (-380, 120), (-440, 170)], 22)
    s = SDF(2, 8).ext(m, -34, 28, 12, 'y'); s.cut('ext', ell(62, 34, -170, 118), -60, 60, 8, 'y', k=10).cut('ext', uni(strip([(60, 130), (150, 130), (220, 110), (240, 60)], 52)), -60, 60, 8, 'y', k=10).box((0, 34, -44), (70, 16, 50), 6, k=6)
    for sx in (-1, 1): s.cap([(sx * 410, 0, -200), (sx * 380, 10, -130), (sx * 330, 0, -10)], 34, k=14).cyl((sx * 418, -40, -196), (sx * 418, 44, -196), 26, k=8).cyl((sx * 334, -40, 0), (sx * 334, 40, 0), 30, k=8)
    s.shell(3.4); hp = [(sx * 418, -196) for sx in (-1, 1)] + [(sx * 334, 0) for sx in (-1, 1)] + [(-300, -110), (300, -110), (-300, -60), (300, -60), (-250, -160), (250, -160), (-60, -180), (60, -180), (0, -44), (-90, -60)]
    for i, (x, z) in enumerate(hp): s.cut('cyl', (x, -80, z), (x, 90, z), 11 if i < 4 else 7, rnd=.1)
    for x in range(-160, 200, 40): s.cut('cyl', (x, 0, -190), (x, 90, -190), 6, rnd=.1)
    P.add('Main cross member', s.mesh(110000), 'eCoat', note='Two pressings welded into a box. Carries the control arms, steering rack and roll-stopper mount.')
    side = lambda sx: (SDF(1.8, 6).cap(spline([(sx * 334, 0, 6), (sx * 340, -4, 60), (sx * 322, -10, 180), (sx * 326, -14, 300), (sx * 350, -14, 372)], 30), 27, k=4).box((sx * 344, -14, 372), (92, 34, 76), 10, k=12).keep('box', (0, -6, 0), (900, 44, 1200), 8, k=6).shell(3).cut('cyl', (sx * 350, -60, 372), (sx * 350, 60, 372), 12, rnd=.1).cut('cyl', (sx * 324, 0, 130), (sx * 324, 60, 130), 8, rnd=.1).cut('cyl', (sx * 322, 0, 230), (sx * 322, 60, 230), 8, rnd=.1).mesh(22000))
    P.add('Side rails', join(side(-1), side(1)), 'eCoat', ex=(0, 0, 90), note='Run forward to the radiator support.')
    P.add('Front cross bar', SDF(1.8, 6).cap(spline([(-330, -14, 384), (-160, -20, 396), (0, -22, 398), (160, -20, 396), (330, -14, 384)], 30), 25).keep('box', (0, -20, 390), (900, 36, 90), 8, k=6).shell(3).cut('cyl', (-120, -20, 380), (-120, 60, 396), 7, rnd=.1).cut('cyl', (120, -20, 380), (120, 60, 396), 7, rnd=.1).mesh(18000), 'eCoat', ex=(0, 0, 170), note='')
    P.add('Bushings', [(join([lathe([(13, -36), (26, -36), (26, -30), (22, -28), (22, 26), (13, 26)], 1.6, 48).up().t(sx * 418, 10, -196) for sx in (-1, 1)]), 'rubber'), (join([tube(13, 7, 70, -38, .6, 40).up().t(sx * 418, 10, -196) for sx in (-1, 1)]), 'steel')], ex=(0, 80, 0), note='')
    P.add('Mounting bolts', join([bolt(14, 80, 'flange').down().t(x, -46, z) for x, z in ((-418, -196), (418, -196), (-334, 0), (334, 0))] + [bolt(12, 60, 'flange').down().t(x, -36, 372) for x in (-350, 350)]), 'zinc', ex=(0, -110, 0), note='Mark the position before loosening: moving the subframe changes the alignment.')


def balljoint_end(a, b, r=16): pass


@part('steering')
def steering(P):
    P.view = dict(az=-22, el=26, cut='y')
    s = SDF(1.3, 5).cyl((-300, 0, 0), (300, 0, 0), 24, rnd=2).cyl((-306, 0, 0), (-270, 0, 0), 28, k=4).cyl((270, 0, 0), (306, 0, 0), 28, k=4)
    for x in range(-240, 250, 60): s.rev([(20, -3), (26.4, -3), (26.4, 3), (20, 3)], (x, 0, 0), (1, 0, 0), 1, k=3)
    s.cap([(170, 0, 0), (186, 0, -34)], 30, k=10).cyl((176, -40, -34), (206, 66, -34), 27, 25, rnd=2, k=8).cyl((180, 0, 10), (180, 0, 50), 24, rnd=2, k=8)
    for x, y in ((-210, 0), (120, 0)): s.cap([(x, 0, 0), (x, 0, -62)], 16, k=8).cyl((x, -26, -62), (x, 26, -62), 19, k=5).cut('cyl', (x, -50, -62), (x, 50, -62), 8, rnd=.1)
    s.cut('cyl', (-330, 0, 0), (330, 0, 0), 14.6, rnd=.1).cut('cyl', (178, -30, -34), (212, 90, -34), 19, rnd=.1).cut('cyl', (180, 0, 12), (180, 0, 70), 17, rnd=.1)
    P.add('Rack housing', s.mesh(70000), 'castAlu', note='Bolted to the subframe. The assist motor is up on the column, so there is no power steering fluid.')
    rk = cyl(13.4, 690, -345, 1.4, 48).right() - join([box(4.2, 12, 40, .6).rx(0).rz(0).t(x, 0, -15.6).rz(0) for x in np.arange(96, 270, 7)]); P.add('Rack bar', rk, 'machined', ex=(0, 0, 90), note='Slides left and right to steer the wheels. Teeth on the back mesh with the pinion.')
    P.add('Pinion', [(join(gear(9, 2.4, 60, 0, .6, -30), cyl(9, 130, -46, .6, 32), splined(8, 20, 22, 84, .9)).rx(-90).rz(-16).t(192, 14, -34), 'forged')], ex=(0, 130, 0), note='Turned by the steering wheel through the shaft.')
    P.add('Rack preload plug', [(join(cyl(16.4, 16, 14, 1, 48)).t(180, 0, 0), 'cageBrown'), (helix(9, 16, 4, 1.4).t(180, 0, 30), 'springBlack'), (join(cyl(16.6, 8, 44, .6, 48), hexhead(24, 7, 50)).t(180, 0, 0), 'zinc')], ex=(0, 0, 160), note='Spring-loaded pad that keeps the teeth tight together. Wear gives a light rattle over rough roads.')
    P.add('Bellows boots', join(bellows(26, 11, 150, 9, 5, 1.8, 10).right().t(300, 0, 0), bellows(26, 11, 150, 9, 5, 1.8, 10).left().t(-300, 0, 0)), 'rubber', ex=(0, -70, 0), note='Keep water off the rack. Squeeze to check: liquid inside means a leaking or torn boot.')
    P.add('Boot clamps', join(wormclamp(26.6, 7).right().t(306, 0, 0), wormclamp(26.6, 7).left().t(-306, 0, 0), torus(11.6, 1.2, 40).right().t(446, 0, 0), torus(11.6, 1.2, 40).left().t(-446, 0, 0)), 'stainless', ex=(0, -110, 0), note='')
    P.add('Inner tie rods', join([join(lathe([(0, 0), (15, 0), (17, 3), (17, 22), (12, 30), (0, 30)], 1.6, 48), ball(11, 30).t(0, 0, 30), cyl(7.4, 170, 32, .6, 32), thread(14, 70, 200, 1.5)).ry(90 * sx).t(sx * 342, 0, 0) for sx in (-1, 1)]), 'steel', ex=(0, 0, -90), note='Ball joint threaded on the end of the rack.')
    def yoke(): return SDF(1, 4).cyl((0, 0, -26), (0, 0, 8), 15).box((0, 19, 24), (24, 9, 44), 4, k=4).box((0, -19, 24), (24, 9, 44), 4, k=4).cut('cyl', (0, 0, -40), (0, 0, 9), 8.4, rnd=.1).cut('cyl', (0, -40, 36), (0, 40, 36), 6.6, rnd=.1).mesh(5000)
    y1 = yoke(); jt = join(cyl(6.4, 46, -23, .4, 24).up(), cyl(6.4, 46, -23, .4, 24).right(), ball(9, 20)); A = np.array([218, 104, -34.]); B = A + np.array([60, 210, -70.]); P.add('Intermediate shaft', [(join(y1.aim(A, A + (.28, 1, 0)), y1.rz(90).aim(A + (A * 0) + np.array([.28, 1, 0]) * 72, A), sweep(np.array([A + np.array([.28, 1, 0]) * 84, B + (0, 60, 0)]), 11, 24), y1.aim(B + (0, 62, 0), B + (10, 140, -30))), 'forged'), (jt.aim(A + np.array([.28, 1, 0]) * 36, A + np.array([.28, 1, 0]) * 100), 'chrome')], ex=(30, 150, 0), note='Two universal joints link the column to the rack. A dry joint gives a notchy feel or a clunk felt in the wheel.')
    P.add('Mounting bolts', join([bolt(12, 80, 'flange').up().t(x, 27, -62) for x in (-210, 120)]), 'zinc', ex=(0, 90, -40), note='')


@part('mdps')
def mdps(P):
    P.view = dict(az=-32, el=24, cut='z')
    # column axis along z, motor to +x
    s = SDF(1.1, 5).cyl((0, 0, -30), (0, 0, 40), 66, 62, rnd=6).cyl((0, 0, 36), (0, 0, 74), 32, rnd=3, k=8).cyl((0, 0, -60), (0, 0, -26), 30, k=8).cyl((-52, 60, 4), (92, 60, 4), 25, rnd=3, k=8).cyl((88, 60, 4), (100, 60, 4), 46, rnd=2, k=5)
    for a in range(0, 360, 45): s.cap([(62 * cos(a), 62 * sin(a), -26), (59 * cos(a), 59 * sin(a), 34)], 7, k=4)
    for x, y in ((-62, -62), (62, -62)): s.cap([(x * .7, y * .7, 14), (x, y, 14)], 13, k=8).cyl((x, y, -14), (x, y, 40), 15, k=4).cut('cyl', (x, y, -40), (x, y, 70), 6, rnd=.1)
    s.cut('cyl', (0, 0, -20), (0, 0, 30), 57, rnd=1).cut('cyl', (0, 0, -90), (0, 0, 100), 19, rnd=.1).cut('cyl', (-46, 60, 4), (120, 60, 4), 17, rnd=.2)
    P.add('Gear housing', s.mesh(70000), 'castAlu', note='Hangs under the dash on the steering column. Hyundai bulletin 20-ST-003H covers noise from this assembly.')
    n = 44; wh = gear(n, 2.4, 20, 40, .8, -6); P.add('Worm wheel', [(wh, 'natural'), (join(tube(40, 14, 14, -3, 1, 80)), 'steel')], ex=(0, 0, 110), note='Nylon teeth on a steel hub, to stay quiet.')
    t = np.linspace(-1, 1, 260); wm = join(cyl(9.4, 170, -80, .6, 32), sweep(np.stack([11 * np.cos(t * 5 * 2 * pi), 11 * np.sin(t * 5 * 2 * pi), t * 5 * 7.54], 1), 2.9, 8)); P.add('Worm shaft', wm.right().t(6, 60, 4), 'machined', ex=(0, 130, 0), note='Turned by the motor. Wear between worm and wheel gives a knock when you wiggle the wheel.')
    P.add('Flexible coupling', ext(ringn(circ(7), 6, 13).union(circ(14)).difference(circ(5)), 9, 1.6).right().t(92, 60, 4), 'silicone', ex=(40, 130, 0), note='Small rubber star between motor and worm. When it crumbles you hear a click or clunk turning the wheel. A known cheap fix on these cars.')
    P.add('Motor', [(lathe([(0, 0), (42, 0), (45, 3), (45, 92), (41, 97), (0, 97)], 1.6, 96).right().t(101, 60, 4), 'zinc'), (None, 'label'), (cyl(6, 24, -14, .5, 24).right().t(101, 60, 4), 'steel')], ex=(110, 0, 0), note='Helps only as much as you need, using the torque sensor. Dead motor or fuse: heavy steering and a warning light.')
    P.add('Control unit', [(SDF(1, 4).box((150, -10, 6), (96, 44, 84), 6).box((150, 8, 6), (80, 20, 70), 4, k=3).mesh(6000), 'castAlu'), (join([m.back().t(x, -14, -36) for x in (130, 170) for m in (plug(26, 18, 20, 4)[0],)]), 'blackPlastic')], ex=(110, -90, 0), note='')
    P.add('Column shafts', [(join(cyl(18, 150, 60, 1, 56), cyl(12, 40, 206, .8, 40), splined(11, 26, 30, 240, 1)), 'steel'), (join(cyl(14, 40, -80, .6, 40), splined(13, 34, 34, -112, 1.2)), 'machined')], ex=(0, 0, 220), note='The steering wheel bolts to the upper end, the intermediate shaft to the lower.')
    P.add('Torque sensor', [(tube(27, 19.4, 16, 34, 1, 64), 'blackPlastic'), (tube(19.2, 17, 20, 32, .5, 64), 'magnet')], ex=(0, 0, 60), note='Measures how hard you turn the wheel.')
    P.add('Tilt bracket', SDF(1.2, 4).box((0, 52, 150), (120, 5, 90), 2).box((-34, 24, 150), (5, 60, 90), 2, k=3).box((34, 24, 150), (5, 60, 90), 2, k=3).cut('box', (-34, 4, 150), (20, 8, 50), 3).cut('box', (34, 4, 150), (20, 8, 50), 3).cut('cyl', (-46, 30, 130), (-46, 80, 130), 6, rnd=.1).cut('cyl', (46, 30, 130), (46, 80, 130), 6, rnd=.1).mesh(12000), 'eCoat', ex=(0, 110, 60), note='')
    P.add('Wiring', join([sweep(spline([(-40, 10, 44), (-80, 30, 60), (-90, 70, 30), (-60, 100, 0), (40, 108, -10), (120, 40, -50)], 60), 4, 14), box(30, 20, 24, 3).t(-46, 6, 44)]), 'loom', ex=(-70, 40, 0), note='')


@part('tieRods')
def tieRods(P):
    P.view = dict(az=-20, el=24, cut='z')
    pth = spline([(60, 0, 0), (110, 0, 0), (150, -6, 0), (190, -8, 0), (224, 4, 0), (250, 20, 0)], 60)
    s = SDF(.9, 5).cap(pth, np.interp(np.arange(len(pth)), [0, 14, 40, len(pth) - 1], [12, 11, 12, 14])).ext(hexp(22), 0, 40, 1.4, 'x', at=(56, 0, 0), k=3).cyl((262, 26, -16), (262, 26, 14), 23, rnd=3, k=7).cut('cyl', (40, 0, 0), (130, 0, 0), 7, rnd=.1).cut('ball', (262, 26, 0), 15).cut('cyl', (262, 26, 0), (262, 26, 40), 12, 16, rnd=.1); P.add('Outer tie rod end', s.mesh(40000), 'eCoat', note='Curved forging that reaches around to the steering knuckle.')
    P.add('Ball stud', [(ball(14.4, 40).t(262, 26, 0), 'chrome'), (join(lathe([(0, 8), (7.4, 10), (8.4, 24), (6.6, 48), (0, 48)], .8, 40), thread(12, 20, 47, 1.25)).t(262, 26, 0), 'zinc')], ex=(0, 0, 60), note='Tapered stud wedges in the knuckle. Grab the wheel at 3 and 9 o\'clock and rock it: play means this joint.')
    P.add('Boot', lathe([(19, 13), (22, 13), (22, 18), (15, 30), (9, 34), (8, 32), (12.4, 28), (19, 18)], 1.4, 56).t(262, 26, 0), 'rubber', ex=(0, 0, 100), note=''); P.add('Nut', nut(12, 11, False, 19).t(262, 26, 50), 'zinc', ex=(0, 0, 140), note='')
    P.add('Lock nut', nut(14, 10, False, 21).right().t(44, 0, 0), 'zinc', ex=(-40, 0, 0), note='Loosen this first. Count the turns as the end comes off so the new one goes on close to the old alignment.')
    P.add('Inner tie rod', [(join(thread(14, 74, 34, 1.5), cyl(7.6, 200, -165, .6, 40)).right().t(0, 0, 0), 'steel'), (ball(12.4, 40).t(-172, 0, 0), 'chrome')], ex=(-120, 0, 0), note='Hides inside the rack boot.')
    P.add('Inner joint housing', [(lathe([(0, -34), (8, -34), (8, -18), (18, -16), (20, -12), (20, 12), (13, 18), (11, 14), (14, 10), (14, -10), (0, -14)], 1, 56).right().t(-172, 0, 0) & box(80, 34, 60, 1, -172, 0, 0), 'zinc'), (thread(16, 18, -52, 1.5).right().t(-172, 0, 0), 'zinc')], ex=(-200, 0, 0), note='Threads into the end of the rack. Needs a special long socket.')
    P.add('Plastic cup', lathe([(12.6, -11), (13.8, -11), (13.8, 11), (10, 13), (9, 11), (12.6, 7)], .5, 56).right().t(-172, 0, 0), 'whitePlastic', ex=(-160, 0, 50), note='When this wears, you hear a knock on rough roads.')


@part('axles')
def axles(P):
    P.view = dict(az=-24, el=18, cut='z')
    # outer (wheel) end at -x
    o = lathe([(0, -122), (12, -122), (13, -112), (13, -50), (17, -46), (20, -40), (40, -26), (43, -14), (43, 26), (41, 30), (37, 30), (37, -6), (26, -20), (0, -22)], 1.6, 96); gr = None
    R = lambda m: m.right().t(-300, 0, 0)
    bell = o - polar(cyl(8, 60, -10, 7, 24).t(32, 0, 0), 6); P.add('Outer joint housing', [(R(bell), 'castSteel'), (R(join(splined(13.4, 52, 28, -108, 1.2), thread(22, 24, -132, 1.5, 32))), 'machined')], ex=(-70, 0, 0), note='The splined end goes through the wheel hub and is held by the big axle nut.')
    P.add('Inner race', R(join(lathe([(12.6, -10), (22, -10), (25, -4), (25, 4), (22, 10), (12.6, 10)], 1.6, 72)) - polar(ball(8.2, 18).s(1, 1, 1.6).t(30.4, 0, 0), 6)), 'chrome', ex=(-20, -100, 0), note='')
    P.add('Balls (6)', R(polar(ball(7.9, 26).t(31, 0, 0), 6)), 'chrome', ex=(-60, -100, 0), note='Clicking when you turn sharply is these running in worn grooves.')
    P.add('Cage', R(lathe([(28, -13), (32, -13), (35, -6), (35.6, 0), (35, 6), (32, 13), (28, 13), (30.6, 6), (31.4, 0), (30.6, -6)], .8, 96) - polar(box(20, 15, 15, 2).t(33, 0, 0), 6)), 'steel', ex=(-100, -100, 0), note='Holds the balls on the bisecting plane, so the wheel turns smoothly at any angle.')
    P.add('Outer boot', bellows(41, 14, 100, 6, 6, 2, 12).right().t(-276, 0, 0), 'rubber', ex=(0, 90, 0), note='Packed with grease. Grease flung around inside the wheel means it is split: fix it early and the joint survives.')
    P.add('Shaft', [(join(cyl(12.4, 520, -290, .8, 40).right(), splined(12.8, 30, 26, -312, 1).right(), splined(12.8, 34, 26, 210, 1).right()), 'castSteel')], ex=(0, 0, 0), note='Solid steel.')
    P.add('Damper ring', [(join(tube(28, 17, 36, -20, 3, 64)).right().t(-40, 0, 0), 'rubber'), (tube(27, 22, 24, -14, 1, 64).right().t(-40, 0, 0), 'castIron')], ex=(0, -80, 60), note='A rubber-mounted weight that quiets a drone. Not a fault if it can slide a little.')
    tp = uni(ringn(circ(17.4), 3, 26)); hs = ext(soft(uni(circ(40), ringn(circ(24), 3, 24)), 8).difference(uni(tp, circ(22), ringn(rect(20, 32, 3), 3, 16))), 66, 1.6, 0); P.add('Inner joint housing', [(join(hs, lathe([(0, 62), (36, 62), (38, 66), (30, 76), (16, 82), (16, 90), (0, 90)], 1.6, 72)).right().t(222, 0, 0), 'castSteel'), (join(splined(13.4, 46, 26, 90, 1.2), torus(13, 1, 40).t(0, 0, 130)).right().t(222, 0, 0), 'machined')], ex=(110, 0, 0), note='Plugs into the transmission. A snap ring holds it: a firm pry pops it out.')
    P.add('Tripod and rollers', [(join(tube(19, 12.8, 24, -12, 1, 48), polar(cyl(8.6, 34, 0, .6, 32).right(), 3)).right().t(246, 0, 0), 'steel'), (polar(lathe([(8.8, -9), (15, -9), (17, -4), (17, 4), (15, 9), (8.8, 9)], 1.4, 48).right().t(26, 0, 0), 3).right().t(246, 0, 0), 'chrome')], ex=(50, -100, 0), note='Three rollers slide in the housing as the suspension moves. Wear here shakes the car when you accelerate hard.')
    P.add('Inner boot', bellows(38, 14, 92, 5, 5, 2, 12).left().t(236, 0, 0), 'rubber', ex=(0, 90, 0), note='')
    P.add('Boot clamps', join([tube(r + 1, r, 9, -4, .3, 72).right().t(x, 0, 0) for r, x in ((41.2, -271), (14.2, -182), (38.2, 230), (14.2, 150))] + [box(9, 5, 11, 1).t(x, r + 3, 0) for r, x in ((41.2, -271), (14.2, -182), (38.2, 230), (14.2, 150))]), 'stainless', ex=(0, 130, 0), note='Crimped once. New ones come with a boot kit.')
    P.add('Axle nut', join(nut(22, 18, False, 32), tube(20, 11, 3, -3, .5, 48)).left().t(-418, 0, 0), 'zinc', ex=(-120, 0, 0), note='Very tight and staked. Always fit a new one: it also sets the wheel bearing load.')


@part('torsionBeam')
def torsionBeam(P):
    P.view = dict(az=28, el=26, nocut=True)
    # x across the car, front toward -z here (bushings), wheels at the ends, rear toward +z
    v = poly([(-40, 34), (0, -30), (40, 34), (32, 36), (0, -18), (-32, 36)], 5); X = np.linspace(-520, 520, 60); rg = []
    base = np.array(shapely.segmentize(v.exterior, 4).coords)[:-1]
    for x in X: k = 1 + .22 * (abs(x) / 520) ** 6; rg.append([(x, -q[1] * k + 6, q[0] * k) for q in base])
    P.add('Twist beam', skin(rg), 'eCoat', note='A folded steel channel joining both sides. When one wheel hits a bump the beam twists, acting as a spring and an anti-roll bar.')
    arms, pl = [], []
    for sx in (-1, 1):
        a = SDF(1.6, 8).cap(spline([(sx * 560, 34, -330), (sx * 548, 24, -220), (sx * 520, 8, -90), (sx * 540, 0, 40), (sx * 590, 0, 160), (sx * 600, 0, 220)], 40), 33).box((sx * 470, -14, 128), (170, 12, 150), 5, k=8).cyl((sx * 560, 36, -340), (sx * 560, 36, -339), 1).box((sx * 600, 0, 70), (14, 130, 130), 4, k=12).keep('box', (0, 0, 0), (1400, 130, 800), 4)
        a.shell(3.4); a.cyl((sx * (560 - 44), 38, -338), (sx * (560 + 44), 38, -338), 36, rnd=2, k=5).cut('cyl', (sx * 480, 38, -338), (sx * 640, 38, -338), 31, rnd=.1).cut('cyl', (sx * 588, 0, 70), (sx * 700, 0, 70), 34, rnd=.1)
        for dy in (-1, 1):
            for dz in (-1, 1): a.cut('cyl', (sx * 560, dy * 46, 70 + dz * 46), (sx * 700, dy * 46, 70 + dz * 46), 6, rnd=.1)
        a.cyl((sx * 600, -8, 236), (sx * 600 + sx * 10, -8, 236), 1); arms.append(a.mesh(34000))
    P.add('Trailing arms', join(arms), 'eCoat', note='The square plates with four holes are where the rear hubs bolt on.')
    P.add('Front bushings', [(join([(tube(30.6, 13, 80, -40, 3, 64) - [cyl(6, 100, -50, 0, 20).s(1, 2, 1).t(21 * c, 0, 0) for c in (-1, 1)]).right().t(sx * 560, 38, -338) for sx in (-1, 1)]), 'rubber'), (join([tube(13, 7, 92, -46, .8, 40).right().t(sx * 560, 38, -338) for sx in (-1, 1)]), 'steel')], ex=(0, 0, -110), note='The whole rear axle hinges here. Worn ones clunk and make the tail feel loose. Pressing them needs a special tool.')
    P.add('Coil springs', join([helix(50, 210, 5.4, 6.4, 12, 30, .8, 46).up().t(sx * 470, -6, 128) for sx in (-1, 1)]), 'springBlack', ex=(0, 150, 0), note='')
    P.add('Spring pads', join([lathe([(28, 0), (60, 0), (60, 6), (54, 10), (36, 10), (28, 18)], 1.6, 56).up().t(sx * 470, y, 128).rx(0) for sx in (-1, 1) for y in (-9, )] + [lathe([(28, 0), (60, 0), (60, 6), (54, 10), (36, 10), (28, 18)], 1.6, 56).down().t(sx * 470, 210, 128) for sx in (-1, 1)]), 'rubber', ex=(0, 240, 0), note='')
    sh = lambda sx: (join(tube(22, 19.6, 250, 0, 1, 56), lathe([(0, 250), (22, 250), (18, 256), (6, 256)] + [(0, 256)], 1, 48), lathe([(0, 0), (22, 0), (22, 3), (0, 3)], .5, 48)), join(cyl(6.4, 240, 252, .5, 32), thread(10, 20, 490, 1.25)), join(tube(19, 8, 34, -17, 1, 48)).right().t(0, 0, -20))
    D = np.array([0, 1, -.18]); parts = [[], [], []]
    for sx in (-1, 1):
        A = np.array([sx * 592, 16, 214.]); [parts[i].append(m.aim(A, A + D)) for i, m in enumerate(sh(sx))]
    P.add('Shock absorbers', [(join(parts[0], parts[2]), 'blackPaint'), (join(parts[1]), 'chrome')], ex=(0, 60, 130), note='Oil on the outside or a bouncy rear means they are worn. Always replace both.')
    P.add('Dust covers and bump stops', join([tube(25, 23, 130, 330, 1, 48).aim(np.array([sx * 592, 16, 214.]), np.array([sx * 592, 16, 214.]) + D) for sx in (-1, 1)]), 'blackPlastic', ex=(0, 210, 130), note='')
    P.add('Shock top mounts', [(join([join(ext(soft(hull((0, 0, 22), (0, 40, 11), (0, -40, 11)), 0).difference(uni(circ(6), circ(5, 0, 40), circ(5, 0, -40))), 5, 1).t(0, 0, 478)).aim(np.array([sx * 592, 16, 214.]), np.array([sx * 592, 16, 214.]) + D) for sx in (-1, 1)]), 'zinc'), (join([lathe([(6, 462), (20, 462), (20, 477), (6, 477)], 2, 40).aim(np.array([sx * 592, 16, 214.]), np.array([sx * 592, 16, 214.]) + D) for sx in (-1, 1)]), 'rubber')], ex=(0, 290, 130), note='')


def wheel(P, front):
    P.view = dict(az=30, el=10, cut='x')
    # rim: 16 x 6.5, bead seat radius 203; outboard toward +z
    B = 203; s = SDF(1.6, 5)
    s.rev([(216, 82), (219, 78), (217, 72), (206, 70), (204, 50), (188, 34), (184, 0), (190, -34), (204, -50), (206, -70), (217, -74), (218, -81), (212, -82), (201, -72), (198, -52), (184, -36), (178, 0), (181, 34), (196, 56), (200, 72)], rnd=.6, k=2)
    face = lambda r: np.interp(r, [0, 40, 80, 130, 175, 205], [44, 44, 52, 62, 68, 70])
    s.rev([(0, 10), (76, 10), (84, 20), (80, 46), (56, 48), (40, 44), (0, 44)], rnd=2, k=4)
    for a in range(5):
        c = 90 + a * 72
        for q in (-1, 1):
            rs = np.linspace(56, 196, 16); sp = [((r * cos(c + q * np.interp(r, [56, 196], [13, 12.5]))), (r * sin(c + q * np.interp(r, [56, 196], [13, 12.5]))), face(r) - 15) for r in rs]
            for r, p in zip(rs[:-1], sp[:-1]): pass
            e = c + q * 12.8; u = poly([(50, -13), (200, -15.5), (200, 15.5), (50, 13)]); s.ext(uni(mov(u, a=e)), 16, 60, 5, 'z', k=8)
    top = [(r, face(r) + 1) for r in (0, 40, 80, 130, 175, 205)]; s.cut('rev', [(r, z) for r, z in top[1:]] + [(205, 100), (36, 100)], rnd=0, k=3)
    s.cut('rev', [(86, -90), (178, -90), (178, 20), (150, 34), (110, 24), (86, 10)], rnd=4, k=5).cut('rev', [(0, -90), (72, -90), (72, -4), (60, 6), (0, 6)], rnd=2, k=3)
    for a in range(5):
        c = 90 + a * 72
        for q in (-1, 1): e = c + q * 12.8; s.cut('cap', [(98 * cos(e), 98 * sin(e), face(98) + 3), (190 * cos(e + q * .8), 190 * sin(e + q * .8), face(190) + 3)], [3, 5], k=3)
    for a in range(5): c = 54 + a * 72; x, y = 57.15 * cos(c), 57.15 * sin(c); s.cut('cyl', (x, y, 26), (x, y, 90), 14.5, 16, rnd=1, k=2).cut('cyl', (x, y, -20), (x, y, 60), 7.2, rnd=.1)
    s.cut('cyl', (0, 0, -90), (0, 0, 90), 29, rnd=.2).cut('cyl', (186 * cos(18) * 1.02, 186 * sin(18) * 1.02, 40), (215 * cos(18), 215 * sin(18), 66), 5.6, rnd=.1)
    P.add('Alloy rim', s.mesh(150000), 'rim', note='16 x 6.5 inch, five pairs of spokes. A bent lip loses air slowly and shakes at speed.')
    # tyre 205/55R16: outer radius 316, section width 205
    prof = [(206, 74), (214, 90), (236, 100), (262, 103), (288, 98), (304, 88), (312, 74), (315, 50), (316, 0)]; prof = prof + [(r, -z) for r, z in prof[::-1][1:]]; inn = [(206, 62), (214, 78), (238, 90), (262, 93), (286, 88), (299, 76), (303, 60), (304, 0)]; inn = inn + [(r, -z) for r, z in inn[::-1][1:]]
    ty = lathe(prof + inn[::-1], 2.4, 144); gr = join([lathe([(307.6, z - w / 2), (330, z - w / 2 - 1), (330, z + w / 2 + 1), (307.6, z + w / 2)], 0, 144) for z, w in ((-44, 8), (-15, 9), (15, 9), (44, 8))])
    lat = polar(join(box(30, 4, 38, .6).rx(14).t(323.4, 0, 70), box(30, 4, 38, .6).rx(-14).t(323.4, 8, -70), box(20, 2, 17, .4).rx(28).t(320, 4, 29.6), box(20, 2, 17, .4).rx(28).t(320, 12, -29.6), box(18, 1.4, 14, .3).rx(-24).t(320, 7, 0)), 62)
    def wrap(m, r, a0): return m.warp(lambda v: np.stack([(r + v[:, 1]) * np.sin(v[:, 0] / r + math.radians(a0)), (r + v[:, 1]) * np.cos(v[:, 0] / r + math.radians(a0)), v[:, 2]], 1))
    lab = join(wrap(text('205/55R16  91H', 17, 1.4, 101.6), 258, 0), wrap(text('TUBELESS   RADIAL', 11, 1.2, 101.8), 258, 120), wrap(text('ALL SEASON   M+S', 14, 1.2, 101.7), 258, 240))
    P.add('Tire', [(ty - gr - lat, 'tire'), (lab, 'tire')], ex=(0, 0, 0 - 210), note='205/55R16. Wear bars sit in the main grooves at 2/32 inch: level with them means replace. ' + ('Inner-edge wear points to alignment.' if front else 'Scalloped wear points to tired rear shocks, and it sounds like a bad wheel bearing.'))
    P.add('Steel belts', join(lathe([(306.6, -72), (307.4, -72), (307.4, 72), (306.6, 72)], .1, 144), lathe([(305.2, -78), (306, -78), (306, 78), (305.2, 78)], .1, 144)), 'copper', ex=(0, 0, -400), note='Woven steel cords under the tread. A bulge or thump means they have broken: change the tire now.')
    P.add('Bead wires', join([torus(210 + i * 2.2, 1, 120, 8).t(0, 0, s_ * (70 + j * 2.2)) for i in range(3) for j in range(3) for s_ in (-1, 1)]), 'steel', ex=(0, 0, -520), note='Steel hoops that lock the tire onto the rim.')
    vx = np.array([cos(18), sin(18), 0]); A, C_ = vx * 188 + (0, 0, 42), vx * 226 * .93 + (0, 0, 78); P.add('Valve and pressure sensor', [(lathe([(0, 0), (6, 0), (6, 6), (4, 9), (4, 34), (0, 34)], .6, 24).aim(vx * 194 + (0, 0, 52), vx * 176 + (0, 0, 80)), 'rubber'), (box(26, 44, 12, 4).rz(18).t(*(vx * 214 + (0, 0, 30))), 'blackPlastic')], ex=(90, 40, 60), note='A battery-powered sensor inside the wheel. It lasts around 7 to 10 years, then the dash light stays on.')
    P.add('Lug nuts (5)', join([(lathe([(0, 0), (9, 0), (11.6, 5), (11.6, 26), (8, 30), (0, 32)], 1.4, 36) & ext(hexp(21), 40, .4, -1)).t(57.15 * cos(54 + a * 72), 57.15 * sin(54 + a * 72), 27) for a in range(5)]), 'chrome', ex=(0, 0, 90), note='21 mm socket. Tighten in a star pattern by hand, then to spec, and check again after 50 miles.')
    P.add('Center cap', lathe([(0, 46), (24, 46), (29.6, 43), (29.6, 39), (27, 38), (27, 26), (25, 26), (25, 40), (0, 42)], 1.2, 72), 'silverTrim', ex=(0, 0, 150), note='Pops out from behind.')
    P.add('Balance weights', join([box(7, 34, 4, 1).rz(a).t(181 * cos(a), 181 * sin(a), 8) for a in (200, 212)]), 'lead', ex=(-90, -40, 60), note='If one falls off, the ' + ('steering wheel shakes' if front else 'seat and floor buzz') + ' at highway speed.')


@part('wheelsF')
def wheelsF(P): wheel(P, True)
@part('wheelsR')
def wheelsR(P): wheel(P, False)


@part('fuelTank')
def fuelTank(P):
    P.view = dict(az=-28, el=38, cut='z')
    o = poly([(-420, -190), (-430, 150), (-380, 200), (300, 200), (420, 120), (420, -60), (330, -180), (-60, -200)], 50); s = SDF(2.4, 14).ext(o, -90, 90, 34, 'y')
    s.cut('cap', [(0, 120, -260), (0, 126, 260)], 74, k=30).cut('cap', [(150, -100, -260), (150, -100, 260)], 44, k=24)  # saddle for the exhaust and floor
    for x in (-300, -210, 260): s.cut('cap', [(x, 104, -150), (x, 104, 120)], 20, k=12)
    s.cyl((-230, 60, 40), (-230, 104, 40), 74, rnd=3, k=10).cap([(-400, 40, -120), (-470, 60, -150)], 26, k=10); s.shell(4.5).cut('cyl', (-230, 60, 40), (-230, 140, 40), 58, rnd=.2).cut('cap', [(-420, 46, -128), (-500, 70, -164)], 20)
    P.add('Tank', s.mesh(80000), 'blackPlastic', note='Molded plastic, about 14 gallons. Sits under the rear seat, ahead of the rear axle, the safest place in a crash.')
    P.add('Fuel', SDF(3, 14).ext(o.buffer(-7), -84, 20, 30, 'y').cut('cap', [(150, -100, -260), (150, -100, 260)], 50, k=24).mesh(9000), 'fuel', ex=(0, -190, 0), note='Keep a quarter tank or more: the fuel cools the pump.')
    x, z = -230, 40; U = lambda m: m.up().t(x, 0, z)
    P.add('Lock ring', U(lathe([(56, 104), (76, 104), (76, 112), (60, 114), (56, 114)], 1, 96) - polar(box(14, 9, 40, 1).t(78, 0, 108), 12)), 'galv', ex=(0, 60, 0), note='Turn it with a brass drift, never steel: sparks and fuel vapor do not mix.')
    P.add('Seal ring', U(torus(62, 3.4, 80).t(0, 0, 103)), 'rubber', ex=(0, 34, 0), note='')
    P.add('Pump module top', [(join(U(lathe([(0, 106), (62, 106), (62, 111), (0, 111)], 1, 96)), sweep(bend([(x + 18, 110, z), (x + 18, 134, z), (x + 70, 134, z)], 8), 5, 20), cyl(14, 16, 110, 2, 40).up().t(x - 20, 0, z + 14)), 'whitePlastic'), (box(26, 16, 20, 3).t(x - 16, 118, z - 26), 'blackPlastic')], ex=(0, 110, 0), note='Reached through a small cover under the rear seat cushion, no need to drop the tank.')
    P.add('Pump reservoir', [(U(tube(50, 47, 120, -74, 2, 80)), 'whitePlastic'), (join([helix(4.6, 60, 14, .9, 6).up().t(x + sx * 42, 48, z) for sx in (-1, 1)]), 'springBlack'), (join([cyl(3, 150, -44, .4, 16).up().t(x + sx * 42, 0, z) for sx in (-1, 1)]), 'steel')], ex=(200, 170, 0), note='Keeps fuel around the pump when you corner on a low tank.')
    P.add('Electric pump', [(U(join(cyl(18, 74, -52, 2, 56), cyl(8, 16, 22, 1, 28))), 'galv'), (U(cyl(18.4, 14, -60, 2, 56)), 'blackPlastic')], ex=(330, 170, 0), note='Hums for two seconds when you turn the key. No hum and no start: check its fuse and relay, then this.')
    P.add('Filter', U(lathe([(20, -50), (44, -50), (44, 30), (20, 30)], 2, 72)), 'paperWhite', ex=(440, 170, 0), note='')
    P.add('Strainer', SDF(1.4, 4).box((x, -80, z), (90, 7, 60), 3).mesh(3000), 'natural', ex=(200, 60, 0), note='Fine mesh on the pump inlet.')
    P.add('Level sender', [(join(box(26, 40, 8, 2).t(x, 10, z + 52), ), 'pcb'), (sweep(np.array([(x, 14, z + 58), (x + 40, -14, z + 70), (x + 110, -30, z + 74)]), 1.4, 8), 'steel'), (SDF(1, 3).box((x + 124, -30, z + 74), (34, 18, 24), 6).mesh(2000), 'blackPlastic')], ex=(200, 260, 60), note='A float on an arm. Worn tracks give a gauge that jumps or reads empty.')
    P.add('Straps', join([sweep(spline([(sx, 60, -226), (sx, -70, -210), (sx, -98, -150), (sx, -98, 120), (sx, -70, 206), (sx, 50, 226)], 40), rect(4, 36, 1), up=(1, 0, 0)) for sx in (-290, 270)]), 'galv', ex=((0, -60, 0)), note='Two steel bands. Salt rusts them first.')
    P.add('Filler neck', [(sweep(spline([(-470, 60, -150), (-540, 100, -180), (-600, 200, -200), (-640, 320, -190), (-680, 380, -190)], 60), 24, 32, inner=2.4), 'eCoat'), (sweep(spline([(-452, 82, -120), (-530, 130, -150), (-590, 230, -168), (-650, 350, -170)], 50), 8, 16, inner=1.6), 'rubber'), (join(wormclamp(26, 9).aim((-500, 78, -164), (-540, 100, -180))), 'stainless')], ex=(-110, 40, 0), note='')
    P.add('Fuel cap', [(join(lathe([(0, 0), (34, 0), (36, 4), (36, 14), (32, 18), (0, 18)], 1.6, 64), box(60, 12, 14, 4).t(0, 0, 22), tube(24, 20, 24, -24, 1, 56)).aim((-684, 386, -190), (-740, 436, -190)), 'blackPlastic')], ex=(-190, 110, 0), note='A loose cap or cracked seal is the most common cause of an EVAP check-engine light. Click it three times.')


@part('fuelLines')
def fuelLines(P):
    P.view = dict(az=-28, el=26, nocut=True)
    # front of the car at -x
    base = lambda dz, dy=0: bend([(-1100, 160 + dy, 40 + dz), (-1000, 60 + dy, 30 + dz), (-880, 0 + dy, dz), (-300, 0 + dy, dz), (-100, 0 + dy, 60 + dz), (500, 0 + dy, 60 + dz), (700, 30 + dy, 110 + dz), (900, 60 + dy, 120 + dz)], 50)
    for dz, r, mt, nm, nt, e in ((-26, 5, 'zinc', 'Fuel supply line', 'Steel pipe, about 50 psi. Rust under the plastic clips is where it fails in salt states. A wet spot or a smell: stop driving.', -40), (0, 4.4, 'galv', 'Vapour (EVAP) line', 'Takes fuel vapour from the charcoal canister to the purge valve. A leak sets codes P0442 or P0455.', 0), (24, 3, 'zincYellow', 'Rear brake lines', 'Run beside the fuel lines to the back wheels. Same rust, bigger danger: check them together.', 40)):
        P.add(nm, join(sweep(base(dz), r, 16), *( [sweep(base(dz + 13), r, 16)] if r == 3 else [])), mt, ex=(0, e / 2, e * 1.6), note=nt)
    cl = SDF(1.2, 3).box((0, 2, 0), (26, 20, 96), 5)
    for dz, r in ((-26, 5.2), (0, 4.6), (24, 3.2), (37, 3.2)): cl.cut('cyl', (-30, 0, dz), (30, 0, dz), r, rnd=.1).cut('box', (0, -8, dz), (60, 14, r * 1.5), .5)
    c = cl.mesh(5000); P.add('Body clips', join([c.t(x, 0, z) for x, z in ((-780, 0), (-600, 0), (-420, 0), (40, 60), (220, 60), (400, 60))]), 'blackPlastic', ex=(0, 60, 0), note='Plastic holders every foot or so. Dirt packs in and holds salty water against the pipe.')
    q = lambda p, d: join(box(22, 22, 34, 4), box(26, 10, 18, 2).t(0, 0, 4)).aim(p, np.add(p, d)); fe, ve = base(-26), base(0); P.add('Quick connectors', [(join(q(fe[0], fe[0] - fe[1]), q(ve[0], ve[0] - ve[1]), q(fe[-1], fe[-1] - fe[-2]), q(ve[-1], ve[-1] - ve[-2])), 'blackPlastic'), (join([box(28, 8, 10, 2).aim(p[0] + (p[0] - p[1]) * .02, p[0] * 2 - p[1]) for p in (fe, ve)]), 'greenPlastic')], ex=(0, 40, -90), note='Squeeze the colored tabs and pull straight. Let fuel pressure off first and wear glasses.')
    def hose(p, d, tgt, r): p = np.asarray(p, float); d = np.asarray(d, float); d /= np.linalg.norm(d); return sweep(spline([p + d * 20, p + d * 60, np.add(tgt, (0, -40, 0)), tgt], 40), r, 20, inner=1.8)
    P.add('Flexible hoses to the engine', join(hose(fe[0], fe[0] - fe[1], (-1190, 330, 10), 7), hose(ve[0], ve[0] - ve[1], (-1160, 330, 60), 6.4)), 'rubber', ex=(-80, 60, 0), note='')
    P.add('Charcoal canister', [(SDF(1.6, 8).box((960, 90, 150), (110, 90, 200), 16).mesh(8000), 'blackPlastic'), (join([cyl(9, 26, 0, 1, 28).left().t(906, 100, z) for z in (110, 150, 190)]), 'blackPlastic')], ex=(110, 0, 0), note='Full of activated carbon that stores fuel vapor. Topping off after the pump clicks floods and ruins it.')
