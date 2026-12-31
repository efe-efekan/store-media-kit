#!/usr/bin/env python3
"""Builds docs/images/styles.jpg: the ready-made styles side by side, rendered from the example apps.

    python3 examples/make_examples.py && python3 examples/make_plants.py      # once: example captures + art
    python3 docs/make_style_images.py

bold / sticker / outline use the habit tracker (a regular app), studio the plant-care app, game the tile puzzle.
Each style is rendered from a temporary copy of the example with only `style` (and a few brand
colours) changed, so the picture always shows what `"style": "<name>"` really produces.
"""
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from kit import screens  # noqa: E402
from kit.common import load_config, render_html, url  # noqa: E402

EX = os.path.join(ROOT, 'examples')
OUT = os.path.join(ROOT, 'docs', 'images', 'styles.jpg')

# style → (example, brand colours on top of the style, sentence-case captions?)
VARIANTS = [
    ('bold', 'habits', None, False),
    ('sticker', 'habits', {'top': '#f4fbf8', 'mid': '#e3f5ee', 'bottom': '#c9ecdd',
                           'headline': '#0b3d31', 'accent_box': '#0f9d7a'}, True),
    ('outline', 'habits', {'top': '#5fe0b8', 'mid': '#22c08f', 'bottom': '#0f9d7a', 'glow': 'rgba(255,255,255,.25)',
                           'headline_outline': '#064636'}, False),
    ('studio', 'plants', None, False),
    ('game', 'tiles', None, False),
]
LABELS = {
    'bold': ('bold', 'default · upper-case headline, brand gradient, caption pill'),
    'sticker': ('sticker', 'sentence case, line 2 on a sticker box · most apps'),
    'outline': ('outline', 'thick outline · bright or busy backgrounds'),
    'studio': ('studio', 'calm background, large floating pieces, gold hero · premium apps'),
    'game': ('game', 'in-game screen fills the image · games'),
}


def sentence(line, first):
    """'BUILD BETTER' / 'HABITS.' → 'Build better' / 'habits.' (one sentence over two lines)."""
    if not line.isupper():
        return line
    low = line.lower()
    return low[:1].upper() + low[1:] if first else low


def render_variant(style, example, colours, lower, work):
    src = os.path.join(EX, example)
    dst = os.path.join(work, style)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('out', 'video', 'node_modules'))
    cfg = json.load(open(os.path.join(dst, 'media.json'), encoding='utf-8'))
    if style != 'bold':
        cfg['style'] = style
    if colours is not None:
        cfg['theme'] = dict(colours)          # the style's own look, with this app's brand colours
    if style == 'game':
        for s in cfg['slides']:
            s['layout'] = 'fullscreen'
    pages = (1, 5) if style == 'studio' else (1, 2)
    json.dump(cfg, open(os.path.join(dst, 'media.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    texts = os.path.join(dst, 'texts', 'en.json')
    t = json.load(open(texts, encoding='utf-8'))
    for s in t['slides']:
        if lower:
            s['line1'], s['line2'] = sentence(s['line1'], True), sentence(s['line2'], False)
        if style != 'bold':
            s['pill'] = ''
    json.dump(t, open(texts, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    screens.render(load_config(dst), 'en', 'iphone69', only=set(pages))
    return [os.path.join(dst, 'out', 'screenshots', 'iphone69', 'en', f'0{n}.png') for n in pages]


def main():
    work = tempfile.mkdtemp(prefix='smk_styles_')
    try:
        cols = []
        for style, example, colours, lower in VARIANTS:
            shots = render_variant(style, example, colours, lower, work)
            name, note = LABELS[style]
            imgs = ''.join(f'<img src="{url(p)}" style="width:170px;border-radius:16px;box-shadow:0 18px 36px rgba(0,0,0,.4)">'
                           for p in shots)
            cols.append(f'<div style="text-align:center"><div style="display:flex;gap:12px">{imgs}</div>'
                        f'<div style="font-weight:800;font-size:30px;margin-top:18px">"style": "{name}"</div>'
                        f'<div style="font-size:17px;opacity:.8;margin-top:6px;max-width:352px">{note}</div></div>')
        html = ('<!doctype html><html><head><meta charset="utf-8"></head>'
                '<body style="margin:0;width:2000px;height:540px;color:#fff;font-family:-apple-system,Helvetica,sans-serif;'
                'background:radial-gradient(1200px 600px at 20% 0%,#2b3a8f 0,transparent 60%),#0d1024">'
                f'<div style="display:flex;gap:36px;justify-content:center;padding:40px 30px 0">{"".join(cols)}</div>'
                '</body></html>')
        png = os.path.join(work, 'styles.png')
        render_html(html, png, 2000, 540)
        from PIL import Image
        Image.open(png).convert('RGB').save(OUT, quality=86, optimize=True)
        print('wrote docs/images/styles.jpg')
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
