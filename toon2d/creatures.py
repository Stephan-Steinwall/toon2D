"""Non-human cast: animals and vehicles drawn in the toon2d ink style.

Every draw function takes (cv, x, y, scale, t, mood_name, dir, st) with the feet / wheels on the ground at (x, y),
dir = 1 facing right, and st the actor state (pose, expr, torso colour and per-creature options).
REGISTRY maps the cast "type" to (draw function, head offset (dx, dy, r) in units) so the director can frame faces.
"""
import math
import skia
from .paint import fill, stroke, ink, shade, path_poly, path_smooth, rrect, ellipse
from .light import grade_color, MOODS

INK = '#2f232e'
W = 6.0
RIDER_DY = 250       # a rider in pose 'sit' goes at y = horse y - RIDER_DY * horse scale (x - 10 * dir * scale)


def _g(mood_name):
    m = MOODS[mood_name]
    return lambda c: grade_color(c, m)


def _eye(cv, g, x, y, r, t, seed=0.0, look=(0.3, 0.0)):
    if (t * 0.37 + seed) % 1.0 < 0.035:
        cv.drawLine(x - r, y, x + r, y, ink(4.5))
        return
    cv.drawPath(ellipse(x, y, r, r * 1.1), fill(g('#ffffff'))); cv.drawPath(ellipse(x, y, r, r * 1.1), ink(4))
    cv.drawCircle(x + look[0] * r * 0.4, y + look[1] * r * 0.4, r * 0.5, fill(INK))
    cv.drawCircle(x + look[0] * r * 0.4 + r * 0.18, y - r * 0.22, r * 0.18, fill('#ffffff'))


# ----------------------------------------------------------------------------------------------- emu
def draw_emu(cv, x, y, s, t, mood_name='day', dir=1, st=None):
    """Tall shaggy emu, about 440 units tall. pose 'run' animates the legs; expr 'shocked' opens the beak."""
    st = st or {}
    g = _g(mood_name)
    col = st.get('torso', '#6e5e4e')
    run = st.get('pose') == 'run'
    ph = t * 2 * math.pi * (2.2 if run else 0.0)
    bob = math.sin(t * 2 * math.pi / 2.2) * 3 + (abs(math.sin(ph)) * -10 if run else 0)
    cv.save(); cv.translate(x, y); cv.scale(s * dir, s); cv.translate(0, bob)
    # legs (behind the body): thigh hidden in feathers, backward knee, three toes
    for k, sh in ((0, -0.15), (1, 0.0)):
        sw = math.sin(ph + k * math.pi) * (40 if run else 0)
        hip = (-10 + k * 30, -190)
        knee = (hip[0] + 18 + sw * 0.6, -105)
        foot = (hip[0] + sw, -6)
        leg = path_poly([hip, knee, foot], close=False)
        cv.drawPath(leg, stroke(g(shade('#8a8494', sh)), 16)); cv.drawPath(leg, stroke(INK, 3.5))
        for dx in (-26, 0, 30):
            cv.drawLine(foot[0], foot[1], foot[0] + dx + 6, foot[1] + 4, stroke(g('#7a7484'), 8))
    # shaggy body
    body = path_smooth([(-150, -250), (-120, -330), (-20, -350), (90, -320), (120, -250), (70, -180), (-40, -170), (-130, -190)])
    cv.drawPath(body, fill(g(col)))
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    cv.drawPath(ellipse(-30, -190, 150, 50), fill(g('#2a1e30'), 0.22))
    for k in range(26):                                     # drooping feather strokes
        fx = -140 + (k * 37) % 250
        fy = -330 + (k * 53) % 140
        cv.drawPath(path_smooth([(fx, fy), (fx - 6, fy + 26), (fx - 16, fy + 44)], close=False), stroke(g(shade(col, -0.25)), 5))
    cv.restore()
    for k in range(9):                                      # ragged hem
        hx = -130 + k * 28
        cv.drawPath(path_poly([(hx, -186 + (k % 2) * 8), (hx + 12, -160 + (k % 3) * 6), (hx + 26, -184)], close=True), fill(g(col)))
    cv.drawPath(body, ink(W))
    # long neck with blue skin near the head
    neck = path_smooth([(70, -300), (110, -380), (98, -470), (120, -520), (150, -512), (140, -460), (150, -380), (115, -290)])
    cv.drawPath(neck, fill(g(col)))
    cv.save(); cv.clipPath(neck, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(60, -540, 200, -440), fill(g('#7aa2d8')))
    cv.restore()
    cv.drawPath(neck, ink(W))
    # head and beak
    hx, hy = 138, -528
    cv.drawPath(ellipse(hx, hy, 40, 34), fill(g('#5a4a42'))); cv.drawPath(ellipse(hx, hy, 40, 34), ink(W))
    if st.get('expr') == 'shocked':
        cv.drawPath(path_poly([(hx + 28, hy - 6), (hx + 82, hy - 14), (hx + 30, hy + 2)]), fill(g('#3a3036'))); cv.drawPath(path_poly([(hx + 28, hy - 6), (hx + 82, hy - 14), (hx + 30, hy + 2)]), ink(3.5))
        cv.drawPath(path_poly([(hx + 28, hy + 6), (hx + 76, hy + 20), (hx + 30, hy + 14)]), fill(g('#3a3036'))); cv.drawPath(path_poly([(hx + 28, hy + 6), (hx + 76, hy + 20), (hx + 30, hy + 14)]), ink(3.5))
    else:
        bk = path_smooth([(hx + 26, hy - 4), (hx + 84, hy + 2), (hx + 28, hy + 14)])
        cv.drawPath(bk, fill(g('#3a3036'))); cv.drawPath(bk, ink(3.5))
    _eye(cv, g, hx + 6, hy - 8, 16, t, 0.6, look=(0.6, 0.0))
    cv.restore()


