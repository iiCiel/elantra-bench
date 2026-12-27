"""Hand tools shown during a fix. Each piece is one tool: the working tip sits at the origin and the tool reaches out along +z.
The note says how it moves: turn, pry, tap, sweep, push or hold."""
from kit import *
from reg import part


def grip(z0, z1, r, mat='rubber', n=9): # ribbed handle
    L = z1 - z0; return lathe([(0, z0)] + [(r * (1 - .1 * np.cos(i / (n * 4) * 2 * np.pi * n)) * (.86 + .14 * np.sin(np.pi * i / (n * 4))), z0 + L * i / (n * 4)) for i in range(n * 4 + 1)] + [(0, z1)], .3, 48)


@part('_tools')
def tools(P):
    P.view = dict(az=30, el=20)
    hx = lambda af: circ(af * .577, n=6)
    sock = lathe([(0, 0), (11, 0), (11, 22), (9, 26), (9, 38), (0, 38)], .8, 64) - ext(hx(14), 16, .1, -1); arm = lambda L, th=8: soft(uni(circ(17), hull((0, 0, 8), (L * .45, 0, 7), (L, 0, 9))), 5)
    rat = [(join(sock, ext(circ(4.5, n=4), 8, .3, 36)), 'chrome'), (join(ext(arm(105), 13, 3, 42), cyl(6, 4, 54, 1, 32)), 'chrome'), (join(grip(0, 112, 12).right().t(96, 0, 48.5)), 'rubber'), (join(ext(circ(1, n=5), .1, 0, 50)), 'rubber')]
    P.add('ratchet', rat, note='turn')
    P.add('torque', [(join(sock, ext(circ(4.5, n=4), 8, .3, 36), ext(soft(uni(circ(18), rect(60, 18, 6, 30, 0)), 4), 14, 3, 42), cyl(8.5, 250, 0, 1, 40).right().t(50, 0, 49)), 'chrome'), (grip(0, 120, 14).right().t(296, 0, 49), 'blackPlastic'), (tube(10.2, 8, 40, 0, .6, 48).right().t(248, 0, 49), 'yellowPlastic')], note='turn')
    we = uni(rect(128, 11, 2, 76, 0), circ(14), circ(12, 150, 0)).buffer(-3).buffer(3).difference(uni(hx(13), rect(26, 11.2, .2, -14, 0), circ(7.6, 150, 0, n=12))); P.add('wrench', [(ext(we, 7, 1.6, 1), 'chrome')], note='turn')
    P.add('driver', [(join(cyl(3.2, 95, 8, .4, 32), lathe([(0, 0), (1, .4), (3.2, 9), (0, 9)], .2, 32)), 'chrome'), (join(grip(100, 205, 14), lathe([(0, 96), (8, 96), (11, 103), (0, 103)], .8, 48)), 'redPlastic')], note='turn')
    P.add('torx', [(join(cyl(3.4, 95, 8, .4, 32), ext(unary_union([rect(1.6, 6, .5).buffer(0), sa.rotate(rect(1.6, 6, .5), 60, origin=(0, 0)), sa.rotate(rect(1.6, 6, .5), 120, origin=(0, 0))]), 9, .2)), 'chrome'), (join(grip(100, 205, 14), lathe([(0, 96), (8, 96), (11, 103), (0, 103)], .8, 48)), 'greenPlastic')], note='turn')
    jaw = lambda s: ext(soft(poly([(0, 0), (s * 6, 0), (s * 13, 46), (s * 11, 62), (0, 62)], 3), 0), 9, 1.6, -4.5).rx(90).ry(0); h = lambda s: sweep(spline([(s * 5, 0, 58), (s * 14, 0, 84), (s * 24, 0, 120), (s * 21, 0, 170), (s * 15, 0, 205)], 40), rect(9, 13, 4), up=(0, 1, 0)); P.add('pliers', [(join(jaw(1).t(.6, 0, 0), jaw(-1).t(-.6, 0, 0), cyl(8, 13, -6.5, 1, 40).rx(90).t(0, 0, 54)), 'steel'), (join(h(1), h(-1)), 'redPlastic')], note='hold')
    P.add('pry', [(sweep(spline([(0, 0, 0), (4, 0, 16), (22, 0, 44), (22, 0, 120), (22, 0, 330)], 60), rect(16, 9, 3), up=(0, 1, 0)), 'blackPaint')], note='pry')
    P.add('trim', [(sweep(spline([(0, 0, 0), (3, 0, 14), (9, 0, 40), (9, 0, 110), (9, 0, 180)], 50), rect(24, 5, 2), up=(0, 1, 0)), 'orangePlastic')], note='pry')
    P.add('mallet', [(join(cyl(26, 78, 0, 3, 64), tube(27, 20, 10, 32, 1, 64)), 'rubber'), (sweep(np.array([(0, 0, 40), (120, 0, 40), (250, 0, 40)]), ell(11, 9), 32), 'woodHandle')], note='tap')
    br = join([cyl(.6, 26, 0, 0, 5).t(x, y, 0) for x in np.arange(-26, 27, 3.4) for y in np.arange(-7, 8, 3.2)]); P.add('brush', [(br, 'brass'), (join(box(64, 22, 14, 4).t(0, 0, 32), sweep(spline([(20, 0, 34), (70, 0, 44), (150, 0, 60), (210, 0, 66)], 40), ell(9, 12), 28)), 'woodHandle')], note='sweep')
    P.add('rag', [(SDF(2.2, 10).ball((0, 0, 16), (46, 38, 18)).ball((22, 12, 24), (26, 20, 16)).ball((-20, -10, 26), (28, 18, 15)).ball((4, 20, 28), (20, 16, 13)).cap([(-30, 8, 28), (0, -4, 40), (26, -14, 26)], 9).mesh(9000), 'blueCloth')], note='sweep')
    P.add('spray', [(join(cyl(24, 120, 0, 3, 64).rx(-62).t(0, 66, 92)), 'bluePlastic'), (join(cyl(24.4, 60, 32, .4, 64).rx(-62).t(0, 66, 92)), 'whitePlastic'), (join(lathe([(24, 0), (14, -10), (9, -14), (0, -14)], 1, 48).rx(-62).t(0, 66, 92), box(14, 14, 12, 3).t(0, 58, 84)), 'redPlastic'), (sweep(np.array([(0, 54, 80), (0, 6, 8), (0, 0, 0)]), 1.6, 12), 'redPlastic')], note='hold')
    P.add('meter', [(join(lathe([(0, 0), (.7, 1), (1.6, 14), (1.6, 18), (0, 18)], .1, 20), lathe([(0, 18), (5, 18), (6, 30), (5, 92), (0, 95)], 1, 32)), 'redPlastic'), (join(lathe([(0, 0), (.7, 1), (1.6, 14), (1.6, 18), (0, 18)], .1, 20), lathe([(0, 18), (5, 18), (6, 30), (5, 92), (0, 95)], 1, 32)).t(26, 0, 0), 'blackPlastic'), (join(sweep(spline([(0, 0, 94), (10, 0, 150), (70, 10, 170), (110, 0, 150)], 40), 2.2, 12)), 'redPlastic'), (sweep(spline([(26, 0, 94), (36, 0, 130), (80, -6, 140), (110, 0, 130)], 40), 2.2, 12), 'rubber'), (box(76, 30, 140, 8).t(146, 0, 120), 'yellowPlastic'), (box(58, 4, 34, 2).t(146, 15, 160), 'lcd'), (cyl(17, 6, 0, 1, 48).rx(-90).t(146, 14, 112), 'blackPlastic'), (join(text('12.6', 20, .6, 0, 0, 0).rx(-90).rz(180).t(146, 17.4, 154)), 'print')], note='hold')
    P.add('compressor', [(join(thread(12, 250, -30), hexhead(19, 14, 220)), 'steel'), (join([SDF(1.4, 6).box((-14, 0, z), (44, 34, 22), 6).cap([(-34, -20, z), (-52, -16, z - 6 * s)], 7).cap([(-34, 20, z), (-52, 16, z - 6 * s)], 7).mesh(3000) for z, s in ((0, -1), (150, 1))]), 'blackPaint')], note='turn')
    P.add('syringe', [(tube(14, 12.6, 110, 22, .6, 48), 'clearPlastic'), (join(lathe([(0, 0), (1.4, 0), (1.8, 14), (6, 18), (14, 22), (0, 22)], .4, 40), tube(20, 13, 3, 130, .6, 48)), 'natural'), (join(cyl(12.2, 8, 70, 1, 48), cyl(4, 90, 78, .4, 24), cyl(13, 4, 166, 1, 48)), 'blackPlastic')], note='push')
    P.add('jack', [(join(lathe([(0, 0), (24, 0), (24, 6), (15, 10), (15, 70), (0, 70)], 1, 56), lathe([(15, 60), (22, 62), (22, 150), (0, 150)], 1.4, 56)), 'zinc'), (join(lathe([(22, 150), (38, 152), (38, 175), (0, 175)], 2, 56), box(120, 110, 12, 6).t(0, 0, 180)), 'redPlastic')], note='push')
    P.add('scraper', [(ext(poly([(-22, 0), (22, 0), (14, 60), (-14, 60)], 1), 1.6, .3).rx(90).t(0, .8, 0), 'steel'), (sweep(np.array([(0, 0, 54), (0, 0, 100), (0, 0, 165)]), ell(13, 8), 32), 'woodHandle')], note='sweep')
    P.add('funnel', [(lathe([(4, 0), (5.4, 0), (8, 50), (46, 100), (48, 122), (46.6, 122), (44, 101), (6.6, 51)], .6, 72), 'yellowPlastic')], note='hold')
    P.add('scan', [(join(box(48, 18, 26, 3).t(0, 0, 13), box(60, 26, 50, 6).t(0, 0, 50)), 'blackPlastic'), (box(34, 3, 18, 1).t(0, 13, 54), 'led')], note='push')
    P.add('vacuum', [(tube(16, 13, 70, 0, 1, 48), 'blackPlastic'), (sweep(spline([(0, 0, 70), (0, 0, 120), (40, 0, 190), (120, 10, 230)], 60), 17, 32, inner=2), 'greyPlastic')], note='sweep')
    for i, p in enumerate(P.pieces): p['ex'] = [(i % 5) * 360., 0., (i // 5) * 330.] # laid out side by side when looked at on their own
