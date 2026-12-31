"""App Store screenshot compositor (one PNG per slide, per locale, per device).

Layout (designed on the 1320x2868 iPhone canvas, scaled for other devices):
  * a two-line headline at the top (line 1 light, line 2 in the accent colour),
    auto-shrunk to fit, both lines the same size;
  * the real app capture inside a device frame, pulled up right under the
    headline and bleeding off the bottom edge (fills the canvas);
  * optional decorations (your own app art) in the corners;
  * a short "pill" caption at the bottom.
"""
import os
import random

from . import studio
from .common import DEVICES, clean_capture, font_css, image_size, load_texts, project_path, render_html, url

BASE_W, BASE_H = 1320, 2868

def confetti_svg(theme, w, h, seed):
    colors = theme.get('confetti') or []
    if not colors:
        return ''
    rnd = random.Random(seed)
    k = w / BASE_W
    out = []
    for _ in range(int(46 * (w * h) / (BASE_W * BASE_H))):
        x = rnd.randint(0, w)
        y = rnd.randint(0, h)
        s = rnd.randint(10, 22) * k
        out.append(f'<rect x="{x}" y="{y}" width="{s*1.8:.0f}" height="{s:.0f}" rx="{s/2:.0f}" fill="{rnd.choice(colors)}" '
                   f'opacity="{theme.get("confetti_opacity", .45)}" transform="rotate({rnd.randint(0, 180)} {x} {y})"/>')
    return f'<svg class="layer" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(out)}</svg>'


def device_html(cfg, shot, dev, slide, k):
    """Device frame with the capture inside. Its `top` is set later by the page script.

    Default: a clean phone / tablet drawn in CSS (no third-party artwork). A project can use its
    own bezel PNG instead: media.json "frame_png": {"src": "art/frame.png", "w": 1470, "h": 3000,
    "screen": [75, 67, 1320, 2866], "radius": 175} (screen = x, y, w, h of the opening)."""
    tilt = slide.get('tilt', 0)
    width_frac = slide.get('device_width', cfg.get('device_width', 0.864 if dev['frame'] == 'phone' else 0.84))
    pw = dev['w'] * width_frac
    fp = cfg.get('frame_png')
    if fp and dev['frame'] == 'phone':
        s = pw / fp['w']
        sx, sy, sw, sh = (v * s for v in fp['screen'])
        return (f'<div class="device" id="device" style="left:{(dev["w"]-pw)/2:.1f}px;top:0;width:{pw:.1f}px;height:{fp["h"]*s:.1f}px;transform:rotate({tilt}deg)">'
                f'<img class="screen" src="{url(shot)}" style="left:{sx:.1f}px;top:{sy:.1f}px;width:{sw:.1f}px;height:{sh:.1f}px;border-radius:{fp.get("radius", 0)*s:.1f}px">'
                f'<img class="bezel" src="{url(project_path(cfg, fp["src"]))}"></div>')
    iw, ih = image_size(shot)
    phone = dev['frame'] == 'phone'
    bezel = pw * (0.045 if phone else 0.028)
    sw = pw - 2 * bezel
    sh = sw * ih / iw
    outer_r = pw * (0.16 if phone else 0.05)
    inner_r = max(outer_r - bezel, pw * 0.02)
    notch = ''
    if dev['notch'] == 'island':
        nw, nh = sw * 0.3, sw * 0.085
        notch = (f'<div class="notch" style="left:{(pw-nw)/2:.1f}px;top:{bezel + sw*0.03:.1f}px;width:{nw:.1f}px;'
                 f'height:{nh:.1f}px;border-radius:{nh/2:.1f}px"></div>')
    elif dev['notch'] == 'punch':
        d = sw * 0.045
        notch = (f'<div class="notch" style="left:{(pw-d)/2:.1f}px;top:{bezel + sw*0.03:.1f}px;width:{d:.1f}px;'
                 f'height:{d:.1f}px;border-radius:50%"></div>')
    buttons = ''
    if phone:
        bw = pw * 0.012
        buttons = (f'<i class="btn" style="right:{-bw:.1f}px;top:{sh*0.2:.1f}px;width:{bw:.1f}px;height:{sh*0.09:.1f}px"></i>'
                   f'<i class="btn" style="left:{-bw:.1f}px;top:{sh*0.16:.1f}px;width:{bw:.1f}px;height:{sh*0.05:.1f}px"></i>'
                   f'<i class="btn" style="left:{-bw:.1f}px;top:{sh*0.23:.1f}px;width:{bw:.1f}px;height:{sh*0.05:.1f}px"></i>')
    return (f'<div class="device drawn" id="device" style="left:{(dev["w"]-pw)/2:.1f}px;top:0;width:{pw:.1f}px;height:{sh + 2*bezel:.1f}px;'
            f'padding:{bezel:.1f}px;border-radius:{outer_r:.1f}px;transform:rotate({tilt}deg)">{buttons}'
            f'<img src="{url(shot)}" style="display:block;width:{sw:.1f}px;height:{sh:.1f}px;object-fit:cover;border-radius:{inner_r:.1f}px">'
            f'{notch}</div>')


