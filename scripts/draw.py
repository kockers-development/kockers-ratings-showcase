from base64 import b64encode
from functools import cache
from math import cos, pi, sin
from pathlib import Path
import re
import sys
import urllib.request

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

VERSION = "0.4.0"
DAY = "22 декабря"
NEWS = ["Меню, фильтры и окна сделаны под телефон", "Сравнение до пяти объектов", "Тир-лист стал полками с обложками"]

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
SITE = "kockers-ratings.vercel.app"
AUTHORS = ("stillmvd", "nestjest")
RANKS = [
    ("Грязь", "#b98a63", "1–5,99", "4,20"),
    ("Бронза", "#e8965a", "6–10,99", "8,90"),
    ("Серебро", "#cdd8e8", "11–15,49", "13,25"),
    ("Золото", "#ffd23f", "15,5–19,49", "17,80"),
    ("Платина", "#8db4ea", "19,5–22,99", "21,40"),
    ("Алмаз", "#8df0e2", "23–25", "24,60"),
]

INK, DIM, SOFT = "#17171a", "#2f2430", "#c9c3d1"
SHADE = "rgba(23,23,26,.13)"
PINK, LILAC, GREEN, AMBER, SKY, CORAL, LIME = "#ff4d8d", "#c4a1ff", "#5fc98a", "#ffb13d", "#6fd3e8", "#ff5e6c", "#b5e06a"
GAP = 6
MARK = "M35.1 7.1C33.2 7.5 30.9 9.3 29.9 11.1C28.8 12.9 28.8 15.6 28.8 17.8C28.7 20 29.3 22.3 29.7 24.6C30 26.8 30.6 29 31 31.3C31.5 33.5 31.9 35.7 32.4 38C32.8 40.2 33.3 42.4 33.7 44.7C34.1 46.9 34.8 49.3 34.8 51.4C34.8 53.6 34.9 56.1 33.6 57.5C32.3 59 29.3 59.1 27.2 60C25.1 61 23 61.8 21.1 63C19.1 64.1 17.1 65.3 15.4 66.8C13.8 68.4 12.1 70.1 11 72.1C9.9 74 9.1 76.3 8.9 78.5C8.8 80.7 9.1 83.2 10 85.2C10.9 87.1 12.6 89.1 14.3 90.3C16.1 91.6 18.6 92.2 20.8 92.4C23 92.7 25.4 92.4 27.6 91.8C29.7 91.1 31.8 89.9 33.5 88.5C35.3 87.1 36.8 85.3 38 83.4C39.3 81.5 40.2 79.4 40.9 77.2C41.6 75.1 42 72.8 42.4 70.5C42.8 68.3 42.5 65.2 43.2 63.7C43.9 62.3 45.3 61.2 46.4 61.9C47.6 62.5 48.9 65.7 50 67.7C51.1 69.7 52 71.8 53 73.8C54.1 75.9 55.1 77.9 56.3 79.8C57.5 81.8 58.8 83.7 60.3 85.4C61.8 87.1 63.4 88.8 65.3 90.1C67.1 91.3 69.3 92.5 71.5 92.8C73.6 93 76.5 92.7 78 91.5C79.5 90.2 80.6 87.4 80.5 85.4C80.5 83.4 79.1 80.9 77.6 79.5C76.1 78 73.5 77.6 71.4 76.8C69.3 75.9 67 75.3 65.1 74.2C63.2 73 61.5 71.4 59.9 69.8C58.3 68.2 57.2 66.1 55.8 64.3C54.4 62.5 53.2 60.5 51.6 59C50 57.4 46.2 56.5 46.1 55.1C46 53.7 49.4 52 51.1 50.7C52.9 49.3 55 48.2 56.9 47C58.9 45.8 60.8 44.7 62.8 43.6C64.8 42.5 66.8 41.4 68.8 40.3C70.8 39.2 72.8 38.1 74.8 37C76.8 35.8 78.7 34.6 80.6 33.3C82.4 31.9 84.3 30.5 85.8 28.9C87.3 27.2 89 25.4 89.9 23.4C90.7 21.4 91.4 18.7 90.8 16.8C90.3 14.8 88.3 12.6 86.5 11.8C84.7 11 81.9 11.3 79.9 12C77.8 12.6 75.8 14.1 74.1 15.5C72.3 16.9 70.9 18.8 69.4 20.5C67.9 22.2 66.5 24.1 65.2 25.9C63.8 27.7 62.5 29.6 61.1 31.4C59.8 33.2 58.4 35.1 57 36.9C55.6 38.7 54.2 40.5 52.7 42.2C51.2 43.9 49.7 46.1 48.1 47.3C46.5 48.4 44.1 50 43.3 49.1C42.4 48.3 43 44.6 43 42.3C42.9 40 42.9 37.7 42.9 35.5C43 33.2 43.2 30.9 43.4 28.6C43.6 26.4 43.9 24.1 44 21.8C44.2 19.5 44.6 17.1 44.2 15C43.8 12.8 43 10.2 41.5 8.9C39.9 7.6 37 6.8 35.1 7.1Z"
MARK_HOLE = "M33.8 62.7C34.4 62.6 35.3 63.1 35.6 63.6C35.9 64.2 35.5 65.3 35.5 66.2C35.4 67 35.3 67.8 35.2 68.7C35.1 69.5 35 70.3 34.9 71.2C34.8 72 34.6 72.8 34.4 73.6C34.2 74.4 33.9 75.2 33.6 76C33.3 76.8 32.9 77.6 32.5 78.3C32.1 79 31.6 79.7 31.1 80.4C30.5 81 29.9 81.6 29.2 82C28.5 82.5 27.8 83 27 83.3C26.3 83.6 25.4 83.8 24.6 83.9C23.8 84 22.9 83.9 22.1 83.7C21.3 83.5 20.4 83.1 19.8 82.6C19.2 82.1 18.8 81.3 18.5 80.5C18.2 79.7 18 78.8 18.1 78C18.1 77.2 18.4 76.4 18.7 75.6C19 74.8 19.4 74.1 19.9 73.4C20.3 72.7 20.9 72 21.4 71.4C22 70.8 22.7 70.3 23.3 69.7C23.9 69.2 24.6 68.7 25.3 68.2C25.9 67.6 26.6 67.2 27.3 66.7C28 66.2 28.7 65.8 29.4 65.3C30.1 64.8 30.9 64.4 31.6 64C32.3 63.6 33.1 62.8 33.8 62.7Z"
FACES = {"Regular": "Manrope-Medium", "Bold": "Manrope-Bold", "Title": "Unbounded-Bold"}
TITLE_FROM, TITLE_SCALE = 19, 0.8

