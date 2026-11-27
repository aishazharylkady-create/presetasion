"""Magnum marketing analysis deck on the Narxoz template (python-pptx)."""
import copy, os, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree

W = sys.argv[1]
OUT = sys.argv[2]
A = os.path.join(W, "assets")
FONT = "Times New Roman"
PINK = RGBColor(0xF5, 0x0F, 0x64)
BURG = RGBColor(0x4A, 0x0E, 0x23)
INK = RGBColor(0x2D, 0x2F, 0x32)
BLUSH = RGBColor(0xFD, 0xEC, 0xF2)
ROSE = RGBColor(0xF9, 0xC9, 0xDA)
GREY = RGBColor(0x6E, 0x6E, 0x73)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xE9, 0xC4, 0xD1)

prs = Presentation(os.path.join(W, "tpl.pptx"))
S = list(prs.slides)


# ---------------------------------------------------------------- helpers
def I(v):
    return Inches(v)


def kill(shape):
    el = shape._element
    el.getparent().remove(el)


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


def _bullet(p, char="•", color=None, indent=0.16):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(-int(Inches(indent))))
    if color is not None:
        bc = etree.SubElement(pPr, qn("a:buClr"))
        c = etree.SubElement(bc, qn("a:srgbClr"))
        c.set("val", str(color))
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", FONT)
    bu = etree.SubElement(pPr, qn("a:buChar"))
    bu.set("char", char)


def text(slide, x, y, w, h, paras, size=11, color=INK, bold=False, italic=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spc=None, after=0, line=None,
         margin=0.0, name=None, rot=0):
    """paras: str | list of paragraphs; paragraph = str | list of runs | dict.
    run = str | (text, {opts}). dict paragraph: {'runs':..., 'bullet':True, 'after':pt, 'align':..}"""
    tb = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    if name:
        tb.name = name
    if rot:
        tb.rotation = rot
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, I(margin))
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        opts = {}
        if isinstance(para, dict):
            opts = para
            runs = para.get("runs", "")
        else:
            runs = para
        if isinstance(runs, str):
            runs = [runs]
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("after", after))
        if opts.get("before"):
            p.space_before = Pt(opts["before"])
        ls = opts.get("line", line)
        if ls:
            p.line_spacing = ls
        if opts.get("bullet"):
            _bullet(p, opts.get("char", "•"), opts.get("bcolor", PINK), opts.get("indent", 0.16))
        for r in runs:
            if isinstance(r, str):
                r = (r, {})
            t, o = r
            run = p.add_run()
            run.text = t
            _font(run, o.get("size", opts.get("size", size)), o.get("color", opts.get("color", color)),
                  o.get("bold", opts.get("bold", bold)), o.get("italic", opts.get("italic", italic)),
                  o.get("spc", spc))
    return tb


def box(slide, x, y, w, h, fill=None, line=None, lw=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08,
        name=None):
    sp = slide.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    if name:
        sp.name = name
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sp.adjustments[0] = radius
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
    sp.text_frame.text = ""
    return sp


def shape_text(sp, paras, size=10, color=INK, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
               margin=0.04, italic=False, spc=None):
    tf = sp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, I(margin))
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        runs = para if isinstance(para, list) else [para]
        for r in runs:
            if isinstance(r, str):
                r = (r, {})
            run = p.add_run()
            run.text = r[0]
            o = r[1]
            _font(run, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("italic", italic),
                  o.get("spc", spc))


def star(slide, x, y, s, color=PINK, name=None):
    sp = box(slide, x, y, s, s, fill=color, shape=MSO_SHAPE.STAR_4_POINT, name=name)
    sp.adjustments[0] = 0.16
    return sp


def png(slide, path, x, y, w, pad=0.35, frame_w=None, name=None):
    """Place a rendered PNG so its *visible frame* starts at (x, y) with width frame_w."""
    full = os.path.join(A, path)
    from PIL import Image
    im = Image.open(full)
    fw = frame_w if frame_w is not None else w
    scale = fw / (im.size[0] / 200 - 2 * pad)
    tw = im.size[0] / 200 * scale
    pic = slide.shapes.add_picture(full, I(x - pad * scale), I(y - pad * scale), I(tw))
    if name:
        pic.name = name
    return pic


def header(slide, num, label, big, caps, caps_x, star_x=None, caps_size=24):
    text(slide, 0.8, 0.3, 8, 0.3, [[(f"{num:02d}", {"bold": True, "color": PINK}),
                                    ("  —  " + label, {"color": GREY})]], size=10, spc=200)
    text(slide, 0.72, 0.42, 6.5, 1.1, big, size=54, color=PINK, bold=True, italic=True)
    text(slide, caps_x, 0.88, 12.6 - caps_x, 0.55, caps, size=caps_size, color=BURG, bold=True, spc=60)
    if star_x:
        star(slide, star_x, 0.52, 0.26)
        star(slide, star_x + 0.27, 0.42, 0.14, color=BURG)


def source(slide, s):
    text(slide, 0.8, 7.04, 8.85, 0.36, s, size=7.5, color=GREY, italic=True, line=0.95)


def nav7(slide, active, caption):
    labels = ["Product", "Price", "Place", "Promotion", "People", "Process", "Physical evidence"]
    x0, d, g = 9.62, 0.36, 0.05
    for i in range(7):
        on = (i + 1) in active
        c = box(slide, x0 + i * (d + g), 0.33, d, d, fill=PINK if on else WHITE,
                line=None if on else ROSE, lw=1, shape=MSO_SHAPE.OVAL)
        shape_text(c, f"{i + 1}", size=10, color=WHITE if on else GREY, bold=True, margin=0)
    text(slide, x0, 0.74, 7 * (d + g), 0.25, caption, size=8.5, color=GREY, align=PP_ALIGN.CENTER, spc=100)


def bar_chart(slide, x, y, w, h, cats, vals, colors, fmt='0.0', label_size=10, cat_size=9.5, gap=55, labels=None):
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series("s", vals)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(x), I(y), I(w), I(h), cd)
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name = FONT
    ch.font.size = Pt(cat_size)
    ch.font.color.rgb = INK
    pl = ch.plots[0]
    pl.gap_width = gap
    pl.has_data_labels = True
    dl = pl.data_labels
    dl.number_format = fmt
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(label_size)
    dl.font.bold = True
    dl.font.name = FONT
    dl.font.color.rgb = BURG
    ser = pl.series[0]
    for i, c in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()
    if labels:
        for i, l in enumerate(labels):
            dlb = ser.points[i].data_label
            tf = dlb.text_frame
            tf.text = l
            _font(tf.paragraphs[0].runs[0], label_size, BURG, True)
            dlb.position = XL_LABEL_POSITION.OUTSIDE_END
    va = ch.value_axis
    va.visible = False
    va.has_major_gridlines = False
    va.minimum_scale = 0
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(cat_size)
    ca.tick_labels.font.name = FONT
    ca.tick_labels.font.color.rgb = GREY
    ca.format.line.color.rgb = LINE
    ca.has_major_gridlines = False
    return ch


