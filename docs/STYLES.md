# Styles

store-media-kit is for **any app**: productivity, finance, health, education, shopping, social, utilities,
and games. One line in `media.json` picks a ready-made look:

```json
"style": "sticker"
```

![The five styles](images/styles.jpg)

| Style | Look | Good for |
| --- | --- | --- |
| `bold` (default) | upper-case two-line headline on your brand gradient, device frame, caption pill | apps with a strong brand colour; the classic store look |
| `sticker` | sentence-case headline, line 2 on a coloured "sticker" box, centred, one headline size per language, light background | most apps: productivity, finance, health, education, lifestyle, utilities |
| `outline` | upper-case headline with a thick outline and drop shadow, centred, one size per language | bright, busy or photo backgrounds; kids and casual apps |
| `studio` | calm warm background, black condensed headline, large cards, glass boxes and art around the device, a dark hero with a gold headline; eight page templates | health, beauty, lifestyle, education; any app with a result to show. Tutorial: [STUDIO.md](STUDIO.md) |
| `game` | the in-game screen fills the whole image, bold arched caption on a domed panel | games (mix with framed slides: set `"layout": "framed"` on a slide) |

A style is a **starting point**, not a lock: every key it sets can be set again in `media.json` and
yours wins. Most of the time you only add your brand colours:

```json
"style": "sticker",
"theme": { "top": "#f4fbf8", "mid": "#e3f5ee", "bottom": "#c9ecdd", "headline": "#0b3d31", "accent_box": "#0f9d7a" }
```

What each style sets is in [`kit/common.py`](../kit/common.py) (`STYLES`); every key is explained in
[MEDIA-JSON.md](MEDIA-JSON.md) ("Headline style", "Layouts").

## Writing captions for each style

- `bold`, `outline`: write captions in any case; they are shown upper-case. Two short lines, keyword first.
- `sticker`: write them as one sentence over two lines, in the case you want shown
  (`"Build better"` / `"habits."`). The second line is the highlight on the box.
- `studio`: title case (`"Know Your"` / `"Plants"`), the words people search for. The small texts of a page go into `t` of
  the same slide and are used as `"@key"` in `media.json`.
- `game`: two short, punchy lines; the first is gold, the second white.

With `sticker` and `outline` every slide of a language shares one headline size, the largest that fits
the longest line. One long line therefore makes all headlines of that language smaller: keep long
languages (German, Finnish, Hungarian, Polish…) short, and rephrase rather than translate word by word.

## Try them

```bash
python3 examples/make_examples.py && python3 examples/make_plants.py      # example captures + art
python3 docs/make_style_images.py      # renders all five styles into docs/images/styles.jpg
```