# ---------------------------------------------------------------------------------------------- horse
def draw_horse(cv, x, y, s, t, mood_name='day', dir=1, st=None):
    """Chestnut horse in profile, back about 300 units up. A rider sits at (x - 10 * dir * scale, y - RIDER_DY * scale)
    in pose 'sit', drawn in front of the horse. Options: saddle (default true), pose 'walk' animates the legs."""
    st = st or {}
    g = _g(mood_name)
    col = st.get('torso', '#a8603a')
    walk = st.get('pose') in ('walk', 'run')
    ph = t * 2 * math.pi * 1.4
    br = math.sin(t * 2 * math.pi / 2.8)
    cv.save(); cv.translate(x, y); cv.scale(s * dir, s)
    legs = [(-120, -0.18, 0), (110, -0.18, math.pi), (-90, 0.0, math.pi), (140, 0.0, 0)]
    for lx, sh, off in legs[:2]:
        _horse_leg(cv, g, col, lx, sh, (math.sin(ph + off) * 22) if walk else 0)
    # tail
    tail = path_smooth([(-180, -250), (-240, -200 + br * 4), (-250, -110), (-215, -130), (-200, -210)])
    cv.drawPath(tail, fill(g('#3a2420'))); cv.drawPath(tail, ink(W))
    # body
    body = path_smooth([(-190, -250), (-150, -300), (60, -300), (150, -290), (180, -220), (140, -170), (-150, -170), (-195, -200)])
    cv.drawPath(body, fill(g(col)))
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    cv.drawPath(ellipse(0, -165, 220, 40), fill(g('#2a1e30'), 0.25))
    cv.drawPath(ellipse(-60, -280, 90, 16), fill(g('#ffffff'), 0.15))
    cv.restore()
    cv.drawPath(body, ink(W))
    for lx, sh, off in legs[2:]:
        _horse_leg(cv, g, col, lx, sh, (math.sin(ph + off) * 22) if walk else 0)
    # neck and head
    neck = path_smooth([(100, -290), (170, -400), (210, -450), (260, -430), (230, -360), (180, -240)])
    cv.drawPath(neck, fill(g(col))); cv.drawPath(neck, ink(W))
    head = path_smooth([(196, -458), (240, -480), (330, -400), (338, -372), (300, -360), (220, -400)])
    cv.drawPath(head, fill(g(col))); cv.drawPath(head, ink(W))
    cv.drawPath(ellipse(320, -382, 8, 6), fill(INK))
    ear = path_poly([(214, -470), (222, -510), (238, -474)])
    cv.drawPath(ear, fill(g(col))); cv.drawPath(ear, ink(4))
    mane = path_smooth([(196, -470), (150, -400), (110, -310), (130, -300), (172, -390), (214, -452)])
    cv.drawPath(mane, fill(g('#3a2420'))); cv.drawPath(mane, ink(4))
    cv.drawPath(path_smooth([(262, -430), (300, -400)], close=False), stroke(g('#f4ece0'), 10))   # blaze
    _eye(cv, g, 256, -436, 12, t, 0.3, look=(0.5, 0.1))
    if st.get('saddle', True):
        sad = path_smooth([(-70, -300), (-50, -330), (40, -330), (60, -300), (40, -250), (-60, -250)])
        cv.drawPath(sad, fill(g('#6a3a26'))); cv.drawPath(sad, ink(5))
        cv.drawPath(rrect(-80, -262, 150, 20, 6), fill(g('#b8322f'))); cv.drawPath(rrect(-80, -262, 150, 20, 6), ink(4))
    cv.restore()