CSS = {
    "cyc": "@keyframes cyc{0%{opacity:1}16.66%,to{opacity:0}}.cyc{opacity:0;animation:cyc 15s step-end infinite}",
    "bar": "@keyframes bar{0%,4%{transform:scaleX(0)}26%,94%{transform:none}to{transform:scaleX(0)}}.bar{transform-box:fill-box;transform-origin:0 50%;animation:bar 8s cubic-bezier(.3,0,.1,1) infinite}",
    "spin": "@keyframes spin{0%,60%{transform:none}to{transform:rotate(90deg)}}.spin{transform-box:fill-box;transform-origin:center;animation:spin 2.5s cubic-bezier(.6,0,.1,1) infinite}",
    "rise": "@keyframes rise{0%,70%,to{transform:none}82%{transform:translateY(-8px)}}.rise{animation:rise 5s cubic-bezier(.3,0,.2,1) infinite}",
    "nudge": "@keyframes nudge{0%,60%,to{transform:none}78%{transform:translateX(8px)}}.nudge{animation:nudge 2.6s cubic-bezier(.3,0,.2,1) infinite}",
    "hopto": "@keyframes hopto{0%,20%,to{transform:none}35%,80%{transform:var(--to)}}.hopto{animation:hopto 6s cubic-bezier(.4,0,.1,1) infinite}",
    "duel": "@keyframes duel{0%,to{transform:none}50%{transform:scaleX(var(--k))}}.duel{transform-box:fill-box;transform-origin:0 50%;animation:duel 7s ease-in-out infinite}",
    "slide": "@keyframes slide{0%,30.33%{opacity:1}33.33%,97%{opacity:0}to{opacity:1}}.slide{opacity:0;animation:slide 12s linear infinite}",
    "live": ".still{display:none}@media(prefers-reduced-motion:reduce){.live{display:none}.still{display:inline}}",
}
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


