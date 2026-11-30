"""Sets added for Toon Logic: paris (street with the Eiffel Tower), supermarket (aisle), and a flood overlay.

paris and supermarket follow the same rules as the other sets: materials on every surface, real perspective,
4-6 depth planes and a near blurred plane. flood_layer() returns a water plane any set can use through
set_args {"flood": <water line y in set pixels>} (see sets.build_set).
"""
import math
import skia
from .paint import (fill, stroke, ink, shade, mix, path_poly, path_smooth, rrect, ellipse, lin_grad, rad_grad, argb,
                    surface, draw_in_quad, rng)
from . import textures as tx
from . import setkit as sk
from .light import MOODS, halo, pool, god_rays
from .sets import Ground
from .text import draw_text

NIGHT = ('night',)


# =============================================================================== PARIS
def _facade(cv, w, h, seed, stone, roof, awning, night, E_rects):
    """One Haussmann block in a flat w x h design space (mapped onto a receding wall quad by the caller)."""
    r = rng(seed)
    cv.drawRect(skia.Rect.MakeWH(w, h), fill(stone))
    for y in range(0, int(h), 46):                               # ashlar courses
        cv.drawLine(0, y, w, y, stroke(shade(stone, -0.12), 2, 0.7))
    roof_h = h * 0.17
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, w, roof_h), fill(roof))       # zinc mansard
    for x in range(0, int(w), 26):
        cv.drawLine(x, 0, x, roof_h, stroke(shade(roof, -0.15), 2, 0.6))
    cv.drawRect(skia.Rect.MakeLTRB(0, roof_h - 10, w, roof_h + 8), fill(shade(stone, -0.08)))
    cv.drawLine(0, roof_h + 8, w, roof_h + 8, ink(3))
    bays = max(3, int(w / 150))
    bw = w / bays
    for i in range(bays):                                         # dormers
        cx = (i + 0.5) * bw
        cv.drawPath(path_poly([(cx - bw * 0.16, roof_h - 6), (cx - bw * 0.16, roof_h * 0.45), (cx, roof_h * 0.22),
                               (cx + bw * 0.16, roof_h * 0.45), (cx + bw * 0.16, roof_h - 6)]), fill(shade(stone, 0.05)))
        cv.drawRect(skia.Rect.MakeLTRB(cx - bw * 0.1, roof_h * 0.5, cx + bw * 0.1, roof_h - 8), fill('#3a4a6a'))
    shop_top = h * 0.8
    floors = 4
    fh = (shop_top - roof_h - 10) / floors
    for f in range(floors):
        y0 = roof_h + 14 + f * fh
        for i in range(bays):
            cx = (i + 0.5) * bw
            wx0, wx1 = cx - bw * 0.2, cx + bw * 0.2
            wy0, wy1 = y0 + fh * 0.16, y0 + fh * 0.86
            lit = night and r.random() < 0.55
            cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill('#f8d890' if lit else '#4a5a7a'))
            if lit:
                E_rects.append((wx0, wy0, wx1 - wx0, wy1 - wy0))
            cv.drawLine(cx, wy0, cx, wy1, stroke('#f4ece0', 4))
            cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), stroke('#f4ece0', 6))
            cv.drawRect(skia.Rect.MakeLTRB(wx0 - 8, wy0 - 14, wx1 + 8, wy0 - 4), fill(shade(stone, -0.1)))   # lintel
            if f in (0, 3) or r.random() < 0.3:                   # wrought-iron balcony
                by = wy1 - fh * 0.2
                cv.drawRect(skia.Rect.MakeLTRB(wx0 - 14, wy1 - 6, wx1 + 14, wy1 + 4), fill(shade(stone, -0.2)))
                for bx in range(int(wx0 - 10), int(wx1 + 14), 10):
                    cv.drawLine(bx, by, bx, wy1 - 6, stroke('#2a2232', 2.5))
                cv.drawLine(wx0 - 14, by, wx1 + 14, by, stroke('#2a2232', 4))
    if f == floors - 1:                                           # long balcony on the top floor
        pass
    # ground-floor shopfronts with awnings
    cv.drawRect(skia.Rect.MakeLTRB(0, shop_top, w, h), fill(shade(stone, -0.18)))
    for i in range(bays):
        cx = (i + 0.5) * bw
        cv.drawRect(skia.Rect.MakeLTRB(cx - bw * 0.36, shop_top + 60, cx + bw * 0.36, h), fill('#f8e0a0' if night else '#5a6a8a'))
        if night:
            E_rects.append((cx - bw * 0.36, shop_top + 60, bw * 0.72, h - shop_top - 60))
        aw = path_poly([(cx - bw * 0.44, shop_top + 20), (cx + bw * 0.44, shop_top + 20), (cx + bw * 0.5, shop_top + 90),
                        (cx - bw * 0.5, shop_top + 90)])
        cv.drawPath(aw, fill(awning))
        for k in range(8):
            if k % 2:
                sx = cx - bw * 0.44 + k * bw * 0.11
                cv.drawPath(path_poly([(sx, shop_top + 20), (sx + bw * 0.11, shop_top + 20), (sx + bw * 0.12, shop_top + 90),
                                       (sx + bw * 0.005, shop_top + 90)]), fill('#f4ece0', 0.85))
        cv.drawPath(aw, ink(3))
    cv.drawLine(0, shop_top, w, shop_top, ink(4))


