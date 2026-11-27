"""Magnum marketing deck v2 — graphite / white cards / violet / chrome style (python-pptx)."""
import os, sys
from PIL import Image, ImageDraw, ImageOps, ImageEnhance, ImageFilter
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree

W = sys.argv[1]
OUT = sys.argv[2]
CH = os.path.join(W, "chrome")
CAND = os.path.join(W, "cand")
A2 = os.path.join(W, "assets2")
os.makedirs(A2, exist_ok=True)
FONT = "Times New Roman"
INK = RGBColor(0x23, 0x23, 0x26)
CARD = RGBColor(0x2E, 0x2E, 0x33)
VIO = RGBColor(0x5B, 0x4C, 0xF0)
LAV = RGBColor(0xEC, 0xEA, 0xFE)
LAV2 = RGBColor(0xB9, 0xB2, 0xFA)
GREY = RGBColor(0x76, 0x76, 0x7E)
MID = RGBColor(0xC9, 0xC9, 0xCF)
LIGHT = RGBColor(0xF3, 0xF3, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SW, SH = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


def I(v):
    return Inches(v)


# ------------------------------------------------------------------ raster assets
def make_bg(dark=True):
    w, h = 2667, 1500
    im = Image.new("RGB", (w, h), (41, 41, 44) if dark else (255, 255, 255))
    d = ImageDraw.Draw(im)
    # soft radial light
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse([w * 0.15, -h * 0.6, w * 0.95, h * 0.7], fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    im = Image.composite(Image.new("RGB", (w, h), (95, 95, 100)), im, glow)
    d = ImageDraw.Draw(im)
    vio = (91, 76, 240)
    d.ellipse([w * 0.72, -h * 0.35, w * 1.35, h * 0.75], outline=vio, width=12)
    d.ellipse([-w * 0.25, h * 0.55, w * 0.22, h * 1.45], outline=vio, width=12)
    p = os.path.join(A2, "bg_dark.png")
    im.save(p)
    return p


def photo(name, w_in, h_in, rad_in=0.28, out=None, focus=(0.5, 0.5), sat=0.85):
    dpi = 200
    w, h = int(w_in * dpi), int(h_in * dpi)
    im = Image.open(os.path.join(CAND, name)).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    im = ImageOps.fit(im, (w, h), centering=focus).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], int(rad_in * dpi), fill=255)
    im.putalpha(m)
    p = os.path.join(A2, out)
    im.save(p)
    return p


BG = make_bg()


# ------------------------------------------------------------------ pptx helpers
def _font(run, size, color, bold=False, italic=False, spc=None):
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rPr.set("lang", "kk-KZ")
    if spc is not None:
        rPr.set("spc", str(int(spc)))
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", FONT)


def _bullet(p, color, indent=0.17, char="•"):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(-int(Inches(indent))))
    bc = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(bc, qn("a:srgbClr")).set("val", str(color))
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONT)
    etree.SubElement(pPr, qn("a:buChar")).set("char", char)


def fill_tf(tf, paras, size, color, bold, italic, align, spc, after, line):
    first = True
    if isinstance(paras, str):
        paras = [paras]
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        opts = para if isinstance(para, dict) else {}
        runs = para.get("runs", "") if isinstance(para, dict) else para
        if isinstance(runs, (str, tuple)):
            runs = [runs]
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("after", after))
        if opts.get("line", line):
            p.line_spacing = opts.get("line", line)
        if opts.get("bullet"):
            _bullet(p, opts.get("bcolor", VIO))
        for r in runs:
            if isinstance(r, str):
                r = (r, {})
            run = p.add_run()
            run.text = r[0]
            o = r[1]
            _font(run, o.get("size", opts.get("size", size)), o.get("color", opts.get("color", color)),
                  o.get("bold", opts.get("bold", bold)), o.get("italic", opts.get("italic", italic)),
                  o.get("spc", spc))


def text(s, x, y, w, h, paras, size=11, color=INK, bold=False, italic=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spc=None, after=0, line=None, margin=0.0):
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, I(margin))
    tf.vertical_anchor = anchor
    fill_tf(tf, paras, size, color, bold, italic, align, spc, after, line)
    return tb


def box(s, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, rad=0.12):
    sp = s.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sp.adjustments[0] = min(0.5, rad / min(w, h))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(lw)
    sp.shadow.inherit = False
    return sp


def stext(sp, paras, size=10, color=WHITE, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
          margin=0.05, line=None):
    tf = sp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, I(margin))
    tf.vertical_anchor = anchor
    fill_tf(tf, paras, size, color, bold, False, align, None, 0, line)