@cache
def font(weight):
    return TTFont(HERE / "fonts" / f"{FACES[weight]}.ttf")


@cache
def glyph(weight, char):
    face = font(weight)
    name = face.getBestCmap()[ord(char)]
    pen = SVGPathPen(face.getGlyphSet(), ntos=lambda n: str(round(n)))
    face.getGlyphSet()[name].draw(pen)
    return pen.getCommands(), face["hmtx"][name][0]


def pick(size, weight):
    return (size * TITLE_SCALE, "Title") if weight == "Bold" and size >= TITLE_FROM else (size, weight)


def text_width(text, size, weight):
    size, weight = pick(size, weight)
    return sum(glyph(weight, char)[1] for char in text) * size / font(weight)["head"].unitsPerEm


def wrap(text, size, weight, width):
    lines = [""]
    for word in text.split(" "):
        candidate = f"{lines[-1]} {word}".strip()
        if lines[-1] and text_width(candidate, size, weight) > width:
            lines.append(word)
        else:
            lines[-1] = candidate
    return lines


class Canvas:
    def __init__(self):
        self.glyphs = {}
        self.spans = []

    def text(self, x, y, text, size, weight, fill):
        self.spans.append((x, x + text_width(text, size, weight), y, text))
        size, weight = pick(size, weight)
        scale = size / font(weight)["head"].unitsPerEm
        uses, at = [], 0
        for char in text:
            path, advance = glyph(weight, char)
            if path:
                key = self.glyphs.setdefault((weight, char), f"g{len(self.glyphs)}")
                uses.append(f'<use href="#{key}" x="{at}"/>')
            at += advance
        return f'<g transform="translate({x:g} {y:g}) scale({scale:.5f} {-scale:.5f})" fill="{fill}">{"".join(uses)}</g>'

    def center(self, x, y, text, size, weight, fill):
        return self.text(x - text_width(text, size, weight) / 2, y, text, size, weight, fill)

    def lines(self, x, y, lines, size, weight, fill, step):
        return "".join(self.text(x, y + i * step, line, size, weight, fill) for i, line in enumerate(lines))

    def svg(self, width, height, body, css="", defs=""):
        for left, right, y, text in self.spans:
            if left < 5 or right > width - 24 or y > height - 22:
                sys.exit(f"«{text}» не помещается в карточку {width}×{height}")
        used = {name for names in re.findall(r'class="([^"]+)"', body) for name in names.split()}
        css += "".join(rule for name, rule in CSS.items() if name in used)
        glyphs = "".join(f'<path id="{key}" d="{glyph(*pair)[0]}"/>' for pair, key in self.glyphs.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f"{f'<style>{css}{CALM}</style>' if css else ''}<defs>{defs}{glyphs}</defs>{body}</svg>\n"
        )


def card(color, width, height, draw, radius=24):
    canvas = Canvas()
    w, h = width - GAP * 2, height - GAP * 2
    clip = f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>'
    body = f'<g transform="translate({GAP} {GAP})" clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{color}"/>{draw(canvas, w, h)}</g>'
    return canvas.svg(width, height, body, defs=clip)