def eiffel(cv, x, base, h, col, night=False):
    """Original lattice tower drawing: curved legs, the big arch, two platforms and the spire."""
    w = h * 0.42
    lg = path_smooth([(x - w / 2, base), (x - w * 0.28, base - h * 0.2), (x - w * 0.12, base - h * 0.5), (x - w * 0.03, base - h * 0.86),
                      (x + w * 0.03, base - h * 0.86), (x + w * 0.12, base - h * 0.5), (x + w * 0.28, base - h * 0.2), (x + w / 2, base)],
                     tension=0.35)
    arch = skia.Path(); arch.moveTo(x - w * 0.36, base); arch.quadTo(x, base - h * 0.32, x + w * 0.36, base); arch.close()
    body = skia.Op(lg, arch, skia.PathOp.kDifference_PathOp)
    cv.drawPath(body, fill(col))
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    lat = shade(col, -0.25)
    for k in range(40):                                          # lattice cross-bracing
        y = base - k * h * 0.025
        cv.drawLine(x - w, y, x + w, y - h * 0.05, stroke(lat, max(1.0, h * 0.003)))
        cv.drawLine(x - w, y - h * 0.05, x + w, y, stroke(lat, max(1.0, h * 0.003)))
    cv.drawRect(skia.Rect.MakeLTRB(x, base - h, x + w, base), fill('#2a1e30', 0.18))
    cv.restore()
    cv.drawPath(body, ink(max(2.0, h * 0.005)))
    for (fy, fw) in ((0.28, 0.3), (0.52, 0.17)):                 # platforms
        pr_ = rrect(x - w * fw, base - h * fy - h * 0.018, w * fw * 2, h * 0.03, 3)
        cv.drawPath(pr_, fill(shade(col, -0.1))); cv.drawPath(pr_, ink(max(1.5, h * 0.004)))
    cv.drawPath(rrect(x - w * 0.05, base - h * 0.9, w * 0.1, h * 0.05, 2), fill(shade(col, -0.1)))
    cv.drawLine(x, base - h * 0.9, x, base - h, stroke(col, max(2.0, h * 0.006)))
    if night:
        for k in range(30):
            yy = base - (k / 30) * h * 0.88
            sp = (1 - k / 30) * w * 0.4
            cv.drawCircle(x + ((k * 37) % 11 - 5) / 5 * sp, yy, max(1.5, h * 0.004), fill('#fff0b0', 0.9))


