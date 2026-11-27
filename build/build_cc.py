"""Coca-Cola marketing analysis deck — Narxoz template, red/white, Times New Roman."""
import os, sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cc_helpers.py")).read())

CC = os.path.join(W, "cc")
A = os.path.join(W, "assets_cc")
os.makedirs(A, exist_ok=True)
RED = RGBColor(0xF4, 0x00, 0x09)
DARK = RGBColor(0x1E, 0x1E, 0x20)
SOFT = RGBColor(0xFD, 0xE8, 0xE9)
LGREY = RGBColor(0xF4, 0xF4, 0xF5)
MGREY = RGBColor(0xC8, 0xC8, 0xCC)
PINK, BURG, BLUSH, ROSE = RED, DARK, SOFT, RGBColor(0xFF, 0xB3, 0xB7)
INK = DARK
DPI = 200


# ------------------------------------------------------------------ raster helpers
def _load(name, sat=1.0):
    im = Image.open(os.path.join(CC, name)).convert("RGB")
    if sat != 1.0:
        im = ImageEnhance.Color(im).enhance(sat)
    return im


def polaroid(name, w_in, h_in, angle, out, focus=(0.5, 0.5), border=0.09, bottom=0.3):
    w, h = int(w_in * DPI), int(h_in * DPI)
    b, bb = int(border * DPI), int(bottom * DPI)
    ph = ImageOps.fit(_load(name), (w, h), centering=focus)
    card = Image.new("RGBA", (w + 2 * b, h + b + bb), (255, 255, 255, 255))
    card.paste(ph, (b, b))
    pad = int(0.35 * DPI)
    can = Image.new("RGBA", (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", can.size, 0)
    ImageDraw.Draw(sh).rectangle([pad + 10, pad + 22, pad + card.width + 10, pad + card.height + 22], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    blk = Image.new("RGBA", can.size, (40, 0, 0, 0))
    blk.putalpha(sh)
    can = Image.alpha_composite(can, blk)
    can.alpha_composite(card, (pad, pad))
    can = can.rotate(angle, resample=Image.BICUBIC, expand=True)
    p = os.path.join(A, out)
    can.save(p)
    return p


def rphoto(name, w_in, h_in, out, rad=0.2, focus=(0.5, 0.5)):
    w, h = int(w_in * DPI), int(h_in * DPI)
    ph = ImageOps.fit(_load(name), (w, h), centering=focus).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], int(rad * DPI), fill=255)
    ph.putalpha(m)
    p = os.path.join(A, out)
    ph.save(p)
    return p


def circle(name, d_in, out, focus=(0.5, 0.5), ring=(255, 255, 255), glow=(244, 0, 9)):
    d = int(d_in * DPI)
    pad = int(0.3 * DPI)
    ph = ImageOps.fit(_load(name), (d, d), centering=focus).convert("RGBA")
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    ph.putalpha(m)
    can = Image.new("RGBA", (d + 2 * pad, d + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("L", can.size, 0)
        ImageDraw.Draw(g).ellipse([pad, pad + 12, pad + d, pad + d + 12], fill=170)
        g = g.filter(ImageFilter.GaussianBlur(30))
        gl = Image.new("RGBA", can.size, glow + (0,))
        gl.putalpha(g)
        can = Image.alpha_composite(can, gl)
    r = 14
    ImageDraw.Draw(can).ellipse([pad - r, pad - r, pad + d + r, pad + d + r], fill=ring + (255,))
    can.alpha_composite(ph, (pad, pad))
    p = os.path.join(A, out)
    can.save(p)
    return p


def bubbles(w_in, h_in, n, out, color=(255, 255, 255), seed=1, rmax=0.22):
    random.seed(seed)
    w, h = int(w_in * DPI), int(h_in * DPI)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(n):
        r = int(random.uniform(0.03, rmax) * DPI * (random.random() ** 1.6 + 0.25))
        x, y = random.randint(r, w - r), random.randint(r, h - r)
        a = random.randint(90, 200)
        d.ellipse([x - r, y - r, x + r, y + r], outline=color + (a,), width=max(3, r // 7))
        hr = max(2, r // 4)
        d.ellipse([x - r // 2 - hr, y - r // 2 - hr, x - r // 2 + hr, y - r // 2 + hr], fill=color + (a,))
    p = os.path.join(A, out)
    im.save(p)
    return p


def wave_panel(w_in, h_in, out, flip=False):
    """Red rounded panel with flowing white wave lines (generic, decorative)."""
    w, h = int(w_in * DPI), int(h_in * DPI)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], int(0.3 * DPI), fill=255)
    base = Image.new("RGBA", (w, h), (244, 0, 9, 255))
    # subtle vertical gradient
    grad = Image.linear_gradient("L").resize((w, h)).point(lambda v: int(v * 0.35))
    dark = Image.new("RGBA", (w, h), (150, 0, 10, 255))
    base = Image.composite(dark, base, grad)
    d = ImageDraw.Draw(base)
    import math
    for k, (amp, off, wd, al) in enumerate([(0.04, 0.86, 22, 255), (0.035, 0.91, 9, 200), (0.05, 0.81, 5, 150)]):
        pts = []
        for i in range(0, w + 1, 6):
            t = i / w
            y = h * (off + amp * math.sin(2 * math.pi * (t * 0.9 + 0.15 * k)) - 0.06 * t)
            pts.append((i, y))
        d.line(pts, fill=(255, 255, 255, al), width=wd, joint="curve")
    base.putalpha(m)
    if flip:
        base = base.transpose(Image.FLIP_LEFT_RIGHT)
    p = os.path.join(A, out)
    base.save(p)
    return p


def add(slide, path, x, y, w=None, h=None, name=None):
    kw = {}
    if w:
        kw["width"] = I(w)
    if h:
        kw["height"] = I(h)
    p = slide.shapes.add_picture(path, I(x), I(y), **kw)
    if name:
        p.name = name
    return p


def link_run(p, t, url, size, color=RED):
    r = p.add_run()
    r.text = t
    _font(r, size, color)
    r.hyperlink.address = url
    r.font.underline = True
    return r


def title(s, num, label, t, size=28, w=11.6):
    text(s, 0.8, 0.28, 8, 0.3, [[(f"{num:02d}", {"bold": True, "color": RED}), ("   " + label, {"color": GREY})]],
         size=10, spc=250)
    text(s, 0.78, 0.52, w, 0.9, t, size=size, bold=True, color=DARK, spc=20, line=0.9)


def src(s, t):
    text(s, 0.8, 7.05, 8.9, 0.36, t, size=8, color=GREY, italic=True, line=0.95)


def numdot(s, x, y, n, d=0.42, fill=RED, size=13):
    c = box(s, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    shape_text(c, str(n), size=size, color=WHITE, bold=True, margin=0)
    return c


for s_ in S:
    for sh in list(s_.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip() in ("", ".") and not sh.is_placeholder:
            kill(sh)

# ------------------------------------------------------------------ assets
P = {}
P["t1"] = polaroid("coca_cola_fridge_0.jpg", 2.3, 2.6, 7, "t1.png", focus=(0.5, 0.5))
P["t2"] = polaroid("coca-cola_truck_1.jpg", 2.6, 1.75, -6, "t2.png")
P["t3"] = polaroid("coca_cola_glass_bott_3.jpg", 1.9, 1.9, -2, "t3.png")
P["bub_w"] = bubbles(3.2, 4.5, 26, "bub_w.png", seed=3)
P["bub_r"] = bubbles(2.4, 2.0, 16, "bub_r.png", color=(244, 0, 9), seed=7, rmax=0.16)
P["bub_r2"] = bubbles(2.0, 2.6, 14, "bub_r2.png", color=(244, 0, 9), seed=11, rmax=0.15)
P["wave"] = wave_panel(3.6, 5.3, "wave.png")
P["wave2"] = wave_panel(4.0, 2.2, "wave2.png", flip=True)
P["crate"] = rphoto("coca_cola_glass_bott_4.jpg", 3.15, 2.45, "crate.png")
P["share"] = circle("coca_cola_glass_bott_3.jpg", 1.85, "share.png")
P["six"] = rphoto("coca_cola_glass_bott_0.jpg", 2.9, 2.0, "six.png")
P["truck"] = circle("coca-cola_truck_2.jpg", 1.45, "truck.png", focus=(0.45, 0.5))
P["pepsi"] = rphoto("soft_drinks_shelf_0.jpg", 2.6, 1.55, "pepsi.png")
P["ice"] = circle("friends_drinking_sod_2.jpg", 1.25, "ice.png")
P["share2"] = polaroid("coca_cola_glass_bott_3.jpg", 2.1, 1.55, 4, "share2.png", focus=(0.5, 0.45))
P["recycle"] = circle("recycling_plastic_bo_3.jpg", 1.5, "recycle.png", focus=(0.5, 0.45))
P["xmas"] = circle("coca-cola_truck_1.jpg", 1.4, "xmas.png", ring=(255, 255, 255), glow=None)

# ================================================================== 1. TITLE
s = S[0]
for sh in list(s.shapes):
    if sh.is_placeholder:
        kill(sh)
add(s, P["bub_w"], 6.7, 0.2, w=3.2)
text(s, 2.85, 0.6, 5.8, 0.3, "МАРКЕТИНГ НЕГІЗДЕРІ  ·  ОҚУ ЖОБАСЫ", size=11, color=WHITE, spc=300)
text(s, 2.75, 0.85, 6.0, 1.3, "Coca-Cola", size=80, color=WHITE, bold=True, italic=True)
text(s, 2.85, 2.25, 5.9, 1.55, "КОМПАНИЯСЫНЫҢ МАРКЕТИНГТІК ЖОСПАРЫ ЖӘНЕ МАРКЕТИНГТІК МҮМКІНДІКТЕРІН ТАЛДАУ",
     size=24, color=WHITE, bold=True, spc=30, line=0.95)
text(s, 2.85, 3.85, 5.9, 0.45, "4P · жағдайлық талдау · PEST · SWOT · ұсыныстар", size=17, color=WHITE, italic=True)
pill(s, 3.6, 4.55, 4.7, 0.44, [[("Пәні:  ", {"bold": True}), ("Маркетинг негіздері", {})]], size=13)
pill(s, 3.6, 5.1, 4.7, 0.44, [[("Орындаған:  ", {"bold": True}), ("Жарылқады Айша Әсетқызы", {})]], size=13)
pill(s, 3.6, 5.65, 4.7, 0.44, [[("Қабылдаған:  ", {"bold": True}), ("Нурахова Ботагөз", {})]], size=13)
text(s, 3.6, 6.35, 4.7, 0.3, "Нархоз университеті  ·  2026 жыл", size=12, color=WHITE, spc=120)
add(s, P["t1"], 9.55, 1.6, w=3.1)
add(s, P["t2"], 8.15, 3.95, w=3.25)
add(s, P["t3"], 10.65, 4.45, w=2.35)

# ================================================================== 2. COMPANY
s = S[1]
title(s, 2, "КОМПАНИЯ ПРОФИЛІ", "COCA-COLA КОМПАНИЯСЫНА ЖАЛПЫ СИПАТТАМА")
add(s, P["crate"], 0.8, 1.55, w=3.15)
st = box(s, 2.95, 3.55, 1.25, 1.25, fill=RED, shape=MSO_SHAPE.OVAL)
shape_text(st, [[("1886", {"bold": True, "size": 20})], [("Атланта, АҚШ", {"size": 9})]], color=WHITE, margin=0)
text(s, 0.8, 4.15, 2.1, 0.6, "Негізі қаланған жыл мен қала →", size=10, color=GREY, italic=True, line=0.95)
text(s, 0.8, 4.9, 3.4, 2.1, [
    {"runs": [("The Coca-Cola Company ", {"bold": True}), ("— алкогольсіз сусындар өндіру және өткізу саласындағы әлемдік компания; 200-ден астам елде жұмыс істейді [1].", {})], "after": 4},
    {"runs": "Газдалған сусындармен қатар су, шырын, спорттық және энергетикалық сусындар, шай шығарады."},
], size=12.5, line=0.95)
text(s, 4.45, 1.5, 4.2, 2.3, [
    {"runs": [("Басты ерекшелігі", {"bold": True, "color": RED, "size": 14})], "after": 4},
    {"runs": "Компания тек өнім сатумен шектелмейді: тұтынушылардың эмоциясына, өмір салтына және брендке деген сеніміне әсер етеді.", "after": 5},
    {"runs": "Маркетингте қуаныш, достық, отбасылық қарым-қатынас және ортақ мерекелер құндылықтарын алға тартады."},
], size=13.5, line=0.97)
box(s, 4.45, 4.0, 4.2, 2.95, fill=DARK, radius=0.06)
add(s, P["bub_r"], 6.9, 1.25, w=1.7)
text(s, 4.65, 4.12, 3.8, 2.8, [
    {"runs": [("Талдау", {"bold": True, "color": ROSE, "size": 14})], "after": 5},
    {"runs": "Қазақстандағы кең өндірістік және дистрибуциялық желі Coca-Cola-ға өнімді тұтынушыға жақын орналастыруға мүмкіндік береді.", "after": 5},
    {"runs": "Бұл — компанияның нарықтағы бәсекелік артықшылықтарының бірі: 3 зауыттың қуаты жылына 1 млрд литрден асады [4]."},
], size=13, color=WHITE, line=0.97)
text(s, 8.95, 1.5, 3.7, 0.3, "ҚАЗАҚСТАН НАРЫҒЫНДАҒЫ ҚЫЗМЕТІ", size=10, color=RED, bold=True, spc=200)
kz = [("1994", "Coca-Cola өнімдерін Қазақстанда өндіру және тарату басталды [4]"),
      ("2008", "Coca-Cola İçecek (CCI) Қазақстандағы қызметін жүргізеді [2]"),
      ("3", "өндірістік зауыт: Алматы облысы, Астана, Шымкент [4]"),
      ("900+", "қызметкер [2]"),
      ("57 000+", "сауда нүктесіне таратылады [2]"),
      ("19 млн+", "тұтынушыны қамтитын желі [2]")]
for i, (a, b) in enumerate(kz):
    y = 1.85 + i * 0.85
    box(s, 8.95, y, 3.65, 0.76, fill=SOFT if i % 2 == 0 else LGREY, radius=0.12)
    text(s, 9.08, y, 1.3, 0.76, a, size=19, color=RED, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 10.35, y, 2.2, 0.76, b, size=10.5, line=0.92, anchor=MSO_ANCHOR.MIDDLE)
src(s, "[1] The Coca-Cola Company, Form 10-K 2025; [2] Coca-Cola İçecek — Kazakhstan; [4] ҚР Ауыл шаруашылығы министрлігі, 25.06.2025. "
       "Фото: basheertome / Flickr, CC BY.")

# ================================================================== 3. MARKETING PLAN
s = S[2]
title(s, 3, "МАРКЕТИНГ ЖОСПАРЫ", "МАРКЕТИНГТІК ЖОСПАРЫ: МАҚСАТЫ, МІНДЕТТЕРІ ЖӘНЕ НАРЫҚТЫҚ ОРТА", size=26)
box(s, 0.8, 1.5, 4.1, 1.95, fill=RED, radius=0.08)
text(s, 1.0, 1.58, 3.7, 1.82, [
    {"runs": [("МАҚСАТЫ", {"bold": True, "spc": 250, "size": 10})], "after": 3},
    {"runs": "Тұтынушылардың брендке адалдығын сақтау, бәсекелік позицияны нығайту және ассортиментті өзгеретін сұранысқа бейімдеу."},
], size=13.5, color=WHITE, line=0.97)
text(s, 0.8, 3.62, 4.1, 0.3, "МАРКЕТИНГТІК МІНДЕТТЕР", size=10, color=RED, bold=True, spc=200)
tasks = ["Бренд танымалдылығы мен сенімді арттыру", "Әр жас пен табыс деңгейіне өнім ұсыну",
         "Дәстүрлі және цифрлық жарнамамен жаңа тұтынушы тарту", "Сауда нүктелерінде қолжетімділікті қамтамасыз ету",
         "Қантсыз және аз қантты өнімдер үлесін дамыту", "Қаптама мен өндірістің экологиялық тиімділігі"]
for i, t_ in enumerate(tasks):
    x = 0.8 + (i % 2) * 2.08
    y = 3.95 + (i // 2) * 0.98
    box(s, x, y, 2.0, 0.9, fill=LGREY, radius=0.1)
    numdot(s, x + 0.08, y + 0.08, i + 1, d=0.34, size=11)
    text(s, x + 0.48, y + 0.06, 1.47, 0.8, t_, size=10.5, line=0.92, anchor=MSO_ANCHOR.MIDDLE)
text(s, 5.2, 1.5, 3.9, 0.3, "МАҚСАТТЫ АУДИТОРИЯ", size=10, color=RED, bold=True, spc=200)
aud = [("Жастар", "жаңа формат, трендтер, әлеуметтік желідегі жарнама"),
       ("Отбасылар", "мерекелер мен күнделікті тұтынуға арналған сусындар"),
       ("Ересек тұтынушылар", "брендке үйренген; сапа мен қолжетімділікке мән береді"),
       ("Белсенді өмір салты", "су, қантсыз және балама сусындар")]
for i, (a, b) in enumerate(aud):
    y = 1.85 + i * 0.95
    c = box(s, 5.2, y + 0.05, 0.62, 0.62, fill=DARK if i % 2 else RED, shape=MSO_SHAPE.OVAL)
    shape_text(c, ["Ж", "О", "Е", "Б"][i], size=17, color=WHITE, bold=True, margin=0)
    text(s, 5.95, y, 3.1, 0.9, [[(a, {"bold": True, "size": 13.5})], [(b, {})]], size=11.5, line=0.93)
box(s, 5.2, 5.75, 3.9, 1.2, fill=SOFT, radius=0.1)
text(s, 5.35, 5.78, 3.65, 1.15, [[("Позициялау: ", {"bold": True, "color": RED}),
                                 ("Coca-Cola — тек сусын өндіруші емес, адамдарды біріктіретін, жағымды эмоциямен байланысты бренд.", {})]],
     size=12, line=0.95, anchor=MSO_ANCHOR.MIDDLE)
add(s, P["share"], 9.55, 1.35, w=2.75)
text(s, 9.45, 3.65, 3.15, 0.45, "«Share a Coke» — есіммен жекелендірілген бөтелкелер", size=9.5, color=GREY, italic=True,
     align=PP_ALIGN.CENTER, line=0.93)
box(s, 9.45, 4.2, 3.15, 2.75, fill=DARK, radius=0.07)
text(s, 9.62, 4.28, 2.85, 2.6, [
    {"runs": [("Талдау", {"bold": True, "color": ROSE, "size": 14})], "after": 4},
    {"runs": "Жоспардың ерекшелігі — өнімнің функционалдық қасиеті мен эмоционалдық құндылығын қатар ұсыну.", "after": 4},
    {"runs": "Денсаулыққа бағытталған тұтыну үрдісі ассортиментті әртараптандыруды талап етеді."},
], size=12, color=WHITE, line=0.95)
src(s, "Дереккөз: The Coca-Cola Company ресми материалдары [1], [6]; автордың талдауы. Фото: davispuh / Flickr, CC BY.")

# ================================================================== 4. 4P
s = S[3]
title(s, 4, "МАРКЕТИНГ КЕШЕНІ", "COCA-COLA КОМПАНИЯСЫНЫҢ 4P МАРКЕТИНГ КЕШЕНІ")
rows = [["4P", "Coca-Cola компаниясының стратегиясы", "Талдау"],
        [[[("P", {"size": 22, "bold": True, "color": RED})], [("Product", {"bold": True})], [("өнім", {"italic": True, "size": 10})]],
         "Coca-Cola Original, Zero Sugar, Diet Coke және басқа сусындар; пластик және шыны бөтелкелер, алюминий банкалар, әртүрлі көлем.",
         "Тұтынушылардың әртүрлі қажеттіліктерін қанағаттандыруға бағытталған."],
        [[[("P", {"size": 22, "bold": True, "color": RED})], [("Price", {"bold": True})], [("баға", {"italic": True, "size": 10})]],
         "Сатып алу қабілетіне бейімделген баға: көлемге, қаптамаға, сату арнасына және бәсекелестер бағасына байланысты өзгереді.",
         "Қолжетімділікті сақтай отырып, бренд құндылығын ескереді."],
        [[[("P", {"size": 22, "bold": True, "color": RED})], [("Place", {"bold": True})], [("орын", {"italic": True, "size": 10})]],
         "Супермаркеттер, шағын дүкендер, жанармай бекеттері, кафе-ресторандар, сауда автоматтары, онлайн сауда.",
         "Өнім қажетті уақытта, қажетті жерде қолжетімді — Қазақстанда 57 000+ нүкте [2]."],
        [[[("P", {"size": 22, "bold": True, "color": RED})], [("Promotion", {"bold": True})], [("жылжыту", {"italic": True, "size": 10})]],
         "Теледидар, әлеуметтік желілер, инфлюенсерлер, спорттық іс-шаралар, мерекелік науқандар, акциялар, брендтік жобалар.",
         "Тұтынушымен эмоционалдық байланыс және брендтің есте сақталуы."]]
fl = {(r, 0): SOFT for r in range(1, 5)}
tb = table(s, 0.8, 1.5, 8.35, [1.3, 4.25, 2.8], rows, size=12, header_fill=RED, row_h=[0.36, 1.2, 1.2, 1.2, 1.2],
           fills=fl)
for r in range(1, 5):
    for p in tb.cell(r, 0).text_frame.paragraphs:
        p.alignment = PP_ALIGN.CENTER
add(s, P["six"], 9.45, 1.5, w=3.15)
text(s, 9.45, 3.55, 3.15, 0.25, "Әртүрлі қаптама — Product элементінің көрінісі", size=9, color=GREY, italic=True,
     align=PP_ALIGN.CENTER)
add(s, P["wave"], 9.45, 3.9, w=3.15, h=3.05)
text(s, 9.65, 4.0, 2.8, 2.85, [
    {"runs": [("Қорытынды", {"bold": True, "size": 14})], "after": 4},
    {"runs": "4P элементтері өзара тығыз байланысты. Басты артықшылық — танымал өнімді кең тарату жүйесімен және ұзақ мерзімді эмоционалдық жарнамамен ұштастыру."},
], size=12.5, color=WHITE, line=0.97)
src(s, "[2] Coca-Cola İçecek — Kazakhstan; автордың талдауы. Фото: JeepersMedia / Flickr, CC BY.")

# ================================================================== 5. SITUATION ANALYSIS
s = S[4]
title(s, 5, "ЖАҒДАЙЛЫҚ ТАЛДАУ", "ЖАҒДАЙЛЫҚ ТАЛДАУ (SITUATION ANALYSIS)")
text(s, 0.8, 1.45, 4.1, 0.3, "1. НАРЫҚТЫҢ ЖАҒДАЙЫ", size=10.5, color=RED, bold=True, spc=150)
text(s, 0.8, 1.75, 4.1, 0.3, "Қазақстандағы алкогольсіз сусындар өндірісі, млн литр", size=11.5, bold=True)
ch = bar_chart(s, 0.75, 2.0, 4.1, 2.35, ["2023", "2024"], [2414.2, 2485.7], [MGREY, RED], label_size=13,
               cat_size=11, gap=70, labels=["2 414,2", "2 485,7"])
ch.value_axis.minimum_scale = 2000
table(s, 0.8, 4.4, 4.1, [2.0, 1.05, 1.05], [
    ["Көрсеткіш", "2023", "2024"],
    ["Сусындар өндірісі, млн л", "2 414,2", "2 485,7"],
    ["Өзгерісі", "—", "+3%"],
    ["Экспорт, мың т", "—", "436,6 (+12,2%)"],
], size=11, header_fill=DARK, row_h=0.33)
text(s, 0.8, 6.15, 4.1, 0.3, "Дереккөз: ҚР АШМ, 25.06.2025 [4]. Өндіріс құны 2024 ж. — 920,4 млрд ₸.", size=8.5, color=GREY,
     italic=True)
text(s, 5.15, 1.45, 3.75, 0.3, "2. БӘСЕКЕЛЕСТІК ОРТА", size=10.5, color=RED, bold=True, spc=150)
add(s, P["pepsi"], 5.15, 1.78, w=3.75)
text(s, 5.15, 4.05, 3.75, 1.1, "Негізгі халықаралық бәсекелес — PepsiCo; нарықта жергілікті өндірушілер мен басқа халықаралық брендтер де бәсекелестік тудырады.",
     size=12, line=0.95)
text(s, 5.15, 5.15, 3.75, 0.3, "3. ТҰТЫНУШЫЛАРДЫҢ МІНЕЗ-ҚҰЛҚЫ", size=10.5, color=RED, bold=True, spc=150)
chips = ["дәмі", "бағасы", "бренд", "қолжетімділік", "қаптама көлемі", "қант мөлшері ↓"]
cx, cy = 5.15, 5.5
for c_ in chips:
    cw = 0.32 + 0.085 * len(c_)
    if cx + cw > 8.95:
        cx, cy = 5.15, cy + 0.42
    pill(s, cx, cy, cw, 0.34, c_, color=WHITE if c_.startswith("қант") else DARK, fill=RED if c_.startswith("қант") else LGREY,
         line=None, size=11, margin=0.02)
    cx += cw + 0.08
text(s, 9.2, 1.45, 3.45, 0.3, "4. НАРЫҚТЫҚ МҮМКІНДІГІ", size=10.5, color=RED, bold=True, spc=150)
add(s, P["truck"], 9.25, 1.75, w=1.45)
text(s, 10.75, 1.85, 1.95, 1.3, [[("57 000+", {"bold": True, "color": RED, "size": 22})],
                                 [("сауда нүктесі — кең таратуға және тұрақты байланысқа мүмкіндік [2]", {"size": 10.5})]],
     line=0.92)
box(s, 9.2, 3.45, 3.45, 3.5, fill=DARK, radius=0.07)
text(s, 9.38, 3.55, 3.12, 3.35, [
    {"runs": [("Талдау қорытындысы", {"bold": True, "color": ROSE, "size": 13.5})], "after": 4},
    {"runs": "Сусын өндірісінің +3% өсуі нарықты кеңейту мүмкіндігін көрсетеді.", "after": 4},
    {"runs": "Бірақ өндіріс көлемінің артуы Coca-Cola сатылымының автоматты өсуін білдірмейді: компания өзгеретін талғамға бейімделіп, бәсекелестерден ерекшеленетін ұсыныстар әзірлеуі қажет."},
], size=13, color=WHITE, line=0.97)
src(s, "[2] Coca-Cola İçecek — Kazakhstan; [4] ҚР Ауыл шаруашылығы министрлігі, 25.06.2025. Фото: Abhisek Sarda, sillygwailo / Flickr, CC BY.")

# ================================================================== 6. PEST
s = S[5]
title(s, 6, "СЫРТҚЫ ОРТА", "PEST-ТАЛДАУ")
add(s, P["ice"], 11.0, 0.15, w=1.6)
V = lambda a, b: [[(a, {"bold": True, "color": WHITE})], [(b, {"color": WHITE, "size": 9.5, "italic": True})]]
F = lambda l, n: [[(l, {"size": 26, "bold": True, "color": RED})], [(n, {"bold": True, "size": 11})]]
rows = [["Фактор", "Компанияға әсері және талдау", "Бағасы"],
        [F("P", "Саяси-құқықтық"),
         "Азық-түлік қауіпсіздігі, сусын құрамы мен таңбалауға қойылатын талаптар, салық саясаты және экологиялық заңнама тікелей әсер етеді. Қант мөлшері жоғары өнімдерге салықтық реттеу тәуекел туғызуы мүмкін.",
         V("ТӘУЕКЕЛ", "заңнаманы бақылау")],
        [F("E", "Экономикалық"),
         "Инфляция, сатып алу қабілеті, шикізат, қаптама және тасымалдау шығындарының өсуі өзіндік құнға әсер етеді. Валюта бағамының өзгеруі импорттық материалдар мен жабдық бағасын өзгертеді.",
         V("ҚАУІП", "бағаға қысым")],
        [F("S", "Әлеуметтік"),
         "Дұрыс тамақтануға, қантты аз тұтынуға және экологиялық жауапкершілікке қызығушылық артуда — қантсыз сусындар мен су ассортиментін дамытуға мүмкіндік.",
         V("МҮМКІНДІК", "жаңа өнімдер")],
        [F("T", "Технологиялық"),
         "Өндірісті автоматтандыру, жаңа қаптама технологиялары, цифрлық жарнама, онлайн сауда және деректерді талдау тиімділікті арттырады.",
         V("МҮМКІНДІК", "тиімділік")]]
fl = {(1, 2): DARK, (2, 2): DARK, (3, 2): RED, (4, 2): RED}
for r in range(1, 5):
    fl[(r, 0)] = SOFT
tb = table(s, 0.8, 1.5, 8.6, [1.75, 5.35, 1.5], rows, size=12, header_fill=DARK, row_h=[0.36, 1.08, 1.08, 1.0, 1.0],
           fills=fl)
for r in range(1, 5):
    for j in (0, 2):
        for p in tb.cell(r, j).text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
box(s, 9.7, 1.95, 2.95, 2.4, fill=SOFT, radius=0.08)
text(s, 9.85, 2.02, 2.7, 2.3, [
    {"runs": [("PEST нәтижесі", {"bold": True, "color": RED, "size": 13.5})], "after": 4},
    {"runs": "Ең маңызды факторлар — денсаулыққа қатысты талғамның өзгеруі (жаңа өнімге мүмкіндік) және өндіріс шығындарының өсуі (бағаға қысым)."},
], size=12.5, line=0.97)
add(s, P["wave"], 9.7, 4.5, w=2.95, h=2.45)
text(s, 9.88, 4.58, 2.6, 2.3, [
    {"runs": [("Стратегиялық шешім", {"bold": True, "size": 13})], "after": 4},
    {"runs": "Қантсыз өнімдер үлесін арттыру, шығынды азайтатын технологияларға инвестиция салу, ҚР заңнамасын тұрақты бақылау."},
], size=12, color=WHITE, line=0.95)
src(s, "Дереккөз: автордың талдауы; [1] The Coca-Cola Company, 10-K 2025; [5]–[6] Coca-Cola экологиялық есептері. Фото: comedy_nose / Flickr, Public Domain.")

# ================================================================== 7. SWOT
s = S[6]
title(s, 7, "ІШКІ ЖӘНЕ СЫРТҚЫ ФАКТОРЛАР", "SWOT-ТАЛДАУ")
add(s, P["bub_r"], 10.6, 0.1, w=2.0)
quads = [("S", "КҮШТІ ЖАҚТАРЫ", RED, WHITE, ["Әлемге танымал, қалыптасқан бренд", "Тұтынушылардың жоғары сенімі мен адалдығы",
                                             "Қазақстандағы 3 зауыт және кең тарату жүйесі", "Өнім ассортиментінің кеңдігі"]),
         ("W", "ӘЛСІЗ ЖАҚТАРЫ", LGREY, DARK, ["Газдалған сусындардағы қантқа қатысты сын", "Пластик қаптамаға байланысты экологиялық сын",
                                             "Негізгі өнімдердің газдалған сусынға тәуелділігі", "Кейбір өнімдер бағасы баламалардан жоғары"]),
         ("O", "МҮМКІНДІКТЕР", SOFT, DARK, ["Қантсыз және төмен калориялы өнімге сұраныс", "Аймақтарда тарату желісін дамыту",
                                           "Экологиялық қаптама және қайта өңдеу", "Цифрлық жарнама мен онлайн сатуды кеңейту"]),
         ("T", "ҚАУІПТЕР", DARK, WHITE, ["PepsiCo мен жергілікті өндірушілердің бәсекесі", "Инфляция мен өндіріс шығындарының өсуі",
                                         "Денсаулыққа қатысты талаптардың өзгеруі", "Экологиялық және қауіпсіздік талаптарының қатаюы"])]
qw, qh = 3.95, 2.18
for k, (L, t_, f, c, items) in enumerate(quads):
    x = 0.8 + (k % 2) * (qw + 0.12)
    y = 1.45 + (k // 2) * (qh + 0.12)
    box(s, x, y, qw, qh, fill=f, radius=0.07)
    text(s, x + 0.15, y + 0.02, 0.8, 0.8, L, size=40, color=WHITE if f in (RED, DARK) else RED, bold=True, italic=True)
    text(s, x + 0.85, y + 0.15, qw - 1.0, 0.35, t_, size=12, color=c, bold=True, spc=150)
    text(s, x + 0.85, y + 0.52, qw - 1.0, qh - 0.55,
         [{"runs": it, "bullet": True, "after": 2, "bcolor": WHITE if f in (RED, DARK) else RED} for it in items],
         size=11.5, color=c, line=0.95)
text(s, 9.1, 1.45, 3.55, 0.3, "SWOT НӘТИЖЕСІ: СТРАТЕГИЯЛАР", size=10, color=RED, bold=True, spc=150)
tows = [("SO", "Бренд пен кең желіні пайдаланып, қантсыз өнімдерді белсенді ілгерілету"),
        ("WO", "Экологиялық қаптама мен жаңа өнімге инвестиция — әлсіз тұстарды азайту"),
        ("ST", "Брендке сенімді пайдаланып, сапа мен жарнама ерекшелігі арқылы бәсекелестерден озу"),
        ("WT", "Шығынды оңтайландыру және ассортиментті әртараптандыру")]
for i, (a, b) in enumerate(tows):
    y = 1.8 + i * 0.87
    c = box(s, 9.1, y, 0.62, 0.62, fill=RED if i % 2 == 0 else DARK, shape=MSO_SHAPE.OVAL)
    shape_text(c, a, size=12.5, color=WHITE, bold=True, margin=0)
    text(s, 9.82, y - 0.04, 2.85, 0.82, b, size=11, line=0.92, anchor=MSO_ANCHOR.MIDDLE)
box(s, 0.8, 6.06, 11.85, 0.9, fill=SOFT, radius=0.1)
text(s, 0.98, 6.06, 11.5, 0.9, [[("Қорытынды: ", {"bold": True, "color": RED}),
                                 ("негізгі бәсекелік артықшылық — бренд капиталы мен тарату желісі; ұзақ мерзімді даму үшін денсаулық пен экологияға байланысты тәуекелдерді төмендету маңызды.", {})]],
     size=12.5, anchor=MSO_ANCHOR.MIDDLE, line=0.95)
src(s, "Дереккөз: автордың талдауы; [1] The Coca-Cola Company, 10-K 2025; [2] CCI Kazakhstan.")

# ================================================================== 8. OPPORTUNITIES
s = S[7]
title(s, 8, "ӨСУ ӘЛЕУЕТІ", "COCA-COLA КОМПАНИЯСЫНЫҢ МАРКЕТИНГТІК МҮМКІНДІКТЕРІ", size=26)
opp = [("Ассортиментті кеңейту", "қантсыз және төмен калориялы сусындар; Coca-Cola Zero Sugar-ды белсенді ілгерілету"),
       ("Цифрлық маркетинг", "TikTok, Instagram: интерактивті жарнама, блогерлер, жеке ұсыныстар — жастармен байланыс"),
       ("Аймақтарда кеңею", "3 зауыт пен 57 000+ нүктені пайдаланып, аймақтарда қолжетімділікті арттыру [2]"),
       ("Экологиялық маркетинг", "қайта өңделетін қаптама, суды тиімді пайдалану — жауапты бренд имиджі [5], [6]"),
       ("Жаңа тұтынушылық тәжірибе", "«Share a Coke»: қазақша есімдер, ұлттық мерекелерге арналған дизайн")]
for i, (a, b) in enumerate(opp):
    y = 1.5 + i * 1.08
    box(s, 0.8, y, 5.1, 0.98, fill=LGREY if i % 2 else SOFT, radius=0.12)
    numdot(s, 0.92, y + 0.24, i + 1, d=0.5, size=14)
    text(s, 1.55, y + 0.04, 4.25, 0.92, [[(a, {"bold": True, "size": 13})], [(b, {})]], size=11, line=0.93,
         anchor=MSO_ANCHOR.MIDDLE)
text(s, 6.2, 1.45, 3.3, 0.3, "Таза түсім, млрд $", size=12.5, bold=True)
bar_chart(s, 6.1, 1.7, 3.2, 2.3, ["2024", "2025"], [47.061, 47.941], [MGREY, RED], label_size=14, cat_size=11, gap=60,
          labels=["47,1", "47,9"])
text(s, 9.6, 1.45, 3.1, 0.3, "Сатылым көлемі, млрд бірлік", size=12.5, bold=True)
bar_chart(s, 9.5, 1.7, 3.15, 2.3, ["2024", "2025"], [33.7, 33.8], [MGREY, DARK], label_size=14, cat_size=11, gap=60,
          labels=["33,7", "33,8"])
text(s, 6.2, 4.15, 3.4, 0.3, "Жалпы көлем құрылымы, 2025 [1]", size=12, bold=True)
sp = box(s, 6.2, 4.55, 3.4 * 0.69, 0.62, fill=RED, shape=MSO_SHAPE.RECTANGLE)
shape_text(sp, "69%", size=16, color=WHITE, bold=True, margin=0)
sp = box(s, 6.2 + 3.4 * 0.69, 4.55, 3.4 * 0.31, 0.62, fill=MGREY, shape=MSO_SHAPE.RECTANGLE)
shape_text(sp, "31%", size=14, color=DARK, bold=True, margin=0)
text(s, 6.2, 5.22, 3.4, 0.9, [[("■ ", {"color": RED}), ("газдалған сусындар  ", {}), ("■ ", {"color": MGREY}), ("басқа санаттар", {})],
                              [("Coca-Cola сауда белгісі — көлемнің 47%-ы; 200+ ел", {"italic": True})]], size=10.5, line=0.95)
add(s, P["share2"], 9.75, 4.0, w=2.95)
box(s, 6.15, 6.18, 6.5, 0.8, fill=DARK, radius=0.1)
text(s, 6.3, 6.18, 6.25, 0.8, [[("Талдау: ", {"bold": True, "color": ROSE}),
                                ("2025 ж. түсім +2%. Негізгі мүмкіндік — қалыптасқан брендті цифрлық маркетинг, жаңа ассортимент және экология арқылы жаңа қажеттіліктермен байланыстыру.", {})]],
     size=11, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, line=0.93)
src(s, "[1] The Coca-Cola Company: Form 10-K 2025; Q4 & FY 2025 Results, 10.02.2026; [2] CCI Kazakhstan; [5], [6] экологиялық есептер. Фото: davispuh / Flickr, CC BY.")

# ================================================================== 9. RECOMMENDATIONS
s = S[8]
title(s, 9, "ҰСЫНЫСТАР", "МАРКЕТИНГТІК СТРАТЕГИЯНЫ ЖЕТІЛДІРУ БОЙЫНША ҰСЫНЫСТАР", size=26)
rows = [["Ұсыныс", "Іске асыру жолы", "Күтілетін нәтиже"],
        [[[("1  ", {"bold": True, "color": RED}), ("Қантсыз өнімдерді дамыту", {"bold": True})]], "Coca-Cola Zero Sugar жарнамасы, дегустациялар", "Денсаулыққа мән беретін жаңа аудитория"],
        [[[("2  ", {"bold": True, "color": RED}), ("Цифрлық жарнаманы күшейту", {"bold": True})]], "TikTok, Instagram: жергілікті блогерлермен жұмыс", "Жастар арасында танымалдылық"],
        [[[("3  ", {"bold": True, "color": RED}), ("Ұлттық ерекшелікті пайдалану", {"bold": True})]], "Наурыз, Тәуелсіздік күніне арнайы қаптама", "Эмоционалдық байланыстың күшеюі"],
        [[[("4  ", {"bold": True, "color": RED}), ("Экологиялық бастамалар", {"bold": True})]], "Қайта өңдеу пункттерімен серіктестік, бөтелке жинау акциялары", "Жауапкершілік және бренд имиджі"],
        [[[("5  ", {"bold": True, "color": RED}), ("Адалдықты арттыру", {"bold": True})]], "Бонустар, QR-код акциялары, арнайы ұсыныстар", "Қайта сатып алу жиілігінің өсуі"]]
table(s, 0.8, 1.5, 8.45, [2.85, 3.1, 2.5], rows, size=12, header_fill=RED, row_h=[0.38, 0.66, 0.66, 0.66, 0.66, 0.66])
text(s, 0.8, 5.4, 8.4, 0.3, "ТИІМДІЛІКТІ БАҒАЛАУ КӨРСЕТКІШТЕРІ (KPI)", size=10, color=RED, bold=True, spc=150)
kpis = ["Қантсыз өнімдер сатылымының үлесі", "Әлеуметтік желі қамтуы мен белсенділігі", "Акцияға қатысушылар саны",
        "Қайта сатып алу көрсеткіші", "Қайта өңдеуге жиналған қаптама көлемі"]
kx, ky = 0.8, 5.72
for k_ in kpis:
    kw = 0.3 + 0.072 * len(k_)
    if kx + kw > 9.3:
        kx, ky = 0.8, ky + 0.44
    pill(s, kx, ky, kw, 0.36, k_, color=DARK, fill=SOFT, line=None, size=11, margin=0.03)
    kx += kw + 0.08
add(s, P["recycle"], 9.75, 1.4, w=2.2)
add(s, P["bub_r2"], 11.4, 1.3, w=1.3)
box(s, 9.5, 3.85, 3.15, 3.1, fill=DARK, radius=0.07)
text(s, 9.68, 3.93, 2.82, 2.95, [
    {"runs": [("Күтілетін жалпы нәтиже", {"bold": True, "color": ROSE, "size": 13})], "after": 4},
    {"runs": "Бәсекеге қабілеттілікті сақтау, тұтынушылармен байланысты нығайту және ұзақ мерзімді даму.", "after": 5},
    {"runs": [("Маңызды: ", {"bold": True, "color": ROSE}), ("KPI енгізбес бұрын бастапқы көрсеткіштер мен мақсатты мәндер белгіленуі керек.", {})]},
], size=12.5, color=WHITE, line=0.97)
src(s, "Ұсыныстар 4P, жағдайлық, PEST және SWOT талдауларынан туындайды (4–8-слайдтар). Фото: Hitesh Chauhan / WordPress Photos, CC0.")

# ================================================================== 10. CONCLUSION + REFERENCES
s = S[9]
add(s, P["bub_w"], 0.3, 0.2, w=2.6)
text(s, 0.7, 0.55, 2.7, 0.3, "10  —  ҚОРЫТЫНДЫ", size=10, color=WHITE, bold=True, spc=200)
text(s, 0.62, 0.8, 2.9, 0.8, "Қорытынды", size=36, color=WHITE, bold=True, italic=True)
add(s, P["xmas"], 1.0, 2.0, w=1.8)
box(s, 3.6, 0.42, 9.0, 6.64, fill=WHITE, radius=0.035)
text(s, 3.85, 0.58, 5.0, 4.6, [
    {"runs": [("НЕГІЗГІ ТҰЖЫРЫМДАР", {"bold": True, "color": RED, "size": 10, "spc": 200})], "after": 4},
    {"runs": "Coca-Cola-ның табысы брендтің әлемдік танымалдылығына, тұтынушылар сеніміне, ассортименттің кеңдігіне, тиімді баға саясатына, дамыған тарату жүйесіне және эмоционалдық жарнамаға негізделеді.", "after": 4},
    {"runs": [("4P ", {"bold": True}), ("— элементтер өзара үйлесімді; ", {}), ("жағдайлық талдау ", {"bold": True}),
              ("— сусындар өндірісі +3% (2024); ", {}), ("PEST ", {"bold": True}), ("— денсаулық талғамы мен шығындар өсуі негізгі факторлар; ", {}),
              ("SWOT ", {"bold": True}), ("— бренд капиталы мен тарату желісі басты артықшылық.", {})], "after": 6},
    {"runs": [("Менің қорытынды пікірім", {"bold": True, "color": RED, "size": 12.5})], "after": 2},
    {"runs": "Coca-Cola тұтынушыға жай сусын емес, эмоция мен өмір салтын ұсынады. Бірақ бүгін тек танымалдылық жеткіліксіз: қантсыз өнімдер, ұлттық ерекшелікке негізделген жарнама және экологиялық бастамалар компанияның Қазақстандағы болашақ бәсекелік артықшылығын нығайтады."},
], size=12.8, line=0.97)
for k, (big, small) in enumerate([("47,9 млрд $", "түсім, 2025"), ("+3%", "сусын өндірісі, ҚР 2024"), ("57 000+", "сауда нүктесі, ҚР")]):
    x = 3.85 + k * 1.68
    box(s, x, 5.45, 1.58, 1.4, fill=RED if k == 0 else (DARK if k == 1 else SOFT), radius=0.12)
    col = WHITE if k < 2 else RED
    text(s, x + 0.06, 5.55, 1.46, 0.5, big, size=15.5, color=col, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.06, 6.08, 1.46, 0.7, small, size=9.5, color=WHITE if k < 2 else DARK, align=PP_ALIGN.CENTER, line=0.92)
text(s, 9.15, 0.58, 3.3, 0.3, "ПАЙДАЛАНЫЛҒАН ӘДЕБИЕТТЕР", size=10, color=RED, bold=True, spc=150)
refs = [("The Coca-Cola Company. (2025). Annual Report (Form 10-K) 2025.",
         "https://investors.coca-colacompany.com/filings-reports/annual-filings-10-k/content/0001628280-26-010047/ko-20251231.htm"),
        ("Coca-Cola İçecek. Kazakhstan — Company Overview.",
         "https://cci.com.tr/en/cci-at-a-glance/our-operating-geography/central-asia/kazakhstan"),
        ("Coca-Cola İçecek. Central Asia — Kazakhstan.", "https://www.cci.com.tr/en/"),
        ("ҚР Ауыл шаруашылығы министрлігі. (2025). Алкогольсіз сусындар өндірісі туралы ақпарат.",
         "https://www.gov.kz/org/moa/press/news/details/1023708?lang=ru"),
        ("The Coca-Cola Company. (2024). Environmental Update.",
         "https://www.coca-colacompany.com/content/dam/corporate/us/en/reports/2024-environmental-update/2024-environmental-update.pdf"),
        ("The Coca-Cola Company. (2024). Evolves Voluntary Environmental Goals.",
         "https://www.coca-colacompany.com/media-center/the-coca-cola-company-evolves-voluntary-environmental-goals"),
        ("The Coca-Cola Company. (2026). Fourth Quarter and Full Year 2025 Results.",
         "https://investors.coca-colacompany.com/news-events/press-releases/detail/1151/coca-cola-reports-fourth-quarter-and-full-year-2025-results")]
tb_ = s.shapes.add_textbox(I(9.15), I(0.9), I(3.3), I(5.0))
tf = tb_.text_frame
tf.word_wrap = True
for side in ("left", "right", "top", "bottom"):
    setattr(tf, "margin_" + side, 0)
for i, (t_, u) in enumerate(refs):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.space_after = Pt(4)
    p.line_spacing = 0.93
    r = p.add_run()
    r.text = f"[{i + 1}] "
    _font(r, 9, RED, True)
    r = p.add_run()
    r.text = t_ + " "
    _font(r, 9, DARK)
    link_run(p, "Сілтеме", u, 9)
text(s, 9.15, 5.75, 3.3, 1.2, "Фото: Julien.Belli, W_Minshull, davispuh, basheertome, JeepersMedia, sillygwailo, Abhisek Sarda (Flickr, CC BY 2.0); "
     "comedy_nose (Public Domain); Hitesh Chauhan (CC0).", size=7.5, color=GREY, italic=True, line=0.93)

# slide number font -> TNR
for s_ in S:
    for sh in s_.shapes:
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
print("saved", OUT, len(prs.slides))
