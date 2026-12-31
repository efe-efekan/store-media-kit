"""The `studio` look: a calm warm background, a black condensed headline, a softly lit device and a few
large "paper" and "glass" pieces around it that enlarge what matters on the screen.

Every slide picks a `template`:
  hero    dark background (your picture), gold headline, score boxes with pointers, a strip of features
  phone   headline, device, two info boxes at the bottom (device bleeds off when there are no boxes)
  angled  the device turned in 3D with a real side, glass boxes in front of it
  top     the device hangs from the top edge, headline in the middle, stat cards below
and adds `floats` (cards, art, glass, notes, a banner), `metrics`, `boxes`, `stats`, `scores`, `strip`.

Texts: a value like "@strength" is looked up in the caption file: slides[n].t.strength.
Sizes are design px on a 1320x2868 canvas. Floats hang on the device's edges (`side`, `at`), so one
config fits phones and tablets, and right-to-left languages get a mirrored layout.
Guide with pictures: docs/STUDIO.md.
"""
import math

from .common import CYRILLIC, DEVICES, SCRIPT_FONTS, font_css, image_size, project_path, script_key, url

BASE_W, BASE_H = 1320, 2868

ICONS = {
    'timer': '<circle cx="32" cy="36" r="22"/><path d="M32 36V23M24 5h16"/>',
    'star': '<path d="M32 6l7.500 16.500 18 2-13.300 12.300 3.600 18L32 45.800 16.200 54.800l3.600-18L6.500 24.500l18-2z"/>',
    'bell': '<path d="M13 46h38c-5-5-6-9-6-18a13 13 0 00-26 0c0 9-1 13-6 18zM27 55h10M32 9v5"/>',
    'calendar': '<rect x="8" y="12" width="48" height="44" rx="10"/><path d="M8 27h48M21 6v11M43 6v11M23 41l7 6 12-12"/>',
    'scan': '<path d="M8 20V8h12M44 8h12v12M56 44v12H44M20 56H8V44M22 32h20"/>',
    'sun': '<circle cx="32" cy="32" r="11"/><path d="M32 5v7M32 52v7M5 32h7M52 32h7M13 13l5 5M46 46l5 5M13 51l5-5M46 18l5-5"/>',
    'moon': '<path d="M50 38A21 21 0 0126 14a21 21 0 1024 24z"/>',
    'lock': '<rect x="12" y="28" width="40" height="28" rx="8"/><path d="M20 28v-7a12 12 0 0124 0v7"/>',
    'target': '<circle cx="32" cy="32" r="18"/><path d="M32 6v14M32 44v14M6 32h14M44 32h14"/>',
    'check': '<circle cx="32" cy="32" r="25"/><path d="M21 33l8 8 15-17"/>',
    'heart': '<path d="M32 54S8 40 8 23a13 13 0 0124-7 13 13 0 0124 7c0 17-24 31-24 31z"/>',
    'bolt': '<path d="M36 5L12 37h17l-3 22 26-34H34z"/>',
    'drop': '<path d="M32 6s18 20 18 33a18 18 0 01-36 0C14 26 32 6 32 6z"/>',
    'leaf': '<path d="M12 52C8 24 26 10 54 10c0 30-14 44-36 40M12 56c4-14 14-24 26-30"/>',
    'chart': '<path d="M8 56h48M16 46V32M32 46V14M48 46V24"/>',
    'camera': '<rect x="6" y="17" width="52" height="38" rx="9"/><circle cx="32" cy="36" r="10"/><path d="M22 17l4-8h12l4 8"/>',
}


def icon(name, size, color, width=5.5, fill='none'):
    body = ICONS.get(name)
    if body is None:
        raise SystemExit(f'unknown icon "{name}" (one of: {", ".join(sorted(ICONS))})')
    return (f'<svg width="{size:.0f}" height="{size:.0f}" viewBox="0 0 64 64" fill="{fill}" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" style="flex:none;display:block">{body}</svg>')


def headline_face(locale):
    """(font-family, weight, stretch, line-height) of the condensed display headline for a locale.
    Anton draws Latin; other scripts use their own heavy face, never a fake-bold of a thin one."""
    key = script_key(locale)
    if key == 'vi':
        return 'Archivo', 900, '62%', 1.16
    if key in CYRILLIC:
        return 'FiraXC, Anton', 900, '100%', 1.06
    if key in SCRIPT_FONTS:
        return f'{SCRIPT_FONTS[key][1]}, sans-serif', 900, '100%', 1.36 if key in ('th', 'hi') else 1.22
    return "Anton, 'Arial Narrow', sans-serif", 400, '100%', 1.17


