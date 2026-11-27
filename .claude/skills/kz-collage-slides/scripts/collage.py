"""Коллаж-стиль презентацияларға арналған ортақ құралдар.

Фон PIL арқылы салынады (қағаз текстурасы, жыртылған жиектер, коллаж, дисплей-тақырыптар),
негізгі мәтін PowerPoint-та өңделетін болып қалады; «!!атау» қабаттары Morph ауысуы үшін.
Қажет: pillow, numpy, python-pptx, lxml; assets/ (шрифттер OFL, суреттер — The Met Open Access).
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(ROOT, "assets")
OUT_DIR = os.path.join(ROOT, "build")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 1920, 1080          # 10 x 5.625 in
PX = 192                   # px / inch


def p(v):
    return int(round(v * PX))


# ---------- palette ----------
CREAM = (239, 230, 216)
PAPER2 = (228, 216, 198)
RUST = (178, 67, 42)
RUST_D = (128, 46, 30)
MUSTARD = (229, 158, 56)
ESPRESSO = (43, 33, 29)
SEPIA = (107, 84, 70)
BEIGE = (214, 199, 178)
WHITE = (250, 247, 241)


def hexs(c):
    return "%02X%02X%02X" % c


# ---------- fonts ----------
def F(name, size):
    return ImageFont.truetype(os.path.join(A, "fonts", name), size)


OSWALD = "oswald700.ttf"
MONT8 = "mont800.ttf"
MONT7 = "mont700.ttf"
PLAYI = "playfairI.ttf"
LOBSTER = "lobster.ttf"


# ---------- textures ----------
def paper(color, seed=0, dark=False, size=(W, H)):
    rng = np.random.default_rng(seed)
    w, h = size
    base = np.ones((h, w, 3), np.float32) * np.array(color, np.float32)
    # low-frequency blotches
    small = rng.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32)
    blot = np.array(Image.fromarray(small).resize((w, h), Image.BICUBIC))
    base += blot[..., None] * (7 if not dark else 5)
    # mid-frequency mottling
    mid = rng.normal(0, 1, (h // 12 + 2, w // 12 + 2)).astype(np.float32)
    mid = np.array(Image.fromarray(mid).resize((w, h), Image.BICUBIC))
    base += mid[..., None] * 3
    # fine grain
    base += rng.normal(0, 5 if not dark else 6, (h, w, 1))
    # vignette
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    base *= (1 - 0.10 * np.clip(d - 0.55, 0, 1))[..., None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    # fibres
    dr = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(seed)
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(h)
        L = rnd.randrange(8, 40)
        a = rnd.random() * math.pi
        c = (255, 255, 255, rnd.randrange(10, 30)) if not dark else (255, 240, 220, rnd.randrange(6, 16))
        dr.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=c, width=1)
    return img.convert("RGBA")


def texture_fill(size, color, seed):
    return paper(color, seed=seed, size=size)


def torn_path(x0, x1, y, amp, step, rnd):
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, y + rnd.uniform(-amp, amp)))
        x += rnd.uniform(step * 0.4, step)
    pts.append((x1, y + rnd.uniform(-amp, amp)))
    return pts


def torn_band(canvas, y0, y1, color, seed, x0=-20, x1=W + 20, edge_color=WHITE, top=True, bottom=True, amp=10):
    """Жыртылған қағаз жолағы: астында ақ қағаз шеті көрінеді, көлеңкесі бар."""
    rnd = random.Random(seed)
    top_pts = torn_path(x0, x1, y0, amp, 26, rnd) if top else [(x0, y0), (x1, y0)]
    bot_pts = torn_path(x0, x1, y1, amp, 26, rnd) if bottom else [(x0, y1), (x1, y1)]
    # white under-layer (slightly larger)
    under_t = [(x, y - rnd.uniform(4, 16)) for x, y in top_pts] if top else top_pts
    under_b = [(x, y + rnd.uniform(4, 16)) for x, y in bot_pts] if bottom else bot_pts
    under = under_t + under_b[::-1]
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 4, y + 8) for x, y in under], fill=(0, 0, 0, 90))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    m = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(m).polygon(under, fill=255)
    canvas.paste(texture_fill(canvas.size, edge_color, seed + 7), (0, 0), m)
    m2 = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(m2).polygon(top_pts + bot_pts[::-1], fill=255)
    canvas.paste(texture_fill(canvas.size, color, seed + 3), (0, 0), m2)


def torn_patch(canvas, box, color, seed, amp=8, shadow=True):
    x0, y0, x1, y1 = box
    rnd = random.Random(seed)
    pts = torn_path(x0, x1, y0, amp, 22, rnd)
    pts += [(x1 + rnd.uniform(-amp, amp), y) for y in np.linspace(y0, y1, 8)[1:-1]]
    pts += torn_path(x0, x1, y1, amp, 22, rnd)[::-1]
    pts += [(x0 + rnd.uniform(-amp, amp), y) for y in np.linspace(y1, y0, 8)[1:-1]]
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon([(x + 5, y + 9) for x, y in pts], fill=(0, 0, 0, 80))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    m = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    canvas.paste(texture_fill(canvas.size, color, seed), (0, 0), m)


def drop_shadow(canvas, im, xy, blur=14, off=(6, 10), alpha=110):
    a = im.split()[-1]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * alpha // 255))
    pad = blur * 3
    big = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(big, (xy[0] - pad + off[0], xy[1] - pad + off[1]))
    canvas.alpha_composite(im, xy)


def rounded_rect(canvas, box, r, fill, seed=None, outline=None, width=0, shadow=False):
    x0, y0, x1, y1 = [int(v) for v in box]
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, x1 - x0 - 1, y1 - y0 - 1], r, fill=255)
    tile = texture_fill((x1 - x0, y1 - y0), fill, seed) if seed is not None else Image.new("RGBA", (x1 - x0, y1 - y0), fill + (255,))
    tile.putalpha(m)
    if outline:
        ImageDraw.Draw(tile).rounded_rectangle([0, 0, x1 - x0 - 1, y1 - y0 - 1], r, outline=outline, width=width)
    if shadow:
        drop_shadow(canvas, tile, (x0, y0), blur=10, off=(4, 7), alpha=90)
    else:
        canvas.alpha_composite(tile, (x0, y0))


# ---------- art ----------
def art(name):
    return Image.open(os.path.join(A, "art", name)).convert("RGBA")


def warm(im, amount=0.28):
    """Суреттерді бір жылы реңкке келтіру (сепия-дуотон)."""
    rgb = im.convert("RGB")
    g = ImageOps.grayscale(rgb)
    sep = ImageOps.colorize(g, (40, 26, 18), (246, 232, 206))
    out = Image.blend(rgb, sep, amount).convert("RGBA")
    out.putalpha(im.split()[-1])
    return out


def cover_fit(im, w, h, focus=(0.5, 0.5)):
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))), Image.LANCZOS)
    x = int((im.width - w) * focus[0])
    y = int((im.height - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def framed_circle(canvas, img, c, r, ring=WHITE, ring_w=10, focus=(0.5, 0.4), warmth=0.25, shadow=True):
    d = 2 * r
    tile = warm(cover_fit(img, d, d, focus), warmth)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    tile.putalpha(m)
    full = Image.new("RGBA", (d + ring_w * 2, d + ring_w * 2), (0, 0, 0, 0))
    ImageDraw.Draw(full).ellipse([0, 0, d + ring_w * 2 - 1, d + ring_w * 2 - 1], fill=ring + (255,))
    full.alpha_composite(tile, (ring_w, ring_w))
    xy = (int(c[0] - r - ring_w), int(c[1] - r - ring_w))
    if shadow:
        drop_shadow(canvas, full, xy, blur=12, off=(5, 9), alpha=100)
    else:
        canvas.alpha_composite(full, xy)


def framed_rect(canvas, img, box, border=WHITE, bw=12, rot=0, focus=(0.5, 0.4), warmth=0.25, gray=False):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    tile = cover_fit(img, w - 2 * bw, h - 2 * bw, focus)
    if gray:
        tile = ImageOps.grayscale(tile.convert("RGB")).convert("RGBA")
        tile = Image.blend(tile, Image.new("RGBA", tile.size, (235, 228, 218, 255)), 0.35)
    else:
        tile = warm(tile, warmth)
    fr = Image.new("RGBA", (w, h), border + (255,))
    fr.alpha_composite(tile, (bw, bw))
    if rot:
        fr = fr.rotate(rot, expand=True, resample=Image.BICUBIC)
    drop_shadow(canvas, fr, (x0 - (fr.width - w) // 2, y0 - (fr.height - h) // 2), blur=12, off=(6, 10), alpha=110)


def arch(canvas, img, box, frame=RUST, fw=14, focus=(0.5, 0.35)):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0

    def arch_mask(ww, hh):
        m = Image.new("L", (ww, hh), 0)
        d = ImageDraw.Draw(m)
        d.ellipse([0, 0, ww - 1, ww - 1], fill=255)
        d.rectangle([0, ww // 2, ww - 1, hh - 1], fill=255)
        return m

    outer = texture_fill((w, h), frame, 11)
    outer.putalpha(arch_mask(w, h))
    inner = warm(cover_fit(img, w - 2 * fw, h - 2 * fw, focus), 0.22)
    inner.putalpha(arch_mask(w - 2 * fw, h - 2 * fw))
    outer.alpha_composite(inner, (fw, fw))
    # thin inner gold line
    ImageDraw.Draw(outer)
    drop_shadow(canvas, outer, (x0, y0), blur=14, off=(6, 12), alpha=130)


def sticker(im, outline=WHITE, width=12):
    """Кесілген суретке ақ «стикер» жиегі."""
    a = im.split()[-1]
    pad = width + 4
    big = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    big.paste(a, (pad, pad))
    grown = big.filter(ImageFilter.MaxFilter(width * 2 + 1)).filter(ImageFilter.GaussianBlur(1))
    out = Image.new("RGBA", big.size, outline + (0,))
    out.putalpha(grown)
    out.alpha_composite(im, (pad, pad))
    return out


def cutout(name, height, warmth=0.15, outline=WHITE):
    im = Image.open(os.path.join(A, "cut", name)).convert("RGBA")
    s = height / im.height
    im = im.resize((int(im.width * s), height), Image.LANCZOS)
    a = im.split()[-1].filter(ImageFilter.GaussianBlur(max(3, height // 120)))
    a = a.point(lambda v: 255 if v > 140 else 0).filter(ImageFilter.GaussianBlur(1.2))
    im.putalpha(a)
    im = warm(im, warmth)
    return sticker(im, outline=outline, width=10) if outline else im


# ---------- decor ----------
def halftone_circle(canvas, c, r, color, bg=None, step=14):
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if bg:
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=bg + (255,))
    for yy in range(int(c[1] - r), int(c[1] + r), step):
        for xx in range(int(c[0] - r), int(c[0] + r), step):
            dist = math.hypot(xx - c[0], yy - c[1])
            if dist < r - 4:
                rad = 1.2 + 4.2 * (1 - (yy - (c[1] - r)) / (2 * r))
                d.ellipse([xx - rad, yy - rad, xx + rad, yy + rad], fill=color + (255,))
    canvas.alpha_composite(lay)


def dotted(canvas, pts, color, r=3, gap=14):
    d = ImageDraw.Draw(canvas)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(L / gap))
        for i in range(n + 1):
            x = xa + (xb - xa) * i / n
            y = ya + (yb - ya) * i / n
            d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def plus(canvas, c, s, color, w=4):
    d = ImageDraw.Draw(canvas)
    d.line([(c[0] - s, c[1]), (c[0] + s, c[1])], fill=color, width=w)
    d.line([(c[0], c[1] - s), (c[0], c[1] + s)], fill=color, width=w)


def barcode(canvas, x, y, h, color, seed=3):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(canvas)
    cx = x
    for _ in range(34):
        w = rnd.choice([2, 2, 3, 5])
        d.rectangle([cx, y, cx + w - 1, y + h], fill=color)
        cx += w + rnd.choice([2, 3, 4])


def ring(canvas, c, r, color, w=4):
    ImageDraw.Draw(canvas).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=color, width=w)


def disc(canvas, c, r, color, seed=None):
    if seed is None:
        ImageDraw.Draw(canvas).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=color)
        return
    tile = texture_fill((2 * r, 2 * r), color, seed)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    tile.putalpha(m)
    canvas.alpha_composite(tile, (int(c[0] - r), int(c[1] - r)))


def search_icon(canvas, c, r, color, w=5):
    d = ImageDraw.Draw(canvas)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=color, width=w)
    d.line([(c[0] + r * 0.7, c[1] + r * 0.7), (c[0] + r * 1.6, c[1] + r * 1.6)], fill=color, width=w + 1)


# ---------- display type ----------
def text_img(text, font, fill, extrude=None, depth=0, stroke=0, stroke_fill=None, spacing=0):
    """Мәтінді сурет ретінде; extrude — 3D көлем түсі."""
    if spacing:
        widths = [font.getlength(ch) for ch in text]
        tw = int(sum(widths) + spacing * (len(text) - 1))
    else:
        tw = int(font.getlength(text))
    asc, desc = font.getmetrics()
    pad = depth + stroke + 10
    im = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def draw_at(dx, dy, col, sw=0, sf=None):
        if spacing:
            x = pad + dx
            for ch in text:
                d.text((x, pad + dy), ch, font=font, fill=col, stroke_width=sw, stroke_fill=sf)
                x += font.getlength(ch) + spacing
        else:
            d.text((pad + dx, pad + dy), text, font=font, fill=col, stroke_width=sw, stroke_fill=sf)

    if extrude:
        for k in range(depth, 0, -1):
            draw_at(k, k, extrude)
    draw_at(0, 0, fill, stroke, stroke_fill)
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def fit_font(name, text, max_w, max_size, min_size=10):
    s = max_size
    while s > min_size:
        f = F(name, s)
        if f.getlength(text) <= max_w:
            return f
        s -= 2
    return F(name, min_size)


def place(canvas, im, x, y, anchor="lt", shadow=False):
    if anchor[0] == "m":
        x -= im.width // 2
    elif anchor[0] == "r":
        x -= im.width
    if anchor[1] == "m":
        y -= im.height // 2
    elif anchor[1] == "b":
        y -= im.height
    if shadow:
        drop_shadow(canvas, im, (int(x), int(y)), blur=8, off=(4, 6), alpha=90)
    else:
        canvas.alpha_composite(im, (int(x), int(y)))
    return (int(x), int(y), int(x) + im.width, int(y) + im.height)


def stagger_word(text, font, fill, extrude, depth, seed=1, jitter=14, rot=6):
    """«TECH ADVANCEMENTS» сияқты секірмелі 3D әріптер."""
    rnd = random.Random(seed)
    letters = [text_img(ch, font, fill, extrude, depth) if ch != " " else None for ch in text]
    sp = int(font.size * 0.28)
    tw = sum((l.width if l else sp) for l in letters) + 4 * len(letters)
    th = max(l.height for l in letters if l) + jitter * 2 + 40
    im = Image.new("RGBA", (tw + 40, th), (0, 0, 0, 0))
    x = 20
    for l in letters:
        if l is None:
            x += sp
            continue
        lr = l.rotate(rnd.uniform(-rot, rot), expand=True, resample=Image.BICUBIC)
        y = 20 + jitter + rnd.uniform(-jitter, jitter)
        im.alpha_composite(lr, (x - (lr.width - l.width) // 2, int(y)))
        x += l.width + 4
    return im.crop(im.getbbox())


# ---------- morph layers ----------
LAYERS = []


def L(name):
    """Морф үшін жеке қабат: PowerPoint-та бірдей атауы бар объект («!!name») слайдтан слайдқа ұшып ауысады."""
    for n, lay in LAYERS:
        if n == name:
            return lay
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    LAYERS.append((name, lay))
    return lay


# ======================================================================
#                           PPTX (editable text)
# ======================================================================
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(5.625)
BLANK = prs.slide_layouts[6]


def rgb(c):
    return RGBColor(*c)


def add_text(slide, x, y, w, h, runs, size=14, color=ESPRESSO, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, font="Arial", name=None, line=1.0):
    """runs: str | list of paragraphs; paragraph = str | list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        pg = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pg.alignment = align
        pg.line_spacing = line
        segs = para if isinstance(para, list) else [(para, {})]
        for text, o in segs:
            r = pg.add_run()
            r.text = text
            r.font.name = font
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False)
            r.font.color.rgb = rgb(o.get("color", color))
    return tb