def _horse_leg(cv, g, col, lx, sh, sw):
    leg = path_poly([(lx - 20, -200), (lx + 18, -200), (lx + 12 + sw, -24), (lx - 12 + sw, -24)])
    cv.drawPath(leg, fill(g(shade(col, sh)))); cv.drawPath(leg, ink(5))
    cv.drawPath(rrect(lx - 20 + sw, -30, 40, 30, 6), fill(g('#2a2232'))); cv.drawPath(rrect(lx - 20 + sw, -30, 40, 30, 6), ink(4))


# ----------------------------------------------------------------------------------------- office fish
def draw_fish(cv, x, y, s, t, mood_name='day', dir=1, st=None):
    """A fish standing on its tail fin, about 330 units tall, with a shirt collar and tie (tie: false removes them).
    expr: happy, smug, shocked."""
    st = st or {}
    g = _g(mood_name)
    col = st.get('torso', '#f08a3a')
    sway = math.sin(t * 2 * math.pi / 2.4) * 3
    cv.save(); cv.translate(x, y); cv.scale(s * dir, s); cv.rotate(sway)
    tail = path_smooth([(-10, -40), (-80, 0), (-30, -10), (0, -2), (30, -10), (80, 0), (10, -40)])
    cv.drawPath(tail, fill(g(shade(col, -0.12)))); cv.drawPath(tail, ink(W))
    body = path_smooth([(0, -40), (-90, -130), (-96, -230), (-50, -310), (20, -330), (80, -290), (96, -200), (80, -110)])
    cv.drawPath(body, fill(g(col)))
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    cv.drawPath(ellipse(30, -160, 70, 110), fill(g('#fff0d0'), 0.55))
    for k in range(4):
        cv.drawPath(path_smooth([(-80 + k * 20, -200 + k * 24), (-60 + k * 20, -186 + k * 24), (-40 + k * 20, -200 + k * 24)], close=False), stroke(g(shade(col, -0.25)), 4))
    cv.drawPath(ellipse(-70, -150, 50, 120), fill(g('#2a1e30'), 0.18))
    cv.restore()
    cv.drawPath(body, ink(W))
    fin = path_smooth([(-60, -300), (-110, -330), (-120, -270), (-90, -250)])
    cv.drawPath(fin, fill(g(shade(col, -0.12)))); cv.drawPath(fin, ink(4.5))
    side = path_smooth([(50, -170), (110, -150 + sway * 3), (96, -120 + sway * 3), (48, -140)])
    cv.drawPath(side, fill(g(shade(col, -0.12)))); cv.drawPath(side, ink(4.5))
    _eye(cv, g, 30, -250, 26, t, 0.1, look=(0.5, 0.0))
    expr = st.get('expr', 'happy')
    if expr == 'shocked':
        cv.drawPath(ellipse(74, -206, 12, 14), fill(g('#7a2a3a'))); cv.drawPath(ellipse(74, -206, 12, 14), ink(4))
    else:
        m = skia.Path(); m.moveTo(52, -212); m.quadTo(74, -196 if expr == 'happy' else -204, 88, -214)
        cv.drawPath(m, ink(4.5))
    if expr == 'smug':
        cv.drawLine(6, -282, 54, -276, ink(5))
    if st.get('tie', True):
        coll = path_poly([(-20, -126), (40, -150), (60, -120), (20, -100)])
        cv.drawPath(coll, fill(g('#f4f1ea'))); cv.drawPath(coll, ink(4))
        tie = path_poly([(24, -118), (40, -122), (46, -60), (30, -44), (20, -62)])
        cv.drawPath(tie, fill(g('#2a4fa8'))); cv.drawPath(tie, ink(4))
    cv.restore()


