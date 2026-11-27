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