def deco_html(cfg, d, sx, sy, rtl=False, locale='en'):
    # "{locale}" in src picks a per-language image, e.g. "art/{locale}_badge.png".
    src = project_path(cfg, d['src'].replace('{locale}', locale))
    if '{locale}' in d['src'] and not os.path.exists(src):
        src = project_path(cfg, d['src'].replace('{locale}', cfg.get('fallback_locale', 'en')))
    if rtl and cfg.get('mirror_rtl', True):  # right-to-left: decorations swap sides with the headline
        d = dict(d, x=BASE_W - d['x'] - d['w'], rot=-d.get('rot', 0))
    t = f'rotate({d.get("rot", 0)}deg)' + (' scaleX(-1)' if d.get('flip') else '')
    cls = 'deco badge' if d.get('badge') else 'deco'
    return (f'<img class="{cls}" src="{url(src)}" style="left:{d["x"]*sx:.0f}px;top:{d["y"]*sy:.0f}px;'
            f'width:{d["w"]*sx:.0f}px;transform:{t};z-index:{d.get("z", 5)}">')


def raw_capture(cfg, locale, device, n, slide):
    """raw/<device>/<locale>/NN.png, else raw/<device>/en/NN.png (captures without text serve every
    locale), with the system status bar removed (common.clean_capture)."""
    raw = project_path(cfg, cfg.get('raw_dir', 'raw'), device)
    name = slide.get('raw', f'{n:02d}.png')
    for loc in (locale, cfg.get('fallback_locale', 'en')):
        p = os.path.join(raw, loc, name)
        if os.path.exists(p):
            return clean_capture(cfg, p, device)
    raise SystemExit(f'missing capture: {os.path.join(raw, locale, name)} (or {cfg.get("fallback_locale", "en")})')


# Display faces whose files have no dotted capital I (U+0130); İ is drawn as I plus the font's own dot.
NO_IDOT_FONTS = {'TitanOne'}
IDOT_TOP = -0.04  # where the drawn dot sits above the I (em from the letter box top)