def paris(mood):
    """A Paris street running to the Eiffel Tower: cream stone facades with zinc mansard roofs, wrought-iron
    balconies and striped awnings, cobbled road, wide pavements with cafe tables, plane trees and street lamps."""
    from .outdoor import _band_painter, _sky_band
    m = MOODS[mood]
    night = mood in NIGHT
    vx, h0 = 540, 930
    G = Ground(vx, h0, 1.45)
    E = {}
    tiles = [(tx.stone_blocks(700, 700, bw=140, bh=90, base='#c8c0b8', seed=21), 2.0, 2.0, (-400, 400), {}),
             (tx.bricks(720, 720, bw=90, bh=60, base='#7a7488', mortar='#4a4658', seed=22, ink_a=0.35), 1.6, 1.6, (-3.4, 3.4), {})]
    objs = []

    def make_curbs(za, zb):
        def curbs(cv):                                   # each band draws only its own stretch of curb
            for sgn in (-1, 1):
                G.line(cv, sgn * 3.4, za, sgn * 3.4, zb, stroke('#e0d8d0', 9))
                G.line(cv, sgn * 3.55, za, sgn * 3.55, zb, ink(2.6))
        return curbs
    for zz, za, zb in ((1.0, 0.4, 6.0), (8.0, 3.2, 13.0), (20.0, 6.9, 40.0), (100.0, 20.9, 900.0)):
        objs.append((zz, make_curbs(za, zb)))

    stones = ['#efe2c8', '#e8d6b6', '#f2e8d4', '#e4d2b0']
    awnings = ['#b8322f', '#2f6a4a', '#2a4f8a', '#b8322f', '#6a2a5a']
    segs = [(2.0, 9.0), (9.0, 19.0), (19.0, 34.0), (34.0, 60.0), (60.0, 110.0), (110.0, 200.0)]
    k = 0
    for z0, z1 in segs:
        for sgn in (-1, 1):
            def fac(cv, z0=z0, z1=z1, sgn=sgn, k=k):
                X = sgn * 6.2
                Hm = 16.0
                a, b = G.proj(X, z0), G.proj(X, z1)
                ta = (a[0], a[1] - Hm * G.scale(z0)); tb = (b[0], b[1] - Hm * G.scale(z1))
                quad = [ta, tb, b, a] if sgn < 0 else [tb, ta, a, b]
                dw = (z1 - z0) * 120
                rects = []
                draw_in_quad(cv, dw, 1600, quad, lambda c: _facade(c, dw, 1600, 40 + k, stones[k % 4], '#6a7488',
                                                                    awnings[k % 5], night, rects))
                cv.drawPath(path_poly(quad), fill('#3a2a5a', 0.16 if sgn > 0 else 0.06))
                cv.drawPath(path_poly(quad), ink(3))
            objs.append((z0 + 0.01, fac))
            k += 1
    # plane trees and lamps along the pavement
    for k2, Z in enumerate((4.0, 8.5, 14.0, 22.0, 34.0, 52.0, 80.0)):
        for sgn in (-1, 1):
            def tr(cv, Z=Z + (1.8 if sgn > 0 else 0), sgn=sgn, sd=k2 * 2 + (sgn > 0)):
                x, y = G.proj(sgn * 4.6, Z)
                cv.drawPath(rrect(x - 0.12 * G.scale(Z), y - 3.2 * G.scale(Z), 0.24 * G.scale(Z), 3.2 * G.scale(Z), 4), fill('#8a7a5a'))
                sk.tree(cv, x, y, 6 * G.scale(Z), '#5a8a3a', seed=sd)
            objs.append((Z + (1.8 if sgn > 0 else 0), tr))
    for k2, Z in enumerate((3.0, 11.0, 19.0, 30.0, 46.0, 70.0)):
        sgn = 1 if k2 % 2 == 0 else -1
        def lp(cv, Z=Z, sgn=sgn):
            x, y = G.proj(sgn * 3.8, Z)
            s = G.scale(Z) / 230
            sk.lamp_post(cv, x, y, 640 * s, E=E.setdefault(Z, []), scale=s, lit=night)
        objs.append((Z, lp))
    # cafe tables on the right pavement
    for k2, Z in enumerate((6.0, 7.6, 12.5)):
        def cafe(cv, Z=Z, sd=k2):
            x, y = G.proj(4.9 + (sd % 2) * 0.5, Z)
            s = G.scale(Z)
            cv.drawPath(ellipse(x, y - 0.75 * s, 0.38 * s, 0.1 * s), fill('#e8e4dc')); cv.drawPath(ellipse(x, y - 0.75 * s, 0.38 * s, 0.1 * s), ink(max(1.5, s * 0.01)))
            cv.drawLine(x, y - 0.75 * s, x, y, stroke('#2a2232', max(2, s * 0.03)))
            for dx in (-0.5, 0.5):
                cx_ = x + dx * s
                cv.drawPath(rrect(cx_ - 0.18 * s, y - 0.5 * s, 0.36 * s, 0.06 * s, 2), fill('#b8322f'))
                cv.drawLine(cx_ - 0.15 * s, y - 0.5 * s, cx_ - 0.15 * s, y, stroke('#2a2232', max(1.5, s * 0.02)))
                cv.drawLine(cx_ + 0.15 * s, y - 0.5 * s, cx_ + 0.15 * s, y, stroke('#2a2232', max(1.5, s * 0.02)))
                cv.drawPath(rrect(cx_ - 0.18 * s, y - 0.95 * s, 0.36 * s, 0.45 * s, 6), stroke('#2a2232', max(1.5, s * 0.02)))
        objs.append((Z, cafe))

    def far_extra(cv):
        eiffel(cv, 548, h0 + 6, 760, mix('#8a6a4a', m['fog'], 0.3), night)

    bands = [('ground', 1.0, 0.35, 6.0), ('near', 2.2, 5.8, 13.0), ('mid', 5.0, 12.5, 40.0), ('far', 14.0, 38.0, 900.0)]

    def lights(z0, z1):
        def f(cv, mm):
            for Z, es in E.items():
                if z0 <= Z < z1:
                    sk.draw_emitters(cv, es, mm, night)
                    if night:
                        for e in es:
                            if e['kind'] == 'lamp' and e.get('ground') is not None:
                                pool(cv, e['pos'][0], e['ground'], 140, 40, mm['key'], 0.35)
        return f

    layers = [('sky', 30.0, _sky_band(G, m, seed=23, clouds=6, cloud_band=(-400, 450), cloud_scale=1.2,
                                       moon=(800, 140, 70) if night else None, stars=200 if night else 0,
                                       cloud_cols=((96, 104, 200), (44, 46, 120)) if night else None), dict(grade=False))]
    for name, pz, z0, z1 in bands:
        ob = [o for o in objs if not (o[1].__name__ == 'curbs' and not (z0 <= o[0] < z1))]
        if name == 'far':
            ob.append((899.0, far_extra))
        opts = dict(lights=lights(z0, z1))
        if name == 'far':
            opts.update(blur=0.8)
        layers.append(('b_' + name, pz, _band_painter(G, tiles, ob, z0, z1, fog=(m['fog'], 0.3, 200)), opts))

    def fg(cv):
        sk.foliage(cv, -60, -360, 300, '#3a6a3a', seed=7)
        sk.foliage(cv, 1150, -420, 280, '#3a6a3a', seed=8)
        sk.foliage(cv, 1180, 2150, 240, '#2f5a3a', seed=9)
    layers.append(('fg', 0.55, fg, dict(blur=10)))
    return layers, dict(ground=G, ground_y=1600, h0=h0, vx=vx, tower=(548, h0 + 6))