def add_bullets(slide, x, y, w, h, items, size=14, color=ESPRESSO, bullet_color=RUST, space=6, name=None):
    tb = add_text(slide, x, y, w, h, [it if isinstance(it, list) else [(it, {})] for it in items],
                  size=size, color=color, name=name)
    for pg in tb.text_frame.paragraphs:
        pPr = pg._p.get_or_add_pPr()
        pPr.set("marL", str(Emu(Inches(0.2))))
        pPr.set("indent", str(-Emu(Inches(0.2))))
        for tag in ("a:buClr", "a:buFont", "a:buChar"):
            el = pPr.find(qn(tag))
            if el is not None:
                pPr.remove(el)
        bc = pPr.makeelement(qn("a:buClr"), {})
        clr = bc.makeelement(qn("a:srgbClr"), {"val": hexs(bullet_color)})
        bc.append(clr)
        pPr.append(bc)
        pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": "Arial"}))
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))
        pg.space_after = Pt(space)
    return tb


def new_slide(idx, art_fn, alt, notes):
    LAYERS.clear()
    img = art_fn()
    path = os.path.join(OUT_DIR, f"bg{idx}.jpg")
    img.convert("RGB").save(path, quality=88)
    s = prs.slides.add_slide(BLANK)
    pic = s.shapes.add_picture(path, 0, 0, prs.slide_width, prs.slide_height)
    pic.name = "Background art"
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    # морф қабаттары — жеке суреттер, атаулары слайдтар арасында бірдей
    for name, lay in LAYERS:
        bb = lay.getbbox()
        if not bb:
            continue
        lp = os.path.join(OUT_DIR, f"layer{idx}_{name.strip('!')}.png")
        lay.crop(bb).quantize(colors=200, method=Image.Quantize.FASTOCTREE).save(lp, optimize=True)
        sh = s.shapes.add_picture(lp, Emu(bb[0] * 914400 // PX), Emu(bb[1] * 914400 // PX),
                                  Emu((bb[2] - bb[0]) * 914400 // PX), Emu((bb[3] - bb[1]) * 914400 // PX))
        sh.name = name
        sh._element.nvPicPr.cNvPr.set("descr", "Декоративті коллаж элементі")
    s.notes_slide.notes_text_frame.text = notes
    return s


def title_holder(slide, text):
    """Көрінбейтін тақырып — экран оқу құралдары мен слайдтар тізімі үшін (дисплей-тақырып фонда)."""
    tb = add_text(slide, 0, -1.2, 10, 0.6, text, size=24, color=ESPRESSO, bold=True, name="Title")
    return tb


# ======================================================================
#                              ANIMATION
# ======================================================================
from lxml import etree  # noqa: E402

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def _effect(ids, spid, delay, rise):
    """Fade-in (+ жеңіл көтерілу) әсері, «алдыңғымен бірге» кідіріспен."""
    c0, c1, c2, c3 = ids
    motion = ""
    if rise:
        motion = (
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base">'
            f'<p:cTn id="{c3}" dur="600" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+0.04"/></p:val></p:tav>'
            f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim>'
        )
    return (
        f'<p:par><p:cTn id="{c0}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" '
        f'nodeType="withEffect"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
        f'<p:set><p:cBhvr><p:cTn id="{c1}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName>'
        f'</p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
        f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{c2}" dur="600"/>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
        f'{motion}</p:childTnLst></p:cTn></p:par>'
    )


def animate(slide, transition="fade", step=220):
    """Слайд ауысуы + мәтін блоктарының кезекпен автоматты түрде пайда болуы."""
    sld = slide._element
    targets = [sh.shape_id for sh in slide.shapes
               if sh.name not in ("Background art", "Title") and not sh.name.startswith("!!")]
    n = 3
    effects = []
    for i, spid in enumerate(targets):
        effects.append(_effect((n, n + 1, n + 2, n + 3), spid, i * step, rise=True))
        n += 4
    timing = (
        f'<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        f'<p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
        f'<p:childTnLst><p:par><p:cTn id="{n}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
        f'<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
        f'<p:par><p:cTn id="{n + 1}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
        + "".join(effects)
        + '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
        '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        '</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>'
        + "".join(f'<p:bldP spid="{s}" grpId="0"/>' for s in targets)
        + "</p:bldLst></p:timing>"
    )
    if transition == "morph":
        # «Трансформация» (Morph): PowerPoint 2019 / 365; ескі нұсқаларда — fade
        tr = etree.fromstring(
            f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
            f'xmlns:p="{P_NS}">'
            f'<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
            f'<p:transition xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" spd="slow" p14:dur="1600">'
            f'<p159:morph option="byObject"/></p:transition></mc:Choice>'
            f'<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
    else:
        tr = etree.fromstring(f'<p:transition xmlns:p="{P_NS}" spd="slow"><p:fade/></p:transition>')
    clr = sld.find(qn("p:clrMapOvr"))
    idx = list(sld).index(clr) + 1 if clr is not None else 1
    sld.insert(idx, tr)
    sld.insert(idx + 1, etree.fromstring(timing))


def finish(filename):
    """Анимация қосып, файлды сақтау."""
    for i, sl in enumerate(prs.slides):
        animate(sl, "fade" if i == 0 else "morph", step=180)
    out = os.path.join(ROOT, filename)
    prs.save(out)
    print("Wrote", out)
    return out