def page_fullscreen(cfg, locale, device, n, slide, text):
    """"fullscreen" layout (common for games): the in-game capture fills the whole canvas, no device
    frame, and a rounded brand panel at the bottom carries a two-line caption in a bold rounded font
    (line 1 gold, line 2 white, both outlined). The capture should be clean: no buttons, no HUD."""
    dev = DEVICES[device]
    W, H = dev['w'], dev['h']
    k = W / BASE_W
    th = cfg['theme']
    head, fam, lh, direction = font_css(locale)
    fam = fam.replace('Archivo', cfg.get('fullscreen', {}).get('font', 'TitanOne'), 1)  # rounded game-style display face
    sx, sy = W / BASE_W, H / BASE_H
    decos = ''.join(deco_html(cfg, d, sx, sy, direction == 'rtl', locale) for d in slide.get('fs_decos', []))
    shot = raw_capture(cfg, locale, device, n, slide)
    fs = cfg.get('fullscreen', {})
    panel_h = H * fs.get('panel_height', 0.2)
    top = fs.get('panel_top', th['top'])
    bottom = fs.get('panel_bottom', th['bottom'])
    rim = fs.get('panel_rim', th['accent'])
    ink = fs.get('outline', '#0b2a7a')
    gold_a, gold_b = fs.get('line1_colors', [th['accent'], '#ff9f1a'])
    line2 = fs.get('line2_color', '#ffffff')
    focus = slide.get('focus_y', fs.get('focus_y', 0))  # 0 = keep the top of the capture, 1 = keep the bottom
    # Game-banner lettering (like most casual game store art): letters lean forward (slant, degrees)
    # and each line bows upwards (arc, fraction of the font size); tilt rotates the whole caption.
    slant = slide.get('caption_slant', fs.get('slant', -9))
    arc = slide.get('caption_arc', fs.get('arc', 0.1))
    tilt = slide.get('caption_tilt', fs.get('tilt', 0))
    # The panel's top edge bows upwards like a dome (height of the bow in px); 0 = flat with round corners.
    curve = fs.get('panel_curve', 150) * k
    l1, l2 = text.get('line1', ''), text.get('line2', '')
    if fs.get('upper', True):
        l1, l2 = l1.upper(), l2.upper()
    return f'''<!doctype html><html lang="{locale}" dir="{direction}"><head><meta charset="utf-8">{head}<style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{bottom}}}
.shot{{position:absolute;left:0;top:0;width:{W}px;height:{H - panel_h + curve + 20*k:.0f}px;object-fit:cover;object-position:50% {focus*100:.0f}%}}
.deco{{position:absolute;filter:drop-shadow(0 {26*k:.0f}px {30*k:.0f}px rgba(5,20,80,.45))}}
.badge{{border-radius:50%;border:{12*k:.0f}px solid #fff}}
.panel{{position:absolute;left:0;right:0;bottom:0;height:{panel_h:.0f}px;z-index:6;
  border-radius:50% 50% 0 0 / {curve:.0f}px {curve:.0f}px 0 0;background:linear-gradient(180deg,{top} 0%,{bottom} 100%);
  border-top:{16*k:.0f}px solid {rim};box-shadow:0 -{18*k:.0f}px {40*k:.0f}px rgba(0,0,0,.28), inset 0 {10*k:.0f}px 0 rgba(255,255,255,.18);
  display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 {60*k:.0f}px;box-sizing:border-box}}
.t{{display:block;position:relative;white-space:nowrap;font-family:{fam};font-weight:{'800' if 'Baloo' in fam else '400'};line-height:1.0;letter-spacing:-.005em}}
.t .o{{display:block;color:{ink};-webkit-text-stroke:{22*k:.0f}px {ink};text-shadow:0 {14*k:.0f}px 0 {ink}}}
.t .f{{position:absolute;left:0;top:0}}
/* each letter box gets a margin of paint around it: a bowed (rotated) letter leans out of its box
   and the gold fill (background-clip:text) is only painted inside the box */
.t b{{display:inline-block;font-weight:inherit;white-space:pre;padding:0 .08em;margin:0 -.08em}}
.t1 .f b{{background:linear-gradient(180deg,#fff7c2 0%,{gold_a} 42%,{gold_b} 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.t2 .f{{color:{line2}}}
.t b.idot{{position:relative}}
.t b.idot::after{{content:'';position:absolute;left:50%;top:{IDOT_TOP}em;width:.2em;height:.2em;margin-left:-.1em;border-radius:50%}}
.t .o b.idot::after{{background:{ink};box-shadow:0 0 0 {11*k:.0f}px {ink},0 {14*k:.0f}px 0 {11*k:.0f}px {ink}}}
.t1 .f b.idot::after{{background:#fff7c2}}
.t2 .f b.idot::after{{background:{line2}}}
.cap{{display:flex;flex-direction:column;align-items:center;transform:rotate({tilt}deg) skewX({slant}deg)}}
</style></head><body>
<img class="shot" src="{url(shot)}">
{decos}
<div class="panel" id="panel"><div class="cap" id="cap"><span class="t t1" id="l1"><span class="o">{l1}</span><span class="f">{l1}</span></span><span class="t t2" id="l2"><span class="o">{l2}</span><span class="f">{l2}</span></span></div></div>
<script>
(async () => {{
  await document.fonts.ready;
  const panel = document.getElementById('panel');
  const maxW = panel.clientWidth - {(140 + abs(tilt) * 30 + abs(slant) * 8)*k:.0f}, maxH = panel.clientHeight - {(130 + abs(tilt) * 12)*k:.0f};
  const l1 = document.getElementById('l1'), l2 = document.getElementById('l2');
  // One <b> per letter (same in the outline and the fill layer) so each line can bow upwards.
  const ARC = {arc};
  const NO_IDOT = {'true' if fs.get('font', 'TitanOne') in NO_IDOT_FONTS else 'false'};
  // Scripts that join letters (Devanagari, Thai, Arabic… — any combining mark) stay one piece:
  // splitting them breaks the shaping (dotted circles), so those lines are slanted but not bowed.
  const split = (el) => el.querySelectorAll('.o, .f').forEach((layer) => {{
    const text = layer.textContent;
    const chars = /[\\p{{M}}\u0600-\u06FF\u0590-\u05FF]/u.test(text) ? [text] : [...text];
    layer.textContent = '';
    chars.forEach((c) => {{
      const b = document.createElement('b');
      // Fonts without a dotted capital I (Turkish/Azerbaijani İ): draw the font's own I and put the
      // font's own full stop over it, so the letter keeps the same weight, outline and fill.
      if (c === 'İ' && NO_IDOT) {{ b.textContent = 'I'; b.className = 'idot'; }} else b.textContent = c;
      layer.appendChild(b);
    }});
  }});
  const bow = (el, size) => {{
    if (!ARC) return;
    el.querySelectorAll('.o, .f').forEach((layer) => {{
      const bs = [...layer.children], n = bs.length;
      bs.forEach((b, i) => {{
        const u = n > 1 ? (i / (n - 1)) * 2 - 1 : 0;           // -1 … 1 across the line
        const y = ARC * size * u * u;                          // middle higher, ends lower
        const r = Math.atan(2 * ARC * size * u / (el.offsetWidth / 2 || 1)) * 180 / Math.PI;
        b.style.transform = `translateY(${{y}}px) rotate(${{r}}deg)`;
      }});
    }});
  }};
  split(l1); split(l2);
  let s = {230*k:.0f};
  const fit = () => {{ l1.style.fontSize = s + 'px'; l2.style.fontSize = s + 'px'; }};
  fit();
  while ((l1.scrollWidth > maxW || l2.scrollWidth > maxW || l1.offsetHeight + l2.offsetHeight + ARC * s * 2 > maxH) && s > 40) {{ s -= 4; fit(); }}
  bow(l1, s); bow(l2, s);
}})();
</script></body></html>'''


