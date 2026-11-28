"""Render preview sheets of characters, creatures, props and sets (no captions).

python tools/preview_sheets.py OUT_DIR [--sets name:mood[:flood=Y],...] [--cast]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

import skia  # noqa: E402
from toon2d.paint import surface, fill  # noqa: E402
from toon2d.text import draw_text  # noqa: E402
from toon2d.sets import build_set  # noqa: E402
from toon2d.scene import composite, W, H  # noqa: E402
from toon2d.director import cam_from_frame  # noqa: E402
from toon2d.character import make, draw_character  # noqa: E402
from toon2d.creatures import REGISTRY as CREATURES, RIDER_DY  # noqa: E402
from toon2d.render import hold_fn  # noqa: E402


def set_still(name, mood, cache, frame=(540, 960, 1920), **kw):
    layers, _ = build_set(name, mood, cache, **kw)
    s = surface(W, H)
    cv = s.getCanvas()
    cv.clear(skia.ColorWHITE)
    composite(cv, layers, cam_from_frame(list(frame) + [0.0]), 0.0, mood)
    return s.makeImageSnapshot()


def sets_sheet(specs, out, cache):
    tw, th = 360, 640
    cols = min(4, len(specs))
    rows = (len(specs) + cols - 1) // cols
    s = surface(cols * tw, rows * (th + 40))
    cv = s.getCanvas()
    cv.clear(skia.Color(24, 18, 30))
    for i, sp in enumerate(specs):
        parts = sp.split(':')
        name, mood = parts[0], parts[1]
        kw = {}
        for p in parts[2:]:
            k, v = p.split('=')
            kw[k] = float(v)
        img = set_still(name, mood, cache, **kw)
        x, y = (i % cols) * tw, (i // cols) * (th + 40)
        cv.drawImageRect(img, skia.Rect.MakeXYWH(x, y, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
        label = '%s / %s' % (name, mood) + (' + flood' if kw.get('flood') else '')
        draw_text(cv, label, x + 12, y + th + 28, 20, '#f2ece0', align='left')
    s.makeImageSnapshot().save(out, skia.kJPEG)


def cast_sheet(out):
    """Rows: new characters and hats, creatures and vehicles, held props."""
    Wd, Hd = 2700, 1750
    s = surface(Wd, Hd)
    cv = s.getCanvas()
    cv.clear(skia.Color(216, 220, 234))
    draw_text(cv, 'new characters, creatures and props', Wd / 2, 60, 46, '#2f232e')

    def label(x, y, txt):
        draw_text(cv, txt, x, y, 30, '#2f232e')

    # row 1: characters
    y = 700
    row = [('soldier', dict(), 'soldier'), ('soldier', dict(pose='point', expr='angry'), 'soldier: point'),
           ('emperor', dict(pose='hips', expr='smug'), 'emperor'), ('worker', dict(pose='hold', hold='pudding', expr='happy'), 'hold: pudding'),
           ('cashier', dict(pose='hold', hold='ticket', expr='happy'), 'hold: ticket'),
           ('kid', dict(pose='hold', hold='bigsign:MARKETING', expr='smug', dir=-1), 'hold: bigsign (facing left)')]
    for i, (arch, over, txt) in enumerate(row):
        x = 230 + i * 440
        hold = over.pop('hold', None)
        sp = make(arch, **over)
        hf = hold_fn(hold)
        if hf:
            sp['hold_fn'] = hf
        draw_character(cv, sp, x, y, 1.0, 0.4, 'day')
        label(x, y + 60, txt)
    # row 2: creatures
    y = 1500
    items = [('emu', dict(), 0.75, 'emu'), ('emu', dict(pose='run', expr='shocked'), 0.75, 'emu: run, shocked'),
             ('horse', dict(), 0.75, 'horse (+ knight riding)'), ('fish', dict(expr='smug'), 0.95, 'office fish'),
             ('truck', dict(gun=True), 0.62, 'truck (gun: true)'), ('wagon', dict(), 0.55, 'freight wagon')]
    xs = [190, 560, 980, 1440, 1860, 2380]
    for (typ, st, sc, txt), x in zip(items, xs):
        draw, _ = CREATURES[typ]
        dx = -60 if typ in ('horse',) else 0
        draw(cv, x + dx, y, sc, 0.4, 'day', dir=1, st=st)
        if typ == 'horse':
            rider = make('knight', pose='sit', expr='smug')
            draw_character(cv, rider, x + dx - 8 * sc, y - RIDER_DY * sc, 0.62, 0.4, 'day')
        label(x, y + 60, txt)
    s.makeImageSnapshot().save(out, skia.kJPEG)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--sets', default='')
    ap.add_argument('--cast', action='store_true')
    ap.add_argument('--cache', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cache = a.cache or os.path.join(a.out, '.cache')
    if a.cast:
        cast_sheet(os.path.join(a.out, 'preview_cast.jpg'))
    if a.sets:
        sets_sheet(a.sets.split(','), os.path.join(a.out, 'preview_sets.jpg'), cache)