def star(x, y, r, fill=INK, cls=""):
    shape = "M0-50C5-17 17-5 50 0C17 5 5 17 0 50C-5 17-17 5-50 0C-17-5-5-17 0-50Z"
    name = f' class="{cls}"' if cls else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({r / 50:.3f})"><path{name} d="{shape}" fill="{fill}"/></g>'


def cycle(draw):
    frames = "".join(f'<g class="cyc" style="animation-delay:{i * 2.5 - 15:g}s">{draw(i)}</g>' for i in range(6))
    return f'<g class="still">{draw(4)}</g><g class="live">{frames}</g>'


def hero(phone):
    slogan = "Оценивай фильмы, музыку, аниме и что угодно ещё по семи критериям"
    colors = [rank[1] for rank in reversed(RANKS)] + [PINK]
    count, step, tempo = len(colors), 34, 5
    frames = "".join(f"{k * 100 / count:.3f}%{{stroke:{colors[-k % count]};fill:{colors[-k % count]}}}" for k in range(count))
    css = (
        "@keyframes grow{from{stroke-width:var(--a)}to{stroke-width:var(--b)}}"
        f"@keyframes hue{{{frames}to{{stroke:{colors[0]};fill:{colors[0]}}}}}"
        f".w{{animation:grow {tempo}s linear infinite,hue {tempo * count}s step-end infinite}}"
    )
    width, height = (360, 420) if phone else (816, 320)
    left, w, h, scale, layers = (0, 348, 210, 1.2, 8) if phone else (384, 420, 308, 1.75, 7)
    waves = "".join(
        f'<use href="#k" class="w" fill="{colors[i % count]}" stroke="{colors[i % count]}" stroke-width="{i * step}" '
        f'style="--a:{i * step}px;--b:{(i + 1) * step}px;animation-delay:0s,{-(-i % count) * tempo}s"/>'
        for i in reversed(range(layers))
    )
    canvas = Canvas()
    if phone:
        text = canvas.text(24, 262, "Kockers Ratings", 34, "Bold", "#fff")
        text += canvas.lines(24, 296, wrap(slogan, 17, "Regular", 300), 17, "Regular", SOFT, 25)
        text += canvas.text(24, 384, SITE, 15, "Bold", PINK)
    else:
        text = canvas.lines(34, 92, ["Kockers", "Ratings"], 54, "Bold", "#fff", 56)
        text += canvas.lines(34, 190, wrap(slogan, 18, "Regular", 330), 18, "Regular", SOFT, 26)
        text += canvas.text(34, 278, SITE, 17, "Bold", PINK)
    defs = f'<clipPath id="c"><rect width="{width - 12}" height="{height - 12}" rx="28"/></clipPath><path id="k" d="{MARK}" stroke-linejoin="round"/>'
    body = (
        f'<g transform="translate({GAP} {GAP})" clip-path="url(#c)"><rect width="{width}" height="{height}" fill="{INK}"/>'
        f'<svg x="{left}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{PINK}"/>'
        f'<g transform="translate({w / 2 - 50 * scale:g} {h / 2 - 50 * scale:g}) scale({scale})">{waves}'
        f'<use href="#k" fill="{INK}" stroke="{INK}" stroke-width="5"/><path d="{MARK}{MARK_HOLE}" fill="#fff" fill-rule="evenodd"/></g></svg>{text}</g>'
    )
    return canvas.svg(width, height, body, css, defs)


def slides(names, x, y, w, h, radius, uid):
    frames = ""
    for i, name in enumerate(names):
        data = b64encode((HERE / "screens" / f"{name}.webp").read_bytes()).decode()
        frames += (
            f'<g class="slide" style="animation-delay:{i * 4 - 12}s{"" if i else ";opacity:1"}">'
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" href="data:image/webp;base64,{data}"/></g>'
        )
    return f'<clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"/></clipPath><g clip-path="url(#{uid})">{frames}</g>'