def headline_box_css(th, k, center=False, rtl=False):
    """`theme.accent_box` (a colour): the second headline line sits on a rounded, slightly turned
    box of that colour (text colour = `accent`), like a highlighter sticker."""
    box = th.get('accent_box')
    if not box:
        return ''
    turn = th.get('accent_box_turn', -2)
    return (f".hl .l2{{display:inline-block;align-self:{'center' if center else 'flex-start'};background:{box};padding:.02em .22em .1em;margin-top:.12em;"
            f"border-radius:.16em;transform:rotate({turn}deg);transform-origin:{'50%' if center else ('100%' if rtl else '0')} 50%;"
            f"box-shadow:0 {12*k:.0f}px {28*k:.0f}px rgba(0,0,0,.22)}}")


def headline_shadow(th, k):
    """Headline shadow (and outline). With `theme.headline_outline` (a colour) the letters get a solid
    outline `headline_outline_w` design px wide and a deep drop shadow, so they stay readable on light
    backgrounds; lines are spaced so one line's outline never covers the other."""
    oc = th.get('headline_outline')
    if not oc:
        return f"0 {8*k:.0f}px 0 {th['shadow']}"
    w = th.get('headline_outline_w', 14) * k
    drop = th.get('headline_drop', 14) * k
    return (f"0 {drop:.1f}px 0 {oc}, 0 {drop + 10*k:.1f}px {24*k:.0f}px rgba(0,0,0,.30);"
            f"-webkit-text-stroke:{2*w:.1f}px {oc};paint-order:stroke fill;letter-spacing:.012em;"
            f"padding:0 {w:.1f}px;margin-bottom:{w*1.8:.1f}px")