# ---------------------------------------------------------------------------------------------- truck
def draw_truck(cv, x, y, s, t, mood_name='day', dir=1, st=None):
    """1930s flatbed truck in profile, about 300 units tall and 640 long, cab facing dir. Options: torso (paint
    colour), gun: true mounts a machine gun on a post in the bed, pose 'drive' bounces the body."""
    st = st or {}
    g = _g(mood_name)
    col = st.get('torso', '#6a7a4a')
    drive = st.get('pose') in ('drive', 'run', 'walk')
    bounce = math.sin(t * 2 * math.pi * 3.1) * 4 if drive else 0
    cv.save(); cv.translate(x, y); cv.scale(s * dir, s)
    cv.save(); cv.translate(0, bounce)
    # chassis and bed
    cv.drawPath(rrect(-330, -120, 560, 26, 6), fill(g('#2a2232'))); cv.drawPath(rrect(-330, -120, 560, 26, 6), ink(5))
    bed = rrect(-330, -175, 360, 58, 4)
    cv.drawPath(bed, fill(g('#8a5a36')))
    for k in range(6):
        cv.drawLine(-330 + k * 60, -175, -330 + k * 60, -117, stroke(g('#5a3a26'), 3))
    cv.drawPath(bed, ink(5))
    for px in (-320, -200, -80, 20):                         # side stakes
        cv.drawPath(rrect(px, -240, 14, 70, 3), fill(g('#7a4a2e'))); cv.drawPath(rrect(px, -240, 14, 70, 3), ink(4))
    cv.drawPath(rrect(-330, -232, 364, 14, 4), fill(g('#7a4a2e'))); cv.drawPath(rrect(-330, -232, 364, 14, 4), ink(4))
    # cab
    cab = path_smooth([(30, -110), (30, -300), (60, -320), (150, -320), (170, -250), (170, -110)], tension=0.2)
    cv.drawPath(cab, fill(g(col)))
    cv.save(); cv.clipPath(cab, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(120, -330, 180, -100), fill(g('#2a1e30'), 0.2))
    cv.restore()
    cv.drawPath(cab, ink(W))
    win = path_poly([(56, -290), (140, -290), (156, -240), (56, -240)])
    cv.drawPath(win, fill(g('#bcd8e8'))); cv.drawPath(win, ink(4))
    cv.drawLine(70, -282, 96, -250, stroke('#ffffff', 5, 0.6))
    # hood, grille, lamp
    hood = path_smooth([(170, -245), (300, -230), (322, -200), (322, -112), (170, -112)], tension=0.2)
    cv.drawPath(hood, fill(g(col))); cv.drawPath(hood, ink(W))
    for k in range(5):
        cv.drawLine(190 + k * 24, -228, 190 + k * 24, -130, stroke(g(shade(col, -0.25)), 4))
    cv.drawPath(rrect(318, -230, 22, 118, 6), fill(g('#b8b4c4'))); cv.drawPath(rrect(318, -230, 22, 118, 6), ink(4))
    cv.drawCircle(300, -248, 18, fill(g('#f8f0c0'))); cv.drawCircle(300, -248, 18, ink(4))
    # fenders
    for fx in (-210, 250):
        fd = skia.Path(); fd.addArc(skia.Rect.MakeLTRB(fx - 86, -190, fx + 86, -20), 180, 180)
        cv.drawPath(fd, fill(g(shade(col, -0.1)))); cv.drawPath(fd, ink(5))
    if st.get('gun'):                                          # Lewis-style gun on a post: jacketed barrel, pan magazine
        cv.drawPath(rrect(-176, -320, 18, 150, 4), fill(g('#3a3440'))); cv.drawPath(rrect(-176, -320, 18, 150, 4), ink(4))
        cv.save(); cv.translate(-166, -330); cv.rotate(-8)
        cv.drawPath(rrect(-90, -18, 120, 36, 10), fill(g('#4a4450'))); cv.drawPath(rrect(-90, -18, 120, 36, 10), ink(4))   # stock + body
        cv.drawPath(rrect(20, -16, 150, 32, 12), fill(g('#3a3440'))); cv.drawPath(rrect(20, -16, 150, 32, 12), ink(4))     # jacket
        for k in range(5):
            cv.drawLine(36 + k * 26, -14, 36 + k * 26, 14, stroke(g('#2a2632'), 3))
        cv.drawPath(rrect(168, -6, 40, 12, 4), fill(g('#2a2632'))); cv.drawPath(rrect(168, -6, 40, 12, 4), ink(3))
        cv.drawPath(ellipse(-10, -30, 52, 14), fill(g('#2a2632'))); cv.drawPath(ellipse(-10, -30, 52, 14), ink(4))         # pan magazine
        cv.restore()
    cv.restore()
    for wx in (-210, 250):                                  # wheels stay on the ground
        cv.drawCircle(wx, -62, 62, fill(g('#2a2232'))); cv.drawCircle(wx, -62, 62, ink(W))
        cv.drawCircle(wx, -62, 30, fill(g('#b8b4c4'))); cv.drawCircle(wx, -62, 30, ink(4))
        a = t * (6 if drive else 0)
        for k in range(3):
            aa = a + k * 2 * math.pi / 3
            cv.drawLine(wx, -62, wx + math.cos(aa) * 26, -62 + math.sin(aa) * 26, stroke(g('#6a6474'), 4))
    cv.restore()