# =============================================================================== SUPERMARKET
def _shelf_tex(w, h, seed, pudding=False):
    """Long shelving unit face: 5 shelves of boxes, cans and bottles; pudding=True fills it with pudding cups."""
    s = surface(w, h)
    cv = s.getCanvas()
    cv.drawRect(skia.Rect.MakeWH(w, h), fill('#d8dce4'))
    r = rng(seed)
    rows = 5
    rh = h / (rows + 0.6)
    cols = ['#d8483a', '#3f8ac8', '#e8b040', '#2f8a6a', '#8a4ab0', '#f08a3a', '#e86a8a', '#5ab0d8', '#f2ece0']
    for i in range(rows):
        y1 = (i + 1) * rh + rh * 0.3
        x = 6
        while x < w - 20:
            if pudding:
                pw = 54
                cup = path_poly([(x, y1 - 66), (x + pw, y1 - 66), (x + pw - 8, y1 - 4), (x + 8, y1 - 4)])
                cv.drawPath(cup, fill('#f4ece0')); cv.drawPath(cup, ink(2.5))
                cv.drawRect(skia.Rect.MakeLTRB(x + 4, y1 - 52, x + pw - 4, y1 - 30), fill('#6a3a26'))
                cv.drawRect(skia.Rect.MakeLTRB(x - 2, y1 - 72, x + pw + 2, y1 - 64), fill('#3f8ac8'))
                x += pw + 6
                continue
            kind = r.random()
            c = r.choice(cols)
            if kind < 0.55:
                bw, bh = r.uniform(40, 80), r.uniform(70, rh * 0.85)
                cv.drawRect(skia.Rect.MakeLTRB(x, y1 - bh, x + bw, y1 - 2), fill(c))
                cv.drawRect(skia.Rect.MakeLTRB(x + bw * 0.15, y1 - bh * 0.7, x + bw * 0.85, y1 - bh * 0.45), fill('#ffffff', 0.7))
                cv.drawRect(skia.Rect.MakeLTRB(x, y1 - bh, x + bw, y1 - 2), ink(2.5))
            elif kind < 0.8:
                bw = 34
                for j in range(2):
                    yy = y1 - 2 - (j + 1) * 46
                    cv.drawPath(rrect(x, yy, bw, 44, 6), fill(c)); cv.drawPath(rrect(x, yy, bw, 44, 6), ink(2))
            else:
                bw = 30
                bot = path_smooth([(x + 6, y1 - 2), (x + 4, y1 - 70), (x + 10, y1 - 90), (x + 12, y1 - 110), (x + 18, y1 - 110),
                                   (x + 20, y1 - 90), (x + 26, y1 - 70), (x + 24, y1 - 2)], tension=0.2)
                cv.drawPath(bot, fill(c, 0.85)); cv.drawPath(bot, ink(2))
            x += bw + r.uniform(2, 8)
        cv.drawRect(skia.Rect.MakeLTRB(0, y1, w, y1 + 18), fill('#a8acb8'))
        cv.drawRect(skia.Rect.MakeLTRB(0, y1 + 18, w, y1 + 30), fill('#f2c640'))          # price rail
        for px in range(30, int(w), 160):
            cv.drawRect(skia.Rect.MakeLTRB(px, y1 + 16, px + 46, y1 + 32), fill('#ffffff'))
        cv.drawLine(0, y1, w, y1, ink(2.5))
    return s.makeImageSnapshot()