def page(cfg, locale, device, n, slide, text):
    layout = slide.get('layout', cfg.get('layout', 'framed'))
    if layout == 'fullscreen':
        return page_fullscreen(cfg, locale, device, n, slide, text)
    if layout == 'studio':
        shot = None if slide.get('template') == 'hero' else raw_capture(cfg, locale, device, n, slide)
        return studio.page(cfg, locale, device, slide, text, shot)
    dev = DEVICES[device]
    W, H = dev['w'], dev['h']
    sx, sy = W / BASE_W, H / BASE_H
    k = sx
    th = cfg['theme']
    head, fam, lh, direction = font_css(locale)
    decos = ''.join(deco_html(cfg, d, sx, sy, direction == 'rtl', locale) for d in slide.get('decos', []))
    shot = raw_capture(cfg, locale, device, n, slide)
    weight = cfg.get('headline_weight', 900)
    stretch = cfg.get('headline_stretch', '62%')
    sparks = ''
    if th.get('sparks'):
        spark = lambda side, lines: (f'<svg class="spark" style="{side}:{150*k:.0f}px" viewBox="0 0 70 90"><g stroke="{th["accent"]}" '
                                     f'stroke-width="10" stroke-linecap="round">{lines}</g></svg>')
        sparks = (spark('left', '<line x1="60" y1="10" x2="40" y2="30"/><line x1="66" y1="45" x2="30" y2="45"/><line x1="60" y1="80" x2="40" y2="60"/>')
                  + spark('right', '<line x1="10" y1="10" x2="30" y2="30"/><line x1="4" y1="45" x2="40" y2="45"/><line x1="10" y1="80" x2="30" y2="60"/>'))
    pill = text.get('pill', '')
    # Room for a corner decoration on the side the headline ends (mirrored for right-to-left).
    hl_far = cfg.get('headline_right', 186)
    # A centred headline keeps the same free space on both sides (it stays centred and clear of corner art).
    hl_near = hl_far if cfg.get('headline_align') == 'center' else 64
    return f'''<!doctype html><html lang="{locale}" dir="{direction}"><head><meta charset="utf-8">{head}<style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;background:
  radial-gradient(ellipse {900*k:.0f}px {800*k:.0f}px at 50% {1700*sy:.0f}px, {th['glow']}, rgba(255,255,255,0) 70%),
  linear-gradient(180deg, {th['top']} 0%, {th['mid']} 45%, {th['bottom']} 100%);}}
.layer{{position:absolute;left:0;top:0}}
.deco{{position:absolute;filter:drop-shadow(0 {26*k:.0f}px {30*k:.0f}px rgba(5,20,80,.45))}}
.badge{{border-radius:50%;border:{12*k:.0f}px solid #fff;box-shadow:0 {18*k:.0f}px 0 rgba(10,40,120,.35)}}
.hl{{position:absolute;left:{(hl_far if direction == 'rtl' else hl_near)*k:.0f}px;right:{(hl_near if direction == 'rtl' else hl_far)*k:.0f}px;top:{60*sy:.0f}px;height:{slide.get('headline_height', cfg.get('headline_height', 620))*sy:.0f}px;display:flex;flex-direction:column;z-index:7;{'align-items:center;text-align:center' if cfg.get('headline_align') == 'center' else ''}}}
.hl span{{display:block;font-family:{fam};font-weight:{weight};font-stretch:{stretch};line-height:{lh};letter-spacing:-.005em;white-space:nowrap;
  text-transform:{'uppercase' if cfg.get('headline_upper', True) else 'none'};text-shadow:{headline_shadow(th, k)}}}
.l1{{color:{th['headline']}}} .l2{{color:{th['accent']}}}
{headline_box_css(th, k, cfg.get('headline_align') == 'center', direction == 'rtl')}
.device{{position:absolute;z-index:4;filter:drop-shadow(0 {50*k:.0f}px {60*k:.0f}px rgba(5,25,90,.55));transform-origin:50% 50%;box-sizing:border-box}}
.device .screen{{position:absolute;object-fit:cover}}
.device .bezel{{position:absolute;left:0;top:0;width:100%;height:100%}}
.device.drawn{{background:linear-gradient(145deg,#3a3f47,{th['device_body']} 18%,{th['device_body']} 82%,#2b3038);
  box-shadow:inset 0 0 0 {3*k:.0f}px rgba(255,255,255,.12), inset 0 0 0 {7*k:.0f}px {th['device_body']}}}
.device .notch{{position:absolute;background:#050607}}
.device .btn{{position:absolute;background:#2a2e35;border-radius:{4*k:.0f}px}}
.pill{{position:absolute;left:50%;bottom:{70*sy:.0f}px;transform:translateX(-50%);z-index:9;background:{th['pill_bg']};color:{th['pill_ink']};
  font-family:{fam};font-weight:900;font-stretch:75%;font-size:{82*k:.0f}px;letter-spacing:.02em;padding:{22*k:.0f}px {64*k:.0f}px {24*k:.0f}px;
  border-radius:999px;white-space:nowrap;box-shadow:0 {14*k:.0f}px 0 {th['pill_edge']}, 0 {30*k:.0f}px {50*k:.0f}px rgba(0,0,0,.3)}}
.spark{{position:absolute;bottom:{80*sy:.0f}px;z-index:9;width:{70*k:.0f}px;height:{90*k:.0f}px}}
</style></head><body>
{confetti_svg(th, W, H, n)}
{decos}
<div class="hl" id="hl"><span class="l1">{text.get('line1', '')}</span><span class="l2">{text.get('line2', '')}</span></div>
{device_html(cfg, shot, dev, slide, k)}
{sparks if pill else ''}
{f'<div class="pill" id="pill">{pill}</div>' if pill else ''}
<script>
(async () => {{
  await document.fonts.ready;
  const box = document.getElementById('hl');
  const maxW = box.clientWidth, maxH = box.clientHeight;
  const l1 = box.querySelector('.l1'), l2 = box.querySelector('.l2');
  // Both lines start large and shrink until they fit; then they share the smaller size.
  // `headline_max` caps the size so short headlines match the others (one scale across the set).
  // A caption's `size` (design px) sets one headline size for a whole locale; it only shrinks if a line would not fit.
  let s1 = {text.get('size', cfg.get('headline_max', 360))*k:.0f}, s2 = {text.get('size', cfg.get('headline_max', 360))*k:.0f};
  const fit = () => {{ l1.style.fontSize = s1 + 'px'; l2.style.fontSize = s2 + 'px'; }};
  fit();
  while (l1.scrollWidth > maxW && s1 > 40) {{ s1 -= 4; fit(); }}
  while (l2.scrollWidth > maxW && s2 > 40) {{ s2 -= 4; fit(); }}
  const s = Math.min(s1, s2); s1 = s2 = s; fit();
  while (box.scrollHeight > maxH && s1 > 40) {{ s1 -= 4; s2 -= 4; fit(); }}
  document.body.dataset.hsize = s1 / {k};  // read by `headline_uniform` (design px)
  // Device right under the headline's real height.
  const textH = (l1.textContent ? l1.offsetHeight : 0) + (l2.textContent ? l2.offsetHeight : 0);
  // `device_top` pins the device (design px); otherwise it sits right under the headline.
  document.getElementById('device').style.top = {('%.0f' % (cfg['device_top']*sy)) if 'device_top' in cfg else '(box.offsetTop + textH + %.0f)' % (cfg.get('device_gap', 46)*k)} + 'px';
  const pill = document.getElementById('pill');
  if (pill) {{ let ps = {78*k:.0f}; while (pill.offsetWidth > {1000*k:.0f} && ps > 30) {{ ps -= 2; pill.style.fontSize = ps + 'px'; }} }}
}})();
</script></body></html>'''


