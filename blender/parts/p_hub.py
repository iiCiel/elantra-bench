"""Wheel hubs and bearings (front bolt-in unit, rear bolt-on unit)."""
from kit import *
from reg import part


def seal(ri, ro, z): return lathe([(ri, z), (ro, z), (ro, z + 1.2), (ro - 1.4, z + 2), (ri + 2, z + 2), (ri, z + 1.2)], .25, 96)


def race_out(ro, rm, rb, dz, t, z0, z1): # outer ring with two ball grooves
    g = []
    for s in (-1, 1): g += [(rm + rb * math.cos(a), s * dz + rb * math.sin(a)) for a in (np.linspace(-.9, 1.05, 9) if s > 0 else np.linspace(-1.05, .9, 9))]
    return lathe([(ro, z0), (ro, z1), (rm + rb * .62 + 1.5, z1)] + g[::-1] + [(rm + rb * .62 + 1.5, z0)], .3, 128)


def studs(n, r, L, z):
    s = join(thread(12, L * .72, L * .28, 1.5), splined(6.9, L * .2, 26, L * .08, .7), cyl(9, 3.4, 0, .8, 32), cyl(5.4, 3, L, 1.5, 24)); return polar(s.t(0, 0, z), n, r, 90, 'z')


@part('bearings')
def bearings(P):
    P.view = dict(az=-35, el=22, cut='x')
    # ── front: one-piece bearing unit, three ears bolt it to the knuckle, splined bore for the CV axle
    P.variant('Front hub')
    R = 57.15; rm, rb, dz = 34, 6.35, 9.5
    fl = circ(70, n=128).difference(uni(ringn(circ(6.1), 5, R, 90), ringn(circ(8.5), 5, 45, 54), circ(3.6).buffer(0) and mov(circ(4), 0, 57, 25)))
    hub = lathe([(15.2, -33), (22, -33), (22, -20), (27.5, -19.5), (27.5, 12), (31, 17), (36, 22), (52, 24), (52, 33.6), (34, 33.6), (34, 46), (31.5, 46), (31.5, 36), (20, 34), (15.2, 34)], 1, 128)
    hub = hub
    spl = tube(16, 15.2, 60, -30, 0, 96); teeth = polar(box(2, 1.7, 58, .4).t(14.9, 0, 0), 28)
    flange = ext(fl, 9.4, .8, 24.2) - cyl(50, 20, 20)
    P.add('Hub flange', [(hub, 'machined'), (join(flange, teeth), 'forged')], ex=(0, 0, 62), note='The wheel and brake rotor bolt to this face. The splines inside grip the CV axle, so it turns with the wheel.')
    P.add('Wheel studs (5)', studs(5, R, 42, 20.8), 'zinc', ex=(0, 0, 118), note='M12 x 1.5, pressed in from the back. The lug nuts pull the wheel against the flange.')
    ears = uni(circ(47, n=128), *[hull((0, 0, 30), (62 * cos(a), 62 * sin(a), 10.5)) for a in (90, 210, 330)]).difference(uni(circ(40, n=96), *[circ(5.4, 62 * cos(a), 62 * sin(a)) for a in (90, 210, 330)]))
    out = race_out(43.5, rm, rb, dz, 0, -24, 17.5); ear = ext(soft(ears, 6, 1), 11, 1, -14)
    P.add('Outer ring with mounting ears', [(out, 'machined'), (ear, 'castSteel')], ex=(0, 0, 0), note='Stays still. Three bolts hold it in the steering knuckle.')
    P.add('Inner ring', lathe([(22.1, -29), (28.2, -29), (28.2, -17)] + [(rm - rb * math.cos(a), -dz + rb * math.sin(a)) for a in np.linspace(-.9, .7, 8)] + [(27.8, -3), (22.1, -3)], .5, 96), 'bearingSteel', ex=(0, 0, -58), note='A separate race pressed on the hub. It sets the bearing preload.')
    for s, nm, e in ((1, 'Outboard', 34), (-1, 'Inboard', -30)):
        P.add(f'{nm} balls (13)', polar(ball(rb * .985, 22).t(rm, 0, s * dz), 13), 'chrome', ex=(0, 0, e), note='Hardened steel balls. A pit or flat spot on one of these is the hum you hear at speed.')
        P.add(f'{nm} cage', tube(rm + 2.3, rm - 2.3, 15.4, s * dz - 7.7, .6, 128) - polar(ball(rb * 1.05, 16).t(rm, 0, s * dz), 13), 'cageBrown', ex=(0, 0, e + 13 * s), note='Keeps the balls evenly spaced.')
    P.add('Outboard seal', seal(31.8, 38.6, 13.6), 'rubber', ex=(0, 0, 50), note='Keeps water and grit out. Once it leaks, the grease washes out and the bearing dies.')
    P.add('Inboard seal with ABS ring', [(seal(28.4, 38.6, -25.2), 'rubber'), (tube(38, 29.5, 1.2, -26.6, .3, 128), 'magnetBrown')], ex=(0, 0, -76), note='The brown face is a magnetic ring. The wheel speed sensor reads it for ABS and traction control.')
    # ── rear: complete hub unit on a square four-bolt plate with a grease cap
    P.variant('Rear hub')
    rm, rb, dz = 30, 5.95, 9
    f2 = circ(69.5, n=128).difference(uni(ringn(circ(6.1), 5, R, 90), ringn(circ(12.5), 5, 46, 54), mov(circ(4), 0, 60, 22)))
    P.add('Hub flange', [(lathe([(0, -26), (17, -26), (17, -4), (23.4, -3), (23.4, 14), (28, 19), (34, 23), (50, 24), (50, 33), (34, 33), (34, 44), (31.5, 44), (31.5, 30), (12, 26), (0, 26)], 1, 128), 'machined'), (ext(f2, 9, .8, 24) - cyl(48, 20, 20), 'forged')], ex=(0, 0, 62), note='The rear wheel and rotor bolt here. No splines: the rear wheels just roll.')
    P.add('Wheel studs (5)', studs(5, R, 42, 20.6), 'zinc', ex=(0, 0, 116), note='M12 x 1.5, pressed in from the back.')
    sq = uni(rect(74, 62, 10), *[hull((0, 0, 28), (sx * 40, sy * 33, 11)) for sx in (-1, 1) for sy in (-1, 1)])
    sq = soft(sq, 14, 2).difference(uni(circ(35, n=96), *[circ(5.2, sx * 40, sy * 33) for sx in (-1, 1) for sy in (-1, 1)]))
    P.add('Outer ring with four-bolt plate', [(join(race_out(38.5, rm, rb, dz, 0, -28, 17), tube(41.5, 36, 9, -12, .6, 128)), 'machined'), (ext(sq, 11, 1, -13), 'castSteel'), (None, 'zinc')], ex=(0, 0, 0), note='Four bolts through the rear axle plate hold it. You replace the hub, bearing and this ring as one unit.')
    P.add('Inner ring', lathe([(17.1, -26), (24.4, -26), (24.4, -16)] + [(rm - rb * math.cos(a), -dz + rb * math.sin(a)) for a in np.linspace(-.9, .7, 8)] + [(24, -4), (17.1, -4)], .5, 96), 'bearingSteel', ex=(0, 0, -52), note='Pressed on and held by the rolled lip of the hub shaft.')
    for s, nm, e in ((1, 'Outboard', 34), (-1, 'Inboard', -28)):
        P.add(f'{nm} balls (12)', polar(ball(rb * .985, 22).t(rm, 0, s * dz), 12), 'chrome', ex=(0, 0, e), note='Pitted balls or races make the growl that rises with road speed.')
        P.add(f'{nm} cage', tube(rm + 2.2, rm - 2.2, 14.6, s * dz - 7.3, .6, 128) - polar(ball(rb * 1.05, 16).t(rm, 0, s * dz), 12), 'cageBrown', ex=(0, 0, e + 12 * s), note='Keeps the balls evenly spaced.')
    P.add('Outboard seal', seal(28, 34.2, 13.2), 'rubber', ex=(0, 0, 50), note='Keeps water out of the bearing.')
    P.add('ABS ring', tube(33.5, 25, 1.4, -27.8, .3, 128), 'magnetBrown', ex=(0, 0, -70), note='Magnetic ring the rear wheel speed sensor reads.')
    cap = [(35, -22), (36.4, -22), (36.4, -30), (39.5, -31), (39.5, -33), (32.5, -33.5), (27, -37), (21, -62), (0, -64)]
    P.add('Grease cap', lathe([(0, -62.6), (20, -60.8), (26, -36), (32, -32), (35, -31), (35, -22)] + cap[1:], .9, 128), 'zinc', ex=(0, 0, -104), note='Pressed steel cap that seals the inboard end.')