def supermarket(mood):
    """A supermarket aisle in deep perspective: product shelves on both sides (pudding cups on the right),
    glossy floor tiles, ceiling tiles with fluorescent strips, a hanging DESSERTS sign, a cart close to the lens."""
    from .interiors import room_box
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    back = (400, 760, 680, 1180)

    def aisle(cv):
        room_box(cv, back,
                 back_tex=tx.stone_blocks(560, 840, bw=140, bh=210, base='#e8e4dc', seed=31),
                 left_tex=_shelf_tex(2400, 1200, 32), right_tex=_shelf_tex(2400, 1200, 33, pudding=True),
                 floor_tex=tx.checker_tiles(1400, 1400, size=140, c1='#f0ece4', c2='#d8d4cc', gloss=True),
                 ceil_tex=tx.ceiling_tiles(1400, 1000, size=140), right_shade=0.08, left_shade=0.14)
        # back wall: freezer doors
        for k in range(3):
            x0 = back[0] + 20 + k * 86
            cv.drawPath(rrect(x0, back[1] + 140, 76, 260, 4), fill('#bcd8e8')); cv.drawPath(rrect(x0, back[1] + 140, 76, 260, 4), ink(2.5))
        # fluorescent strips receding along the ceiling
        for k in range(7):
            t0 = 0.12 + k * 0.12
            def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            yy = -900 + (back[1] + 900) * (1 - (1 - t0) ** 2.2)
            ww = 520 * (1 - t0) ** 2.2 + 40
            q = [(540 - ww / 2, yy), (540 + ww / 2, yy), (540 + ww / 2 * 0.9, yy + ww * 0.08), (540 - ww / 2 * 0.9, yy + ww * 0.08)]
            cv.drawPath(path_poly(q), fill('#fffaf0')); cv.drawPath(path_poly(q), ink(2))
            E.append((540, yy + ww * 0.04, ww))
        # hanging aisle sign
        cv.drawLine(470, 300, 470, 420, stroke('#2a2232', 4)); cv.drawLine(610, 300, 610, 420, stroke('#2a2232', 4))
        sg = rrect(400, 420, 280, 110, 14)
        cv.drawPath(sg, fill('#2a4f8a')); cv.drawPath(sg, ink(4))
        draw_text(cv, 'AISLE 5', 540, 462, 30, '#f2c640', align='center')
        draw_text(cv, 'DESSERTS', 540, 506, 38, '#ffffff', align='center')

    def lights_aisle(cv, mm):
        for (x, y, ww) in E:
            halo(cv, x, y, ww * 0.9, (255, 250, 230), 0.35, core=0.2)
        pool(cv, 540, 1700, 520, 120, (255, 250, 230), 0.25)

    def near(cv):
        # a small pyramid of pudding cups on a low crate, peeking in at the bottom-left corner
        cv.drawPath(rrect(-240, 1800, 470, 300, 10), fill('#b07a48')); cv.drawPath(rrect(-240, 1800, 470, 300, 10), ink(6))
        for k in range(3):
            cv.drawLine(-240, 1850 + k * 70, 230, 1850 + k * 70, stroke('#7a4a2e', 6))
        for row, n in enumerate((4, 3, 2)):
            for i in range(n):
                x = -210 + row * 48 + i * 96
                y = 1800 - row * 88
                cup = path_poly([(x, y - 84), (x + 84, y - 84), (x + 73, y), (x + 11, y)])
                cv.drawPath(cup, fill('#f4ece0')); cv.drawPath(cup, ink(5))
                cv.drawRect(skia.Rect.MakeLTRB(x + 6, y - 64, x + 78, y - 38), fill('#6a3a26'))
                cv.drawPath(rrect(x - 6, y - 96, 96, 15, 5), fill('#3f8ac8')); cv.drawPath(rrect(x - 6, y - 96, 96, 15, 5), ink(4))
        tag = rrect(120, 1560, 150, 80, 10)
        cv.drawPath(tag, fill('#f2c640')); cv.drawPath(tag, ink(5))
        draw_text(cv, '25\u00a2', 195, 1617, 48, '#b8322f')

    return [
        ('aisle', 1.5, aisle, dict(lights=lights_aisle)),
        ('near', 0.62, near, dict(blur=12)),
    ], dict(ground_y=1500)


# =============================================================================== FLOOD overlay
def flood_painter(level, mood):
    """Water standing at y = level in set pixels: translucent blue body, a wavy foam line, ripples and reflections."""
    m = MOODS[mood]

    def paint(cv):
        top = path_smooth([(-600 + k * 120, level + math.sin(k * 1.3) * 10) for k in range(20)] + [(1700, 2600), (-600, 2600)],
                          tension=0.4)
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((0, level), (0, level + 700), ['#5aa8d8', '#2a5a9a']))
        p.setAlphaf(0.78)
        cv.drawPath(top, p)
        crest = path_smooth([(-600 + k * 120, level + math.sin(k * 1.3) * 10) for k in range(20)], close=False, tension=0.4)
        cv.drawPath(crest, stroke('#f4fbff', 12, 0.9))
        cv.drawPath(crest, ink(3, 0.7))
        r = rng(51)
        for k in range(40):
            x = r.uniform(-300, 1400)
            y = level + 40 + r.uniform(0, 900) ** 1.0
            w = r.uniform(40, 120) * (0.6 + (y - level) / 900)
            cv.drawPath(path_smooth([(x - w, y), (x, y - 6), (x + w, y)], close=False), stroke('#e8f6ff', 4, 0.55))
    return paint