def table(slide, x, y, w, col_w, rows, size=9.5, header_fill=BURG, row_h=0.3, fills=None, name=None):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, I(x), I(y), I(w), I(sum(row_h) if isinstance(row_h, list) else row_h * nr))
    if name:
        gt.name = name
    tbl = gt.table
    # strip built-in style banding
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "0")
    tblPr.set("bandRow", "0")
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = I(cw)
    for i in range(nr):
        tbl.rows[i].height = I(row_h if not isinstance(row_h, list) else row_h[i])
        for j in range(nc):
            cell = tbl.cell(i, j)
            val = rows[i][j]
            cell.margin_left = cell.margin_right = I(0.07)
            cell.margin_top = cell.margin_bottom = I(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            f = None
            if i == 0 and header_fill is not None:
                f = header_fill
            elif fills and fills.get((i, j)) is not None:
                f = fills[(i, j)]
            else:
                f = WHITE if i % 2 else RGBColor(0xFE, 0xF6, 0xF9)
            cell.fill.solid()
            cell.fill.fore_color.rgb = f
            tf = cell.text_frame
            tf.word_wrap = True
            paras = val if isinstance(val, list) else [val]
            for k, para in enumerate(paras):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                runs = para if isinstance(para, list) else [para]
                if isinstance(para, tuple):
                    runs = [para]
                for r in runs:
                    if isinstance(r, str):
                        r = (r, {})
                    run = p.add_run()
                    run.text = r[0]
                    o = r[1]
                    col = o.get("color", WHITE if (i == 0 and header_fill is not None) else INK)
                    _font(run, o.get("size", size), col, o.get("bold", i == 0), o.get("italic", False))
                if isinstance(paras[k], dict):
                    pass
    return tbl


def pill(slide, x, y, w, h, t, color=WHITE, fill=None, size=12, line=WHITE, margin=0.08):
    sp = box(slide, x, y, w, h, fill=fill, line=line, lw=1, radius=0.5)
    shape_text(sp, t, size=size, color=color, margin=margin)
    return sp


for s in S:
    for sh in list(s.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip() in ("", ".") and not sh.is_placeholder:
            kill(sh)

# ================================================================ SLIDE 1
s = S[0]
for sh in list(s.shapes):
    if sh.is_placeholder:
        kill(sh)
text(s, 2.85, 0.55, 5.6, 0.3, "МАРКЕТИНГ НЕГІЗДЕРІ  ·  ОҚУ ЖОБАСЫ", size=10.5, color=WHITE, spc=300)
text(s, 2.72, 0.75, 5.6, 1.45, "Magnum", size=96, color=WHITE, bold=True, italic=True)
star(s, 6.95, 0.95, 0.42, color=WHITE)
star(s, 7.4, 0.82, 0.2, color=WHITE)
text(s, 2.85, 2.5, 5.75, 1.45,
     "КОМПАНИЯСЫНЫҢ МАРКЕТИНГТІК ЖОСПАРЫ МЕН МАРКЕТИНГТІК МҮМКІНДІКТЕРІН БАҒАЛАУ",
     size=21, color=WHITE, bold=True, spc=40, line=0.95)
text(s, 2.85, 3.86, 5.75, 0.45, "7P, PEST және SWOT талдау негізінде", size=19, color=WHITE, italic=True)
pill(s, 3.6, 4.55, 4.75, 0.42, [[("Пән:  ", {"bold": True}), ("Маркетинг негіздері", {})]], size=12.5)
pill(s, 3.6, 5.07, 4.75, 0.42, [[("Орындаған:  ", {"bold": True}), ("Жарылқады Айша Әсетқызы", {})]], size=12.5)
pill(s, 3.6, 5.59, 4.75, 0.42, [[("Қабылдаған:  ", {"bold": True}), ("Нурахова Ботагөз", {})]], size=12.5)
text(s, 3.6, 6.3, 4.8, 0.3, "Нархоз университеті  ·  Алматы, 2026", size=11.5, color=WHITE, spc=100)
png(s, "s1_arch.png", 8.95, 2.0, 3.3, frame_w=3.15)
star(s, 8.55, 2.2, 0.34, color=WHITE)
star(s, 12.1, 6.25, 0.24, color=WHITE)

# ================================================================ SLIDE 2
s = S[1]
header(s, 2, "КОМПАНИЯ ПРОФИЛІ", "Magnum", "СИПАТТАМАСЫ ЖӘНЕ НАРЫҚТАҒЫ ОРНЫ", 3.75, star_x=None,
       caps_size=22)
# left column
pic = s.shapes.add_picture(os.path.join(A, "s2_2007.png"), I(0.72), I(1.62), I(3.45))
text(s, 0.8, 2.92, 3.45, 0.62,
     [[("14 қыркүйек 2007 ж. ", {"bold": True}),
       ("Алматыда алғашқы Magnum Cash & Carry гипермаркеті ашылды. Негізін қалаушы — Александр Гарбер [2], [18].", {})]],
     size=10.5, line=0.95)
q = box(s, 0.8, 3.65, 3.45, 1.12, fill=BLUSH)
text(s, 0.95, 3.7, 3.2, 0.25, "МИССИЯСЫ", size=8.5, color=PINK, bold=True, spc=250)
text(s, 0.95, 3.93, 3.2, 0.8, "«Күн сайын отбасылық бюджетті сақтай отырып, өмір сапасын арттырамыз» [15]",
     size=12.5, color=BURG, italic=True, line=0.95)
text(s, 0.8, 4.92, 3.45, 2.05, [
    {"runs": [("Қызмет бағыты", {"bold": True, "color": BURG, "size": 11.5})], "after": 3},
    {"runs": "Азық-түлік пен күнделікті тауарлардың бөлшек және көтерме (Cash & Carry) саудасы.", "bullet": True,
     "after": 2},
    {"runs": "Жеке өндіріс (дайын тағам, аспаздық) және жеке сауда маркалары — СТМ [1].", "bullet": True,
     "after": 2},
    {"runs": "Kaspi.kz-пен бірлескен онлайн азық-түлік саудасы: Magnum E-commerce-тегі үлесі — 9,99% [5].",
     "bullet": True},
], size=10.5, line=0.95)
# middle: formats
text(s, 4.55, 1.62, 4.0, 0.3, "ФОРМАТТАР ПОРТФЕЛІ", size=9, color=PINK, bold=True, spc=250)
fmts = [
    ("Magnum Cash & Carry / 24/7", "гипермаркеттер: кең әрі терең ассортимент, көлемдік баға, отбасылық апталық сатып алу"),
    ("Magnum Super", "сауда орталықтарындағы супермаркеттер, орта көлемді себет"),
    ("Magnum Express", "тұрғын аудандардағы шағын формат (2017 жылдан) [2]"),
    ("Magnum Daily", "үй жанындағы минимаркет (2021 ж. шілдеден) [2]; 2026 ж. Kaspi моделімен 42 пилоттық дүкен [4]"),
    ("Kaspi Magnum (онлайн)", "Kaspi суперқосымшасы арқылы тапсырыс: 9 ай 2026 ж. — 1,7 млн тұтынушы [4]"),
]
yy = 1.95
for i, (t1, t2) in enumerate(fmts):
    c = box(s, 4.55, yy + 0.06, 0.36, 0.36, fill=PINK if i < 4 else BURG, shape=MSO_SHAPE.OVAL)
    shape_text(c, str(i + 1), size=11, color=WHITE, bold=True, margin=0)
    text(s, 5.05, yy, 3.55, 0.92, [[(t1, {"bold": True, "color": BURG, "size": 11.5})], [(t2, {})]],
         size=10, line=0.95)
    yy += 0.98
# right: KPI tiles
tiles = [("200+", "дүкен, 14 қала\n(2025) [1]", BURG, WHITE),
         ("453,1", "млрд ₸ түсім,\n2024 ж. [1]", BLUSH, BURG),
         ("9 599", "қызметкер\n(2025) [1]", BLUSH, BURG),
         ("№ 7", "Forbes «75 ең ірі жеке\nкомпания», 2025 [1]", PINK, WHITE)]
for k, (big, small, f, c) in enumerate(tiles):
    tx = 8.95 + (k % 2) * 1.85
    ty = 1.62 + (k // 2) * 1.35
    box(s, tx, ty, 1.72, 1.22, fill=f)
    text(s, tx + 0.12, ty + 0.06, 1.5, 0.55, big, size=28, color=c if f != BLUSH else PINK, bold=True)
    text(s, tx + 0.12, ty + 0.62, 1.55, 0.58, small, size=9.5, color=c, line=0.92)
text(s, 8.95, 4.43, 3.6, 2.55, [
    {"runs": [("Нарықтағы орны", {"bold": True, "color": BURG, "size": 11.5})], "after": 3},
    {"runs": "Kaspi.kz есебінде Magnum — Қазақстандағы №1 азық-түлік ритейлері, бүкіл ел бойынша өкілдігі бар [5].",
     "bullet": True, "after": 2},
    {"runs": "INFOLine бағалауы: түсімі бойынша Орталық Азиядағы ең ірі ритейлер [10], [11].", "bullet": True,
     "after": 2},
    {"runs": "2025 ж. Өзбекстан нарығынан шықты (Ташкенттегі 6 дүкен) — компания ішкі нарыққа шоғырланды [3].",
     "bullet": True},
], size=10.5, line=0.95)
star(s, 12.2, 1.35, 0.22)
source(s, "Дереккөздер: [1] Forbes Kazakhstan, 08.12.2025; [2] Forbes Kazakhstan, рейтинг карточкасы; [3] Forbes Kazakhstan, 19.06.2025; "
          "[4] Kaspi.kz 3Q 2026; [5] Forbes Kazakhstan, 30.07.2024; [10]–[11] INFOLine; [15] Нархоз дәрісі; [18] Wikipedia. Толық тізім — 10-слайд.")

# ================================================================ SLIDE 3
s = S[2]
header(s, 3, "МАРКЕТИНГ ЖОСПАРЫ  ·  ЖАҒДАЙЛЫҚ ТАЛДАУ", "Нарық", "МАРКЕТИНГ ЖОСПАРЫ ЖӘНЕ НАРЫҚТЫҚ ЖАҒДАЙ", 3.2,
       caps_size=22)
chain = [("Жағдайлық талдау", "3-слайд"), ("Нарықтық мүмкіндіктер", "4–5-слайд"), ("Маркетинг кешені 7P", "6–9-слайд"),
         ("Мақсаттар мен стратегия", "9-слайд"), ("Бағдарлама (ұсыныстар)", "9-слайд"), ("Бюджет және KPI", "9-слайд"),
         ("Бақылау, қорытынды", "10-слайд")]
text(s, 0.8, 1.5, 6, 0.22, "МАРКЕТИНГ ЖОСПАРЫНЫҢ ҚҰРЫЛЫМЫ ОСЫ ЖҰМЫСТА", size=8, color=PINK, bold=True, spc=200)
cw = 11.75 / 7
for i, (a, b) in enumerate(chain):
    sp = box(s, 0.8 + i * cw, 1.74, cw - 0.06, 0.5, fill=BURG if i < 2 else BLUSH,
             shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
    sp.adjustments[0] = 0.25
    shape_text(sp, [[(a, {"bold": True})], [(b, {"size": 7.5, "italic": True})]], size=8.5,
               color=WHITE if i < 2 else BURG, margin=0.02)
# column A: market
text(s, 0.8, 2.42, 3.7, 0.3, "Бөлшек сауда нарығы", size=12.5, color=BURG, bold=True)
stats = [("26,4 трлн ₸", "2025 ж. бөлшек сауда көлемі; 90,4%-ы жеке меншік сектор [7]"),
         ("≈ 1/3", "азық-түліктің үлесі: 7,3 трлн ₸ / 22,4 трлн ₸ (2024) [8]"),
         ("55 / 45", "заманауи және дәстүрлі сауда арақатынасы, % (NielsenIQ, 2025) [9]"),
         ("70 000+", "азық-түлік дүкені, ал топ-50 FMCG желісінде 2 000-нан аз дүкен → нарық шашыраңқы [9], [10]")]
yy = 2.78
for big, d in stats:
    text(s, 0.8, yy, 1.55, 0.5, big, size=17, color=PINK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 2.38, yy, 2.12, 0.62, d, size=9, line=0.92, anchor=MSO_ANCHOR.MIDDLE)
    yy += 0.68
text(s, 0.8, 5.55, 3.7, 1.42, [
    {"runs": [("Негізгі тенденциялар: ", {"bold": True, "color": BURG})], "after": 1},
    {"runs": "e-commerce жылына +37%, көлемі ≈ 6 млрд $ [9];", "bullet": True},
    {"runs": "шағын форматтар (<40 м²) — арнаның 30%-ы, 100–300 м² дүкендер жылына +16% [9];", "bullet": True},
    {"runs": "дискаунтерлер мен convenience желілерінің жылдам кеңеюі [10].", "bullet": True},
], size=9.5, line=0.92)
# column B: Magnum position
text(s, 4.75, 2.42, 3.9, 0.3, "Magnum позициясы: түсім, млрд ₸", size=12.5, color=BURG, bold=True)
bar_chart(s, 4.65, 2.68, 4.0, 2.2, ["2020", "2021", "2022", "2023", "2024"], [291.1, 345.0, 463.1, 480.0, 453.1],
          [ROSE, ROSE, PINK, BURG, PINK], label_size=10, cat_size=9.5,
          labels=['291,1', '345,0', '463,1', '480,0', '453,1'])
text(s, 4.75, 4.86, 3.9, 0.22, "Forbes Kazakhstan рейтингтері, 2021–2025 (алдыңғы жыл түсімі) [1], [2]", size=7.5,
     color=GREY, italic=True)
text(s, 4.75, 5.12, 3.9, 1.85, [
    {"runs": [("2020–2023 жж. ", {"bold": True}), ("түсім 1,65 есе өсті (291,1 → 480,0 млрд ₸), ", {}),
              ("2024 ж. −5,6%: ", {"bold": True, "color": PINK}),
              ("13 дүкен жабылды, Өзбекстаннан шығу басталды [3], [10].", {})], "after": 3},
    {"runs": [("Ағымдағы маркетингтік жағдай: ", {"bold": True, "color": BURG}),
              ("баға мен акцияға негізделген позиция, Magnum Club (1,4 млн+ қатысушы, 2022) және Kaspi арқылы онлайн арна; "
               "2024 ж. айналымдағы онлайн үлес — 16% [2], [11].", {})]},
], size=9.5, line=0.93)
# column C: target audience + competitors
text(s, 8.9, 2.42, 2.1, 0.3, "Мақсатты аудитория", size=12.5, color=BURG, bold=True)
text(s, 8.9, 2.75, 2.1, 1.5, [
    {"runs": [("Ядро: ", {"bold": True}), ("орта табысты отбасылар, үй шаруашылығы ≈ 4 адам, орташа жас — 32 [9].", {})],
     "after": 3},
    {"runs": "Табыстың ≈ 50%-ы FMCG-ге жұмсалады — бағаға сезімталдық жоғары [9].", "after": 0},
], size=9.5, line=0.92)
png(s, "s3_arch.png", 11.1, 2.38, 1.45, frame_w=1.42)
text(s, 8.9, 4.3, 3.7, 0.95, [
    {"runs": [("① Отбасылар: ", {"bold": True, "color": PINK}), ("апталық ірі себет, акциялар (гипер/супер).", {})]},
    {"runs": [("② Уақыты тапшы қала тұрғындары: ", {"bold": True, "color": PINK}), ("Kaspi арқылы онлайн тапсырыс.", {})]},
    {"runs": [("③ Күнделікті сатып алушылар: ", {"bold": True, "color": PINK}), ("Express / Daily форматы.", {})]},
], size=9.3, line=0.92)
table(s, 8.9, 5.28, 3.6, [1.0, 1.05, 1.55], [
    ["Бәсекелес", "Формат", "Көрсеткіш"],
    ["Small (SPAR)", "супермаркет", "16 қала; +34 дүкен (2024–25) [9]"],
    ["Fix Price", "дискаунтер", "370 дүкен, +40 (2025, 9 ай) [10]"],
    ["CU", "convenience", "+25 дүкен (2025) [10]"],
    ["Galmart", "премиум", "Астана, Алматы [20]"],
], size=8.3, row_h=0.33)
source(s, "Дереккөздер: [1]–[3] Forbes Kazakhstan; [7] Kursiv, 13.01.2026 (ҰСБ); [8] Profit.kz (ҰСБ); [9] Informburo, 17.10.2025 (NielsenIQ, INFOLine); "
          "[10] Forbes Kazakhstan, 28.10.2025 (INFOLine); [11] New Retail, 27.03.2025; [20] DigitalBusiness.kz, 10.09.2026.")

# ================================================================ SLIDE 4 — PEST
s = S[3]
header(s, 4, "МАРКЕТИНГТІК МҮМКІНДІКТЕР  ·  PEST-ТАЛДАУ", "PEST", "СЫРТҚЫ МАКРООРТАНЫҢ MAGNUM-ҒА ЫҚПАЛЫ", 2.95,
       caps_size=22)
png(s, "s4_circle.png", 11.5, 0.25, 1.1, frame_w=1.05)
THREAT, OPP = BURG, PINK
rows = [
    ["Фактор", "Нақты деректер (2024–2026)", "Magnum қызметіне ықпалы", "Бағасы"],
    [[[("P", {"size": 26, "bold": True, "color": PINK})], [("Political", {"bold": True})], [("саяси", {"italic": True, "size": 9})]],
     [[("1.01.2026 ж. жаңа Салық кодексі: ", {"bold": True}), ("ҚҚС мөлшерлемесі 12% → 16% [12].", {})],
      [("Әлеуметтік маңызы бар азық-түлік бағасы мемлекеттік реттеуде; бизнес оларға ҚҚС-ты 10%-ға дейін төмендетуді ұсынуда, шешім қабылданбаған [13].", {})]],
     "Сатып алу және сөре бағалары өседі, бағаға сезімтал сегментте сұраныс әлсірейді; реттелетін тауарларда үстеменің шектелуі маржаны қысады. Ірі желі ретінде Magnum жеткізушілермен келіссөз күші мен СТМ арқылы әсерді ішінара бәсеңдете алады.",
     [[("ҚАУІП", {"bold": True, "color": WHITE})], [("ықпалы: жоғары", {"color": WHITE, "size": 8.5, "italic": True})]]],
    [[[("E", {"size": 26, "bold": True, "color": PINK})], [("Economic", {"bold": True})], [("экономикалық", {"italic": True, "size": 9})]],
     [[("Инфляция 2025 ж. — 12,3%, ", {"bold": True}), ("азық-түлік +13,5% [6]; 2026 ж. қыркүйекте 9,3%-ға баяулады [14].", {})],
      [("Базалық мөлшерлеме 18% (2025 ж. қазан) [16]; халықтың нақты ақшалай табысы 2025 ж. −0,7% [17].", {})]],
     "Орташа чек номиналды өседі, бірақ заттай көлем төмендейді; тұтынушылар арзан брендтер мен дискаунтерлерге ауысады. Қымбат кредит жаңа дүкен ашу мен жаңғыртуды қымбаттатады. Тиімді жауап — бағалық позицияны күшейту және СТМ үлесін арттыру.",
     [[("ҚАУІП", {"bold": True, "color": WHITE})], [("ықпалы: жоғары", {"color": WHITE, "size": 8.5, "italic": True})]]],
    [[[("S", {"size": 26, "bold": True, "color": PINK})], [("Social", {"bold": True})], [("әлеуметтік", {"italic": True, "size": 9})]],
     [[("Тұрғындардың 75%-ы шығынын қысқартқан, 41%-ы арзан брендтерге көшкен; ", {"bold": True}),
       ("табыстың ≈ 50%-ы FMCG-ге жұмсалады; орташа жас — 32, үй шаруашылығы — 4 адам [9].", {})],
      [("Шағын дүкендер (<40 м²) — арнаның 30%-ы (+6%), 100–300 м² форматы жылына +16% [9].", {})]],
     "Жас әрі көп балалы отбасылар құрылымы ірі отбасылық себетке сұранысты сақтайды. «Үй жанында, тез» сатып алу әдеті Express / Daily форматтарына, ал үнемдеу мінез-құлқы СТМ мен Magnum Club арқылы жеке ұсыныстарға мүмкіндік береді.",
     [[("МҮМКІНДІК", {"bold": True, "color": WHITE})], [("ықпалы: орташа", {"color": WHITE, "size": 8.5, "italic": True})]]],
    [[[("T", {"size": 26, "bold": True, "color": PINK})], [("Technological", {"bold": True})], [("технологиялық", {"italic": True, "size": 9})]],
     [[("E-commerce ≈ 6 млрд $ жылына, +37%; ", {"bold": True}), ("тұтынушылардың 75%-ы ай сайын онлайн сатып алады [9].", {})],
      [("Kaspi e-Grocery GMV 2025 ж. — 206 млрд ₸, 9 ай 2026 ж. +39%, 1,7 млн тұтынушы [4]; 2024 ж. Magnum айналымындағы онлайн үлес — 16% [11].", {})]],
     "Онлайн арна — ең жылдам өсетін сегмент: darkstore желісі, жеткізу және деректерге негізделген дербестендіру. Алайда онлайн бизнестің 90,01%-ы Kaspi-ге тиесілі [5], сондықтан Magnum цифрлық клиент деректері мен онлайн маржаға тәуелді.",
     [[("МҮМКІНДІК", {"bold": True, "color": WHITE})], [("+ тәуелділік қаупі", {"color": WHITE, "size": 8.5, "italic": True})]]],
]
fills = {(1, 3): THREAT, (2, 3): THREAT, (3, 3): OPP, (4, 3): OPP}
for r in range(1, 5):
    fills[(r, 0)] = BLUSH
tb = table(s, 0.8, 1.62, 11.75, [1.2, 4.8, 4.75, 1.0], rows, size=9, row_h=[0.3, 1.12, 1.12, 1.12, 1.12],
           fills=fills)
for r in range(1, 5):
    for j in (0, 3):
        for p in tb.cell(r, j).text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
for j in range(4):
    for p in tb.cell(0, j).text_frame.paragraphs:
        p.alignment = PP_ALIGN.CENTER if j in (0, 3) else PP_ALIGN.LEFT
box(s, 0.8, 6.55, 11.75, 0.44, fill=BLUSH)
text(s, 0.95, 6.55, 11.5, 0.44,
     [[("PEST қорытындысы: ", {"bold": True, "color": PINK}),
       ("саяси және экономикалық факторлар қысқа мерзімде баға мен маржаға қысым түсіреді (қауіп), ал әлеуметтік және технологиялық "
        "факторлар — convenience форматы мен онлайн арна арқылы Magnum өсуінің негізгі драйверлері (мүмкіндік).", {})]],
     size=9.5, color=BURG, anchor=MSO_ANCHOR.MIDDLE, line=0.92)
source(s, "Дереккөздер: [4] Kaspi.kz 3Q 2026; [5] Forbes Kazakhstan, 30.07.2024; [6] ҰСБ, 05.01.2026; [9] Informburo, 17.10.2025 (NielsenIQ, INFOLine, Минсауда); "
          "[11] New Retail (INFOLine); [12] ҚР МКК, gov.kz; [13] NUR.KZ; [14] Halyk Finance; [16] ҚР Ұлттық Банкі; [17] ҰСБ деректері.")

# ================================================================ SLIDE 5 — SWOT
s = S[4]
header(s, 5, "МАРКЕТИНГТІК МҮМКІНДІКТЕР  ·  SWOT-ТАЛДАУ", "SWOT", "ІШКІ ЖӘНЕ СЫРТҚЫ ФАКТОРЛАР МАТРИЦАСЫ", 3.15,
       caps_size=22)
png(s, "s5_circle.png", 11.5, 0.25, 1.1, frame_w=1.05)
quads = [
    ("S", "Strengths — күшті жақтары", BURG, WHITE, ROSE, [
        ("Масштаб пен көшбасшылық. ", "453,1 млрд ₸ түсім (2024), 200+ дүкен, 14 қала [1] → сатып алу көлемі жеткізушілермен келіссөзде бағалық артықшылық береді."),
        ("Көпформатты портфель + жеке өндіріс. ", "Гипер, супер, express, daily форматтары және СТМ («Все в дом», Kunde, Pasteroni, Tompi) барлық табыс топтарын қамтиды [1], [2]."),
        ("Kaspi-мен стратегиялық серіктестік. ", "e-Grocery GMV 206 млрд ₸ (2025), 1,7 млн тұтынушы [4]; Magnum Club — 1,4 млн+ қатысушы [2]."),
    ]),
    ("W", "Weaknesses — әлсіз жақтары", BLUSH, INK, PINK, [
        ("Өсудің тоқтауы. ", "Түсім 480,0 → 453,1 млрд ₸ (−5,6%), 2024 ж. 13 дүкен жабылды; қызметкерлер 13 509 → 9 599 [1], [10]."),
        ("Сәтсіз шетелдік экспансия. ", "3,5 жылдан кейін Өзбекстаннан шығу (2025) — инвестиция мен басқару ресурсының жоғалуы [3]."),
        ("Онлайн арнаны бақылаудың шектеулілігі. ", "Magnum E-commerce-тің 90,01%-ы Kaspi-ге тиесілі, Magnum үлесі 9,99% — клиент деректері мен онлайн маржа серіктесте [5]."),
    ]),
    ("O", "Opportunities — мүмкіндіктер", BLUSH, INK, PINK, [
        ("Үй жанындағы нарық ≈ 9 млрд $. ", "Magnum Daily: 42 пилоттық дүкен, EBITDA ≈ 15%, 2027 ж. соңына 300, орта мерзімде 3 000 дүкен жоспары [4]."),
        ("Нарықтың шашыраңқылығы. ", "70 000+ азық-түлік дүкені, топ-50 желіде 2 000-нан аз → сатып алу және франчайзинг арқылы шоғырландыру [9]."),
        ("Онлайн азық-түліктің өсуі. ", "e-Grocery GMV +40% (2026 ж. 3-тоқсан) [4]; Алматыда онлайн сатылым офлайнның 30%-ына жетті [9]."),
    ]),
    ("T", "Threats — қауіптер", INK, WHITE, ROSE, [
        ("Макроэкономикалық қысым. ", "ҚҚС 16% [12], инфляция 12,3% [6], нақты табыс −0,7% [17] → орташа чектің заттай көлемі мен маржа төмендейді."),
        ("Дискаунтерлер мен convenience-тің шабуылы. ", "Fix Price — 370 дүкен (+40), CU — +25, Small — +34 дүкен (2024–2025) [9], [10]."),
        ("Тұтынушылардың ауысуы. ", "41%-ы арзан брендтерге көшті [9]; онлайн агрегаторлар (Wolt, Glovo, Arbuz.kz) трафикті бөліседі."),
    ]),
]
qw, qh = 5.8, 2.52
for k, (L, title, f, c, acc, items) in enumerate(quads):
    qx = 0.8 + (k % 2) * (qw + 0.15)
    qy = 1.68 + (k // 2) * (qh + 0.12)
    box(s, qx, qy, qw, qh, fill=f, radius=0.06)
    text(s, qx + 0.15, qy + 0.02, 0.9, 0.95, L, size=50, color=acc, bold=True, italic=True)
    text(s, qx + 0.95, qy + 0.17, qw - 1.1, 0.35, title.upper(), size=10.5, color=c, bold=True, spc=120)
    paras = []
    for n, (h1, h2) in enumerate(items):
        paras.append({"runs": [(f"{L}{n + 1}. ", {"bold": True, "color": acc}), (h1, {"bold": True}), (h2, {})],
                      "after": 3})
    text(s, qx + 0.95, qy + 0.52, qw - 1.12, qh - 0.55, paras, size=11, color=c, line=0.95)
source(s, "Дереккөздер: [1]–[3] Forbes Kazakhstan; [4] Kaspi.kz 3Q 2026; [5] Forbes Kazakhstan, 30.07.2024; [6] ҰСБ; [9] Informburo (NielsenIQ, INFOLine); "
          "[10] Forbes Kazakhstan (INFOLine); [12] ҚР МКК; [17] ҰСБ деректері. S1–T3 кодтары 9-слайдтағы ұсыныстарда қолданылады.")

# ================================================================ SLIDE 6 — Product & Price
s = S[5]
header(s, 6, "МАРКЕТИНГ КЕШЕНІ 7P", "Product", "ЖӘНЕ PRICE", 3.55, caps_size=24)
nav7(s, [1, 2], "PRODUCT · PRICE")
png(s, "s6_arch.png", 0.85, 1.75, 2.3, frame_w=2.25)
png(s, "s6_circle.png", 2.35, 3.95, 1.25, frame_w=1.15)
star(s, 0.62, 1.72, 0.3)
text(s, 0.8, 5.2, 2.6, 0.25, "ЖЕКЕ САУДА МАРКАЛАРЫ (СТМ)", size=8.5, color=PINK, bold=True, spc=150)
brands = ["Все в дом", "Kunde", "Pasteroni", "Tompi", "Toibastar", "Ocean food", "Coffee Time", "Мясная лавка"]
bx, by = 0.8, 5.47
for b in brands:
    bw = 0.24 + 0.06 * len(b)
    if bx + bw > 3.45:
        bx, by = 0.8, by + 0.34
    pill(s, bx, by, bw, 0.28, b, color=BURG, line=BURG, size=8.5, margin=0.02)
    bx += bw + 0.06
# product column
text(s, 3.75, 1.5, 4.3, 0.35, [[("PRODUCT", {"bold": True, "color": PINK, "spc": 200}),
                                ("  — өнім және ассортимент саясаты", {"bold": True, "color": BURG})]], size=12)
text(s, 3.75, 1.9, 4.25, 3.4, [
    {"runs": [("Ассортимент: ", {"bold": True}), ("азық-түлік (жаңа піскен өнім, ет, сүт, нан), сусындар, тұрмыстық химия, үй тауарлары. Тереңдігі форматқа байланысты: гипермаркетте — кең әрі терең, Daily-де — күнделікті сұраныс тауарлары.", {})],
     "bullet": True, "after": 4},
    {"runs": [("Жеке өндіріс: ", {"bold": True}), ("дайын тағамдар мен аспаздық өнім [1] — «жаңа піскен өнім» санатында дискаунтерлерден ерекшелендіреді.", {})],
     "bullet": True, "after": 4},
    {"runs": [("СТМ стратегиясы: ", {"bold": True}), ("2020 ж. «Все в дом» маркасынан бастап эконом және орта сегментте 8+ бренд [1], [2].", {})],
     "bullet": True, "after": 4},
    {"runs": [("Отандық тауар: ", {"bold": True}), ("2018 ж. сатылған тауарлардың шамамен жартысы Қазақстанда өндірілген [18]; Kaspi e-Grocery ассортименті негізінен жергілікті өндіріс [4].", {})],
     "bullet": True, "after": 4},
], size=11, line=0.95)
box(s, 3.75, 5.3, 4.25, 1.67, fill=BLUSH)
text(s, 3.9, 5.35, 4.0, 1.58, [[("Талдау: ", {"bold": True, "color": PINK}),
                               ("азық-түлік бағасы +13,5% өскен жағдайда (2025) [6] СТМ — Magnum-ның ең тиімді бағалық құралы. "
                                "Бірақ СТМ үлесі ашық жарияланбайды, сондықтан оны негізгі KPI ретінде бақылау ұсынылады (9-слайд).", {})]],
     size=10, color=BURG, line=0.95, anchor=MSO_ANCHOR.MIDDLE)
# price column
text(s, 8.3, 1.5, 4.3, 0.35, [[("PRICE", {"bold": True, "color": PINK, "spc": 200}),
                               ("  — баға стратегиясы", {"bold": True, "color": BURG})]], size=12)
text(s, 8.3, 1.9, 4.25, 1.75, [
    {"runs": [("Позициясы: ", {"bold": True}), ("«отбасылық бюджетті сақтау» миссиясына негізделген қолжетімді баға көшбасшылығы [15].", {})],
     "bullet": True, "after": 4},
    {"runs": [("Тетіктері: ", {"bold": True}), ("Cash & Carry көлемдік бағалары (EDLP) + апталық акциялар мен промо-каталог (Hi-Lo); Magnum Club бонустары; серіктестік акциялар (мыс., ALSER.kz-пен «Новогодний Magnum») [19].", {})],
     "bullet": True, "after": 4},
], size=11, line=0.95)
# price ladder infographic
text(s, 8.3, 3.75, 4.2, 0.25, "БАҒА БАСПАЛДАҒЫ", size=8.5, color=PINK, bold=True, spc=150)
steps = [("Эконом", "СТМ: «Все в дом», Tompi", 0.62, ROSE, BURG), ("Орта", "ұлттық брендтер", 0.85, PINK, WHITE),
         ("Жоғары", "импорт, деликатес", 1.15, BURG, WHITE)]
for i, (a, b, hgt, f, c) in enumerate(steps):
    x = 8.3 + i * 1.43
    sp = box(s, x, 5.12 - hgt, 1.36, hgt, fill=f, radius=0.06)
    shape_text(sp, [[(a, {"bold": True, "size": 10.5})], [(b, {"size": 8.5})]], color=c, margin=0.03)
box(s, 8.3, 5.3, 4.25, 1.67, fill=BLUSH)
text(s, 8.45, 5.35, 4.0, 1.58, [[("Талдау: ", {"bold": True, "color": PINK}),
                                ("ҚҚС 16% және Fix Price (370 дүкен) қысымы кезінде EDLP + Hi-Lo гибридін сақтап, әлеуметтік маңызы бар "
                                 "тауарлар бойынша баға индексін бәсекелестерден төмен ұстау — трафикті сақтаудың шарты [10], [12].", {})]],
     size=10, color=BURG, line=0.95, anchor=MSO_ANCHOR.MIDDLE)
source(s, "Дереккөздер: [1], [2] Forbes Kazakhstan; [4] Kaspi.kz 3Q 2026; [6] ҰСБ; [10] Forbes Kazakhstan (INFOLine); [12] ҚР МКК; "
          "[15] Нархоз дәрісі; [18] Wikipedia; [19] magnum.kz. EDLP — тұрақты төмен баға; Hi-Lo — акциялық баға саясаты.")

# ================================================================ SLIDE 7 — Place & Promotion
s = S[6]
header(s, 7, "МАРКЕТИНГ КЕШЕНІ 7P", "Place", "ЖӘНЕ PROMOTION", 2.55, caps_size=24)
nav7(s, [3, 4], "PLACE · PROMOTION")
text(s, 0.8, 1.5, 5.6, 0.35, [[("PLACE", {"bold": True, "color": PINK, "spc": 200}),
                               ("  — өткізу арналары және орналасуы", {"bold": True, "color": BURG})]], size=12)
text(s, 0.8, 1.88, 5.65, 1.75, [
    {"runs": [("Офлайн желі: ", {"bold": True}), ("200+ дүкен, 14 қала — Алматы, Астана, Шымкент, Қарағанды, Өскемен, Талдықорған, Қызылорда, Петропавл және т.б. [1], [18]. 2021 ж. «Семейный» желісін (17 дүкен) сатып алу арқылы солтүстік өңірлерге кеңейді [2].", {})],
     "bullet": True, "after": 4},
    {"runs": [("Онлайн: ", {"bold": True}), ("Kaspi Magnum — Kaspi.kz суперқосымшасындағы тапсырыс және darkstore-лардан жеткізу; Magnum Daily дүкендері де осы darkstore желісінен жабдықталады [4].", {})],
     "bullet": True},
], size=10.8, line=0.95)
text(s, 0.8, 3.7, 3.9, 0.3, "Kaspi e-Grocery (Magnum) GMV, млрд ₸", size=11, color=BURG, bold=True)
bar_chart(s, 0.72, 3.95, 3.9, 2.5, ["2023", "2024", "2025"], [69, 135, 206], [ROSE, PINK, BURG], fmt='0',
          label_size=12, cat_size=10, gap=45)
text(s, 0.8, 6.45, 3.9, 0.5, [[("Белсенді тұтынушылар: ", {"bold": True}), ("0,5 → 0,9 → 1,4 млн", {})],
                              [("Дереккөз: Kaspi.kz 3Q & 9M 2026 [4]", {"italic": True, "color": GREY, "size": 7.5})]],
     size=9.5, line=0.95)
png(s, "s7_circle.png", 4.95, 3.95, 1.35, frame_w=1.3)
text(s, 4.75, 5.35, 1.75, 1.6, [[("Талдау: ", {"bold": True, "color": PINK}),
                                ("онлайн GMV 2 жылда 3 есе өсті (69 → 206 млрд ₸) — Place элементінің ең серпінді арнасы.", {})]],
     size=9.6, line=0.95)
# promotion
text(s, 6.85, 1.5, 5.7, 0.35, [[("PROMOTION", {"bold": True, "color": PINK, "spc": 200}),
                                ("  — жарнама және жылжыту", {"bold": True, "color": BURG})]], size=12)
for i, (ph, lab) in enumerate([("s7_ph1.png", "Instagram"), ("s7_ph2.png", "TikTok"), ("s7_ph3.png", "Telegram")]):
    px_ = 6.9 + i * 1.12
    png(s, ph, px_, 1.95, 0.95, pad=0.25, frame_w=0.95)
    text(s, px_ - 0.1, 3.73, 1.15, 0.25, lab, size=9, color=BURG, bold=True, align=PP_ALIGN.CENTER, spc=80)
star(s, 9.95, 1.85, 0.22)
text(s, 10.3, 1.9, 2.28, 2.1, [
    {"runs": [("Magnum Club ", {"bold": True}), ("адалдық бағдарламасы (2019), 1,4 млн+ қатысушы [2]", {})], "bullet": True, "after": 3},
    {"runs": "Апталық акциялар, промо-каталог, Instagram-дағы ұтыс ойындары [19]", "bullet": True, "after": 3},
    {"runs": "Серіктестік акциялар (ALSER.kz) [19]", "bullet": True, "after": 3},
    {"runs": "Kaspi суперқосымшасындағы көріну — 1,7 млн тұтынушы [4]", "bullet": True},
], size=9.6, line=0.93)
box(s, 6.85, 4.15, 5.7, 2.82, fill=BURG)
star(s, 12.2, 4.32, 0.2, color=ROSE)
text(s, 7.05, 4.25, 5.3, 2.65, [
    {"runs": [("Талдау", {"bold": True, "color": ROSE, "size": 12})], "after": 4},
    {"runs": [("Күшті жағы: ", {"bold": True}), ("жылжыту сауда промоушеніне (акциялар, бонустар, ұтыстар) негізделген — инфляция кезеңінде бұл трафикті ұстап тұрады.", {})],
     "after": 4},
    {"runs": [("Әлсіз жағы: ", {"bold": True}), ("онлайн тұтынушылар туралы деректер негізінен Kaspi экожүйесінде жиналады [5], ал Magnum Club-тың дербес ұсыныстары офлайнмен шектеледі; эмоционалдық бренд-коммуникация (бренд мәні, сторителлинг) әлсіз көрінеді.", {})],
     "after": 4},
    {"runs": [("Бағыт: ", {"bold": True, "color": ROSE}), ("Magnum Club ID-ін Kaspi Magnum-мен біріктіру және деректерге негізделген дербес маркетинг (9-слайд, 2-ұсыныс).", {})]},
], size=11, color=WHITE, line=0.97)
source(s, "Дереккөздер: [1], [2] Forbes Kazakhstan; [4] Kaspi.kz 3Q & 9M 2026; [5] Forbes Kazakhstan, 30.07.2024; [18] Wikipedia; "
          "[19] magnum.kz (ресми әлеуметтік желілер мен акциялар). Фото: CC0.")

# ================================================================ SLIDE 8 — People & Process
s = S[7]
header(s, 8, "МАРКЕТИНГ КЕШЕНІ 7P", "People", "ЖӘНЕ PROCESS", 2.85, caps_size=24)
nav7(s, [5, 6], "PEOPLE · PROCESS")
png(s, "s8_arch.png", 0.85, 1.6, 2.0, frame_w=1.95)
text(s, 3.1, 1.5, 3.5, 0.35, [[("PEOPLE", {"bold": True, "color": PINK, "spc": 200}),
                               ("  — персонал", {"bold": True, "color": BURG})]], size=12)
text(s, 3.1, 1.88, 3.45, 2.75, [
    {"runs": "Кассирлер, сатушы-кеңесшілер, жаңа піскен өнім бөлімдерінің аспазшылары мен наубайшылары, логистика мен darkstore қызметкерлері — қызмет сапасының негізгі тасымалдаушылары.",
     "after": 4},
    {"runs": [("Тұтынушымен байланыс: ", {"bold": True}), ("Magnum Club, сайттағы онлайн-чат, әлеуметтік желілер [19].", {})],
     "bullet": True, "after": 3},
    {"runs": [("Тәуекел: ", {"bold": True, "color": PINK}), ("персонал азайғанда касса кезегі мен сөре толықтығы нашарлауы мүмкін → NPS және күту уақыты KPI-ын бақылау қажет.", {})],
     "bullet": True},
], size=10.6, line=0.95)
text(s, 0.8, 4.68, 5.7, 0.3, "Қызметкерлер саны, адам (Forbes рейтинг жылы)", size=11, color=BURG, bold=True)
bar_chart(s, 0.72, 4.92, 3.75, 2.05, ["2021", "2022", "2023", "2024", "2025"], [11500, 12466, 13509, 10000, 9599],
          [ROSE, ROSE, BURG, PINK, PINK], fmt='0', label_size=9.5, cat_size=9.5, gap=45,
          labels=['11 500', '12 466', '13 509', '10 000', '9 599'])
text(s, 4.6, 5.0, 1.95, 1.95, [[("−29%", {"bold": True, "color": PINK, "size": 24})],
                               [("2023 → 2025 ж. персонал қысқарды, ал дүкендер саны 200+ деңгейінде сақталды → "
                                 "автоматтандыру мен онлайн арна үлесі өсті [1].", {"size": 9.5})]], line=0.95)
# process
text(s, 6.85, 1.5, 5.7, 0.35, [[("PROCESS", {"bold": True, "color": PINK, "spc": 200}),
                                ("  — қызмет көрсету және сатып алу процесі", {"bold": True, "color": BURG})]], size=12)


def flow(slide, y, title, steps, fill, color):
    text(slide, 6.85, y, 5.7, 0.26, title, size=9, color=PINK, bold=True, spc=150)
    n = len(steps)
    w = 5.7 / n
    for i, st in enumerate(steps):
        sp = box(slide, 6.85 + i * w, y + 0.28, w - 0.04, 0.72, fill=fill if i % 2 == 0 else ROSE,
                 shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
        sp.adjustments[0] = 0.22
        shape_text(sp, st, size=8.6, color=color if i % 2 == 0 else BURG, bold=True, margin=0.02)


flow(s, 1.9, "ОФЛАЙН: ДҮКЕНДЕГІ КЛИЕНТ ЖОЛЫ",
     ["Кіру, навигация", "Таңдау: жаңа піскен өнім, СТМ", "Касса, төлем", "Magnum Club бонусы", "Кері байланыс"], BURG,
     WHITE)
flow(s, 3.05, "ОНЛАЙН: KASPI MAGNUM",
     ["Kaspi-де тапсырыс", "Darkstore-да жинау", "Курьерлік жеткізу", "Бағалау, қайта тапсырыс"], PINK, WHITE)
text(s, 6.85, 4.2, 2.75, 1.0, [[("20 000+", {"bold": True, "color": PINK, "size": 22})],
                               [("онлайн тапсырыс тәулігіне (Magnum–Kaspi, 2025) [9]", {"size": 9.3})]], line=0.92)
text(s, 9.8, 4.2, 2.75, 1.0, [[("30%", {"bold": True, "color": PINK, "size": 22})],
                              [("Алматыда онлайн азық-түлік сатылымының офлайнға қатынасы [9]", {"size": 9.3})]], line=0.92)
box(s, 6.85, 5.28, 5.7, 1.69, fill=BLUSH)
text(s, 7.0, 5.32, 5.45, 1.62, [
    {"runs": [("Талдау: ", {"bold": True, "color": PINK}),
              ("Process-тің күшті жағы — онлайн мен офлайн бір логистикаға сүйенеді (darkstore → жеткізу → Magnum Daily) [4]. "
               "Cash & Carry форматы B2B клиенттерге (HoReCa, шағын дүкендер) көлемдік сатып алу процесін ұсынады. "
               "Даму резерві — Magnum Club пен Kaspi Magnum профильдерін біріктіріп, клиент жолын үздіксіз ету.", {})]},
], size=10.6, color=BURG, line=0.95, anchor=MSO_ANCHOR.MIDDLE)
source(s, "Дереккөздер: [1] Forbes Kazakhstan, 2021–2025 рейтингтері; [4] Kaspi.kz 3Q 2026; [9] Informburo, 17.10.2025 (INFOLine, NielsenIQ); "
          "[19] magnum.kz. Фото: CC0.")

# ================================================================ SLIDE 9 — Physical evidence + recommendations
s = S[8]
header(s, 9, "7P  ·  СТРАТЕГИЯЛЫҚ ҰСЫНЫСТАР", "Physical", "EVIDENCE ЖӘНЕ ҰСЫНЫСТАР", 3.55, caps_size=22)
nav7(s, [7], "PHYSICAL EVIDENCE")
png(s, "s9_arch.png", 0.85, 1.62, 2.2, frame_w=2.1)
star(s, 2.75, 1.55, 0.3)
text(s, 0.8, 4.68, 2.85, 2.3, [
    {"runs": [("PHYSICAL EVIDENCE", {"bold": True, "color": PINK, "spc": 150, "size": 10})], "after": 2},
    {"runs": "Фирмалық қызғылт түс (#F50F64) пен ақ фондағы бірізді визуалды сәйкестік [19]; форматқа сай навигация, жаңа піскен өнім мен аспаздық аймақтары; чек, бонус картасы, пакет, Kaspi-дегі дүкен беті.",
     "after": 3},
    {"runs": [("Тәуекел: ", {"bold": True, "color": PINK}), ("Kaspi серіктестері басқаратын Magnum Daily дүкендерінде бренд стандартын бақылау [4].", {})]},
], size=10, line=0.95)
recs = [
    ("01", "Баға көшбасшылығын СТМ арқылы қорғау", "W1 · T1 · T2  |  PEST: P, E", BLUSH, INK, PINK,
     "Инфляция 12,3% және ҚҚС 16% кезінде тұтынушылардың 41%-ы арзан брендтерге көшті, Fix Price 370 дүкенге жетті; Magnum түсімі −5,6% (2024).",
     "«Magnum эконом» СТМ желісін әлеуметтік маңызы бар 150–200 тауармен кеңейту; жеткізушілермен ұзақ мерзімді келісімшарт; бәсекелестермен апта сайынғы баға индексі мониторингі.",
     "Бағаға сезімтал отбасыларды ұстап қалу, маржаны сақтай отырып заттай сатылымды қалпына келтіру.",
     "СТМ-ның тауар айналымындағы үлесі, %; баға индексі (≤ 100); заттай сатылым динамикасы; сатып алу жиілігі."),
    ("02", "Omni-channel: Magnum Club + Kaspi бірыңғай профилі", "W3 · S3 · O3  |  PEST: T", BURG, WHITE, ROSE,
     "e-Grocery GMV 206 млрд ₸, бірақ онлайн бизнестің 90,01%-ы Kaspi-ге тиесілі — Magnum клиент деректеріне толық қол жеткізбейді.",
     "Magnum Club ID-ін Kaspi Magnum-мен байланыстыру; 200+ дүкенде click & collect (онлайн тапсырыс — дүкеннен алу); бірлескен дербес ұсыныстар.",
     "Офлайн мен онлайн клиенттердің бірыңғай базасы, клиенттің өмірлік құндылығы (CLV) мен дүкен трафигінің өсуі.",
     "Омниарналы клиенттер үлесі; CLV; click & collect үлесі; Magnum Club белсенді мүшелері."),
    ("03", "Үй жанындағы форматта «жаңа піскен өнім» арқылы ерекшелену", "O1 · O2 · S2 · T2  |  PEST: S", BLUSH, INK, PINK,
     "Үй жанындағы нарық ≈ 9 млрд $; 100–300 м² форматы жылына +16%; CU, Small, Fix Price белсенді ашылуда.",
     "Magnum Daily / Express дүкендеріне жеке өндірістің дайын тағамдары мен нан өнімдерін енгізу; Kaspi серіктестері үшін бірыңғай бренд стандарты және «құпия сатып алушы» аудиті.",
     "Дискаунтерлерден сапа арқылы ерекшелену; орташа чек пен сатып алу жиілігінің өсуі; біртұтас бренд тәжірибесі.",
     "1 м² сатылым; чектегі дайын тағам үлесі; NPS; дүкеннің өтелу мерзімі (≤ 18 ай [4])."),
]
cw_, gap_ = 2.81, 0.1
for k, (num, title, tag, f, c, acc, prob, sol, res, kpi) in enumerate(recs):
    x = 3.85 + k * (cw_ + gap_)
    box(s, x, 1.5, cw_, 5.47, fill=f, radius=0.05)
    text(s, x + 0.15, 1.48, 0.9, 0.62, num, size=30, color=acc, bold=True, italic=True)
    text(s, x + 0.85, 1.6, cw_ - 0.98, 0.62, title, size=10.5, color=c, bold=True, line=0.92,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.15, 2.22, cw_ - 0.3, 0.22, tag, size=7.8, color=acc, bold=True, spc=60)
    paras = []
    for lab, body in (("МӘСЕЛЕ", prob), ("ШЕШІМ", sol), ("НӘТИЖЕ", res), ("KPI", kpi)):
        paras.append({"runs": [(lab, {"bold": True, "color": acc, "size": 8, "spc": 150})], "after": 0})
        paras.append({"runs": body, "after": 4})
    text(s, x + 0.15, 2.5, cw_ - 0.28, 4.45, paras, size=10.7, color=c, line=0.95)
source(s, "Ұсыныстар SWOT (5-слайд) және PEST (4-слайд) нәтижелерінен туындайды. Дереккөздер: [4] Kaspi.kz 3Q 2026; [9] Informburo; [10] Forbes Kazakhstan (INFOLine); "
          "[19] magnum.kz.")

# ================================================================ SLIDE 10 — Conclusion & references
s = S[9]
text(s, 0.7, 0.45, 3.0, 0.3, "10  —  ҚОРЫТЫНДЫ", size=10, color=WHITE, bold=True, spc=200)
text(s, 0.62, 0.66, 3.0, 0.9, "Қорытынды", size=33, color=WHITE, bold=True, italic=True)
text(s, 0.7, 1.45, 2.9, 0.7, "ЖӘНЕ ПАЙДАЛАНЫЛҒАН ӘДЕБИЕТТЕР", size=13, color=WHITE, bold=True, spc=60, line=0.95)
png(s, "s10_circle.png", 1.4, 2.45, 1.25, pad=0.35, frame_w=1.25)
star(s, 2.75, 2.35, 0.32, color=WHITE)
star(s, 3.05, 2.2, 0.16, color=WHITE)
box(s, 3.6, 0.42, 9.0, 6.64, fill=WHITE, radius=0.035)
text(s, 3.85, 0.58, 4.5, 0.3, "НЕГІЗГІ ТҰЖЫРЫМДАР", size=9, color=PINK, bold=True, spc=250)
concl = [
    ("Көшбасшы, бірақ трансформация кезеңінде. ", "Magnum — 453,1 млрд ₸ түсім, 200+ дүкен, 14 қала; алайда 2024 ж. түсім −5,6%, персонал −29% — компания экспансиядан тиімділікке көшуде."),
    ("7P: ", "Product пен Price (СТМ, Cash & Carry, Magnum Club) — ең дамыған элементтер; Place онлайн арна есебінен серпінді (GMV 2023–2025 ж. ×3); People, Process және Physical Evidence — стандарт пен бақылауды қажет етеді."),
    ("PEST: ", "инфляция 12,3%, ҚҚС 16% және нақты табыстың −0,7%-ға төмендеуі — қысқа мерзімді қауіп; әлеуметтік (convenience) және технологиялық (онлайн) факторлар — өсу мүмкіндігі."),
    ("SWOT: ", "SO-стратегия — масштаб пен Kaspi серіктестігін ≈ 9 млрд $ үй жанындағы нарықта пайдалану; WT-стратегия — СТМ мен баға индексі арқылы бағалық позицияны қорғау."),
]
paras = []
for n, (a, b) in enumerate(concl):
    paras.append({"runs": [(f"{n + 1}.  ", {"bold": True, "color": PINK}), (a, {"bold": True, "color": BURG}), (b, {})],
                  "after": 5})
text(s, 3.85, 0.92, 4.55, 4.3, paras, size=11.4, line=0.97)
for k, (big, small) in enumerate([("−5,6%", "түсім динамикасы, 2024"), ("×3", "онлайн GMV, 2023–2025"),
                                   ("≈ 9 млрд $", "үй жанындағы нарық")]):
    tx = 3.85 + k * 1.53
    box(s, tx, 4.25, 1.45, 0.88, fill=BLUSH)
    text(s, tx + 0.08, 4.28, 1.3, 0.45, big, size=17, color=PINK, bold=True, align=PP_ALIGN.CENTER)
    text(s, tx + 0.05, 4.7, 1.35, 0.4, small, size=8.5, color=BURG, align=PP_ALIGN.CENTER, line=0.9)
box(s, 3.85, 5.3, 4.55, 1.58, fill=BURG)
text(s, 4.0, 5.34, 4.3, 1.5, [[("Жалпы баға: ", {"bold": True, "color": ROSE}),
                                ("Magnum-ның маркетингтік мүмкіндіктері жоғары. Ұсынылған үш шара (СТМ, omni-channel, Daily форматындағы "
                                 "дифференциация) іске асса, компания 2026–2027 жж. нарықтағы көшбасшылығын сақтап, түсім динамикасын "
                                 "қалпына келтіре алады.", {})]], size=10.8, color=WHITE, line=0.95, anchor=MSO_ANCHOR.MIDDLE)
text(s, 8.65, 0.58, 3.8, 0.3, "ПАЙДАЛАНЫЛҒАН ӘДЕБИЕТТЕР", size=9, color=PINK, bold=True, spc=250)
refs = [
    "Forbes Kazakhstan. 75 крупнейших частных компаний Казахстана — 2025 // forbes.kz, 08.12.2025.",
    "Forbes Kazakhstan. ТОО «Magnum Cash&Carry»: рейтинг карточкасы 2016–2025 // forbes.kz/ranking/object/847.",
    "Forbes Kazakhstan. Magnum уходит из Узбекистана // forbes.kz, 19.06.2025.",
    "Kaspi.kz. 3Q & 9M 2026 Financial Results // ir.kaspi.kz, 2026.",
    "Forbes Kazakhstan. Как «Kaspi Магазин» купил доли в Magnum E-com и «Колёсах» // forbes.kz, 30.07.2024.",
    "ҚР СЖРА Ұлттық статистика бюросы. Инфляция в Республике Казахстан (декабрь 2025 г.) // stat.gov.kz, 05.01.2026.",
    "Kursiv Media. Розничная торговля в Казахстане по итогам 2025 года // kz.kursiv.media, 13.01.2026.",
    "Profit.kz. Продажи 2024-го: ритейл превысил 22 триллиона тенге // profit.kz, 2025.",
    "Informburo.kz. Какие ретейлеры самые популярные и на чём пытаются экономить казахстанцы // 17.10.2025.",
    "Forbes Kazakhstan. Топ-7 самых быстрорастущих ретейлеров Казахстана в 2025 году // 28.10.2025.",
    "New Retail. В INFOLine назвали Топ-10 розничных сетей Казахстана // new-retail.ru, 27.03.2025.",
    "ҚР ҚМ Мемлекеттік кірістер комитеті. Жаңа Салық кодексіндегі ҚҚС өзгерістері // gov.kz, 2025.",
    "NUR.KZ. Снижение НДС обсуждают в Казахстане // nur.kz, 2026.",
    "Halyk Finance. Инфляция в Казахстане: сентябрь 2026 // halykfinance.kz, 2026.",
    "Нархоз университеті. «Маркетингтегі стратегиялық жоспарлау» дәрісі (Magnum миссиясы).",
    "ҚР Ұлттық Банкі. Базалық мөлшерлеме туралы шешім (18%), 2025 ж. қазан // nationalbank.kz.",
    "ҰСБ деректері: Реальные доходы жителей Казахстана в 2025 г. снизились // fomag.ru, 2026.",
    "Wikipedia. Magnum Cash & Carry // en.wikipedia.org (қаралған күні: 27.11.2026).",
    "Magnum Cash & Carry ресми сайты // magnum.kz (қаралған күні: 27.11.2026).",
    "DigitalBusiness.kz. Magnum, Small, Galmart: кто владеет главными супермаркетами Казахстана // 10.09.2026.",
]
rp = [{"runs": [(f"[{i + 1}] ", {"bold": True, "color": PINK}), (r, {})], "after": 2} for i, r in enumerate(refs)]
text(s, 8.65, 0.88, 3.8, 5.75, rp, size=7.9, line=0.95)
text(s, 8.65, 6.62, 3.8, 0.35, "Фотосуреттер: Openverse / Wikimedia Commons / Flickr, CC0 және Public Domain лицензиялары.",
     size=7, color=GREY, italic=True, line=0.93)

for s in S:
    for sh in s.shapes:
        if sh.is_placeholder and sh.has_text_frame:
            for fld in sh._element.iter(qn("a:fld")):
                rPr = fld.find(qn("a:rPr"))
                if rPr is None:
                    rPr = etree.SubElement(fld, qn("a:rPr"))
                    fld.insert(0, rPr)
                for tag in ("a:latin", "a:cs"):
                    el = rPr.find(qn(tag))
                    if el is None:
                        el = etree.SubElement(rPr, qn(tag))
                    el.set("typeface", FONT)
prs.save(OUT)
print("saved", OUT)