# ---------------------------------------------------------------------------------------------- wagon
def draw_wagon(cv, x, y, s, t, mood_name='day', dir=1, st=None):
    """Big covered freight wagon (blue boat-shaped bed, red wheels, white canvas), about 420 units tall and 620 long.
    Put horses in front of it (higher x when dir is 1). pose 'walk' turns the wheels."""
    st = st or {}
    g = _g(mood_name)
    col = st.get('torso', '#3a6aa8')
    roll = t * 2.0 if st.get('pose') in ('walk', 'run') else 0.0
    cv.save(); cv.translate(x, y); cv.scale(s * dir, s)
    # canvas bonnet with hoops
    bon = path_smooth([(-300, -250), (-330, -400), (-220, -440), (0, -430), (220, -440), (330, -400), (300, -250)])
    cv.drawPath(bon, fill(g('#f2ece0')))
    cv.save(); cv.clipPath(bon, doAntiAlias=True)
    for k in range(6):
        hx = -250 + k * 100
        cv.drawPath(path_smooth([(hx - 10, -250), (hx, -432), (hx + 10, -250)], close=False), stroke(g('#d8d0c0'), 6))
    cv.drawPath(ellipse(0, -250, 340, 40), fill(g('#2a1e30'), 0.18))
    cv.restore()
    cv.drawPath(bon, ink(W))
    # boat-shaped bed
    bed = path_smooth([(-330, -300), (-280, -170), (280, -170), (330, -300), (200, -260), (-200, -260)], tension=0.25)
    cv.drawPath(bed, fill(g(col)))
    cv.save(); cv.clipPath(bed, doAntiAlias=True)
    for k in range(8):
        cv.drawLine(-320, -280 + k * 16, 320, -280 + k * 16, stroke(g(shade(col, -0.2)), 2.5))
    cv.restore()
    cv.drawPath(bed, ink(W))
    cv.drawPath(rrect(-300, -175, 600, 22, 6), fill(g('#b8322f'))); cv.drawPath(rrect(-300, -175, 600, 22, 6), ink(5))
    cv.drawPath(rrect(280, -160, 160, 14, 6), fill(g('#7a4a2e'))); cv.drawPath(rrect(280, -160, 160, 14, 6), ink(4))  # tongue
    for wx, r in ((-200, 92), (200, 76)):
        cv.drawCircle(wx, -r, r, fill(g('#b8322f'), 0.0)); cv.drawCircle(wx, -r, r, stroke(g('#b8322f'), 14)); cv.drawCircle(wx, -r, r, ink(4))
        for k in range(10):
            aa = roll + k * math.pi / 5
            cv.drawLine(wx, -r, wx + math.cos(aa) * r, -r + math.sin(aa) * r, stroke(g('#b8322f'), 6))
        cv.drawCircle(wx, -r, 16, fill(g('#5a3a26'))); cv.drawCircle(wx, -r, 16, ink(4))
    cv.restore()


def _dino(cv, x, y, s, t, mood_name='day', dir=1, st=None):
    from .prehistoric import draw_dino
    st = st or {}
    draw_dino(cv, x, y, s, t, mood_name, dir=dir, expr=st.get('expr', 'happy'), col=st.get('torso', '#5ab88a'))


# type -> (draw, head (dx, dy, r) in units; dx is mirrored by dir)
REGISTRY = {
    'dino': (_dino, (110, -245, 85)),
    'emu': (draw_emu, (138, -528, 60)),
    'horse': (draw_horse, (270, -420, 80)),
    'fish': (draw_fish, (20, -230, 100)),
    'truck': (draw_truck, (100, -230, 120)),
    'wagon': (draw_wagon, (0, -320, 160)),
}
