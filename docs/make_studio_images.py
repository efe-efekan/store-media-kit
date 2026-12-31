#!/usr/bin/env python3
"""Builds the pictures of docs/STUDIO.md from the fictional plant-care example.

    python3 examples/make_plants.py                                   # once
    for d in iphone69 ipad13 android_phone; do python3 kit.py shots examples/plants --locale en --device $d; done
    python3 kit.py shots examples/plants --slides 5                   # every language
    python3 docs/make_studio_images.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from kit.common import font_css, render_html, url  # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'images')
SHOT = lambda dev, loc, n: url(os.path.join(ROOT, 'examples', 'plants', 'out', 'screenshots', dev, loc, f'{n:02d}.png'))
CARD = 'border-radius:22px;box-shadow:0 26px 50px rgba(40,36,32,.28);display:block'


def picture(name, w, h, body, back='#ddd6cc'):
    png = os.path.join(OUT, name + '.png')
    render_html(f'<!doctype html><html><head><meta charset="utf-8">{font_css("en")[0]}</head><body style="margin:0;width:{w}px;height:{h}px;overflow:hidden;position:relative;'
                f'background:{back};color:#1b1b1f;font-family:Archivo,sans-serif">{body}</body></html>', png, w, h)
    from PIL import Image
    Image.open(png).convert('RGB').save(png[:-4] + '.jpg', quality=88, optimize=True)
    os.remove(png)
    print(f'wrote docs/images/{name}.jpg')


def anatomy():
    """Three pages with numbered marks; the numbers are explained beside them (and in docs/STUDIO.md)."""
    w, h = 430, 934
    marks = {5: [(1, .09, .10), (2, .955, .235), (3, .955, .42), (4, .19, .86), (5, .43, .885), (6, .945, .885)], 2: [(7, .955, .37), (8, .60, .80), (9, .87, .66)], 8: [(10, .955, .34), (1, .06, .60), (11, .5, .89)]}
    words = {1: 'Headline: two short lines, black, condensed', 2: 'Notification: the app’s own reminder text', 3: 'Large art on the edges, partly behind the device', 4: 'The real app, whole and readable', 5: 'White box: the promise', 6: 'Accent box: the reason to believe it',
             7: 'Glass box: one label of the screen, enlarged', 8: 'Glass scale: value, range, two proofs', 9: 'A device with a real side', 10: 'Device hangs from the top: a change of rhythm', 11: 'Stat cards: strong point, focus, progress'}
    body = ''
    for i, (page, dots) in enumerate(marks.items()):
        body += f'<div style="position:absolute;left:{50+i*(w+34)}px;top:50px"><img src="{SHOT("iphone69", "en", page)}" style="width:{w}px;{CARD}">' + ''.join(
            f'<b style="position:absolute;left:{x*w-20:.0f}px;top:{y*h-20:.0f}px;width:40px;height:40px;border-radius:50%;background:#1f5bff;color:#fff;border:3px solid #fff;box-shadow:0 6px 14px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:800">{n}</b>' for n, x, y in dots) + '</div>'
    legend = ''.join(f'<div style="display:flex;gap:16px;align-items:center;margin-bottom:22px;font-size:25px;font-weight:560;line-height:1.2"><b style="flex:none;width:40px;height:40px;border-radius:50%;background:#1f5bff;color:#fff;display:flex;align-items:center;justify-content:center;font-size:21px">{n}</b>{t}</div>' for n, t in words.items())
    picture('studio-anatomy', 1960, 1034, body + f'<div style="position:absolute;left:1452px;top:62px;width:460px">{legend}</div>')


def main():
    row = lambda pages: '<div style="display:flex;gap:28px;justify-content:center;margin-bottom:28px">' + ''.join(f'<img src="{SHOT("iphone69", "en", n)}" style="width:360px;{CARD}">' for n in pages) + '</div>'
    picture('studio', 1640, 1690, f'<div style="padding-top:44px">{row((1, 2, 3, 4))}{row((5, 6, 7, 8))}</div>')
    anatomy()
    lab = lambda s: f'<div style="text-align:center;font-weight:700;font-size:26px;margin-top:18px">{s}</div>'
    picture('studio-devices', 1640, 830, '<div style="display:flex;gap:56px;justify-content:center;align-items:flex-end;padding-top:46px">' + ''.join(
        f'<div><img src="{SHOT(d, "en", 5)}" style="height:680px;{CARD}">{lab(t)}</div>' for d, t in (('iphone69', 'iPhone 6.9"'), ('ipad13', 'iPad 13"'), ('android_phone', 'Android phone'))) + '</div>')
    picture('studio-languages', 1640, 780, '<div style="display:flex;gap:24px;justify-content:center;padding-top:46px">' + ''.join(
        f'<div><img src="{SHOT("iphone69", l, 5)}" style="width:290px;{CARD}">{lab(t)}</div>' for l, t in (('en', 'English'), ('tr', 'Türkçe'), ('de', 'Deutsch'), ('ja', '日本語'), ('ar', 'العربية'))) + '</div>')


if __name__ == '__main__':
    main()