def handset(x, y, w, h):
    radius = round(w * 0.12)
    frame = f'<rect x="{x - 7:g}" y="{y - 7}" width="{w + 14}" height="{h + 14}" rx="{radius + 7}" fill="{INK}"/>'
    return frame + slides(["ph-home", "ph-cat2", "ph-cats"], x, y, w, h, radius, "p")


def screens(phone):
    def draw(canvas, w, h):
        if phone:
            return handset((w - 216) / 2, 34, 216, h)
        browser = f'<rect x="28" y="30" width="654" height="444" rx="18" fill="{INK}"/>'
        browser += "".join(f'<circle cx="{50 + i * 17}" cy="48" r="4.500" fill="#fff" fill-opacity=".45"/>' for i in range(3))
        browser += canvas.center(348, 53, SITE, 13, "Regular", SOFT)
        return browser + slides(["pc-home", "pc-cat", "pc-cats0"], 35, 66, 640, 400, 12, "b") + handset(w - 208, 95, 172, 372)

    return card(PINK, 360 if phone else 816, 420 if phone else 512, draw)


def step(phone, color, title, text, art):
    def draw(canvas, w, h):
        return (
            f'<rect width="{w}" height="122" fill="{SHADE}"/>{art(canvas, w)}'
            + canvas.text(20, 156, title, 21, "Bold", INK)
            + canvas.lines(20, 182, wrap(text, 15, "Regular", w - 38), 15, "Regular", DIM, 20)
        )

    return card(color, 360 if phone else 272, 252, draw)


def step_points(phone):
    def art(_, w):
        out = ""
        for i, k in enumerate((0.9, 0.55, 0.75)):
            box = f'x="24" y="{30 + i * 28}" height="12" rx="6"'
            out += f'<rect {box} width="{w - 48}" fill="{SHADE}"/><rect class="bar" style="animation-delay:{i * 0.2 - 8:g}s" {box} width="{(w - 48) * k:.0f}" fill="{INK}"/>'
        return out

    return step(phone, LILAC, "Ставишь баллы", "За семь критериев: от исполнения до желания вернуться", art)


def step_total(phone):
    def art(canvas, w):
        return cycle(lambda i: canvas.center(w / 2, 82, RANKS[i][3], 60, "Bold", INK))

    return step(phone, SKY, "Сайт считает итог", "У критериев разный вес, а итог всегда от\u00a01\u00a0до\u00a025", art)


def step_rank(phone):
    def art(_, w):
        def row(i):
            return "".join(star(34 + j * (w - 68) / 5, 61, *((24, INK, "spin") if j == i else (11, "rgba(23,23,26,.4)"))) for j in range(6))

        return cycle(row)

    return step(phone, AMBER, "Выходит ранг", "Всего их шесть, от\u00a0Грязи до\u00a0Алмаза", art)


def ranks(phone):
    def draw(canvas, w, h):
        base, rise, lift, size = (70, 30, 22, 15) if phone else (78, 28, 32, 24)
        bar, out = w / 6, ""
        for i, (name, color, span, _) in enumerate(RANKS):
            top, x = h - base - i * rise, (i + 0.5) * bar
            out += f'<rect x="{i * bar:.1f}" y="{top}" width="{bar + 1:.1f}" height="{h}" fill="{color}"/>'
            out += f'<g class="rise" style="animation-delay:{i * 0.35 - 5:g}s">{star(x, top - lift, size, color)}</g>'
            if phone:
                out += canvas.center(x, top + 26, span.split("–")[0], 15, "Bold", INK)
            else:
                out += canvas.center(x, top + 32, name, 19, "Bold", INK) + canvas.center(x, top + 54, span, 14, "Regular", DIM)
        if phone:
            return out + canvas.text(20, 38, "От Грязи до Алмаза", 21, "Bold", "#fff") + canvas.text(20, 62, "С какого балла начинается ранг", 14, "Regular", SOFT)
        return out + canvas.text(28, 48, "От Грязи до Алмаза", 28, "Bold", "#fff")

    return card(INK, 360 if phone else 816, 330 if phone else 296, draw)


