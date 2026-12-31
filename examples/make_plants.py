#!/usr/bin/env python3
"""Builds the `examples/plants` project: a fictional plant-care app shown in the `studio` style.

    python3 examples/make_plants.py            # art, captures (5 languages on iPhone; English and Arabic on iPad and Android), texts, media.json

Everything is drawn here from HTML and SVG, so the example has no third-party artwork, no real people and
no real app. In your own project the captures come from your app (docs/CAPTURE.md) and only the art
folder and the two JSON files are yours to write.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from kit.common import DEVICES, font_css, render_html  # noqa: E402

OUT = os.path.join(HERE, 'plants')
CAPTURE_DEVICES = ['iphone69', 'ipad13', 'android_phone']

# ---------------------------------------------------------------- the plant (one drawing, many uses)
LEAVES = [(-64, 74, 1.02), (62, 78, 1.0), (-38, 112, 1.08), (40, 118, 1.06), (-14, 140, 1.12), (16, 142, 1.1), (-86, 50, .82), (86, 52, .84), (0, 150, .92)]


def leaf(angle, length, scale, hue, dull, uid):
    a, b, vein = (('#b9b06a', '#7f7a3c', '#d8cf94') if dull else hue)
    size = length * scale
    return (f'<g transform="translate(200 268) rotate({angle})"><path d="M0 0C{-3} {-size*.3:.0f} 0 {-size*.42:.0f} 0 {-size*.5:.0f}" stroke="{b}" stroke-width="5" fill="none"/>'
            f'<g transform="translate(0 {-size*.42:.0f})"><path d="M0 0C{-size*.42:.0f} {-size*.12:.0f} {-size*.40:.0f} {-size*.62:.0f} 0 {-size*.92:.0f}C{size*.40:.0f} {-size*.62:.0f} {size*.42:.0f} {-size*.12:.0f} 0 0Z" fill="url(#l{uid})"/>'
            f'<path d="M0 -4V{-size*.84:.0f}M0 {-size*.24:.0f}L{-size*.20:.0f} {-size*.42:.0f}M0 {-size*.24:.0f}L{size*.20:.0f} {-size*.42:.0f}M0 {-size*.46:.0f}L{-size*.18:.0f} {-size*.62:.0f}M0 {-size*.46:.0f}L{size*.18:.0f} {-size*.62:.0f}" stroke="{vein}" stroke-opacity=".7" stroke-width="2.600" fill="none" stroke-linecap="round"/></g></g>')


def plant(size, leaves=9, dull=False, hue=('#6fce7e', '#1f8f55', '#c9f2c4'), pot=('#ff8f73', '#d9543b'), uid='a', shadow=True):
    a, b, _ = ('#b9b06a', '#7f7a3c', '') if dull else hue
    chosen = sorted(LEAVES[:leaves], key=lambda x: -abs(x[0]))
    body = ''.join(leaf(ang * (1.18 if dull else 1), ln * (.86 if dull else 1), sc, hue, dull, uid) for ang, ln, sc in chosen)
    ground = '<ellipse cx="200" cy="384" rx="104" ry="13" fill="#000" opacity=".16"/>' if shadow else ''
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 400 400" style="display:block"><defs><linearGradient id="l{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
            f'<linearGradient id="p{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{pot[0]}"/><stop offset=".45" stop-color="{pot[0]}"/><stop offset="1" stop-color="{pot[1]}"/></linearGradient></defs>'
            f'{ground}{body}<path d="M132 268H268L252 372Q250 384 238 384H162Q150 384 148 372Z" fill="url(#p{uid})"/><rect x="122" y="252" width="156" height="30" rx="10" fill="url(#p{uid})"/><rect x="122" y="276" width="156" height="8" rx="4" fill="#000" opacity=".12"/></svg>')


SNAKE = ('#8fd0a0', '#1d6b4b', '#e6f5b8')
ROSE = ('#ff9fb0', '#c7385f', '#ffe0e6')
BLUE = (('#8fb7ff', '#4a6fe0'), ('#ffd36b', '#e59a1f'), ('#c9a4ff', '#8657e0'))


# ---------------------------------------------------------------- art
def art_pages():
    can = ('<svg width="560" height="560" viewBox="0 0 400 400"><defs><linearGradient id="m" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8fd3ff"/><stop offset="1" stop-color="#2f86d8"/></linearGradient></defs>'
           '<path d="M118 150C40 150 40 292 128 292" fill="none" stroke="#2a78c4" stroke-width="22"/><path d="M262 232L352 150" stroke="url(#m)" stroke-width="28" stroke-linecap="round"/><path d="M328 128l44 46" stroke="#2a78c4" stroke-width="22" stroke-linecap="round"/>'
           '<path d="M112 142H262L276 320Q276 332 264 332H112Q100 332 100 320Z" fill="url(#m)"/><rect x="104" y="128" width="166" height="26" rx="13" fill="#bfe6ff"/><path d="M130 170L124 306" stroke="#fff" stroke-opacity=".5" stroke-width="12" stroke-linecap="round"/></svg>')
    drop = ('<svg width="420" height="420" viewBox="0 0 200 200"><defs><radialGradient id="d" cx=".36" cy=".62" r=".8"><stop offset="0" stop-color="#d9f3ff"/><stop offset=".45" stop-color="#5cb8f6"/><stop offset="1" stop-color="#1f6fd0"/></radialGradient></defs>'
            '<path d="M100 14S42 84 42 128a58 58 0 00116 0C158 84 100 14 100 14z" fill="url(#d)"/><path d="M66 118c0 26 12 40 30 46" stroke="#fff" stroke-opacity=".75" stroke-width="9" stroke-linecap="round" fill="none"/></svg>')
    sun = ('<svg width="600" height="600" viewBox="0 0 200 200"><defs><radialGradient id="s"><stop offset="0" stop-color="#fff3b8"/><stop offset="1" stop-color="#ffb52e"/></radialGradient></defs>'
           + ''.join(f'<path d="M100 24V6" stroke="#ff9f1a" stroke-width="11" stroke-linecap="round" transform="rotate({i*30} 100 100)"/>' for i in range(12)) + '<circle cx="100" cy="100" r="52" fill="url(#s)"/></svg>')
    tile = lambda bg, inner: f'<div style="width:720px;height:720px;display:flex;align-items:center;justify-content:center;background:{bg}">{inner}</div>'
    spray = tile('radial-gradient(circle at 40% 30%,#e8f7ff,#b9def5)', can)
    light = tile('radial-gradient(circle at 40% 30%,#fff7dc,#ffe09a)', sun)
    repot = tile('radial-gradient(circle at 40% 30%,#fdeee6,#f3cdbb)', plant(620, 5, uid='r'))
    feed = tile('radial-gradient(circle at 40% 30%,#eef8ea,#c5e6bf)', plant(620, 7, hue=SNAKE, pot=BLUE[1], uid='f'))
    icon = f'<div style="width:512px;height:512px;border-radius:0;background:linear-gradient(150deg,#1f9d62,#0c5a3a);display:flex;align-items:center;justify-content:center">{plant(430, 7, hue=("#c8f7b6", "#6fd07e", "#ffffff"), pot=("#fff", "#d9efe0"), uid="i", shadow=False)}</div>'
    logo = '<div style="width:1400px;height:420px;display:flex;align-items:center;justify-content:center;font:800 230px Archivo,sans-serif;letter-spacing:-10px;color:#fff">demo<span style="color:#ff8f73">plants</span></div>'
    glow = 'radial-gradient(circle at 50% 58%,#2f5a45 0,#16241d 46%,#0c0f0e 78%)'
    hero = (f'<div style="position:relative;width:2064px;height:2868px;background:{glow};overflow:hidden">'
            f'<div style="position:absolute;left:170px;top:1040px;opacity:.96">{plant(1010, 9, hue=SNAKE, pot=BLUE[0], uid="h1")}</div>'
            f'<div style="position:absolute;left:800px;top:930px">{plant(1130, 9, uid="h2")}</div>'
            '<div style="position:absolute;left:0;right:0;bottom:0;height:900px;background:linear-gradient(transparent,#0c0f0e 70%)"></div></div>')
    return {'can.png': (can, 560, 560, True), 'drop.png': (drop, 420, 420, True), 'sun.png': (sun, 600, 600, True), 'card-water.png': (spray, 720, 720, False),
            'card-light.png': (light, 720, 720, False), 'card-repot.png': (repot, 720, 720, False), 'card-feed.png': (feed, 720, 720, False),
            'icon.png': (icon, 512, 512, False), 'logo.png': (logo, 1400, 420, True), 'hero.jpg': (hero, 2064, 2868, False)}


def make_art():
    from PIL import Image
    d = os.path.join(OUT, 'art')
    os.makedirs(d, exist_ok=True)
    head = font_css('en')[0]

    def one(item):
        name, (inner, w, h, clear) = item
        page = f'<!doctype html><html><head><meta charset="utf-8">{head}</head><body style="margin:0;width:{w}px;height:{h}px;overflow:hidden">{inner}</body></html>'
        png = os.path.join(d, os.path.splitext(name)[0] + '.png')
        render_html(page, png, w, h, transparent=clear)
        if name.endswith('.jpg'):
            Image.open(png).convert('RGB').save(os.path.join(d, name), quality=88)
            os.remove(png)
        print('art', name)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, art_pages().items()))


# ---------------------------------------------------------------- words of the fictional app, per language
UI = {
    'en': dict(health='Plant health', water='Water', light='Light', soil='Soil', leaves='Leaves', avg='average 74', plan='My care plan', leafgloss='Leaf colour', spread='Growth balance', stem='Stem line',
               typical='Within the healthy range', month='Day by day', now='Next at 6:00 PM', left='3 waterings left today', all='All', fern='Fern', mint='Mint', lily='Lily', cactus='Cactus', done='3 of 6 done', undo='Tap a drop to undo',
               routine='Routine', week='WEEK 1', topic='Brighter leaves week', why='From your photo: Leaf colour 78', morning='Morning care', move='Turn and prune', evening='Evening care', steps='2 steps', minutes='4 steps, 2 min', start='Start next',
               every='EVERY DAY', weekly='EVERY WEEK', photo='A 10-second photo', begin='Let’s begin', m1='Mist the leaves, Check the soil', m2='Turn to the light, Trim dry tips', m3='Close the curtain, Empty the tray', move_no='STEP 1 OF 3 · SOIL', mist='Watering', misttext='Pour slowly until the tray fills.', summary='Summary', leaf='Leaf', root='Root'),
    'tr': dict(health='Bitki sağlığı', water='Su', light='Işık', soil='Toprak', leaves='Yaprak', avg='ortalama 74', plan='Bakım planım', leafgloss='Yaprak rengi', spread='Büyüme dengesi', stem='Gövde çizgisi',
               typical='Sağlıklı aralıkta', month='Günden güne', now='Sıradaki 18:00', left='Bugün 3 sulama kaldı', all='Hepsi', fern='Eğrelti', mint='Nane', lily='Zambak', cactus='Kaktüs', done='6 işin 3’ü tamam', undo='Geri almak için damlaya dokun',
               routine='Rutin', week='1. HAFTA', topic='Canlı yaprak haftası', why='Fotoğrafından: Yaprak rengi 78', morning='Sabah bakımı', move='Çevir ve buda', evening='Akşam bakımı', steps='2 adım', minutes='4 adım, 2 dk', start='Sıradakine başla',
               every='HER GÜN', weekly='HER HAFTA', photo='10 saniyelik fotoğraf', begin='Başlayalım', m1='Yaprağa su püskürt, Toprağa bak', m2='Işığa çevir, Kuru uçları kes', m3='Perdeyi kapat, Tabağı boşalt', move_no='ADIM 1/3 · TOPRAK', mist='Sulama', misttext='Tabak dolana kadar yavaşça dök.', summary='Özet', leaf='Yaprak', root='Kök'),
    'de': dict(health='Pflanzenzustand', water='Wasser', light='Licht', soil='Erde', leaves='Blätter', avg='Durchschnitt 74', plan='Mein Pflegeplan', leafgloss='Blattfarbe', spread='Wuchsbalance', stem='Stiellinie',
               typical='Im gesunden Bereich', month='Tag für Tag', now='Nächste um 18:00', left='Heute noch 3-mal gießen', all='Alle', fern='Farn', mint='Minze', lily='Lilie', cactus='Kaktus', done='3 von 6 erledigt', undo='Zum Zurücknehmen tippen',
               routine='Routine', week='WOCHE 1', topic='Woche für frisches Grün', why='Aus deinem Foto: Blattfarbe 78', morning='Morgenpflege', move='Drehen und schneiden', evening='Abendpflege', steps='2 Schritte', minutes='4 Schritte, 2 Min.', start='Nächsten starten',
               every='JEDEN TAG', weekly='JEDE WOCHE', photo='Ein Foto in 10 Sekunden', begin='Los geht’s', m1='Blätter besprühen, Erde prüfen', m2='Zum Licht drehen, Spitzen kürzen', m3='Vorhang zu, Untersetzer leeren', move_no='SCHRITT 1 VON 3 · ERDE', mist='Gießen', misttext='Langsam gießen, bis der Teller voll ist.', summary='Überblick', leaf='Blatt', root='Wurzel'),
    'ja': dict(health='植物の状態', water='水', light='光', soil='土', leaves='葉', avg='平均74', plan='お手入れプラン', leafgloss='葉の色', spread='育ちのバランス', stem='茎のライン',
               typical='健康な範囲内', month='日ごとに', now='次は18:00です', left='今日はあと3回', all='すべて', fern='シダ', mint='ミント', lily='ユリ', cactus='サボテン', done='6件中3件完了', undo='しずくをタップで取り消し',
               routine='ルーティン', week='1週目', topic='葉つやアップ週間', why='写真より：葉の色 78', morning='朝のケア', move='向きと剪定', evening='夜のケア', steps='2ステップ', minutes='4ステップ、2分', start='次を始める',
               every='毎日', weekly='毎週', photo='10秒の写真', begin='はじめよう', m1='葉に霧吹き、土をチェック', m2='光に向ける、枯れた先を切る', m3='カーテンを閉める、受け皿を空に', move_no='手順 1/3・土', mist='水やり', misttext='受け皿に出るまでゆっくり注ぎます。', summary='まとめ', leaf='葉', root='根'),
    'ar': dict(health='صحة النبتة', water='الماء', light='الضوء', soil='التربة', leaves='الأوراق', avg='المتوسط 74', plan='خطة العناية', leafgloss='لون الأوراق', spread='توازن النمو', stem='خط الساق',
               typical='ضمن النطاق الصحي', month='يومًا بعد يوم', now='الموعد التالي 6:00 م', left='بقيت 3 سقيات اليوم', all='الكل', fern='سرخس', mint='نعناع', lily='زنبق', cactus='صبار', done='اكتمل 3 من 6', undo='اضغط على القطرة للتراجع',
               routine='الروتين', week='الأسبوع 1', topic='أسبوع أوراق أنضر', why='من صورتك: لون الأوراق 78', morning='عناية الصباح', move='تدوير وتقليم', evening='عناية المساء', steps='خطوتان', minutes='4 خطوات، دقيقتان', start='ابدأ التالية',
               every='كل يوم', weekly='كل أسبوع', photo='صورة في 10 ثوانٍ', begin='هيا نبدأ', m1='رشّ الأوراق، افحص التربة', m2='أدرها نحو الضوء، قصّ الأطراف', m3='أغلق الستارة، أفرغ الصحن', move_no='الخطوة 1 من 3 · التربة', mist='الري', misttext='اسكب ببطء حتى يمتلئ الصحن.', summary='الملخص', leaf='الورقة', root='الجذر'),
}


# ---------------------------------------------------------------- captures (stand-ins for real screenshots)
def screen(n, lang, w, h):
    t, u = UI[lang], w / 100
    tablet = w / h > .6
    if tablet:
        u *= .74
    head, fam, _, direction = font_css(lang)
    start, end = ('right', 'left') if direction == 'rtl' else ('left', 'right')
    side = (w - 100 * u) / 2                       # tablets: the content keeps a comfortable width
    top = (9.5 if tablet else 16) * u
    card = f'background:rgba(255,255,255,.92);border-radius:{5.4*u}px;box-shadow:0 {1.2*u}px {3.4*u}px rgba(60,66,80,.13),inset 0 0 0 1px #fff'
    circle = lambda inner, s=8.6: f'<div style="width:{s*u}px;height:{s*u}px;border-radius:50%;{card};border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none">{inner}</div>'
    svg = lambda d, s=4, c='#1b1b1f', sw=6: f'<svg width="{s*u}" height="{s*u}" viewBox="0 0 64 64" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" style="flex:none">{d}</svg>'
    cross, share = svg('<path d="M14 14l36 36M50 14L14 50"/>', 3.6), svg('<path d="M32 40V8M21 18L32 7l11 11M20 27h-5a5 5 0 00-5 5v20a5 5 0 005 5h34a5 5 0 005-5V32a5 5 0 00-5-5h-5"/>', 4.4, sw=5)
    chev = svg('<path d="M24 14l18 18-18 18"/>', 3.2, '#8a8a93') if direction == 'ltr' else svg('<path d="M40 14L22 32l18 18"/>', 3.2, '#8a8a93')
    bar = lambda v, c='#22b573': f'<div style="height:{1.1*u}px;border-radius:9px;background:#e2e3e8;overflow:hidden;margin-top:{1.2*u}px"><div style="width:{v}%;height:100%;background:{c}"></div></div>'
    dark = lambda s: f'<div style="height:{13*u}px;border-radius:{6.5*u}px;background:#1b1b1f;color:#fff;display:flex;align-items:center;justify-content:center;font-size:{4.4*u}px;font-weight:650;box-shadow:0 {1.6*u}px {4*u}px rgba(27,27,31,.28)">{s}</div>'
    out = ''
    if n in (1, 5):                                # the report: a plant with labels, score, chips
        tabs = ''.join(f'<span style="padding:0 {3.4*u}px;height:{7*u}px;display:flex;align-items:center;border-radius:99px;{"background:#1b1b1f;color:#fff" if i == 1 else "color:#77777f"}">{x}</span>' for i, x in enumerate((t['summary'], t['leaf'], t['root'])))
        label = lambda name, val, css: f'<div style="position:absolute;{css};{card};border-radius:{4*u}px;padding:{2.2*u}px {3.2*u}px;z-index:2"><b style="font-size:{3.5*u}px;font-weight:700;display:flex;align-items:center;gap:{1.4*u}px"><i style="width:{1.6*u}px;height:{1.6*u}px;border-radius:50%;background:#ff6b57"></i>{name}</b><span style="font-size:{3.5*u}px;color:#6d6d76">{val}</span></div>'
        chips = ''.join(f'<div style="flex:1;{card};{"background:#1b1b1f;color:#fff;" if i == 0 else ""}padding:{2.6*u}px {2.4*u}px {3*u}px;text-align:center"><div style="font-size:{3*u}px;opacity:.65;white-space:nowrap">{a}</div><b style="font-size:{7*u}px;letter-spacing:-.03em">{v}</b>{bar(v)}</div>' for i, (a, v) in enumerate(((t['leaves'], 92), (t['water'], 86), (t['light'], 90), (t['soil'], 88))))
        big = (92 if not tablet else 66) * u
        look = dict(hue=SNAKE, pot=BLUE[0], uid='c5') if n == 5 else dict(uid='c1')
        out = (f'<div style="display:flex;justify-content:space-between;align-items:center">{circle(cross)}<div style="{card};border-radius:99px;padding:{.8*u}px;display:flex;font-size:{3.6*u}px;font-weight:650">{tabs}</div>{circle(share)}</div>'
               f'<div style="position:relative;height:{(104 if not tablet else 62)*u}px"><div style="position:absolute;left:50%;top:{(8 if not tablet else 0)*u}px;margin-left:{-big/2}px">{plant(big, 9, **look)}</div>'
               f'{label(t["leafgloss"], "101%" if lang != "tr" else "%101", f"{start}:0;top:{(18 if not tablet else 5)*u}px")}{label(t["stem"], "123°", f"{end}:0;top:{(42 if not tablet else 26)*u}px")}{label(t["spread"], "1.1 cm" if lang in ("en", "ja", "ar") else "1,1 cm", f"{start}:0;top:{(64 if not tablet else 44)*u}px")}</div>'
               f'<div style="text-align:center;margin:{2*u}px 0 {4*u}px"><b style="font-size:{13*u}px;letter-spacing:-.04em">90</b><span style="font-size:{3.4*u}px;color:#77777f;margin-inline-start:{2*u}px">{t["avg"]}</span></div><div style="display:flex;gap:{2.2*u}px">{chips}</div>'
               f'<div style="{card};margin-top:{3.4*u}px;padding:{3*u}px;display:flex;align-items:center;gap:{4*u}px;box-shadow:inset 0 0 0 {.5*u}px #1b1b1f"><div style="border-radius:{4*u}px;background:#eceef2;overflow:hidden">{plant(18*u, 7, **dict(look, uid="k"))}</div><div style="flex:1"><div style="font-size:{3.6*u}px;color:#55555d">{t["leaves"]}</div><b style="font-size:{8.4*u}px;letter-spacing:-.03em">92</b><span style="color:#77777f;font-size:{3.6*u}px"> /100</span><div style="font-size:{3.2*u}px;color:#77777f">{t["typical"]}</div></div>{chev}</div>'
               f'<div style="margin-top:{4*u}px">{dark(t["plan"])}</div>')
    elif n == 2:                                   # a guided step, full-bleed picture
        return (f'<!doctype html><html dir="{direction}" lang="{lang}"><head><meta charset="utf-8">{head}</head><body style="margin:0;width:{w}px;height:{h}px;overflow:hidden;position:relative;font-family:{fam},system-ui,sans-serif;background:radial-gradient(circle at 50% 40%,#e7f3d9,#a9cf9f 60%,#5f9a6d)">'
                f'<div style="position:absolute;left:{5*u}px;right:{5*u}px;top:{(6 if tablet else 17)*u}px;display:flex;gap:{1.4*u}px">' + ''.join(f'<i style="flex:1;height:{1.1*u}px;border-radius:9px;background:{"linear-gradient(90deg,#ff6b57 62%,rgba(255,255,255,.6) 62%)" if i == 0 else "rgba(255,255,255,.6)"}"></i>' for i in range(3)) + '</div>'
                f'<div style="position:absolute;left:50%;top:{h*.24:.0f}px;margin-left:{-min(w,h)*.52:.0f}px">{plant(int(min(w, h)*1.04), 9, uid="c2")}</div><div style="position:absolute;left:{w*.10:.0f}px;top:{h*.17:.0f}px;transform:rotate(18deg)">{art_pages()["can.png"][0].replace("560", str(int(min(w, h)*.36)))}</div>'
                f'<div style="position:absolute;left:{4*u}px;right:{4*u}px;bottom:{5*u}px;border-radius:{6*u}px;padding:{4.6*u}px {5*u}px;background:rgba(255,255,255,.82);backdrop-filter:blur({4*u}px);color:#1b1b1f"><div style="text-align:center;font-size:{2.9*u}px;font-weight:800;color:#e8503c">{t["move_no"]}</div><div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:{11*u}px;letter-spacing:-.04em">{t["mist"]}</b><b style="font-size:{11*u}px;color:#e8503c">16</b></div><div style="font-size:{3.4*u}px;color:#5d5d66">{t["misttext"]}</div></div></body></html>')
    elif n == 3:                                   # before / after
        ph = h * (.60 if not tablet else .62)
        half = lambda dull, uid, bg, leaves, css: f'<div style="position:absolute;top:0;bottom:0;{css};overflow:hidden;background:{bg}"><div style="position:absolute;{"left" if "left:0" in css else "right"}:{(90*u-ph*.86)/2:.0f}px;bottom:{-1*u}px">{plant(int(ph*.86), leaves, dull, uid=uid)}</div></div>'
        tag = lambda s, css, bg, c: f'<span style="position:absolute;top:{3.4*u}px;{css}:{3.4*u}px;padding:{1.6*u}px {3.6*u}px;border-radius:99px;font-size:{3.6*u}px;font-weight:760;background:{bg};color:{c}">{s}</span>'
        thumbs = ''.join(f'<div style="flex:1;text-align:center;font-size:{2.8*u}px;color:#8a8a93"><div style="border-radius:{2.6*u}px;overflow:hidden;background:#dfeedd;{"box-shadow:0 0 0 "+str(.6*u)+"px #ff6b57" if i == 6 else ""}">{plant(int(10.6*u), 3+i, i < 2, uid=f"t{i}", shadow=False)}</div><b style="{"color:#ff6b57" if i == 6 else ""}">{d}</b></div>' for i, d in enumerate((1, 5, 10, 14, 19, 24, 28)))
        out = (f'{circle(cross)}<div style="text-align:center;font-size:{7*u}px;font-weight:560;margin:{(3 if not tablet else -7)*u}px 0 {4*u}px">{t["month"]}<span style="color:#ff6b57">.</span></div>'
               f'<div dir="ltr" style="position:relative;height:{ph}px;border-radius:{6*u}px;overflow:hidden">{half(True, "b1", "linear-gradient(#e9e2cf,#cbbf9d)", 5, "left:0;width:50%")}{half(False, "b2", "linear-gradient(#dff3e0,#9ed0a6)", 9, "right:0;width:50%")}<i style="position:absolute;left:50%;top:0;bottom:0;width:{.6*u}px;margin-left:{-.3*u}px;background:#fff"></i>'
               f'<div style="position:absolute;left:50%;top:74%;margin-left:{-4.6*u}px">{circle(svg("<path d=" + chr(34) + "M24 18L10 32l14 14M40 18l14 14-14 14" + chr(34) + "/>", 4.4), 9.2)}</div>{tag("1", "left", "rgba(255,255,255,.75)", "#1b1b1f")}{tag("28", "right", "#ff6b57", "#fff")}</div><div dir="ltr" style="display:flex;gap:{1.8*u}px;margin-top:{6*u}px">{thumbs}</div>')
    elif n == 4:                                   # today's waterings
        names = [t['fern'], t['mint'], t['lily'], t['cactus'], t['leaves'], t['root']]
        times = ['8:00', '18:00', '8:00', '18:00', '9:00', '20:00']
        looks = [dict(uid='w0'), dict(hue=SNAKE, pot=BLUE[0], uid='w1'), dict(hue=ROSE, pot=BLUE[1], uid='w2'), dict(hue=SNAKE, pot=BLUE[2], uid='w3', leaves=5), dict(pot=BLUE[1], uid='w4', leaves=6), dict(hue=ROSE, pot=BLUE[2], uid='w5', leaves=7)]
        cells = ''.join(f'<div style="{card};position:relative;padding:{2.4*u}px {3*u}px {3.4*u}px;text-align:center"><div style="display:flex;justify-content:center;{"opacity:.42" if i % 2 == 0 else ""}">{plant(int((26 if not tablet else 22)*u), **looks[i])}</div><b style="font-size:{4.2*u}px;{"text-decoration:line-through;text-decoration-color:#ff6b57" if i % 2 == 0 else ""}">{names[i]}</b><div style="font-size:{3.3*u}px;color:#77777f">{times[i]}</div>'
                        f'<div style="position:absolute;{end}:{2.4*u}px;top:{2.4*u}px">{svg("<path d=" + chr(34) + "M32 6s18 20 18 33a18 18 0 01-36 0C14 26 32 6 32 6z" + chr(34) + (" fill=" + chr(34) + "#4aa8f0" + chr(34) if i % 2 == 0 else "") + "/>", 6, "#4aa8f0")}</div></div>' for i in range(6))
        chips = ''.join(f'<span style="{card};border-radius:99px;padding:{1.9*u}px {3.8*u}px;font-size:{3.4*u}px;font-weight:650;white-space:nowrap;{"background:#1b1b1f;color:#fff" if i == 0 else ""}">{x}</span>' for i, x in enumerate((t['all'], t['fern'], t['mint'], t['lily'])))
        out = (f'{circle(cross)}<div style="font-size:{7.4*u}px;font-weight:600;margin-top:{4*u}px">{t["now"]}</div><div style="font-size:{4.4*u}px;color:#77777f;margin:{.6*u}px 0 {4*u}px">{t["left"]}</div><div style="display:flex;gap:{2*u}px;margin-bottom:{4*u}px">{chips}</div>'
               f'<div style="display:grid;grid-template-columns:repeat({2 if not tablet else 3},1fr);gap:{2.6*u}px">{cells}</div><div style="{card};margin-top:{4*u}px;padding:{4*u}px"><b style="font-size:{4.4*u}px">{t["done"]}</b>{bar(50, "#4aa8f0")}<div style="font-size:{3.3*u}px;color:#77777f;margin-top:{2*u}px">{t["undo"]}</div></div>')
    else:                                          # 6: the routine; 7: the plan (seen from its bottom half)
        glyph = {'sun': '<circle cx="32" cy="32" r="10"/><path d="M32 7v6M32 51v6M7 32h6M51 32h6M14 14l5 5M45 45l5 5M14 50l5-5M45 19l5-5"/>', 'cut': '<circle cx="18" cy="46" r="8"/><circle cx="46" cy="46" r="8"/><path d="M23 40L44 10M41 40L20 10"/>', 'moon': '<path d="M46 38A19 19 0 0126 14a19 19 0 1020 24z"/>'}
        row = lambda g, a, b, on, big=False: (f'<div style="{card if not big else ""};{"box-shadow:0 0 0 "+str(.5*u)+"px #ff6b57;" if on and not big else ""}display:flex;align-items:center;gap:{3.6*u}px;padding:{(2.8 if not big else 2.2)*u}px {(3 if not big else 0)*u}px;margin-bottom:{2.4*u}px"><div style="width:{(10.5 if not big else 12)*u}px;height:{(10.5 if not big else 12)*u}px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:{"#ff6b57" if on or big else "#e6e7eb"};flex:none">{svg(glyph[g], 5.4, "#fff" if on or big else "#6d6d76", 5)}</div><div style="flex:1;min-width:0"><b style="font-size:{(4.3 if not big else 5)*u}px;font-weight:680">{a}</b><div style="font-size:{(3.4 if not big else 3.5)*u}px;color:#77777f;white-space:nowrap;overflow:hidden">{b}</div></div>{"" if big else chev}</div>')
        if n == 6:
            shelf = ''.join(f'<div style="flex:1;border-radius:{3.6*u}px;overflow:hidden;background:{bg};display:flex;justify-content:center">{plant(int(19*u), **k)}</div>' for bg, k in (('#f7ddd2', dict(uid='s0', leaves=6)), ('#d7ecd4', dict(uid='s1', hue=SNAKE, pot=BLUE[1])), ('#dbe6fb', dict(uid='s2', hue=ROSE, pot=BLUE[0], leaves=7)), ('#fbedc9', dict(uid='s3', leaves=8, pot=BLUE[2]))))
            out = (f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:{7.6*u}px;font-weight:620">{t["routine"]}</b><span style="{card};border-radius:99px;padding:{2*u}px {3.8*u}px;font-size:{4.6*u}px;font-weight:760;display:flex;gap:{1.4*u}px;align-items:center">{svg("<path d=" + chr(34) + "M32 6s18 20 18 33a18 18 0 01-36 0C14 26 32 6 32 6z" + chr(34) + "/>", 4.6, "#4aa8f0")}10</span></div>'
                   f'<div style="{card};margin:{4*u}px 0 {6*u}px;padding:{4*u}px"><div style="font-size:{4.2*u}px;font-weight:680;margin-bottom:{3*u}px">{t["left"]}</div><div style="display:flex;gap:{2.4*u}px">{shelf}</div></div><div style="font-size:{3.2*u}px;font-weight:760;color:#ff6b57">{t["week"]}</div><div style="font-size:{7.4*u}px;font-weight:560;letter-spacing:-.02em">{t["topic"]}</div><div style="font-size:{3.7*u}px;color:#77777f;margin:{.6*u}px 0 {4*u}px">{t["why"]}</div>'
                   f'{row("sun", t["morning"], t["steps"], False)}{row("cut", t["move"], t["minutes"], True)}{row("moon", t["evening"], t["steps"], False)}<div style="margin:{4*u}px 0">{dark(t["start"])}</div><div style="{card};padding:{4*u}px;display:flex;align-items:center;gap:{4*u}px"><div style="border-radius:{4*u}px;background:#d7ecd4;overflow:hidden">{plant(int(20*u), 8, uid="tip")}</div><div style="flex:1"><b style="font-size:{4.3*u}px;font-weight:680">{t["photo"]}</b><div style="font-size:{3.4*u}px;color:#ff6b57">{t["leafgloss"]}</div>{bar(78, "#a9cc3a")}</div>{chev}</div>')
        else:
            dots = ''.join(f'<b style="width:{11*u}px;height:{11*u}px;box-sizing:border-box;border-radius:50%;border:{.55*u}px solid #ff6b57;display:flex;align-items:center;justify-content:center;font-size:{4.4*u}px;position:relative;{"background:#ff6b57;color:#fff" if d == 28 else "background:#f8f8fa;color:#ff6b57"}">{d}</b>' for d in (7, 14, 21, 28))
            out = (f'<div style="position:absolute;left:{side+5*u}px;right:{side+5*u}px;bottom:{(9 if not tablet else 7)*u}px"><div style="{card};padding:{4.4*u}px {4.6*u}px {2*u}px;margin-bottom:{3*u}px"><div style="font-size:{3.1*u}px;font-weight:760;color:#77777f;margin-bottom:{2*u}px">{t["every"]}</div>{row("sun", t["morning"], t["m1"], True, True)}{row("cut", t["move"], t["m2"], True, True)}{row("moon", t["evening"], t["m3"], True, True)}</div>'
                   f'<div style="{card};padding:{4.4*u}px {4.6*u}px;margin-bottom:{4*u}px"><div style="display:flex;justify-content:space-between;align-items:baseline"><span style="font-size:{3.1*u}px;font-weight:760;color:#77777f">{t["weekly"]}</span><span style="font-size:{4.4*u}px;font-weight:640">{t["photo"]}</span></div><div style="position:relative;display:flex;justify-content:space-between;margin-top:{4*u}px"><i style="position:absolute;left:{5*u}px;right:{5*u}px;top:50%;height:{.45*u}px;background:#ffb3a8"></i>{dots}</div></div>{dark(t["begin"])}</div>')
    joined = '*{letter-spacing:0!important}' if lang in ('ar', 'ja') else ''
    return (f'<!doctype html><html dir="{direction}" lang="{lang}"><head><meta charset="utf-8">{head}<style>*{{box-sizing:border-box}}{joined}</style></head><body style="margin:0;width:{w}px;height:{h}px;overflow:hidden;position:relative;color:#1b1b1f;'
            f'font-family:{fam},system-ui,sans-serif;font-stretch:100%;background:radial-gradient(circle at 50% 38%,#fbfbfc,#eceef2 70%,#e6e8ed)"><div style="padding:{top}px {side+5*u}px 0">{out}</div></body></html>')


def make_captures():
    jobs = [(d, l, n) for d in CAPTURE_DEVICES for l in (UI if d == 'iphone69' else ('en', 'ar')) for n in range(1, 8)]

    def one(job):
        d, lang, n = job
        w, h = DEVICES[d]['w'], DEVICES[d]['h']
        png = os.path.join(OUT, 'raw', d, lang, f'{n:02d}.png')
        render_html(screen(n, lang, w, h), png, w, h)
        from PIL import Image                      # JPEG at about the drawn size keeps the repository small
        shot = Image.open(png).convert('RGB')
        size = min(w, 1440 if d == 'ipad13' else 1080)
        shot.resize((size, round(h * size / w)), Image.LANCZOS).save(png[:-3] + 'jpg', quality=86, optimize=True)
        os.remove(png)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, jobs))
    print('captures', len(jobs))


# ---------------------------------------------------------------- captions
TEXTS = {
    'en': [('Your Plant', 'Doctor', dict(water='Water', light='Light', soil='Soil', all='All in one app', w='Watering', l='Light', r='Repotting', f='Feeding')),
           ('Know Your', 'Plants', dict(strong='Strong point', stem='Stem line', ok='Healthy range', bal='Growth balance', range='Typical 0 to 2.4 cm', v='1.1', a='From one photo', b='On your phone')),
           ('Greener in', '28 Days', dict(w='Watering', l='Light', r='Repotting', b1='2 minutes a day', b1p='3 steps, one at a time', b2='Picked for you', b2p='Steps matched to your plant')),
           ('See Them', 'Grow', dict(n1='A new frame every week', n2='Auto-aligned', n3='Kept on your phone')),
           ('Watering', 'Reminder', dict(note='Time to water your 2 plants', now='now', b1='Right on time', b1p='Every plant at its own hour', b2='Shows what’s left', b2p='Today’s list and the next one')),
           ('Every Leaf,', 'Measured', dict(a='Leaf colour', b='Growth balance', c='Stem line', av='101', bv='1.1')),
           ('Your Plant Care', 'Routine', dict(w='Watering', l='Light', f='Feeding', b1='From your photo', b1p='A new focus every week', b2='Morning and evening', b2p='See what to do, step by step')),
           ('A Care Plan', 'Made for Yours', dict(s='Strong point', st='Stem line', f='Your focus', ft='Leaf colour', c='Leaf by leaf', ct='New leaves', n='Nov 29 to Dec 27'))],
    'tr': [('Bitki', 'Doktorun', dict(water='Su', light='Işık', soil='Toprak', all='Hepsi tek uygulamada', w='Sulama', l='Işık', r='Saksı', f='Besin')),
           ('Bitkini', 'Tanı', dict(strong='Güçlü yanı', stem='Gövde çizgisi', ok='Sağlıklı aralıkta', bal='Büyüme dengesi', range='Tipik 0 - 2,4 cm', v='1,1', a='Tek fotoğraftan', b='Telefonunda')),
           ('28 Günde', 'Yemyeşil', dict(w='Sulama', l='Işık', r='Saksı', b1='Günde 2 dakika', b1p='3 adım, sırayla', b2='Sana özel', b2p='Adımlar bitkine göre seçilir')),
           ('Büyümesini', 'Gün Gün Gör', dict(n1='Her hafta yeni bir kare', n2='Otomatik hizalı', n3='Telefonunda kalır')),
           ('Bitki Sulama', 'Hatırlatıcı', dict(note='2 bitkini sulama vakti geldi', now='şimdi', b1='Vaktinde hatırlatır', b1p='Her bitki kendi saatinde', b2='Kalanı gösterir', b2p='Bugünün listesi ve sıradaki')),
           ('Her Yaprak', 'Ölçülür', dict(a='Yaprak rengi', b='Büyüme dengesi', c='Gövde çizgisi', av='101', bv='1,1')),
           ('Bitki Bakım', 'Rutinin', dict(w='Sulama', l='Işık', f='Besin', b1='Fotoğrafına göre', b1p='Her hafta yeni bir konu', b2='Sabah ve akşam', b2p='Ne yapacağını adım adım gör')),
           ('Bitkine Özel', 'Bir Plan', dict(s='Güçlü yanı', st='Gövde çizgisi', f='Odağın', ft='Yaprak rengi', c='Yaprak yaprak', ct='Yeni yaprak', n='29 Kas - 27 Ara'))],
    'de': [('Hilfe für', 'deine Pflanzen', dict(water='Wasser', light='Licht', soil='Erde', all='Alles in einer App', w='Gießen', l='Licht', r='Umtopfen', f='Düngen')),
           ('Kenne deine', 'Pflanzen', dict(strong='Starke Seite', stem='Stiellinie', ok='Gesunder Bereich', bal='Wuchsbalance', range='Typisch 0 bis 2,4 cm', v='1,1', a='Aus einem Foto', b='Auf dem Handy')),
           ('Grüner in', '28 Tagen', dict(w='Gießen', l='Licht', r='Umtopfen', b1='2 Minuten am Tag', b1p='3 Schritte, einer nach dem anderen', b2='Für dich gewählt', b2p='Schritte passend zur Pflanze')),
           ('Sieh sie', 'wachsen', dict(n1='Jede Woche ein neues Bild', n2='Automatisch gerade', n3='Bleibt auf deinem Handy')),
           ('Erinnerung', 'ans Gießen', dict(note='Zeit, 2 Pflanzen zu gießen', now='jetzt', b1='Erinnert pünktlich', b1p='Jede Pflanze zu ihrer Zeit', b2='Zeigt, was übrig ist', b2p='Die Liste für heute und danach')),
           ('Jedes Blatt', 'gemessen', dict(a='Blattfarbe', b='Wuchsbalance', c='Stiellinie', av='101', bv='1,1')),
           ('Deine Routine', 'zur Pflege', dict(w='Gießen', l='Licht', f='Düngen', b1='Aus deinem Foto', b1p='Jede Woche ein neuer Fokus', b2='Morgens und abends', b2p='Schritt für Schritt erklärt')),
           ('Ein Plan nur', 'für deine Pflanze', dict(s='Starke Seite', st='Stiellinie', f='Dein Fokus', ft='Blattfarbe', c='Blatt für Blatt', ct='Neue Blätter', n='29. Nov. bis 27. Dez.'))],
    'ja': [('あなたの', '植物ドクター', dict(water='水', light='光', soil='土', all='これひとつで全部', w='水やり', l='光', r='植え替え', f='肥料')),
           ('植物を', 'もっと知る', dict(strong='強み', stem='茎のライン', ok='健康な範囲', bal='育ちのバランス', range='目安 0〜2.4 cm', v='1.1', a='写真1枚から', b='スマホの中で')),
           ('28日間で', '生き生き', dict(w='水やり', l='光', r='植え替え', b1='1日2分', b1p='3つの手順を順番に', b2='あなた向け', b2p='植物に合わせて選びます')),
           ('成長を', '見よう', dict(n1='毎週あたらしい1枚', n2='自動で位置合わせ', n3='スマホに保存')),
           ('水やり', 'リマインダー', dict(note='2つの植物に水やりの時間です', now='今', b1='時間どおりに通知', b1p='植物ごとに時間を設定', b2='残りがわかる', b2p='今日のリストと次の予定')),
           ('葉の1枚まで', '測定', dict(a='葉の色', b='育ちのバランス', c='茎のライン', av='101', bv='1.1')),
           ('植物ケアの', 'ルーティン', dict(w='水やり', l='光', f='肥料', b1='写真から', b1p='毎週あたらしいテーマ', b2='朝も夜も', b2p='やることを順番に表示')),
           ('あなたの植物の', 'ためのプラン', dict(s='強み', st='茎のライン', f='フォーカス', ft='葉の色', c='葉の変化', ct='新しい葉', n='11/29〜12/27'))],
    'ar': [('طبيب', 'نباتاتك', dict(water='الماء', light='الضوء', soil='التربة', all='كل شيء في تطبيق واحد', w='الري', l='الضوء', r='نقل الأصيص', f='التسميد')),
           ('اعرف', 'نباتاتك', dict(strong='نقطة القوة', stem='خط الساق', ok='نطاق صحي', bal='توازن النمو', range='المعتاد 0 إلى 2.4 سم', v='1.1', a='من صورة واحدة', b='على هاتفك')),
           ('أكثر خضرة', 'خلال 28 يومًا', dict(w='الري', l='الضوء', r='نقل الأصيص', b1='دقيقتان يوميًا', b1p='3 خطوات بالترتيب', b2='مختار لك', b2p='خطوات تناسب نبتتك')),
           ('شاهدها', 'وهي تنمو', dict(n1='صورة جديدة كل أسبوع', n2='محاذاة تلقائية', n3='تبقى على هاتفك')),
           ('تذكير', 'بالري', dict(note='حان وقت ري نبتتين', now='الآن', b1='تذكير في الوقت المناسب', b1p='كل نبتة في موعدها', b2='يعرض ما تبقّى', b2p='قائمة اليوم والموعد التالي')),
           ('كل ورقة', 'بقياسها', dict(a='لون الأوراق', b='توازن النمو', c='خط الساق', av='101', bv='1.1')),
           ('روتين العناية', 'بنباتاتك', dict(w='الري', l='الضوء', f='التسميد', b1='من صورتك', b1p='محور جديد كل أسبوع', b2='صباحًا ومساءً', b2p='اعرف ما تفعله خطوة بخطوة')),
           ('خطة مصمّمة', 'لنبتتك', dict(s='نقطة القوة', st='خط الساق', f='محور تركيزك', ft='لون الأوراق', c='ورقة بعد ورقة', ct='أوراق جديدة', n='29 نوفمبر إلى 27 ديسمبر'))],
}
CM = {'ar': 'سم'}

SLIDES = [
    {"_page": "1 hero: the promise, three scores, and every feature in one strip", "template": "hero", "background": "art/hero.jpg", "focus": "50% 100%",
     "scores": [{"label": "@water", "value": "92", "x": .035, "y": .335, "point": [.33, .455], "color": "#4aa8f0"},
                {"label": "@light", "value": "88", "x": .66, "y": .30, "point": [.62, .43], "color": "#ffb020"},
                {"label": "@soil", "value": "90", "x": .37, "y": .675, "point": [.60, .655], "color": "#ff8f73"}],
     "strip_title": "@all", "strip": [{"src": "art/card-water.png", "label": "@w"}, {"src": "art/card-light.png", "label": "@l"}, {"src": "art/card-repot.png", "label": "@r"}, {"src": "art/card-feed.png", "label": "@f"}]},
    {"_page": "2 angled device: two glass boxes enlarge one label and one scale", "template": "angled", "raw": "01.jpg",
     "floats": [{"type": "glass", "side": "right", "at": .17, "w": 520, "overlap": 270, "label": "@strong", "title": "@stem", "value": "99", "unit": "/100", "bar": 99, "chips": ["123°", "@ok"]},
                {"type": "glass", "side": "left", "at": .79, "w": 760, "overlap": 640, "title": "@bal", "value": "@v", "unit": "cm", "label": "@range", "scale": 30, "chips": ["@a", "@b"]}]},
    {"_page": "3 one activity: full-bleed capture, three cards, two boxes", "raw": "02.jpg",
     "floats": [{"type": "card", "src": "art/card-water.png", "label": "@w", "side": "left", "at": .13, "rot": -5}, {"type": "card", "src": "art/card-light.png", "label": "@l", "side": "right", "at": .38, "rot": 4},
                {"type": "card", "src": "art/card-repot.png", "label": "@r", "side": "left", "at": .56, "rot": -3}],
     "boxes": [{"icon": "timer", "title": "@b1", "text": "@b1p"}, {"icon": "star", "title": "@b2", "text": "@b2p"}]},
    {"_page": "4 progress: before and after, dark notes; the device bleeds off", "raw": "03.jpg",
     "floats": [{"type": "note", "icon": "camera", "text": "@n1", "side": "left", "at": -.018, "rot": -4}, {"type": "note", "icon": "target", "text": "@n2", "side": "right", "at": .50, "rot": 4}, {"type": "note", "icon": "lock", "text": "@n3", "side": "left", "at": .70, "rot": -4}]},
    {"_page": "5 reminder: a notification over the device, big colourful art around it", "raw": "04.jpg",
     "floats": [{"type": "banner", "icon": "art/icon.png", "text": "@note", "app": "Demo Plants", "time": "@now"},
                {"type": "art", "src": "art/drop.png", "side": "left", "at": .16, "w": 330, "overlap": 120, "rot": -18, "behind": True, "bleed": 70}, {"type": "art", "src": "art/can.png", "side": "right", "at": .08, "w": 420, "overlap": 90, "rot": 8, "bleed": 90},
                {"type": "art", "src": "art/drop.png", "side": "right", "at": .60, "w": 260, "overlap": 50, "rot": 16}, {"type": "art", "src": "art/sun.png", "side": "left", "at": .68, "w": 360, "overlap": 70, "rot": 10, "bleed": 80}],
     "boxes": [{"icon": "bell", "title": "@b1", "text": "@b1p"}, {"icon": "calendar", "title": "@b2", "text": "@b2p"}]},
    {"_page": "6 the numbers: a row of metrics over a large device", "raw": "05.jpg",
     "metrics": [{"label": "@a", "value": "@av", "unit": "%"}, {"label": "@b", "value": "@bv", "unit": "cm"}, {"label": "@c", "value": "123°"}]},
    {"_page": "7 the daily routine: cards stand beside the rows they belong to", "raw": "06.jpg", "device_width": 0.62,
     "floats": [{"type": "card", "src": "art/card-feed.png", "label": "@f", "side": "left", "at": .33, "rot": -4, "overlap": 30, "w": 272}, {"type": "card", "src": "art/card-water.png", "label": "@w", "side": "right", "at": .16, "rot": 4, "overlap": 30, "w": 272},
                {"type": "card", "src": "art/card-light.png", "label": "@l", "side": "right", "at": .74, "rot": -3, "overlap": 30, "w": 272}],
     "boxes": [{"icon": "scan", "title": "@b1", "text": "@b1p"}, {"icon": "sun", "title": "@b2", "text": "@b2p"}]},
    {"_page": "8 the plan: the page is turned upside down, stat cards close the set", "template": "top", "raw": "07.jpg",
     "stats": [{"rows": [{"label": "@s", "title": "@st", "value": "99", "bar": 99}, {"label": "@f", "title": "@ft", "value": "78", "bar": 78, "color": "#a9cc3a"}]},
               {"label": "@c", "title": "@ct", "from": "67", "to": "81", "badge": "+14", "note": "@n"}]},
]


def make_project():
    os.makedirs(os.path.join(OUT, 'texts'), exist_ok=True)
    for lang, rows in TEXTS.items():
        doc = {'slides': [{'line1': a, 'line2': b, 't': t} for a, b, t in rows], 'video': {'line1': rows[0][0], 'line2': rows[0][1]}}
        json.dump(doc, open(os.path.join(OUT, 'texts', f'{lang}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cfg = {'_readme': 'Example project in the studio style: a fictional plant-care app. Render it with: python3 kit.py shots examples/plants --locale en',
           'app': {'name': 'Demo Plants', 'bundle_id': 'com.example.demoplants'}, 'style': 'studio', 'devices': CAPTURE_DEVICES, 'slides': SLIDES,
           'header': {'logo': 'art/logo.png'}, 'status_bar': 'keep', '_status_bar_help': 'example captures are generated without a status bar',
           'store_locales': {'en': ['en-US', 'en-GB'], 'tr': ['tr'], 'de': ['de-DE'], 'ja': ['ja'], 'ar': ['ar-SA']}}
    json.dump(cfg, open(os.path.join(OUT, 'media.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


if __name__ == '__main__':
    make_project()
    if "--texts" not in sys.argv:
        make_art()
        make_captures()
    print('ready: examples/plants')
