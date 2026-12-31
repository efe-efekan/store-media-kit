# The studio style, step by step

[Türkçe](STUDIO.tr.md)

A calm warm background, a black condensed headline, a softly lit device, and a few **large pieces around it** that
enlarge what matters on the screen. The first page is dark with a gold headline and shows everything the app does.

![Eight studio pages](images/studio.jpg)

The app above is fictional ("Demo Plants"); every picture is drawn by [`examples/make_plants.py`](../examples/make_plants.py).

## Start in five minutes

```bash
python3 kit.py init ../my-app/store-media --style studio   # media.json, texts/en.json, placeholder art
# 1. put your captures in raw/iphone69/en/01.png … 07.png (page 1 needs none)
# 2. replace the pictures in art/ and the words in texts/en.json
python3 kit.py check ../my-app/store-media                 # names every missing text, picture and capture
python3 kit.py shots ../my-app/store-media --locale en && python3 kit.py sheet ../my-app/store-media --locale en
```

Drop the pages your app does not need; 5 to 8 is right. Change one colour (`theme.studio_accent`) to make it yours.

## Anatomy

![Numbered parts of three pages](images/studio-anatomy.jpg)

Why it works: at thumbnail size people read **the headline, one big number, one big object**. The app's own screen
is honest but tiny there, so each page takes one or two things *out* of the screen and shows them large beside it.

## Which page for which story

| Page | `template` | Use it for | Pieces |
| --- | --- | --- | --- |
| Hero | `hero` | page 1: the promise, and proof that the app does more than one thing | your picture, 3 `scores`, a 4-tile `strip` |
| Angled device | `angled` | one result, explained | 2 `glass` boxes |
| Activity | `phone` + `boxes` | something the user does (a lesson, a workout, a step) | 3 `card`s, 2 `boxes` |
| Progress | `phone` | before and after, a timeline | 3 dark `note`s |
| Reminder | `phone` + `boxes` | anything with a time | a `banner`, 3–4 pieces of `art`, 2 `boxes` |
| Numbers | `phone` | measurements, statistics | 3 `metrics` |
| Routine | `phone` + `boxes` | a list or a daily plan | 3 `card`s, 2 `boxes` |
| Plan | `top` | the last page: what you get after signing up | 2 `stats` cards |

**Order.** Page 1 names every feature in its strip. Then alternate: never put two pages that show a similar screen next
to each other. Look at all pages in one row (`kit.py sheet`) before you decide.

## The pieces

Texts that start with `@` come from the caption file, so a page is written once for all languages:

```json
{ "template": "angled", "raw": "01.png",
  "floats": [ { "type": "glass", "side": "right", "at": 0.17, "overlap": 270,
                "label": "@strong", "title": "@stem", "value": "99", "unit": "/100", "bar": 99, "chips": ["123°", "@ok"] } ] }
```
```json
{ "line1": "Know Your", "line2": "Plants", "t": { "strong": "Strong point", "stem": "Stem line", "ok": "Healthy range" } }
```

Pieces hang on the **device's edges**, not on pixels: `side` (`left` / `right`), `at` (0 top … 1 bottom of the visible
device), `overlap` (how far it reaches over the device), `rot` (degrees), `w` (width). That is why one file fits iPhone,
iPad and Android, and why right-to-left languages are mirrored without extra work:

![One page on three devices](images/studio-devices.jpg)
![One page in five languages](images/studio-languages.jpg)

| Piece | Keys |
| --- | --- |
| `card` | `src`, `label` (a square picture with a dark label) |
| `art` | `src` (transparent PNG), `behind`: true puts it behind the device, `bleed`: how far it may leave the page |
| `glass` | `label`, `title`, `value`, `unit`, `bar`, `color`, `chips` · or a scale: `title`, `value`, `unit`, `label`, `scale` (0–100), `chips` |
| `note` | `icon`, `text` (dark pill) |
| `banner` | `icon` (your app icon), `text`, `app`, `time` (a notification above the device) |
| `metrics` (slide) | 3 × `label`, `value`, `unit` |
| `boxes` (slide) | 2 × `icon`, `title`, `text`; the first is white, the second has the accent colour |
| `stats` (slide) | 2 cards: `rows` of `label`, `title`, `value`, `bar`, `color` · or `label`, `title`, `from`, `to`, `badge`, `note` |
| `scores` (hero) | `label`, `value`, `color`, `x`, `y`, `point` [x, y] (0–1 of the page) |
| `strip` (hero) | 3–4 × `src`, `label`, with `strip_title` |

Icons: `timer star bell calendar scan sun moon lock target check heart bolt drop leaf chart camera`.
Slide keys: `device_width` (0–1), `headline_size`. Theme keys: `top` (background), `headline`, `studio_accent`,
`gold` (three colours), `gold_edge`, `hero_bg`.

## Rules we learned the hard way

**Pictures**
- A piece may cover the device's frame, never a word on the screen. Give the page a smaller `device_width` first.
- Enlarge something that is really on the screen, with the same number. Two different values on one page look fake.
- The sample person or object should be doing well: high but believable (85–92, not 100). Low sample scores make people
  feel judged before they install. It is sample data, so keep an "example" mark where your app shows one.
- Do not print a score on a page where it can be read as a verdict on something else.
- Doses, prices and medical values in a sample must be realistic: people copy what they see.
- No people without a licence for the picture, no competitor's artwork.

**Words**
- Headline = the words people search for. Look the phrase up in that country before you translate it.
- Two lines, never a word split over them. If a language needs one very long word, find another phrase.
- Keep the app's own names for features. The kit shrinks long texts, but a rewritten short text always looks better.
- Have a second person or model read every language, and ask for unintended meanings, not only for mistakes.

**Many languages**
- Capture every language from the app itself. Use **one** simulator and one script at a time: two scripts on one
  simulator save screens in the wrong language without any error.
- Wait for the screen to settle: pictures that fade in, a splash screen and animations are the usual flaws.
- Then look at a sheet of the text parts of all captures, one row per language. It takes a minute and finds what
  no script finds.

**Store**
- Replace pictures set by set and compare the store with your files afterwards (below). Counting is not enough.
- Open every language of the store page: `en-GB`, `en-CA` or `fr-CA` without pictures fall back to another language.

## Upload and prove it

```bash
export FASTLANE_USER=you@example.com
bundle exec ruby ../store-media-kit/upload/replace_screenshots.rb store-media            # shows what would change
bundle exec ruby ../store-media-kit/upload/replace_screenshots.rb store-media --apply    # after an explicit yes
bundle exec ruby ../store-media-kit/upload/replace_screenshots.rb store-media --audit    # "100/100 sets are exactly the rendered files"
```

Put the number of your app's App Store Connect address in `media.json` as `"app": { "app_id": "…" }`: the script stops
when the store answers with another app.

## Prompt

```text
Use store-media-kit (read AGENTS.md and docs/STUDIO.md) and make my store screenshots in the studio style.
Look at my app first and propose the pages and their order in one line each, with a two-line headline built from
words people search for. Then capture the screens with good sample data and show me English and my language on one sheet.
Other languages, iPad and the upload only after I say yes.
```