def uniform_headlines(cfg, locale, device, slides, texts):
    """`headline_uniform`: one headline size for every slide of a locale, the largest that fits the
    longest line (measured in Chrome with the locale's own fonts)."""
    import re
    from .common import dump_dom
    dev = DEVICES[device]
    sizes = []
    for n, (slide, text) in enumerate(zip(slides, texts), start=1):
        probe = dict(text, size=cfg.get('headline_max', 360))
        dom = dump_dom(page(cfg, locale, device, n, slide, probe), dev['w'], dev['h'])
        m = re.search(r'data-hsize="([0-9.]+)"', dom)
        if m:
            sizes.append(float(m.group(1)))
    if not sizes:
        return texts
    size = min(sizes)
    print(f'{locale}: headline size {size:.0f}')
    return [dict(t, size=size) for t in texts]


def render(cfg, locale, device='iphone69', only=None):
    texts = load_texts(cfg, locale)['slides']
    slides = cfg['slides']
    if len(texts) != len(slides):
        raise SystemExit(f'{locale}: {len(texts)} texts for {len(slides)} slides')
    dev = DEVICES[device]
    out_dir = project_path(cfg, cfg.get('out_dir', 'out'), 'screenshots', device, locale)
    written = []
    if cfg.get('headline_uniform'):
        texts = uniform_headlines(cfg, locale, device, slides, texts)
    for n, (slide, text) in enumerate(zip(slides, texts), start=1):
        if only and n not in only:
            continue
        out = os.path.join(out_dir, f'{n:02d}.png')
        render_html(page(cfg, locale, device, n, slide, text), out, dev['w'], dev['h'])
        written.append(out)
        print('wrote', os.path.relpath(out, cfg['_dir']))
    return written