class Slide:
    """One slide on one device: resolves texts, scales design px and knows where the device sits."""

    def __init__(self, cfg, locale, device, slide, text, shot):
        self.cfg, self.locale, self.slide, self.text, self.shot = cfg, locale, slide, text, shot
        self.dev = DEVICES[device]
        self.W, self.H = self.dev['w'], self.dev['h']
        # Tablets are wide but short: pieces follow the height there, so they never crowd the device.
        self.u = min(self.W / BASE_W, self.H / BASE_H * 1.25)
        self.head, self.family, _, self.dir = font_css(locale)
        self.rtl = self.dir == 'rtl' and cfg.get('mirror_rtl', True)
        self.th = cfg['theme']
        self.accent = self.th.get('studio_accent', '#ff6b57')
        self.box = (0, 0, 0, 0)          # device x, y, w, h

    def px(self, v):
        return v * self.u

    def t(self, value):
        """"@key" → the caption file's text, anything else as it is."""
        if isinstance(value, str) and value.startswith('@'):
            words = self.text.get('t', {})
            if value[1:] not in words:
                raise SystemExit(f'texts/{self.locale}.json: slide text "{value[1:]}" is missing (slides[n].t.{value[1:]})')
            return words[value[1:]]
        return '' if value is None else str(value)

    def art(self, src):
        return url(project_path(self.cfg, src.replace('{locale}', self.locale)))

    # ---------- device ----------
    def aspect(self):
        w, h = image_size(self.shot)
        return h / w

    def flat_device(self, w, y, bottom=None):
        """A device drawn in CSS with a metal edge. `bottom` hangs it from the top edge instead of `y`."""
        phone = self.dev['frame'] == 'phone'
        edge, rim = max(2, w * .0056), w * (.029 if phone else .040)
        sw = w - 2 * rim
        h = sw * self.aspect() + 2 * rim
        if bottom is not None:
            y = bottom - h
        x = (self.W - w) / 2
        self.box = (x, y, w, h)
        r = w * (.165 if phone else .062)
        notch = ''
        if self.dev['notch'] == 'island':
            notch = f'<i style="position:absolute;left:35.5%;width:29%;top:{rim + sw*.031:.1f}px;height:{sw*.083:.1f}px;border-radius:99px;background:#000"></i>'
        elif self.dev['notch'] == 'punch':
            d = sw * .045
            notch = f'<i style="position:absolute;left:{(w-d)/2:.1f}px;top:{rim + sw*.03:.1f}px;width:{d:.1f}px;height:{d:.1f}px;border-radius:50%;background:#000"></i>'
        a, b, c = w * .11, w * .04, w * .011
        return (f'<div style="position:absolute;z-index:4;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;border-radius:{r:.1f}px;'
                'background:linear-gradient(105deg,#4b4642,#b3ada4 16%,#55504b 36%,#ddd7ce 56%,#4d4844 76%,#958f87);'
                f'box-shadow:{a:.0f}px {a*.8:.0f}px {a*1.3:.0f}px rgba(52,47,43,.36),{b:.0f}px {b*.85:.0f}px {b*1.25:.0f}px rgba(40,36,32,.28),{c:.0f}px {c*.8:.0f}px {c*1.3:.0f}px rgba(30,26,22,.22)">'
                f'<div style="position:absolute;inset:{edge:.1f}px;border-radius:{r-edge:.1f}px;background:#050506"></div>'
                f'<img src="{url(self.shot)}" style="position:absolute;left:{rim:.1f}px;top:{rim:.1f}px;width:{sw:.1f}px;height:{sw*self.aspect():.1f}px;border-radius:{r-rim:.1f}px">{notch}</div>')

    def angled_device(self, w, y):
        """The device turned in 3D. Its side is a stack of thin layers: CSS cannot extrude a rounded box."""
        phone = self.dev['frame'] == 'phone'
        rim = w * (.030 if phone else .040)
        sw = w - 2 * rim
        h = sw * self.aspect() + 2 * rim
        x = (self.W - w) / 2 - w * .05
        self.box = (x + w * .06, y, w * .90, h)
        r, depth, n = w * (.163 if phone else .062), w * (.168 if phone else .045), 80
        layers = []
        for i in range(n, 0, -1):
            t = i / n
            v = 15 + 24 * math.exp(-((t - .45) / .2) ** 2) if t > .025 else 105
            layers.append(f'<i style="position:absolute;inset:0;border-radius:{r:.1f}px;transform:translateZ({-depth*t:.1f}px);background:rgb({v:.0f},{v:.0f},{v+2:.0f})"></i>')
        notch = ''
        if self.dev['notch'] == 'island':
            notch = f'<i style="position:absolute;left:35.5%;width:29%;top:{rim + sw*.031:.1f}px;height:{sw*.083:.1f}px;border-radius:99px;background:#000"></i>'
        shade = w * .07
        return (f'<div style="position:absolute;inset:0;perspective:{w*7:.0f}px;perspective-origin:50% 55%;'
                f'filter:drop-shadow({shade:.0f}px {shade*.86:.0f}px {shade*.86:.0f}px rgba(52,47,43,.38)) drop-shadow({shade*.26:.0f}px {shade*.23:.0f}px {shade*.26:.0f}px rgba(40,36,32,.28))">'
                f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;transform-style:preserve-3d;transform:rotateZ(-1.5deg) rotateX(5deg) rotateY(-28deg)">'
                f'{"".join(layers)}<div style="position:absolute;inset:0;border-radius:{r:.1f}px;background:#050506;box-shadow:inset 0 0 0 {w*.003:.1f}px #2c2c30"></div>'
                f'<img src="{url(self.shot)}" style="position:absolute;left:{rim:.1f}px;top:{rim:.1f}px;width:{sw:.1f}px;height:{sw*self.aspect():.1f}px;border-radius:{r-rim:.1f}px">{notch}</div></div>')

    # ---------- floating pieces ----------
    def place(self, f, w):
        """Left / top of a float that hangs on a device edge: `side`, `at` (0 top … 1 bottom of the visible
        device), `overlap` (how far it reaches over the device, design px; keep it off the screen's text)."""
        dx, dy, dw, dh = self.box
        side = f.get('side', 'left')
        if self.rtl:
            side = 'left' if side == 'right' else 'right'
        over = self.px(f.get('overlap', 60))
        x = dx + over - w if side == 'left' else dx + dw - over
        off = self.px(f.get('bleed', -14))                     # negative: stay inside the canvas
        x = max(-off, min(x, self.W - w + off))
        visible_top, visible_bottom = max(dy, 0), min(dy + dh, self.H)
        return x, visible_top + (visible_bottom - visible_top) * f.get('at', .5)

    def rot(self, f):
        return -f.get('rot', 0) if self.rtl else f.get('rot', 0)

    def float_html(self, f):
        kind, p = f.get('type', 'card'), self.px
        w = p(f.get('w', {'card': 290, 'art': 420, 'glass': 520, 'note': 0, 'banner': 0}.get(kind, 300)))
        if kind == 'banner':
            return self.banner_html(f)
        if kind == 'note':
            return self.note_html(f)
        x, y = self.place(f, w)
        base = f'position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;transform:rotate({self.rot(f)}deg)'
        if kind == 'art':        # transparent artwork, in front of or behind the device
            z = 3 if f.get('behind') else 6
            return (f'<img src="{self.art(f["src"])}" style="{base};z-index:{z};'
                    f'filter:drop-shadow(0 {p(34):.0f}px {p(30):.0f}px rgba(40,36,32,.38))">')
        if kind == 'card':       # a photo-like square with a dark label
            label = self.t(f.get('label'))
            tag = (f'<span class="fit same-card" data-max="{w-p(36):.0f}" style="position:absolute;left:{p(18):.0f}px;bottom:{p(18):.0f}px;padding:{p(10):.0f}px {p(22):.0f}px;'
                   f'border-radius:{p(28):.0f}px;background:rgba(27,27,31,.88);color:#fff;font-size:{p(31):.1f}px;font-weight:650;white-space:nowrap">{label}</span>') if label else ''
            return (f'<div style="{base};height:{w:.0f}px;z-index:6;border-radius:{w*.17:.0f}px;background:#fff url({self.art(f["src"])}) center/cover;'
                    f'box-shadow:0 {p(30):.0f}px {p(60):.0f}px rgba(40,36,32,.30),0 0 0 {p(8):.0f}px #fff">{tag}</div>')
        if kind == 'glass':
            return f'<div class="glass" style="{base};z-index:7;border-radius:{p(52):.0f}px;padding:{p(38):.0f}px {p(42):.0f}px;box-sizing:border-box">{self.glass_body(f, w - p(84))}</div>'
        raise SystemExit(f'unknown float type "{kind}" (card, art, glass, note, banner)')

    def glass_body(self, f, inner):
        p, t = self.px, self.t
        label = f'<small class="fit" data-max="{inner:.0f}" style="{self.caps(27)}">{t(f.get("label"))}</small>' if f.get('label') else ''
        unit = f'<span style="font-size:.38em;font-weight:600;color:#8a8a93;letter-spacing:0"> {t(f.get("unit"))}</span>' if f.get('unit') else ''
        chips = ''.join(f'<span class="chip" style="padding:{p(11):.0f}px {p(20):.0f}px;border-radius:99px;font-size:{p(26):.1f}px;font-weight:680;white-space:nowrap;'
                        f'{"background:rgba(52,199,89,.16);color:#1e8e3e" if i else "background:rgba(27,27,31,.07)"}">{t(c)}</span>' for i, c in enumerate(f.get('chips', [])))
        chips = f'<div class="row" style="display:flex;gap:{p(14):.0f}px;margin-top:{p(24):.0f}px">{chips}</div>' if chips else ''
        if 'scale' in f:         # name and value on one line, below it a coloured scale with a marker
            at = 100 - f['scale'] if self.rtl else f['scale']
            turn = 270 if self.rtl else 90
            return (f'<div class="row" style="display:flex;justify-content:space-between;align-items:baseline;gap:{p(24):.0f}px"><span style="font-size:{p(50):.1f}px;font-weight:680;white-space:nowrap">{t(f.get("title"))}</span>'
                    f'<span style="{self.num(64)}">{t(f.get("value"))}{unit}</span></div>{label}'
                    f'<div style="position:relative;height:{p(16):.0f}px;border-radius:99px;margin-top:{p(34):.0f}px;background:linear-gradient({turn}deg,#34c759,#b7d94a 55%,#ffb020 78%,#ff6b57)">'
                    f'<i style="position:absolute;left:{at}%;top:50%;width:{p(42):.0f}px;height:{p(42):.0f}px;margin:{-p(21):.0f}px;box-sizing:border-box;border-radius:50%;background:#fff;border:{p(6):.0f}px solid #1b1b1f;box-shadow:0 4px 12px rgba(0,0,0,.28)"></i></div>{chips}')
        bar = self.bar(f.get('bar'), f.get('color', '#34c759'), 18, 18)
        return (f'{label}<div class="fit" data-max="{inner:.0f}" style="font-size:{p(50):.1f}px;font-weight:680;margin-top:{p(8):.0f}px;white-space:nowrap">{t(f.get("title"))}</div>'
                f'<div style="{self.num(132)};line-height:1.05;direction:ltr;text-align:{"right" if self.rtl else "left"}">{t(f.get("value"))}{unit}</div>{bar}{chips}')

    def note_html(self, f):
        """A dark label pill with an icon. Its width follows the text, so it is placed by its outer edge."""
        p = self.px
        x, y = self.place(f, p(f.get('w', 560)))
        side = f.get('side', 'left')
        if self.rtl:
            side = 'left' if side == 'right' else 'right'
        edge = f'left:{p(20):.0f}px' if side == 'left' else f'right:{p(20):.0f}px'
        return (f'<div class="fit" data-max="{p(700):.0f}" style="position:absolute;{edge};top:{y:.0f}px;z-index:7;display:flex;align-items:center;gap:.5em;height:2.3em;padding:0 1em 0 .4em;'
                f'{"padding:0 .4em 0 1em;" if self.rtl else ""}border-radius:99px;background:#1b1b1f;color:#fff;font-size:{p(44):.1f}px;font-weight:650;white-space:nowrap;transform:rotate({self.rot(f)}deg);'
                f'box-shadow:0 {p(24):.0f}px {p(50):.0f}px rgba(40,36,32,.34)"><i style="width:1.6em;height:1.6em;border-radius:50%;background:{self.accent};display:flex;align-items:center;justify-content:center">'
                f'{icon(f.get("icon", "check"), p(40), "#fff")}</i><span>{self.t(f.get("text"))}</span></div>')

    def banner_html(self, f):
        """A notification: the app icon, the app's own reminder sentence, the app name and "now"."""
        p = self.px
        w = min(p(1140), self.W - p(180))
        end = 'left' if self.rtl else 'right'
        return (f'<div style="position:absolute;left:{(self.W-w)/2:.0f}px;width:{w:.0f}px;top:{self.box[1]-p(174):.0f}px;height:{p(200):.0f}px;z-index:8;box-sizing:border-box;border-radius:{p(60):.0f}px;padding:0 {p(40):.0f}px;'
                f'display:flex;align-items:center;gap:{p(32):.0f}px;background:#fff;box-shadow:0 {p(34):.0f}px {p(80):.0f}px rgba(40,36,32,.30)">'
                f'<img src="{self.art(f["icon"])}" style="width:{p(124):.0f}px;height:{p(124):.0f}px;border-radius:{p(30):.0f}px">'
                f'<div><b class="fit" data-max="{w-p(370):.0f}" style="display:block;font-size:{p(46):.1f}px;font-weight:720;white-space:nowrap">{self.t(f.get("text"))}</b>'
                f'<span style="font-size:{p(34):.1f}px;font-weight:500;color:#77777f">{self.t(f.get("app"))}</span></div>'
                f'<span style="position:absolute;{end}:{p(40):.0f}px;top:{p(44):.0f}px;font-size:{p(32):.1f}px;font-weight:500;color:#8b8b93">{self.t(f.get("time"))}</span></div>')

    # ---------- small parts ----------
    def caps(self, size):
        spaced = '' if script_key(self.locale) in SCRIPT_FONTS else f'letter-spacing:{self.px(3):.1f}px;text-transform:uppercase;'
        return f'display:block;font-size:{self.px(size):.1f}px;font-weight:720;color:#8a8a93;white-space:nowrap;{spaced}'

    def num(self, size):
        return f'font-size:{self.px(size):.1f}px;font-weight:780;letter-spacing:-.03em;white-space:nowrap'

    def bar(self, value, color, height, gap):
        if value is None:
            return ''
        return (f'<div style="height:{self.px(height):.0f}px;border-radius:99px;background:rgba(27,27,31,.10);margin-top:{self.px(gap):.0f}px;overflow:hidden">'
                f'<div style="width:{value}%;height:100%;border-radius:99px;background:{color}"></div></div>')

    def metrics_html(self, y):
        p = self.px
        cells = ''.join(f'<div style="flex:1;min-width:0;border-radius:{p(44):.0f}px;padding:{p(28):.0f}px {p(10):.0f}px {p(30):.0f}px;text-align:center;background:linear-gradient(140deg,#fff,#faf8f5);'
                        f'box-shadow:0 {p(22):.0f}px {p(50):.0f}px rgba(40,36,32,.13),inset 0 0 0 2px #fff"><div class="fit same-metric" data-max="{(self.W-p(160))/3-p(24):.0f}" style="display:inline-block;font-size:{p(31):.1f}px;font-weight:600;color:#8a8a93;white-space:nowrap">{self.t(m.get("label"))}</div>'
                        f'<div style="{self.num(76)};line-height:1.15;direction:ltr">{self.t(m.get("value"))}<span style="font-size:.52em;color:#8a8a93;font-weight:600;letter-spacing:0"> {self.t(m.get("unit"))}</span></div></div>'
                        for m in self.slide.get('metrics', []))
        return f'<div style="position:absolute;left:{p(54):.0f}px;right:{p(54):.0f}px;top:{y:.0f}px;display:flex;gap:{p(26):.0f}px;z-index:5">{cells}</div>'

    def boxes_html(self):
        p, out = self.px, []
        w = (self.W - p(128)) / 2
        inner = w - p(88)
        for i, b in enumerate(self.slide['boxes'][:2]):
            look = (f'background:linear-gradient(140deg,color-mix(in srgb,{self.accent} 82%,#fff),{self.accent});color:#fff;box-shadow:0 {p(24):.0f}px {p(56):.0f}px color-mix(in srgb,{self.accent} 38%,transparent)'
                    if i else f'background:#fff;box-shadow:0 {p(20):.0f}px {p(50):.0f}px rgba(40,36,32,.12)')
            out.append(f'<div style="flex:1;height:{p(300):.0f}px;box-sizing:border-box;border-radius:{p(56):.0f}px;padding:{p(42):.0f}px {p(44):.0f}px;{look}">{icon(b.get("icon", "star"), p(64), "#fff" if i else self.accent)}'
                       f'<b class="fit same-box" data-max="{inner:.0f}" style="display:inline-block;margin-top:{p(20):.0f}px;font-size:{p(54):.1f}px;font-weight:760;letter-spacing:-.02em;line-height:1.15;white-space:nowrap">{self.t(b.get("title"))}</b><br>'
                       f'<span class="fit same-sub" data-max="{inner:.0f}" style="display:inline-block;margin-top:{p(8):.0f}px;font-size:{p(32):.1f}px;font-weight:500;white-space:nowrap;{"opacity:.93" if i else "color:#6f6f78"}">{self.t(b.get("text"))}</span></div>')
        return f'<div style="position:absolute;left:{p(50):.0f}px;right:{p(50):.0f}px;bottom:{p(68):.0f}px;display:flex;gap:{p(28):.0f}px;z-index:9">{"".join(out)}</div>'

    def stats_html(self, y):
        p, out = self.px, []
        inner = (self.W - p(150)) / 2 - p(92)
        for i, s in enumerate(self.slide.get('stats', [])[:2]):
            if 'from' in s:      # before → after with a rising curve
                body = self.stat_head(s, inner - p(110)) + (
                    f'<div style="display:flex;align-items:baseline;gap:{p(20):.0f}px;margin-top:{p(4):.0f}px;{"flex-direction:row" }"><span style="{self.num(72)};font-weight:560;color:#8a8a93">{self.t(s["from"])}</span>'
                    f'<span style="font-size:{p(54):.1f}px;color:#8a8a93">{"←" if self.rtl else "→"}</span><b style="{self.num(134)};line-height:1.05">{self.t(s["to"])}</b></div>'
                    f'<svg viewBox="0 0 524 230" preserveAspectRatio="none" style="display:block;width:100%;height:{p(214):.0f}px;margin-top:{p(10):.0f}px;{"transform:scaleX(-1)" if self.rtl else ""}"><defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6c6fe0" stop-opacity=".34"/><stop offset="1" stop-color="#6c6fe0" stop-opacity="0"/></linearGradient></defs>'
                    '<path d="M8 190C90 190 120 150 210 138S330 140 400 92 470 56 510 52V226H8Z" fill="url(#sg)"/><path d="M8 190C90 190 120 150 210 138S330 140 400 92 470 56 510 52" fill="none" stroke="#6c6fe0" stroke-width="9" stroke-linecap="round"/><circle cx="508" cy="52" r="13" fill="#6c6fe0" stroke="#fff" stroke-width="6"/></svg>'
                    f'<span class="fit" data-max="{inner:.0f}" style="display:inline-block;font-size:{p(30):.1f}px;font-weight:500;color:#8a8a93;white-space:nowrap">{self.t(s.get("note"))}</span>')
                if s.get('badge'):
                    body += (f'<i style="position:absolute;{"left" if self.rtl else "right"}:{p(40):.0f}px;top:{p(40):.0f}px;padding:{p(10):.0f}px {p(22):.0f}px;border-radius:99px;background:#ddf3e3;color:#1f9d55;'
                             f'font-size:{p(38):.1f}px;font-weight:760;font-style:normal;direction:ltr">{self.t(s["badge"])}</i>')
            else:                # one or two rows: label, name, big number with a bar
                rows = []
                for r in s.get('rows', [s]):
                    rows.append(self.stat_head(r, inner) + f'<div style="display:flex;align-items:center;gap:{p(26):.0f}px"><b style="{self.num(116)};line-height:1.15">{self.t(r["value"])}</b>'
                                f'<div style="flex:1">{self.bar(r.get("bar"), r.get("color", "#22b573"), 20, 0)}</div></div>')
                body = f'<hr style="border:0;height:3px;background:#eceae6;margin:{p(22):.0f}px 0 {p(26):.0f}px">'.join(rows)
            tilt = (2 if i else -2) * (-1 if self.rtl else 1)
            out.append(f'<div style="position:relative;flex:1;min-width:0;align-self:flex-start;box-sizing:border-box;border-radius:{p(64):.0f}px;padding:{p(44):.0f}px {p(46):.0f}px;background:linear-gradient(150deg,#fff,#faf8f5);transform:rotate({tilt}deg);'
                       f'box-shadow:0 {p(34):.0f}px {p(70):.0f}px rgba(40,36,32,.16),0 4px 10px rgba(40,36,32,.07),inset 0 0 0 2px #fff">{body}</div>')
        return f'<div style="position:absolute;left:{p(54):.0f}px;right:{p(54):.0f}px;top:{y:.0f}px;display:flex;gap:{p(42):.0f}px;z-index:6">{"".join(out)}</div>'

    def stat_head(self, s, inner):
        return (f'<small class="fit" data-max="{inner:.0f}" style="{self.caps(28)};width:max-content">{self.t(s.get("label"))}</small>'
                f'<div class="fit" data-max="{inner:.0f}" style="width:max-content;font-size:{self.px(46):.1f}px;font-weight:680;margin-top:{self.px(6):.0f}px;white-space:nowrap">{self.t(s.get("title"))}</div>')

    # ---------- headline ----------
    def headline_html(self, y, height, gold=False):
        p = self.px
        fam, weight, stretch, lh = headline_face(self.locale)
        l1, l2 = self.text.get('line1', ''), self.text.get('line2', '')
        size = p(self.slide.get('headline_size', self.cfg.get('headline_max', 262 if gold else 188)))
        lines = f'<span>{l1}</span><span>{l2}</span>'
        style = (f'position:absolute;left:0;right:0;top:{y:.0f}px;height:{height:.0f}px;display:flex;flex-direction:column;align-items:center;justify-content:center;'
                 f'font-family:{fam};font-weight:{weight};font-stretch:{stretch};line-height:{lh};font-size:{size:.0f}px;white-space:nowrap')
        if not gold:
            return f'<div id="hl" data-max="{self.W-p(124):.0f}" data-tall="{height:.0f}" style="{style};z-index:5;color:{self.th["headline"]}">{lines}</div>'
        a, b, c = self.th.get('gold', ['#eba548', '#c98531', '#a96206'])
        # Three stacked copies: glow, cream outline, gold fill (a gradient fill cannot carry its own stroke)
        return (f'<div id="hl" data-max="{self.W-p(200):.0f}" data-tall="{height:.0f}" style="{style};z-index:5;color:transparent;-webkit-text-stroke:.115em {self.th.get("gold_edge", "#fefefa")};'
                f'filter:drop-shadow(0 0 {p(17):.0f}px {self.th.get("gold_glow", "#c07a30")});stroke-linejoin:round;paint-order:stroke">{lines}</div>'
                f'<div class="hl2" style="{style};z-index:5;background:none">{"".join(f"""<span style="background:radial-gradient(ellipse at 50% 50%,{a} 0,{b} 52%,{c} 100%);-webkit-background-clip:text;background-clip:text;color:transparent">{x}</span>""" for x in (l1, l2))}</div>')

    # ---------- hero ----------
    def hero_html(self):
        p, s = self.px, self.slide
        bg = f'<img src="{self.art(s["background"])}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{s.get("focus", "50% 100%")}">' if s.get('background') else ''
        fade = f'<div style="position:absolute;left:0;right:0;bottom:0;height:{p(700):.0f}px;background:linear-gradient(transparent,rgba(10,10,13,.94) 30%)"></div>' if s.get('strip') else ''
        marks, lines = [], []
        top, tall = min(p(150), self.H * .035), min(p(660), self.H * .235)
        floor = self.H - p(590 if s.get('strip') else 40)   # score boxes stay between the headline and the strip
        for m in s.get('scores', []):
            w = p(m.get('w', 330))
            x, y = m['x'] * self.W, m['y'] * self.H
            px_, py = m['point'][0] * self.W, m['point'][1] * self.H
            x = max(p(30), min(x, self.W - w - p(30)))
            hh = p(268)
            y = max(top + tall + p(16), min(y, floor - hh))
            ax, ay = min(max(px_, x + p(40)), x + w - p(40)), (y + hh if py > y + hh else y)
            lines.append(f'<path d="M{ax:.0f} {ay:.0f}L{px_:.0f} {py:.0f}" stroke="#fff" stroke-opacity=".85" stroke-width="{p(5):.1f}" stroke-linecap="round"/><circle cx="{px_:.0f}" cy="{py:.0f}" r="{p(17):.1f}" fill="#fff" stroke="#22222a" stroke-width="{p(5):.1f}"/>')
            marks.append(f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{hh:.0f}px;box-sizing:border-box;padding:{p(30):.0f}px {p(36):.0f}px;border-radius:{p(32):.0f}px;background:rgba(34,34,42,.97);color:#fff;box-shadow:0 {p(24):.0f}px {p(60):.0f}px rgba(0,0,0,.45);z-index:6">'
                         f'<div class="fit same-score" data-max="{w-p(72):.0f}" style="display:inline-flex;align-items:center;gap:.36em;font-size:{p(44):.1f}px;font-weight:520;color:#d9d9e0;white-space:nowrap"><i style="width:.64em;height:.64em;border-radius:50%;background:{m.get("color", self.accent)}"></i>{self.t(m.get("label"))}</div>'
                         f'<div style="{self.num(100)};line-height:1.1;color:#fff">{self.t(m["value"])}</div><div style="height:{p(18):.0f}px;border-radius:99px;background:#6b6b74;overflow:hidden;margin-top:{p(8):.0f}px"><div style="width:{m.get("bar", m["value"])}%;height:100%;border-radius:99px;background:#3cb55f"></div></div></div>')
        svg = f'<svg width="{self.W}" height="{self.H}" style="position:absolute;inset:0;z-index:6">{"".join(lines)}</svg>'
        strip = ''
        if s.get('strip'):
            items = s['strip']
            tw = (self.W - p(88) - p(22) * (len(items) - 1)) / len(items)
            th = min(tw - p(32), p(258))
            tiles = ''.join(f'<div style="flex:1;min-width:0;border-radius:{p(48):.0f}px;background:rgba(34,34,42,.97);box-shadow:0 {p(24):.0f}px {p(60):.0f}px rgba(0,0,0,.45);padding:{p(16):.0f}px {p(16):.0f}px {p(26):.0f}px;text-align:center">'
                            f'<div style="height:{th:.0f}px;border-radius:{p(36):.0f}px;background:#fff url({self.art(i["src"])}) center/cover"></div>'
                            f'<b class="fit same-strip" data-max="{tw-p(28):.0f}" style="display:inline-block;margin-top:{p(20):.0f}px;font-size:{p(40):.1f}px;font-weight:650;color:#fff;white-space:nowrap">{self.t(i.get("label"))}</b></div>' for i in items)
            strip = (f'<div style="position:absolute;left:{p(44):.0f}px;right:{p(44):.0f}px;bottom:{p(66):.0f}px;z-index:7"><div style="text-align:center;margin-bottom:{p(36):.0f}px"><span class="fit" data-max="{self.W-p(160):.0f}" '
                     f'style="display:inline-block;font-size:{p(50):.1f}px;font-weight:620;color:#fff;white-space:nowrap">{self.t(s.get("strip_title"))}</span></div><div style="display:flex;gap:{p(22):.0f}px">{tiles}</div></div>')
        return bg + fade + svg + ''.join(marks) + self.headline_html(top, tall, gold=True) + strip

    # ---------- page ----------
    def body(self):
        p, s, W, H = self.px, self.slide, self.W, self.H
        template = s.get('template', 'phone')
        phone = self.dev['frame'] == 'phone'
        if template == 'hero':
            return self.hero_html()
        parts = []
        banner = any(f.get('type') == 'banner' for f in s.get('floats', []))
        if template == 'top':
            stats = min(H * .735, H - p(770))       # counted from the bottom, so short canvases keep the cards whole
            head = stats - p(500)
            parts.append(self.flat_device(W * s.get('device_width', .82 if phone else .74), 0, bottom=head - p(66)))
            parts.append(self.headline_html(head, p(430)))
            parts.append(self.stats_html(stats))
        else:
            if template == 'angled':  # drawn first: everything else lies over the 3D scene
                parts.append(self.angled_device(W * s.get('device_width', .765 if phone else .62), p(640)))
            parts.append(self.headline_html(p(70), p(440)))
            y = p(590)
            if s.get('metrics'):
                parts.append(self.metrics_html(p(556)))
                y = p(806)
            elif banner:
                y = p(704)
            if template == 'angled':
                pass
            elif s.get('boxes'):      # the whole device stands above the two boxes
                w = min(W * s.get('device_width', .645 if phone else .62), (H - p(400) - y) / self.aspect() * 1.03)
                parts.append(self.flat_device(w, y))
            else:                     # it bleeds off the bottom edge
                parts.append(self.flat_device(W * s.get('device_width', .82 if phone else .78), y))
        parts += [self.float_html(f) for f in s.get('floats', [])]
        if s.get('boxes'):
            parts.append(self.boxes_html())
        return ''.join(parts)

    def html(self):
        dark = self.slide.get('template') == 'hero'
        back = self.th.get('hero_bg', 'radial-gradient(circle at 50% 45%,#34343c,#101014 70%)') if dark else self.th['top']
        spaced = '' if script_key(self.locale) not in SCRIPT_FONTS else '*{letter-spacing:0!important}'
        return f'''<!doctype html><html lang="{self.locale}" dir="{self.dir}"><head><meta charset="utf-8">{self.head}<style>
html,body{{margin:0;width:{self.W}px;height:{self.H}px;overflow:hidden}}
body{{position:relative;background:{back};font-family:{self.family},system-ui,sans-serif;font-stretch:100%;color:#1b1b1f}}
.glass{{background:linear-gradient(140deg,rgba(255,255,255,.80),rgba(255,255,255,.55));-webkit-backdrop-filter:blur({self.px(34):.0f}px) saturate(170%);backdrop-filter:blur({self.px(34):.0f}px) saturate(170%);
  box-shadow:0 {self.px(30):.0f}px {self.px(70):.0f}px rgba(40,36,32,.22),inset 0 0 0 2px rgba(255,255,255,.8),inset 0 3px 0 rgba(255,255,255,.95)}}
{spaced}</style></head><body>{self.body()}
<script>
(async () => {{
  document.body.offsetWidth;
  await Promise.all([...document.fonts].filter(f => f.status !== 'unloaded').map(f => f.load().catch(() => 0)));
  await document.fonts.ready;
  const size = e => parseFloat(getComputedStyle(e).fontSize), set = (e, f) => e.style.setProperty('font-size', f + 'px', 'important');
  // Every text shrinks until it fits its piece; nothing is cut and no word is broken.
  const width = e => {{ const r = document.createRange(); r.selectNodeContents(e); return Math.max(r.getBoundingClientRect().width / 1, 0); }};
  document.querySelectorAll('.fit').forEach(e => {{ let f = size(e), n = 0; const max = +e.dataset.max;
    while ((e.scrollWidth > max + 1 || e.offsetWidth > max + 1) && n++ < 70 && f > 10) {{ f *= .97; set(e, f); }} }});
  document.querySelectorAll('.row').forEach(r => {{ let n = 0; while (r.scrollWidth > r.clientWidth + 1 && n++ < 60) [...r.children].forEach(c => set(c, size(c) * .97)); }});
  // Texts that stand side by side share the smallest size of their group.
  for (const g of ['same-box', 'same-sub', 'same-card', 'same-strip', 'same-metric', 'same-score']) {{
    const a = [...document.querySelectorAll('.' + g)]; if (a.length) {{ const m = Math.min(...a.map(size)); a.forEach(e => set(e, m)); }} }}
  const h = document.getElementById('hl');
  if (h) {{ let f = size(h), n = 0; const lines = [...h.children];
    while ((Math.max(...lines.map(l => l.offsetWidth)) > +h.dataset.max || lines.reduce((s, l) => s + l.offsetHeight, 0) > +h.dataset.tall) && n++ < 90) {{ f *= .98; set(h, f); }}
    document.querySelectorAll('.hl2').forEach(e => set(e, f)); }}
}})();
</script></body></html>'''


def page(cfg, locale, device, slide, text, shot):
    return Slide(cfg, locale, device, slide, text, shot).html()


def files(slide):
    """Every picture a slide points at (for `kit.py check`)."""
    out = [slide.get('background')] + [i.get('src') for i in slide.get('strip', [])]
    for f in slide.get('floats', []):
        out += [f.get('src'), f.get('icon') if f.get('type') == 'banner' else None]
    return [x for x in out if x]


def keys(value):
    """Every "@key" used in a slide (for `kit.py check`)."""
    if isinstance(value, dict):
        return set().union(*(keys(v) for v in value.values())) if value else set()
    if isinstance(value, list):
        return set().union(*(keys(v) for v in value)) if value else set()
    return {value[1:]} if isinstance(value, str) and value.startswith('@') else set()