def feature(phone, color, title, text, art, wide=False):
    def draw(canvas, w, h):
        sw, sh = (w, 140) if phone else (372 if wide else 186, h)
        scene = f'<svg x="{w - sw}" width="{sw}" height="{sh}"><rect width="{sw}" height="{sh}" fill="{SHADE}"/>{art(canvas, sw, sh)}</svg>'
        if phone:
            return scene + canvas.text(22, 180, title, 24, "Bold", INK) + canvas.lines(22, 208, wrap(text, 15.5, "Regular", w - 42), 15.5, "Regular", DIM, 21)
        if wide:
            return scene + canvas.text(28, 78, title, 36, "Bold", INK) + canvas.lines(28, 114, wrap(text, 18, "Regular", 380), 18, "Regular", DIM, 26)
        return scene + canvas.text(22, 50, title, 26, "Bold", INK) + canvas.lines(22, 80, wrap(text, 16, "Regular", w - sw - 38), 16, "Regular", DIM, 22)

    return card(color, 360 if phone else 816 if wide else 408, 286 if phone else 222 if wide else 212, draw)


def compare(phone):
    def art(_, w, h):
        out, row = "", h / 5.4
        for i, (a, b) in enumerate(((0.92, 0.6), (0.55, 0.86), (0.78, 0.7), (0.66, 0.96))):
            for own, other, fill, dy in ((a, b, INK, 0), (b, a, "#fff", 0.42)):
                out += (
                    f'<rect class="duel" style="--k:{other / own:.2f};animation-delay:{-i}s" x="28" y="{row * (0.7 + i * 1.1 + dy):.1f}" '
                    f'width="{(w - 56) * own:.1f}" height="{row * 0.34:.1f}" rx="{row * 0.17:.1f}" fill="{fill}"/>'
                )
        return out

    return feature(phone, CORAL, "Сравнение", "Столкни до пяти объектов: полоски по каждому критерию сразу показывают, кто\u00a0впереди", art, wide=True)


def tiers(phone):
    def art(canvas, w, h):
        row = h / 3
        size, out = row - 18, ""
        for i, letter in enumerate("SAB"):
            out += f'<rect y="{i * row:.1f}" width="46" height="{row - 4:.1f}" fill="{INK}"/><rect x="50" y="{i * row:.1f}" width="{w}" height="{row - 4:.1f}" fill="{SHADE}"/>'
            out += canvas.center(23, (i + 0.5) * row + 7, letter, 22, "Bold", "#fff")
        for i, j, fill in ((0, 0, "#fff"), (1, 0, INK), (1, 1, "#fff"), (2, 0, "#fff")):
            out += f'<rect x="{62 + j * (size + 8):.1f}" y="{i * row + 7:.1f}" width="{size:.1f}" height="{size:.1f}" rx="8" fill="{fill}"/>'
        return out + (
            f'<g class="hopto" style="--to:translate(0,{-2 * row:.1f}px)"><rect x="{70 + size:.1f}" y="{2 * row + 7:.1f}" '
            f'width="{size:.1f}" height="{size:.1f}" rx="8" fill="{PINK}" stroke="{INK}" stroke-width="3"/></g>'
        )

    return feature(phone, LIME, "Тир-листы", "Обложки на полках от\u00a0S\u00a0до\u00a0D: зажми и\u00a0перетащи", art)