def pic(s, path, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = I(w)
    if h:
        kw["height"] = I(h)
    return s.shapes.add_picture(path, I(x), I(y), **kw)


def chrome(s, name, x, y, w=None, h=None, rot=0):
    p = pic(s, os.path.join(CH, name), x, y, w, h)
    if rot:
        p.rotation = rot
    return p


def bar(s, x, y, w=2.6, h=0.07):
    return box(s, x, y, w, h, fill=VIO, shape=MSO_SHAPE.RECTANGLE)


def content_slide(title, sub=None, num=None, title_w=9.0, title_size=30):
    s = prs.slides.add_slide(BLANK)
    s.shapes.add_picture(BG, 0, 0, I(SW), I(SH))
    box(s, 0.22, 0.22, SW - 0.44, SH - 0.44, fill=WHITE, rad=0.35)
    t = text(s, 0.6, 0.42, title_w, 0.62, title, size=title_size, bold=True, color=INK, spc=20,
             anchor=MSO_ANCHOR.BOTTOM, line=0.9)
    bar(s, 0.62, 1.1, 2.9)
    if sub:
        text(s, 0.6, 1.24, 9.2, 0.32, sub, size=11.5, color=GREY, italic=True)
    if num is not None:
        text(s, SW - 1.05, SH - 0.62, 0.6, 0.3, f"{num:02d}", size=10, color=GREY, bold=True, align=PP_ALIGN.RIGHT)
    return s


def source(s, t, w=11.2):
    text(s, 0.6, 6.9, w, 0.34, t, size=7.8, color=GREY, italic=True, line=0.95)


def card(s, x, y, w, h, fill=CARD):
    return box(s, x, y, w, h, fill=fill, rad=0.22)


def pill(s, x, y, w, h, t, fill=CARD, color=WHITE, size=10, line=None, bold=False):
    sp = box(s, x, y, w, h, fill=fill, line=line, rad=h / 2)
    stext(sp, t, size=size, color=color, bold=bold, margin=0.08)
    return sp


def chart_bar(s, x, y, w, h, cats, vals, colors, labels, horiz=False, lsize=10.5, csize=10, gap=50):
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series("s", vals)
    ct = XL_CHART_TYPE.BAR_CLUSTERED if horiz else XL_CHART_TYPE.COLUMN_CLUSTERED
    ch = s.shapes.add_chart(ct, I(x), I(y), I(w), I(h), cd).chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name = FONT
    ch.font.size = Pt(csize)
    pl = ch.plots[0]
    pl.gap_width = gap
    pl.has_data_labels = True
    ser = pl.series[0]
    for i, c in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()
        dl = pt.data_label
        dl.text_frame.text = labels[i]
        _font(dl.text_frame.paragraphs[0].runs[0], lsize, INK, True)
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
    va = ch.value_axis
    va.visible = False
    va.has_major_gridlines = False
    va.minimum_scale = 0
    if horiz:
        va.maximum_scale = max(vals) * 1.25
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(csize)
    ca.tick_labels.font.name = FONT
    ca.tick_labels.font.color.rgb = GREY
    ca.format.line.color.rgb = MID
    ca.has_major_gridlines = False
    if horiz:
        ca.reverse_order = True
    return ch


def table(s, x, y, col_w, rows, size=9.5, row_h=0.3, fills=None, head=CARD, aligns=None):
    nr, nc = len(rows), len(rows[0])
    hs = row_h if isinstance(row_h, list) else [row_h] * nr
    gt = s.shapes.add_table(nr, nc, I(x), I(y), I(sum(col_w)), I(sum(hs)))
    tbl = gt.table
    tbl._tbl.tblPr.set("firstRow", "0")
    tbl._tbl.tblPr.set("bandRow", "0")
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = I(cw)
    for i in range(nr):
        tbl.rows[i].height = I(hs[i])
        for j in range(nc):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = I(0.08)
            c.margin_top = c.margin_bottom = I(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            f = head if i == 0 else (fills or {}).get((i, j), WHITE if i % 2 else LIGHT)
            c.fill.solid()
            c.fill.fore_color.rgb = f
            dark = f in (CARD, INK, VIO)
            al = (aligns[j] if aligns else PP_ALIGN.LEFT)
            fill_tf(c.text_frame, rows[i][j], size, WHITE if dark else INK, i == 0, False, al, None, 0, 0.95)
    return tbl


# =================================================================== 1. TITLE
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, SW, SH, fill=WHITE, shape=MSO_SHAPE.RECTANGLE)
box(s, 0.32, 0.32, SW - 0.64, SH - 0.64, fill=RGBColor(0x2B, 0x2B, 0x2F), rad=0.45)
chrome(s, "drape2.png", -0.75, -0.95, w=3.3, rot=180)
chrome(s, "drape1.png", 7.55, 3.45, w=6.2)
chrome(s, "blob3.png", 10.6, 0.75, w=1.5, rot=20)
text(s, 1.15, 1.35, 8, 0.3, "МАРКЕТИНГ НЕГІЗДЕРІ  ·  NARXOZ UNIVERSITY", size=11, color=LAV2, bold=True, spc=300)
text(s, 1.1, 1.65, 8.5, 1.15, "MAGNUM", size=72, color=WHITE, bold=True, spc=150, anchor=MSO_ANCHOR.BOTTOM)
text(s, 1.15, 2.8, 8.0, 1.05, "МАРКЕТИНГТІК ЖОСПАРЫ МЕН\nМАРКЕТИНГТІК МҮМКІНДІКТЕРІ", size=28, color=WHITE, bold=True,
     line=0.92)
bar(s, 1.17, 3.98, 4.6, 0.09)
text(s, 1.15, 4.2, 6.8, 0.8, [[("Маркетинг жоспарының құрылымы, ", {}), ("жағдайлық талдау, PEST ", {"bold": True}),
                                ("және ", {}), ("SWOT", {"bold": True}), (" негізінде бағалау", {})]],
     size=17, color=RGBColor(0xDA, 0xDA, 0xE0), line=1.0)
pill(s, 1.15, 5.25, 4.3, 0.42, [[("Орындаған: ", {"bold": True}), ("Жарылқады Айша Әсетқызы", {})]],
     fill=None, line=LAV2, size=12)
pill(s, 1.15, 5.8, 4.3, 0.42, [[("Қабылдаған: ", {"bold": True}), ("Нурахова Ботагөз", {})]], fill=None, line=LAV2,
     size=12)
pill(s, 5.6, 5.25, 1.75, 0.42, "Алматы · 2026", fill=VIO, size=12, bold=True)

# =================================================================== 2. STRUCTURE
s = content_slide("ЖҰМЫС ҚҰРЫЛЫМЫ", "Тапсырма логикасы: маркетинг жоспарының құрылымы (40%) → маркетингтік мүмкіндіктер (60%) → ұсыныстар", 2)
chrome(s, "drape2.png", 10.2, -0.3, w=3.3)
groups = [
    ("А", "МАРКЕТИНГ ЖОСПАРЫНЫҢ ҚҰРЫЛЫМЫ · 40%", [
        ("Компания сипаттамасы", "қызмет бағыты, форматтар, нарықтағы орны", "3"),
        ("Нарық және аудитория", "нарық, сегменттер, тұтынушы мінез-құлқы", "4–5"),
        ("Бәсекелестік орта", "негізгі бәсекелестер, позициялау картасы", "6"),
        ("Маркетинг кешені 7P", "Product · Price · Place · Promotion · People · Process · Physical evidence", "9–10"),
    ], "blob1.png"),
    ("Ә", "МАРКЕТИНГТІК МҮМКІНДІКТЕРДІ ТАЛДАУ · 60%", [
        ("Жағдайлық талдау", "бөлшек сауда нарығы, тенденциялар, Magnum позициясы", "4–6"),
        ("PEST-талдау", "саяси, экономикалық, әлеуметтік, технологиялық факторлар", "7"),
        ("SWOT-талдау", "күшті / әлсіз жақтар, мүмкіндіктер мен қауіптер", "8"),
        ("Стратегиялық ұсыныстар", "мәселе → шешім → нәтиже → KPI", "11"),
    ], "flower.png"),
]
for gi, (L, gt, items, ch) in enumerate(groups):
    gy = 1.75 + gi * 2.55
    text(s, 0.62, gy, 6, 0.3, [[(L + "  ", {"color": VIO, "bold": True, "size": 14}), (gt, {"bold": True})]], size=11,
         spc=120)
    for k, (t1, t2, sl) in enumerate(items):
        x = 0.62 + k * 3.03
        card(s, x, gy + 0.42, 2.88, 1.85)
        text(s, x + 0.22, gy + 0.6, 1.85, 0.6, t1, size=13, color=WHITE, bold=True, line=0.92)
        bar(s, x + 0.22, gy + 1.25, 1.5, 0.05)
        text(s, x + 0.22, gy + 1.36, 2.45, 0.8, t2, size=10.5, color=RGBColor(0xD0, 0xD0, 0xD6), line=0.95)
        c = box(s, x + 2.2, gy + 0.6, 0.48, 0.48, fill=VIO, shape=MSO_SHAPE.OVAL)
        stext(c, sl, size=9 if len(sl) > 2 else 11, bold=True, margin=0)
    chrome(s, ch, 11.75, gy - 0.12, w=0.8)
source(s, "Деректер кезеңі: 2020–2026 жж. Негізгі дереккөздер: Forbes Kazakhstan, Kaspi.kz инвесторлық есебі, ҚР Ұлттық статистика бюросы, INFOLine, NielsenIQ. "
          "Шеңбердегі сан — слайд нөмірі. Толық тізім — 12-слайд.")

# =================================================================== 3. COMPANY
s = content_slide("КОМПАНИЯ СИПАТТАМАСЫ", "Magnum Cash & Carry ЖШС — Қазақстандағы ең ірі азық-түлік бөлшек сауда желісі", 3)
chrome(s, "blob2.png", 11.75, 0.3, w=1.2)
p = photo("supermarket_aisle_1.jpg", 3.3, 2.35, out="p3.png", focus=(0.6, 0.5))
pic(s, p, 0.62, 1.75, w=3.3)
text(s, 0.62, 4.2, 3.3, 1.05, [[("2007 жылы 14 қыркүйекте ", {"bold": True}),
                               ("Алматыда алғашқы Magnum Cash & Carry гипермаркеті ашылды. Негізін қалаушы — Александр Гарбер; бас кеңсесі — Алматы [2], [18].", {})]],
     size=10.5, line=0.95)
card(s, 0.62, 5.3, 3.3, 1.5, fill=LAV)
text(s, 0.82, 5.38, 3.0, 0.25, "МИССИЯСЫ", size=9, color=VIO, bold=True, spc=250)
text(s, 0.82, 5.62, 2.95, 1.1, "«Күн сайын отбасылық бюджетті сақтай отырып, өмір сапасын арттырамыз» [15]", size=12.5,
     color=INK, italic=True, line=0.95)
# formats
text(s, 4.25, 1.72, 4.3, 0.3, "ФОРМАТТАР ПОРТФЕЛІ", size=9.5, color=VIO, bold=True, spc=250)
fmts = [("Cash & Carry / 24/7", "гипермаркет: кең ассортимент, көлемдік баға, отбасылық апталық себет"),
        ("Magnum Super", "сауда орталықтарындағы супермаркеттер"),
        ("Magnum Express", "тұрғын аудандардағы шағын формат (2017 жылдан) [2]"),
        ("Magnum Daily", "үй жанындағы минимаркет (2021 ж. шілдеден); 2026 ж. Kaspi моделімен 42 пилоттық дүкен [2], [4]"),
        ("Kaspi Magnum (онлайн)", "Kaspi суперқосымшасы арқылы тапсырыс: 9 ай 2026 ж. — 1,7 млн тұтынушы [4]")]
for i, (a, b) in enumerate(fmts):
    y = 2.05 + i * 0.96
    pill(s, 4.25, y, 0.5, 0.5, str(i + 1), fill=VIO if i < 4 else CARD, size=12, bold=True)
    text(s, 4.9, y - 0.02, 3.6, 0.95, [[(a, {"bold": True, "size": 12})], [(b, {})]], size=10.3, line=0.95)
# KPI tiles
kp = [("200+", "дүкен, 14 қала (2025) [1]"), ("453,1", "млрд ₸ түсім, 2024 ж. [1]"),
      ("9 599", "қызметкер (2025) [1]"), ("№ 7", "Forbes «75 ең ірі жеке компания», 2025 [1]")]
for k, (a, b) in enumerate(kp):
    x = 8.85 + (k % 2) * 1.98
    y = 1.75 + (k // 2) * 1.42
    card(s, x, y, 1.86, 1.3, fill=CARD if k != 1 else VIO)
    text(s, x + 0.18, y + 0.1, 1.6, 0.55, a, size=27, color=WHITE, bold=True)
    text(s, x + 0.18, y + 0.68, 1.6, 0.58, b, size=9.5, color=RGBColor(0xDD, 0xDD, 0xE3), line=0.92)
text(s, 8.85, 4.7, 3.85, 2.15, [
    {"runs": [("Нарықтағы орны", {"bold": True, "size": 12.5})], "after": 4},
    {"runs": "Kaspi.kz есебінде — Қазақстандағы №1 азық-түлік ритейлері, бүкіл ел бойынша өкілдігі бар [5].",
     "bullet": True, "after": 3},
    {"runs": "INFOLine: түсімі бойынша Орталық Азиядағы ең ірі ритейлер [10], [11].", "bullet": True, "after": 3},
    {"runs": "2025 ж. Өзбекстаннан шықты (Ташкенттегі 6 дүкен) — ішкі нарыққа шоғырлану [3].", "bullet": True},
], size=10.5, line=0.95)
source(s, "[1] Forbes Kazakhstan, 08.12.2025; [2] Forbes Kazakhstan, рейтинг карточкасы; [3] Forbes Kazakhstan, 19.06.2025; [4] Kaspi.kz 3Q 2026; "
          "[5] Forbes Kazakhstan, 30.07.2024; [10], [11] INFOLine; [15] Нархоз дәрісі; [18] Wikipedia.")

# =================================================================== 4. SITUATION / MARKET
s = content_slide("ЖАҒДАЙЛЫҚ ТАЛДАУ: НАРЫҚ", "Қазақстанның бөлшек сауда нарығы және Magnum-ның нарықтағы позициясы", 4)
chrome(s, "ribbon1.png", 10.0, 0.2, w=3.0)
st = [("26,4 трлн ₸", "2025 ж. бөлшек сауда көлемі; 90,4%-ы жеке сектор [7]"),
      ("≈ 1/3", "азық-түлік үлесі: 7,3 / 22,4 трлн ₸ (2024) [8]"),
      ("55 / 45", "заманауи / дәстүрлі сауда, % (NielsenIQ, 2025) [9]"),
      ("70 000+", "азық-түлік дүкені; топ-50 FMCG желісінде < 2 000 дүкен [9], [10]")]
for k, (a, b) in enumerate(st):
    x = 0.62 + k * 3.03
    card(s, x, 1.72, 2.88, 1.25, fill=CARD if k % 2 == 0 else LAV)
    dark = k % 2 == 0
    text(s, x + 0.2, 1.8, 2.6, 0.5, a, size=22, color=WHITE if dark else VIO, bold=True)
    text(s, x + 0.2, 2.32, 2.55, 0.62, b, size=9.8, color=RGBColor(0xDD, 0xDD, 0xE3) if dark else INK, line=0.93)
text(s, 0.62, 3.2, 5.6, 0.3, "Magnum түсімі, млрд ₸", size=13, bold=True)
chart_bar(s, 0.55, 3.45, 5.7, 2.95, ["2020", "2021", "2022", "2023", "2024"], [291.1, 345.0, 463.1, 480.0, 453.1],
          [MID, MID, LAV2, INK, VIO], ["291,1", "345,0", "463,1", "480,0", "453,1"])
text(s, 0.62, 6.42, 5.6, 0.3, "Forbes Kazakhstan рейтингтері 2021–2025 (алдыңғы жылдың түсімі) [1], [2]", size=8, color=GREY,
     italic=True)
card(s, 6.55, 3.2, 3.0, 2.35)
text(s, 6.75, 3.3, 2.65, 2.2, [
    {"runs": [("Нарық ерекшеліктері", {"bold": True, "size": 12.5})], "after": 4},
    {"runs": "Шашыраңқы нарық: дәстүрлі сауда (базарлар, шағын дүкендер) әлі 45%.", "bullet": True, "after": 3,
     "bcolor": LAV2},
    {"runs": "Ірі желілердің шоғырлану әлеуеті жоғары.", "bullet": True, "after": 3, "bcolor": LAV2},
    {"runs": "Сұраныс бағаға өте сезімтал: табыстың ≈ 50%-ы FMCG-ге жұмсалады [9].", "bullet": True,
     "bcolor": LAV2},
], size=10.5, color=WHITE, line=0.95)
card(s, 6.55, 5.7, 6.2, 1.1, fill=LAV)
text(s, 6.75, 5.72, 5.85, 1.05, [[("Жағдайлық талдау қорытындысы: ", {"bold": True, "color": VIO}),
     ("нарық өсіп келеді (26,4 трлн ₸), бірақ шашыраңқы әрі бағаға сезімтал. Magnum — ең ірі ойыншы, алайда 2024 ж. түсімнің "
      "төмендеуі өсу моделін экспансиядан тиімділік пен онлайн арнаға ауыстыру қажеттігін көрсетеді.", {})]],
     size=10.3, anchor=MSO_ANCHOR.MIDDLE, line=0.95)
text(s, 9.8, 3.2, 2.95, 2.45, [
    {"runs": [("Тенденциялар", {"bold": True, "size": 12.5})], "after": 4},
    {"runs": "E-commerce ≈ 6 млрд $, жылына +37% [9].", "bullet": True, "after": 3},
    {"runs": "Шағын форматтар (<40 м²) — арнаның 30%-ы; 100–300 м² дүкендер жылына +16% [9].", "bullet": True,
     "after": 3},
    {"runs": "Дискаунтерлер мен convenience желілерінің жылдам кеңеюі [10].", "bullet": True, "after": 3},
    {"runs": [("Magnum: ", {"bold": True, "color": VIO}),
              ("2020–2023 жж. түсім ×1,65; 2024 ж. −5,6% [1], [10].", {})], "bullet": True},
], size=10.2, line=0.93)
source(s, "[1], [2] Forbes Kazakhstan; [7] Kursiv, 13.01.2026 (ҰСБ деректері); [8] Profit.kz (ҰСБ); [9] Informburo, 17.10.2025 (NielsenIQ, INFOLine, Минсауда); "
          "[10] Forbes Kazakhstan, 28.10.2025 (INFOLine).")

# =================================================================== 5. AUDIENCE & BEHAVIOUR
s = content_slide("АУДИТОРИЯ ЖӘНЕ ТҰТЫНУШЫЛАР", "Кім сатып алады, не қажет және қалай шешім қабылдайды", 5)
p = photo("shopping_cart_superm_2.jpg", 2.7, 4.0, out="p5.png", focus=(0.5, 0.4))
pic(s, p, 0.62, 1.75, w=2.7)
chrome(s, "blob1.png", 2.55, 5.3, w=1.35, rot=-15)
segs = [("01", "Отбасылар, 25–45 жас", "Ядро сегмент: орта табыс, үй шаруашылығы ≈ 4 адам [9]. Апталық ірі себет, акциялар, Cash & Carry, гипер/супер."),
        ("02", "Уақыты тапшы қала тұрғындары", "Алматы, Астана; онлайн тапсырыс пен жеткізу (Kaspi Magnum) — 1,7 млн тұтынушы [4]."),
        ("03", "Күнделікті сатып алушылар", "Үй жанында тез сатып алу: нан, сүт, дайын тағам — Express / Daily форматтары.")]
for i, (n, a, b) in enumerate(segs):
    y = 1.75 + i * 1.38
    card(s, 3.6, y, 4.2, 1.26)
    text(s, 3.8, y + 0.12, 0.7, 0.45, n, size=20, color=LAV2, bold=True)
    text(s, 4.5, y + 0.14, 3.15, 0.35, a, size=12.5, color=WHITE, bold=True)
    text(s, 4.5, y + 0.48, 3.2, 0.78, b, size=10.2, color=RGBColor(0xD6, 0xD6, 0xDC), line=0.93)
text(s, 8.1, 1.68, 4.65, 0.3, "Тұтынушылардың мінез-құлқы, % (2025)", size=13, bold=True)
chart_bar(s, 8.0, 1.95, 4.8, 2.55,
          ["Шығынды қысқартқан", "Табыстың FMCG-ге жұмсалатын үлесі", "Арзан брендке көшкен", "Ай сайын онлайн сатып алады"],
          [75, 50, 41, 75], [INK, MID, VIO, LAV2], ["75%", "≈ 50%", "41%", "75%"], horiz=True, csize=9.5, gap=45)
text(s, 8.1, 4.5, 4.6, 0.25, "Дереккөз: NielsenIQ Shopping Trends; INFOLine — Informburo, 17.10.2025 [9]", size=8,
     color=GREY, italic=True)
card(s, 8.1, 4.85, 4.65, 1.95, fill=LAV)
text(s, 8.3, 4.95, 4.3, 1.8, [
    {"runs": [("Негізгі қажеттіліктер → Magnum жауабы", {"bold": True, "size": 11.5})], "after": 3},
    {"runs": [("Үнемдеу: ", {"bold": True}), ("СТМ, акциялар, Magnum Club бонустары", {})], "bullet": True},
    {"runs": [("Ыңғайлылық: ", {"bold": True}), ("үй жанындағы формат, онлайн жеткізу", {})], "bullet": True},
    {"runs": [("Сапа: ", {"bold": True}), ("жаңа піскен өнім, жеке өндіріс", {})], "bullet": True},
    {"runs": [("Цифрлық сервис: ", {"bold": True}), ("Kaspi арқылы тапсырыс және төлем", {})], "bullet": True},
], size=11.2, line=1.0, after=3)
source(s, "[4] Kaspi.kz 3Q & 9M 2026; [9] Informburo.kz, 17.10.2025 (NielsenIQ, INFOLine). Сегменттеу — автордың талдауы. Фото: CC0.")

# =================================================================== 6. COMPETITION
s = content_slide("БӘСЕКЕЛЕСТІК ОРТА", "Тікелей, жанама және онлайн бәсекелестер; позициялау картасы", 6)
chrome(s, "flower.png", 11.85, 0.3, w=1.1)
rows = [["Желі", "Формат / позициясы", "Көрсеткіш (дереккөз)", "Magnum-ға қатері"],
        [[("Magnum", {"bold": True})], "көпформатты көшбасшы", "200+ дүкен, 453,1 млрд ₸ [1]", "—"],
        ["Small (SPAR)", "супермаркет, орта баға", "16 қала; +34 дүкен (2024–25) [9]", "орташа"],
        ["Fix Price", "әмбебап дискаунтер", "370 дүкен, +40 (2025, 9 ай) [10]", "жоғары"],
        ["CU", "корей convenience", "+25 дүкен (2025), 400-ге дейін жоспар [9]", "орташа"],
        ["Galmart", "премиум супермаркет", "Астана, Алматы [20]", "төмен"],
        ["Wolt, Glovo, Arbuz.kz", "онлайн агрегаторлар", "e-commerce +37% жылына [9]", "орташа"],
        ["Дәстүрлі сауда", "базарлар, шағын дүкендер", "70 000+ дүкен; нарықтың 45%-ы [9]", "жоғары"]]
fl = {(1, j): LAV for j in range(4)}
table(s, 0.62, 1.75, [1.65, 1.85, 2.6, 1.05], rows, size=9.8, row_h=[0.36] + [0.52] * 7, fills=fl)
# positioning map
mx, my, mw, mh = 8.35, 1.75, 4.4, 4.2
card(s, mx, my, mw, mh, fill=LIGHT)
box(s, mx + 0.35, my + mh / 2, mw - 0.55, 0.025, fill=MID, shape=MSO_SHAPE.RECTANGLE)
box(s, mx + mw / 2, my + 0.3, 0.025, mh - 0.55, fill=MID, shape=MSO_SHAPE.RECTANGLE)
text(s, mx + 0.25, my + mh - 0.32, 1.5, 0.25, "← төмен баға", size=8.5, color=GREY)
text(s, mx + mw - 1.6, my + mh - 0.32, 1.45, 0.25, "жоғары баға →", size=8.5, color=GREY, align=PP_ALIGN.RIGHT)
text(s, mx + mw / 2 + 0.08, my + 0.12, 2.1, 0.25, "↑ кең ассортимент", size=8.5, color=GREY)
text(s, mx + mw / 2 + 0.08, my + mh - 0.6, 2.1, 0.25, "↓ ыңғайлылық, шағын формат", size=8.5, color=GREY)
pts = [("Magnum", 0.47, 0.25, VIO, 0.62), ("Galmart", 0.82, 0.33, CARD, 0.42), ("Small", 0.6, 0.45, CARD, 0.42),
       ("Fix Price", 0.17, 0.72, CARD, 0.42), ("CU", 0.66, 0.78, CARD, 0.38), ("Онлайн", 0.36, 0.56, LAV2, 0.42),
       ("Базар", 0.14, 0.38, MID, 0.4)]
for nm, px, py, col, d in pts:
    cx, cy = mx + 0.3 + px * (mw - 0.6), my + 0.3 + py * (mh - 0.6)
    c = box(s, cx - d / 2, cy - d / 2, d, d, fill=col, shape=MSO_SHAPE.OVAL)
    text(s, cx + d / 2 + 0.03, cy - 0.13, 1.1, 0.26, nm, size=9.5, bold=True, color=VIO if nm == "Magnum" else INK)
text(s, mx, my + mh + 0.05, mw, 0.25, "Позициялау картасы — автордың сапалық бағалауы", size=8, color=GREY, italic=True)
card(s, 0.62, 6.0, 7.5, 0.82, fill=CARD)
text(s, 0.82, 6.02, 7.15, 0.78, [[("Қорытынды: ", {"bold": True, "color": LAV2}),
                                  ("Magnum кең ассортимент пен қолжетімді баға орталығында тұр, бірақ «төмен баға» шетінде Fix Price, "
                                   "«ыңғайлылық» шетінде CU мен Small күшейіп келеді — екі қанаттан қысым бар.", {})]],
     size=10.3, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, line=0.95)
source(s, "[1] Forbes Kazakhstan, 08.12.2025; [9] Informburo, 17.10.2025 (INFOLine, NielsenIQ); [10] Forbes Kazakhstan, 28.10.2025 (INFOLine); [20] DigitalBusiness.kz, 10.09.2026.")

# =================================================================== 7. PEST
s = content_slide("PEST-ТАЛДАУ", "Сыртқы макроортаның Magnum қызметіне нақты ықпалы", 7)
chrome(s, "blob3.png", 11.7, 0.28, w=1.25)
T_, O_ = CARD, VIO
def F(letter, en, kz):
    return [[(letter, {"size": 24, "bold": True, "color": VIO})], [(en, {"bold": True})], [(kz, {"italic": True, "size": 9})]]
def V(a, b):
    return [[(a, {"bold": True, "color": WHITE})], [(b, {"color": WHITE, "size": 8.5, "italic": True})]]
rows = [["Фактор", "Нақты деректер (2024–2026)", "Magnum қызметіне ықпалы", "Бағасы"],
        [F("P", "Political", "саяси"),
         [[("1.01.2026 ж. жаңа Салық кодексі: ", {"bold": True}), ("ҚҚС 12% → 16% [12].", {})],
          "Әлеуметтік маңызы бар азық-түлік бағасы мемлекеттік реттеуде; бизнес оларға ҚҚС-ты 10%-ға төмендетуді ұсынуда, шешім жоқ [13]."],
         "Сатып алу және сөре бағалары өседі, бағаға сезімтал сегментте сұраныс әлсірейді; үстеменің шектелуі маржаны қысады. Ірі желі ретінде Magnum жеткізушілермен келіссөз күші мен СТМ арқылы әсерді бәсеңдете алады.",
         V("ҚАУІП", "ықпалы: жоғары")],
        [F("E", "Economic", "экономикалық"),
         [[("Инфляция 2025 ж. — 12,3%, ", {"bold": True}), ("азық-түлік +13,5% [6]; 2026 ж. қыркүйекте 9,3% [14].", {})],
          "Базалық мөлшерлеме 18% (2025 ж. қазан) [16]; нақты ақшалай табыс 2025 ж. −0,7% [17]."],
         "Номиналды чек өседі, заттай көлем азаяды; тұтынушылар арзан брендтер мен дискаунтерлерге ауысады. Қымбат кредит жаңа дүкен ашуды қымбаттатады. Жауабы — бағалық позиция және СТМ.",
         V("ҚАУІП", "ықпалы: жоғары")],
        [F("S", "Social", "әлеуметтік"),
         [[("75% шығынды қысқартқан, 41% арзан брендке көшкен; ", {"bold": True}),
           ("орташа жас — 32, үй шаруашылығы — 4 адам [9].", {})],
          "Шағын дүкендер (<40 м²) — арнаның 30%-ы; 100–300 м² форматы жылына +16% [9]."],
         "Көп балалы отбасылар ірі себетке сұранысты сақтайды; «үй жанында, тез» әдеті Express / Daily форматтарына, үнемдеу мінез-құлқы СТМ мен Magnum Club ұсыныстарына мүмкіндік береді.",
         V("МҮМКІНДІК", "ықпалы: орташа")],
        [F("T", "Technological", "технологиялық"),
         [[("E-commerce ≈ 6 млрд $, +37%; ", {"bold": True}), ("75% ай сайын онлайн сатып алады [9].", {})],
          "Kaspi e-Grocery GMV 2025 ж. — 206 млрд ₸; 9 ай 2026 ж. +39% [4]; 2024 ж. Magnum айналымындағы онлайн үлес 16% [11]."],
         "Онлайн — ең жылдам өсетін арна: darkstore, жеткізу, деректерге негізделген дербестендіру. Бірақ онлайн бизнестің 90,01%-ы Kaspi-ге тиесілі [5] — клиент деректеріне тәуелділік.",
         V("МҮМКІНДІК", "+ тәуелділік қаупі")]]
fl = {(1, 3): T_, (2, 3): T_, (3, 3): O_, (4, 3): O_}
for r in range(1, 5):
    fl[(r, 0)] = LAV
table(s, 0.62, 1.68, [1.35, 4.8, 4.75, 1.2], rows, size=9.3, row_h=[0.34, 1.1, 1.1, 1.1, 1.1], fills=fl,
      aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER])
text(s, 0.62, 6.5, 12.1, 0.38, [[("Қорытынды: ", {"bold": True, "color": VIO}),
                                 ("P және E — қысқа мерзімде баға мен маржаға қысым (қауіп); S және T — convenience пен онлайн арна арқылы өсу драйверлері (мүмкіндік).", {})]],
     size=10.5, anchor=MSO_ANCHOR.MIDDLE)
source(s, "[4] Kaspi.kz 3Q 2026; [5] Forbes Kazakhstan, 30.07.2024; [6] ҰСБ, 05.01.2026; [9] Informburo (NielsenIQ, INFOLine, Минсауда); [11] New Retail (INFOLine); "
          "[12] ҚР МКК; [13] NUR.KZ; [14] Halyk Finance; [16] ҚР Ұлттық Банкі; [17] ҰСБ деректері.")

# =================================================================== 8. SWOT
s = content_slide("SWOT-ТАЛДАУ", "Әр тұжырым нақты дерекпен негізделген; S1–T3 кодтары 11-слайдтағы ұсыныстарда қолданылады", 8)
chrome(s, "drape1.png", 10.4, -0.25, w=2.8)
quads = [("S", "STRENGTHS · КҮШТІ ЖАҚТАРЫ", CARD, WHITE, LAV2, [
    ("Масштаб пен көшбасшылық. ", "453,1 млрд ₸ түсім (2024), 200+ дүкен, 14 қала [1] — жеткізушілермен келіссөзде бағалық артықшылық."),
    ("Көпформатты портфель + жеке өндіріс. ", "Гипер, супер, express, daily және СТМ («Все в дом», Kunde, Pasteroni, Tompi) барлық табыс топтарын қамтиды [1], [2]."),
    ("Kaspi серіктестігі. ", "e-Grocery GMV 206 млрд ₸ (2025), 1,7 млн тұтынушы [4]; Magnum Club — 1,4 млн+ қатысушы [2].")]),
    ("W", "WEAKNESSES · ӘЛСІЗ ЖАҚТАРЫ", LIGHT, INK, VIO, [
    ("Өсудің тоқтауы. ", "Түсім 480,0 → 453,1 млрд ₸ (−5,6%); 2024 ж. 13 дүкен жабылды; қызметкерлер 13 509 → 9 599 [1], [10]."),
    ("Сәтсіз экспансия. ", "3,5 жылдан кейін Өзбекстаннан шығу (2025) — инвестиция мен ресурстың жоғалуы [3]."),
    ("Онлайн арнаны бақылау шектеулі. ", "Magnum E-commerce-тің 90,01%-ы Kaspi-ге тиесілі, Magnum үлесі 9,99% — клиент деректері серіктесте [5].")]),
    ("O", "OPPORTUNITIES · МҮМКІНДІКТЕР", LAV, INK, VIO, [
    ("Үй жанындағы нарық ≈ 9 млрд $. ", "Magnum Daily: 42 пилоттық дүкен, EBITDA ≈ 15%; 2027 ж. соңына 300, орта мерзімде 3 000 дүкен [4]."),
    ("Шашыраңқы нарық. ", "70 000+ азық-түлік дүкені, топ-50 желіде < 2 000 — сатып алу мен франчайзинг арқылы шоғырландыру [9]."),
    ("Онлайн азық-түліктің өсуі. ", "e-Grocery GMV +40% (2026 ж. 3-тоқсан) [4]; Алматыда онлайн сатылым офлайнның 30%-ына жетті [9].")]),
    ("T", "THREATS · ҚАУІПТЕР", INK, WHITE, LAV2, [
    ("Макроэкономикалық қысым. ", "ҚҚС 16% [12], инфляция 12,3% [6], нақты табыс −0,7% [17] — себеттің заттай көлемі мен маржа азаяды."),
    ("Дискаунтер мен convenience. ", "Fix Price — 370 дүкен (+40), CU — +25, Small — +34 дүкен (2024–2025) [9], [10]."),
    ("Тұтынушылардың ауысуы. ", "41%-ы арзан брендтерге көшті [9]; агрегаторлар (Wolt, Glovo, Arbuz.kz) трафикті бөліседі.")])]
qw, qh = 6.0, 2.45
for k, (L, t1, f, c, acc, items) in enumerate(quads):
    x = 0.62 + (k % 2) * (qw + 0.12)
    y = 1.72 + (k // 2) * (qh + 0.12)
    card(s, x, y, qw, qh, fill=f)
    text(s, x + 0.22, y + 0.08, 0.9, 0.9, L, size=44, color=acc, bold=True)
    text(s, x + 1.05, y + 0.2, qw - 1.2, 0.3, t1, size=10.5, color=c, bold=True, spc=120)
    paras = [{"runs": [(f"{L}{n + 1}. ", {"bold": True, "color": acc}), (a, {"bold": True}), (b, {})], "after": 4}
             for n, (a, b) in enumerate(items)]
    text(s, x + 1.05, y + 0.55, qw - 1.25, qh - 0.6, paras, size=10.4, color=c, line=0.95)
source(s, "[1]–[3] Forbes Kazakhstan; [4] Kaspi.kz 3Q 2026; [5] Forbes Kazakhstan, 30.07.2024; [6] ҰСБ; [9] Informburo (NielsenIQ, INFOLine); "
          "[10] Forbes Kazakhstan (INFOLine); [12] ҚР МКК; [17] ҰСБ деректері.")

# =================================================================== 9. 7P (1)
s = content_slide("7P: PRODUCT · PRICE · PLACE", "Маркетинг кешенінің алғашқы үш элементі Magnum-ның нақты қызметімен", 9)
chrome(s, "ribbon2.png", 10.5, 0.3, w=2.4)
cols = [("01", "PRODUCT", "өнім және ассортимент", [
    [("Ассортимент: ", {"bold": True}), ("азық-түлік, сусындар, тұрмыстық химия, үй тауарлары; гипермаркетте — кең әрі терең, Daily-де — күнделікті сұраныс.", {})],
    [("Жеке өндіріс: ", {"bold": True}), ("дайын тағам мен аспаздық өнім [1].", {})],
    [("СТМ: ", {"bold": True}), ("2020 ж. «Все в дом»-нан бастап 8+ бренд: Kunde, Pasteroni, Tompi, Toibastar, Ocean food [1], [2].", {})],
    [("Отандық тауар: ", {"bold": True}), ("2018 ж. сатылымның ≈ жартысы [18].", {})]],
    "СТМ үлесі ашық жарияланбайды — оны KPI ретінде бақылау керек."),
    ("02", "PRICE", "баға стратегиясы", [
    [("Позиция: ", {"bold": True}), ("«отбасылық бюджетті сақтау» — қолжетімді баға көшбасшылығы [15].", {})],
    [("EDLP: ", {"bold": True}), ("Cash & Carry көлемдік бағалары.", {})],
    [("Hi-Lo: ", {"bold": True}), ("апталық акциялар, промо-каталог.", {})],
    [("Лоялдық: ", {"bold": True}), ("Magnum Club бонустары; серіктестік акциялар (ALSER.kz) [19].", {})]],
    "ҚҚС 16% пен Fix Price қысымында әлеуметтік тауарлар бойынша баға индексін бәсекелестерден төмен ұстау қажет."),
    ("03", "PLACE", "өткізу арналары", [
    [("Офлайн: ", {"bold": True}), ("200+ дүкен, 14 қала; 2021 ж. «Семейный» (17 дүкен) сатып алынды — солтүстікке кеңею [1], [2].", {})],
    [("Онлайн: ", {"bold": True}), ("Kaspi Magnum — тапсырыс Kaspi-де, жеткізу darkstore-лардан; Magnum Daily осы желіден жабдықталады [4].", {})]],
    "Онлайн GMV 2 жылда 3 есе өсті — Place-тің ең серпінді арнасы.")]
for k, (n, a, b, items, an) in enumerate(cols):
    x = 0.62 + k * 3.0
    card(s, x, 1.72, 2.85, 5.1, fill=CARD if k != 1 else INK)
    text(s, x + 0.22, 1.8, 1.0, 0.5, n, size=22, color=LAV2, bold=True)
    text(s, x + 0.95, 1.85, 1.8, 0.3, a, size=14, color=WHITE, bold=True, spc=100)
    text(s, x + 0.95, 2.13, 1.85, 0.25, b, size=9.5, color=MID, italic=True)
    bar(s, x + 0.22, 2.45, 1.6, 0.05)
    text(s, x + 0.22, 2.58, 2.45, 2.9, [{"runs": it, "bullet": True, "after": 3, "bcolor": LAV2} for it in items],
         size=10.8, color=WHITE, line=0.95)
    box(s, x + 0.15, 5.55, 2.55, 1.15, fill=VIO, rad=0.16)
    text(s, x + 0.28, 5.58, 2.3, 1.1, [[("Талдау: ", {"bold": True}), (an, {})]], size=9.6, color=WHITE,
         anchor=MSO_ANCHOR.MIDDLE, line=0.93)
text(s, 9.7, 1.72, 3.1, 0.3, "Kaspi e-Grocery (Magnum) GMV, млрд ₸", size=11.5, bold=True)
chart_bar(s, 9.6, 2.0, 3.15, 2.4, ["2023", "2024", "2025"], [69, 135, 206], [MID, LAV2, VIO], ["69", "135", "206"],
          gap=40)
text(s, 9.7, 4.35, 3.05, 0.5, [[("Белсенді тұтынушылар: ", {"bold": True}), ("0,5 → 0,9 → 1,4 млн [4]", {})]], size=9.8)
p = photo("warehouse_logistics__1.jpg", 3.05, 1.75, out="p9.png")
pic(s, p, 9.7, 4.95, w=3.05)
text(s, 9.7, 6.68, 3.05, 0.22, "Darkstore — онлайн тапсырыстарды жинау орталығы (иллюстрация, CC0)", size=7.5, color=GREY,
     italic=True)
source(s, "[1], [2] Forbes Kazakhstan; [4] Kaspi.kz 3Q & 9M 2026; [15] Нархоз дәрісі; [18] Wikipedia; [19] magnum.kz. EDLP — тұрақты төмен баға; Hi-Lo — акциялық баға.",
       w=9.0)

# =================================================================== 10. 7P (2)
s = content_slide("7P: PROMOTION · PEOPLE · PROCESS · EVIDENCE", None, 10, title_w=11, title_size=26)
chrome(s, "blob2.png", 11.85, 0.28, w=1.05)
cards4 = [("04", "PROMOTION", [
    [("Magnum Club ", {"bold": True}), ("(2019) — 1,4 млн+ қатысушы [2]", {})],
    "Апталық акциялар, промо-каталог, Instagram-дағы ұтыстар; TikTok, Telegram арналары [19]",
    "Kaspi суперқосымшасындағы көріну — 1,7 млн тұтынушы [4]"],
    "Акцияға негізделген жылжыту трафикті ұстайды, бірақ онлайн клиент деректері Kaspi-де жиналады; бренд-коммуникация әлсіз."),
    ("05", "PEOPLE", [
    "Кассирлер, сатушы-кеңесшілер, аспаздар, darkstore мен логистика қызметкерлері",
    "Байланыс: Magnum Club, сайттағы онлайн-чат, әлеуметтік желілер [19]"],
    "Персонал 2023–2025 жж. −29%, дүкендер 200+ деңгейінде → кезек пен NPS-ті бақылау қажет."),
    ("06", "PROCESS", [
    [("Офлайн: ", {"bold": True}), ("кіру → таңдау → касса → Magnum Club бонусы", {})],
    [("Онлайн: ", {"bold": True}), ("Kaspi-де тапсырыс → darkstore-да жинау → жеткізу", {})],
    [("20 000+ ", {"bold": True}), ("онлайн тапсырыс тәулігіне [9]", {})]],
    "Онлайн мен офлайн бір логистикаға сүйенеді; резерв — Magnum Club пен Kaspi профильдерін біріктіру."),
    ("07", "PHYSICAL EVIDENCE", [
    "Фирмалық қызғылт түс (#F50F64) және ақ фон — бірізді визуалды стиль [19]",
    "Жаңа піскен өнім мен аспаздық аймақтары; чек, бонус картасы, пакет, Kaspi-дегі дүкен беті"],
    "Kaspi серіктестері басқаратын Magnum Daily дүкендерінде бренд стандартын бақылау тәуекелі бар [4].")]
for k, (n, a, items, an) in enumerate(cards4):
    x = 0.62 + (k % 2) * 4.3
    y = 1.45 + (k // 2) * 2.72
    card(s, x, y, 4.15, 2.6, fill=CARD if k in (0, 3) else LIGHT)
    dark = k in (0, 3)
    tc = WHITE if dark else INK
    text(s, x + 0.2, y + 0.1, 0.8, 0.45, n, size=19, color=LAV2 if dark else VIO, bold=True)
    text(s, x + 0.85, y + 0.16, 3.1, 0.35, a, size=13.5, color=tc, bold=True, spc=80)
    text(s, x + 0.2, y + 0.6, 3.8, 1.25, [{"runs": it, "bullet": True, "after": 2, "bcolor": LAV2 if dark else VIO}
                                         for it in items], size=10, color=tc, line=0.94)
    text(s, x + 0.2, y + 1.8, 3.8, 0.75, [[("Талдау: ", {"bold": True, "color": LAV2 if dark else VIO}), (an, {})]],
         size=9.6, color=tc, line=0.93)
text(s, 9.35, 1.45, 3.4, 0.3, "Қызметкерлер саны, адам", size=11.5, bold=True)
chart_bar(s, 9.25, 1.72, 3.55, 2.55, ["2021", "2022", "2023", "2024", "2025"], [11500, 12466, 13509, 10000, 9599],
          [MID, MID, INK, LAV2, VIO], ["11 500", "12 466", "13 509", "10 000", "9 599"], lsize=9, csize=9, gap=35)
text(s, 9.35, 4.25, 3.4, 0.25, "Forbes Kazakhstan рейтинг жылы бойынша [1]", size=8, color=GREY, italic=True)
p = photo("cashier_supermarket_0.jpg", 3.4, 2.15, out="p10.png", focus=(0.3, 0.5))
pic(s, p, 9.35, 4.6, w=3.4)
source(s, "[1], [2] Forbes Kazakhstan; [4] Kaspi.kz 3Q 2026; [9] Informburo, 17.10.2025 (INFOLine); [19] magnum.kz (ресми сайт пен әлеуметтік желілер). Фото: CC0.",
       w=8.6)

# =================================================================== 11. RECOMMENDATIONS
s = content_slide("СТРАТЕГИЯЛЫҚ ҰСЫНЫСТАР", "PEST және SWOT нәтижелерінен туындайтын үш нақты шара", 11)
chrome(s, "drape2.png", 10.5, -0.35, w=2.7)
recs = [("01", "Баға көшбасшылығын СТМ арқылы қорғау", "W1 · T1 · T2  |  PEST: P, E",
         "Инфляция 12,3%, ҚҚС 16%; 41% арзан брендке көшті; Fix Price — 370 дүкен; Magnum түсімі −5,6%.",
         "«Magnum эконом» СТМ желісін әлеуметтік маңызы бар 150–200 тауармен кеңейту; жеткізушілермен ұзақ мерзімді келісімшарт; апта сайынғы баға индексі мониторингі.",
         "Бағаға сезімтал отбасыларды ұстап қалу, маржаны сақтай отырып заттай сатылымды қалпына келтіру.",
         "СТМ үлесі, %; баға индексі ≤ 100; заттай сатылым; сатып алу жиілігі"),
        ("02", "Omni-channel: Magnum Club + Kaspi бірыңғай профилі", "W3 · S3 · O3  |  PEST: T",
         "e-Grocery GMV 206 млрд ₸, бірақ онлайн бизнестің 90,01%-ы Kaspi-ге тиесілі — клиент деректері серіктесте.",
         "Magnum Club ID-ін Kaspi Magnum-мен байланыстыру; 200+ дүкенде click & collect; бірлескен дербес ұсыныстар.",
         "Офлайн мен онлайн клиенттердің бірыңғай базасы, CLV мен дүкен трафигінің өсуі.",
         "Омниарналы клиенттер үлесі; CLV; click & collect үлесі; Magnum Club белсенді мүшелері"),
        ("03", "Үй жанындағы форматта «жаңа піскен өнім» арқылы ерекшелену", "O1 · O2 · S2 · T2  |  PEST: S",
         "Үй жанындағы нарық ≈ 9 млрд $; 100–300 м² форматы жылына +16%; CU, Small, Fix Price белсенді ашылуда.",
         "Daily / Express дүкендеріне жеке өндірістің дайын тағамы мен нанын енгізу; Kaspi серіктестері үшін бірыңғай бренд стандарты және «құпия сатып алушы» аудиті.",
         "Дискаунтерлерден сапа арқылы ерекшелену; орташа чек пен жиіліктің өсуі; біртұтас бренд.",
         "1 м² сатылым; чектегі дайын тағам үлесі; NPS; өтелу мерзімі ≤ 18 ай [4]")]
for k, (n, t1, tag, pr, so, re, kp) in enumerate(recs):
    x = 0.62 + k * 4.07
    card(s, x, 1.72, 3.92, 5.1, fill=CARD if k != 1 else INK)
    c = box(s, x + 3.3, 1.88, 0.45, 0.45, fill=VIO, shape=MSO_SHAPE.OVAL)
    stext(c, "→", size=14, bold=True, margin=0)
    text(s, x + 0.22, 1.82, 0.9, 0.5, n, size=22, color=LAV2, bold=True)
    text(s, x + 0.22, 2.32, 3.45, 0.62, t1, size=12.5, color=WHITE, bold=True, line=0.92)
    text(s, x + 0.22, 2.95, 3.5, 0.25, tag, size=8.3, color=LAV2, bold=True, spc=60)
    paras = []
    for lab, body in (("МӘСЕЛЕ", pr), ("ШЕШІМ", so), ("НӘТИЖЕ", re), ("KPI", kp)):
        paras.append({"runs": [(lab, {"bold": True, "color": LAV2, "size": 8.5, "spc": 150})]})
        paras.append({"runs": body, "after": 5})
    text(s, x + 0.22, 3.25, 3.5, 3.5, paras, size=11, color=WHITE, line=0.96)
source(s, "[4] Kaspi.kz 3Q 2026; [9] Informburo; [10] Forbes Kazakhstan (INFOLine). Кодтар: 8-слайдтағы SWOT, 7-слайдтағы PEST. CLV — клиенттің өмірлік құндылығы; NPS — тұтынушылардың ұсыну индексі.")

# =================================================================== 12. CONCLUSION + REFS
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, SW, SH, fill=WHITE, shape=MSO_SHAPE.RECTANGLE)
box(s, 0.32, 0.32, SW - 0.64, SH - 0.64, fill=RGBColor(0x2B, 0x2B, 0x2F), rad=0.45)
chrome(s, "drape1.png", -0.7, 5.75, w=3.3)
chrome(s, "flower.png", 6.35, 0.6, w=0.85)
text(s, 0.85, 0.65, 6.5, 0.6, "ҚОРЫТЫНДЫ", size=30, color=WHITE, bold=True, spc=40)
bar(s, 0.87, 1.3, 2.6)
concl = [("Көшбасшы, бірақ трансформация кезеңінде: ", "453,1 млрд ₸ түсім, 200+ дүкен; 2024 ж. түсім −5,6%, персонал −29%."),
         ("7P: ", "Product пен Price (СТМ, Cash & Carry, Magnum Club) ең дамыған; Place онлайн есебінен серпінді (GMV ×3); People, Process, Physical Evidence бақылауды қажет етеді."),
         ("PEST: ", "инфляция 12,3%, ҚҚС 16%, нақты табыс −0,7% — қысқа мерзімді қауіп; convenience мен онлайн — өсу мүмкіндігі."),
         ("SWOT: ", "SO — масштаб пен Kaspi серіктестігін ≈ 9 млрд $ үй жанындағы нарықта пайдалану; WT — СТМ арқылы бағалық позицияны қорғау."),
         ("Жалпы баға: ", "маркетингтік мүмкіндіктер жоғары; үш ұсыныс іске асса, Magnum 2026–2027 жж. көшбасшылығын сақтап, түсім динамикасын қалпына келтіре алады.")]
text(s, 0.87, 1.5, 6.3, 2.9, [{"runs": [(f"{i + 1}. ", {"bold": True, "color": LAV2}), (a, {"bold": True}), (b, {})],
                               "after": 6} for i, (a, b) in enumerate(concl)],
     size=11, color=WHITE, line=0.95)
for k, (big, small) in enumerate([("−5,6%", "түсім динамикасы, 2024"), ("×3", "онлайн GMV, 2023–2025"),
                                   ("≈ 9 млрд $", "үй жанындағы нарық")]):
    tx = 0.87 + k * 2.1
    box(s, tx, 4.45, 1.95, 0.85, fill=VIO if k == 1 else RGBColor(0x3C, 0x3C, 0x42), rad=0.18)
    text(s, tx + 0.1, 4.47, 1.75, 0.45, big, size=18, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, tx + 0.1, 4.9, 1.75, 0.35, small, size=9, color=RGBColor(0xDA, 0xDA, 0xE0), align=PP_ALIGN.CENTER)
box(s, 7.55, 0.6, 5.2, 6.3, fill=WHITE, rad=0.3)
text(s, 7.8, 0.75, 4.8, 0.3, "ПАЙДАЛАНЫЛҒАН ӘДЕБИЕТТЕР", size=10, color=VIO, bold=True, spc=200)
refs = ["Forbes Kazakhstan. 75 крупнейших частных компаний Казахстана — 2025 // forbes.kz, 08.12.2025.",
        "Forbes Kazakhstan. ТОО «Magnum Cash&Carry»: рейтинг карточкасы 2016–2025 // forbes.kz/ranking/object/847.",
        "Forbes Kazakhstan. Magnum уходит из Узбекистана // forbes.kz, 19.06.2025.",
        "Kaspi.kz. 3Q & 9M 2026 Financial Results // ir.kaspi.kz, 2026.",
        "Forbes Kazakhstan. Как «Kaspi Магазин» купил доли в Magnum E-com и «Колёсах» // 30.07.2024.",
        "ҚР СЖРА Ұлттық статистика бюросы. Инфляция в РК (декабрь 2025 г.) // stat.gov.kz, 05.01.2026.",
        "Kursiv Media. Розничная торговля в Казахстане по итогам 2025 года // 13.01.2026.",
        "Profit.kz. Продажи 2024-го: ритейл превысил 22 триллиона тенге // 2025.",
        "Informburo.kz. Какие ретейлеры самые популярные и на чём пытаются экономить казахстанцы // 17.10.2025.",
        "Forbes Kazakhstan. Топ-7 самых быстрорастущих ретейлеров Казахстана в 2025 году // 28.10.2025.",
        "New Retail. В INFOLine назвали Топ-10 розничных сетей Казахстана // 27.03.2025.",
        "ҚР ҚМ Мемлекеттік кірістер комитеті. Жаңа Салық кодексіндегі ҚҚС өзгерістері // gov.kz, 2025.",
        "NUR.KZ. Снижение НДС обсуждают в Казахстане // nur.kz, 2026.",
        "Halyk Finance. Инфляция в Казахстане: сентябрь 2026 // halykfinance.kz.",
        "Нархоз университеті. «Маркетингтегі стратегиялық жоспарлау» дәрісі.",
        "ҚР Ұлттық Банкі. Базалық мөлшерлеме туралы шешім (18%), 2025 ж. қазан.",
        "Реальные доходы жителей Казахстана в 2025 г. снизились (ҰСБ деректері) // fomag.ru, 2026.",
        "Wikipedia. Magnum Cash & Carry // en.wikipedia.org (27.11.2026).",
        "Magnum Cash & Carry ресми сайты // magnum.kz (27.11.2026).",
        "DigitalBusiness.kz. Magnum, Small, Galmart: кто владеет главными супермаркетами Казахстана // 10.09.2026."]
text(s, 7.8, 1.08, 4.75, 5.5, [{"runs": [(f"[{i + 1}] ", {"bold": True, "color": VIO}), (r, {})], "after": 1.8}
                               for i, r in enumerate(refs)], size=8.7, line=0.97)
text(s, 7.8, 6.55, 4.75, 0.3, "Фото: Openverse / Wikimedia Commons / Flickr (CC0). 3D-элементтер: автордың генерациясы.",
     size=7.3, color=GREY, italic=True)
text(s, 0.87, 5.45, 6.3, 0.35, "Жарылқады Айша Әсетқызы  ·  Маркетинг негіздері  ·  Нархоз университеті, 2026", size=10,
     color=MID)

prs.save(OUT)
print("saved", OUT, len(prs.slides))