def seasons(phone):
    def art(canvas, w, h):
        bar, out = min(w * 0.24, 74), ""
        left = w / 2 - bar * 1.5
        for i, (k, place, fill, ink) in enumerate(((0.44, "2", "#fff", INK), (0.62, "1", INK, "#fff"), (0.3, "3", "#fff", INK))):
            top = h * (1 - k)
            out += f'<rect x="{left + i * bar:.1f}" y="{top:.1f}" width="{bar - 5:.1f}" height="{h}" rx="8" fill="{fill}"/>' + canvas.center(left + (i + 0.47) * bar, top + 30, place, 22, "Bold", ink)
        return out + f'<g class="rise">{star(left + 1.47 * bar, h * 0.38 - 24, 20)}</g>'

    return feature(phone, AMBER, "Сезоны", "Очки за оценки, пьедестал и стикеры лучшим", art)


def news(phone):
    def draw(canvas, w, h):
        if phone:
            out = canvas.text(24, 66, VERSION, 48, "Bold", INK) + canvas.text(26, 94, DAY, 17, "Bold", INK)
        else:
            out = canvas.text(30, 82, VERSION, 64, "Bold", INK) + canvas.text(32, 114, DAY, 19, "Bold", INK)
        x, y, size, gap = (24, 138, 16, 12) if phone else (286, 46, 19, 16)
        for item in NEWS:
            lines = wrap(item, size, "Regular", w - x - 58)
            out += star(x + 9, y - size * 0.35, 10) + canvas.lines(x + 30, y, lines, size, "Regular", INK, size * 1.35)
            y += size * 1.35 * len(lines) + gap
        return out

    return card(SKY, 360 if phone else 816, 292 if phone else 170, draw)


def button(phone):
    def draw(canvas, w, h):
        text, size, scale = ("Открыть сайт", 21, 0.85) if phone else ("Открыть Kockers Ratings", 26, 1)
        tw = text_width(text, size, "Bold")
        x = w / 2 - tw / 2 - 22
        return canvas.text(x, h / 2 + size * 0.35, text, size, "Bold", INK) + (
            f'<g transform="translate({x + tw + 34:g} {h / 2:g}) scale({scale})"><path class="nudge" d="M-14 0H14M3-11L14 0L3 11" '
            f'fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>'
        )

    return card(GREEN, 360 if phone else 816, 84 if phone else 92, draw, radius=40)


def author(login, avatar, fill, ink):
    canvas = Canvas()
    width = round(text_width(login, 17, "Bold")) + 92
    mime = "png" if avatar.startswith(b"\x89PNG") else "jpeg"
    body = (
        f'<rect x="7" y="7" width="{width - 18}" height="50" rx="25" fill="{fill}"/>'
        f'<image href="data:image/{mime};base64,{b64encode(avatar).decode()}" x="13" y="13" width="38" height="38" clip-path="url(#c)"/>'
        + canvas.text(62, 38, login, 17, "Bold", ink)
    )
    return canvas.svg(width, 68, body, defs='<clipPath id="c"><circle cx="32" cy="32" r="19"/></clipPath>')


def save(path, svg):
    path.write_text(svg, encoding="utf-8", newline="\n")


for draw in (hero, screens, step_points, step_total, step_rank, ranks, compare, tiers, seasons, news, button):
    name = draw.__name__.replace("_", "-")
    save(ASSETS / f"{name}.svg", draw(False))
    save(ASSETS / "phone" / f"{name}.svg", draw(True))

for login in AUTHORS:
    with urllib.request.urlopen(f"https://github.com/{login}.png?size=96", timeout=20) as response:
        avatar = response.read()
    save(ASSETS / "authors" / f"{login}-dark.svg", author(login, avatar, "#1c1c1f", "#ececef"))
    save(ASSETS / "authors" / f"{login}-light.svg", author(login, avatar, "#f1f1f4", INK))

readme = ROOT / "README.md"
summary = f"Версия {VERSION}, {DAY}: {'; '.join(item[0].lower() + item[1:] for item in NEWS)}"
text, found = re.subn(r'(?<=alt=")Версия [^"]*', summary, readme.read_text(encoding="utf-8"))
if found != 1:
    sys.exit("В README нет карточки версии")
readme.write_text(text, encoding="utf-8", newline="\n")
