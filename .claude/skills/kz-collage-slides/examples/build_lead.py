"""«Көшбасшылық қасиеттерді дамыту» — көк/қара/қағаз коллаж стилі, Morph (Трансформация).

Іске қосу:  python3 build_lead.py
Стиль: мыжылған қағаз, жыртылған жиектер, кобальт-көк + қара + ақ, тар қалың тақырыптар,
полутон ақ-қара фотолар, көк сызбалар мен жұлдыздар, нөмірленген кестелер.
"""
from collage import *  # noqa: F401,F403

LD = os.path.join(A, "lead")

BLUE = (38, 74, 226)
BLUE_D = (26, 52, 178)
BLACK = (20, 20, 22)
PAPERL = (232, 230, 224)
WHITE2 = (246, 245, 241)
MID = (110, 110, 112)
DARKP = (34, 34, 36)

OSW = OSWALD
CAVEAT = "caveat700.ttf"


# ---------- textures ----------
def crumpled(color, seed, size=(W, H), strength=9.0, creases=46):
    """Мыжылған қағаз: кездейсоқ бүктемелер + жылтыр қырлар + дән."""
    rng = np.random.default_rng(seed)
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = np.zeros((h, w), np.float32)
    hl = np.zeros((h, w), np.float32)
    for _ in range(creases):
        a = rng.uniform(0, math.pi)
        c = rng.uniform(-0.2, 1.2) * (w * abs(math.cos(a)) + h * abs(math.sin(a)))
        d = xx * math.cos(a) + yy * math.sin(a) - c
        s += rng.uniform(-1, 1) * np.tanh(d / rng.uniform(40, 160))
        hl += np.exp(-np.abs(d) / rng.uniform(1.5, 3.5)) * rng.uniform(-1, 1)
    s = (s - s.mean()) / (s.std() + 1e-6)
    base = np.array(color, np.float32)[None, None, :] * np.ones((h, w, 1), np.float32)
    lum = s * strength + hl * strength * 0.9 + rng.normal(0, 3.5, (h, w))
    out = base + lum[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    return img.convert("RGBA")


def jag(pts, amp, step, rnd):
    """Көпбұрыш шетін жыртылған етіп бөлшектеу."""
    out = []
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(L / step))
        nx, ny = (-(y1 - y0) / (L + 1e-6), (x1 - x0) / (L + 1e-6))
        for j in range(k):
            t = j / k
            o = rnd.uniform(-amp, amp)
            out.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
    return out


def torn_piece(size, poly, color, seed, edge=WHITE2, edge_w=10, shadow=True, amp=9, crumple=True):
    """Жыртылған қағаз кесіндісі (мөлдір фонда): ақ талшықты жиек + мыжылған толтыру."""
    w, h = size
    rnd = random.Random(seed)
    outer = jag(poly, amp + 3, 14, rnd)
    inner = jag(poly, amp, 14, random.Random(seed + 1))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([(x + 6, y + 9) for x, y in outer], fill=110)
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.putalpha(m.filter(ImageFilter.GaussianBlur(9)))
        img.alpha_composite(sh)
    if edge:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon(outer, fill=255)
        m = m.filter(ImageFilter.MaxFilter(edge_w // 2 * 2 + 1))
        e = crumpled(edge, seed + 5, (w, h), strength=4)
        e.putalpha(m)
        img.alpha_composite(e)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(inner, fill=255)
    fill = crumpled(color, seed + 9, (w, h), strength=8 if crumple else 2)
    fill.putalpha(m)
    img.alpha_composite(fill)
    bb = img.getbbox()
    return img.crop(bb), bb


def halftone(img, cell=7, contrast=1.35, angle=45, ink=BLACK, paper=None, gamma=1.0):
    """Амплитудалық полутон (нүктелі растр)."""
    g = np.array(ImageOps.grayscale(img.convert("RGB")), np.float32) / 255.0
    g = np.clip((g - 0.5) * contrast + 0.5, 0, 1) ** gamma
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    screen = (np.cos(u * 2 * math.pi / cell) + np.cos(v * 2 * math.pi / cell)) / 4 + 0.5
    darkmask = g < screen
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = ink
    out[..., 3] = (darkmask * 255).astype(np.uint8)
    res = Image.fromarray(out)
    res = res.filter(ImageFilter.GaussianBlur(0.5))
    if paper is not None:
        bg = Image.new("RGBA", (w, h), paper + (255,))
        bg.alpha_composite(res)
        res = bg
    if img.mode == "RGBA":
        res.putalpha(Image.fromarray(np.minimum(np.array(res.split()[-1]), np.array(img.split()[-1]))))
    return res


def mixed_halftone(img, cell=6, contrast=1.3):
    """Сұр тон + нүктелі растр (референстегідей «газет» фото)."""
    g = ImageOps.grayscale(img.convert("RGB"))
    g = ImageOps.autocontrast(g, cutoff=1)
    base = Image.merge("RGBA", (g, g, g, Image.new("L", g.size, 255)))
    dots = halftone(img.convert("RGB"), cell=cell, contrast=contrast, ink=(10, 10, 12))
    dots.putalpha(dots.split()[-1].point(lambda v: v * 150 // 255))
    base.alpha_composite(dots)
    if img.mode == "RGBA":
        base.putalpha(img.split()[-1])
    return base


def scribble(size, seed, color=BLUE, width=6, loops=26):
    """Көк шатасқан сызба-шарик."""
    w, h = size
    rnd = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, h / 2
    pts = []
    ang = 0
    for i in range(loops * 40):
        t = i / 40
        ang += rnd.uniform(0.12, 0.22)
        r = (0.55 + 0.45 * math.sin(t * 0.9 + rnd.uniform(-0.15, 0.15))) * min(w, h) * 0.44
        ox = math.sin(t * 0.37) * w * 0.12
        oy = math.cos(t * 0.29) * h * 0.1
        pts.append((cx + ox + r * math.cos(ang) * (w / max(w, h)) * 1.1,
                    cy + oy + r * math.sin(ang) * 0.8 * (h / max(w, h)) * 1.2))
    d.line(pts, fill=color, width=width, joint="curve")
    return img


def starburst(r, spikes=14, color=WHITE2, inner=0.48, seed=1):
    rnd = random.Random(seed)
    S = int(r * 2.1)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    c = S / 2
    pts = []
    for k in range(spikes * 2):
        a = math.pi * k / spikes - math.pi / 2
        rr = r * (rnd.uniform(0.85, 1.0) if k % 2 == 0 else inner * rnd.uniform(0.9, 1.1))
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    ImageDraw.Draw(img).polygon(pts, fill=color)
    return img


def figure_head():
    """Референстегідей қара силуэт: ашық «қақпақты» бас, көздер, иық."""
    w, h = 1300, 1700
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # иық пен дене
    d.polygon([(0, h), (40, 1150), (230, 1020), (500, 980), (560, 900), (880, 900), (930, 980),
               (1160, 1030), (1300, 1180), (1300, h)], fill=BLACK)
    # мойын
    d.rectangle([560, 780, 880, 1000], fill=BLACK)
    # бас (тікбұрышты блок)
    d.polygon([(380, 330), (1010, 330), (1030, 860), (930, 900), (420, 900), (370, 860)], fill=BLACK)
    # құлақ
    d.ellipse([300, 520, 420, 700], fill=BLACK)
    d.arc([325, 555, 400, 670], 90, 270, fill=WHITE2, width=6)
    # ашық қақпақ
    d.polygon([(390, 320), (180, 40), (150, 120), (170, 250), (260, 330)], fill=BLACK)
    d.pieslice([120, -40, 520, 360], 150, 300, fill=BLACK)
    # көздер
    for ex in (560, 820):
        d.ellipse([ex - 70, 520, ex + 70, 580], fill=WHITE2)
        d.ellipse([ex - 22, 528, ex + 22, 572], fill=BLACK)
    # мұрын мен ауыз
    d.line([(700, 560), (660, 700), (720, 712)], fill=WHITE2, width=6)
    d.line([(620, 790), (760, 780)], fill=WHITE2, width=6)
    # ақ сызықты қол (ойлану қимылы)
    d.arc([580, 1080, 820, 1400], 200, 340, fill=WHITE2, width=6)
    for k in range(4):
        d.line([(640 + k * 40, 1150), (650 + k * 42, 1060 - k * 6)], fill=WHITE2, width=6)
    d.line([(600, 1260), (560, 1500)], fill=WHITE2, width=6)
    # әсер сызықтары
    for k in range(3):
        d.arc([60 + k * 30, 560, 220 + k * 30, 900], 250, 330, fill=BLACK, width=6)
    return img


def stairs_door():
    """Есікке қарай баспалдақ және силуэт (даму жолы)."""
    w, h = 900, 1200
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bg = crumpled((70, 70, 72), 77, (w, h), strength=10)
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    d.rectangle([340, 80, 640, 640], fill=WHITE2)
    n = 7
    for k in range(n):
        y = 640 + k * 80
        x0 = 340 - k * 55
        x1 = 640 + k * 55
        d.rectangle([x0, y, x1, y + 80], fill=(40, 40, 42))
        d.line([(x0, y), (x1, y)], fill=(150, 150, 152), width=4)
    # адам силуэті
    cx = 490
    d.ellipse([cx - 28, 380, cx + 28, 436], fill=BLACK)
    d.polygon([(cx - 50, 446), (cx + 50, 446), (cx + 42, 560), (cx - 42, 560)], fill=BLACK)
    d.rectangle([cx - 38, 555, cx - 8, 640], fill=BLACK)
    d.rectangle([cx + 8, 555, cx + 38, 640], fill=BLACK)
    return img


def icon(kind, s=140, col=WHITE2, wd=7):
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    if kind == "eye":
        d.chord([10, 35, s - 10, s - 35], 200, 340, fill=None, outline=col, width=wd)
        d.arc([10, 20, s - 10, s - 20], 20, 160, fill=col, width=wd)
        d.arc([10, 20, s - 10, s - 20], 200, 340, fill=col, width=wd)
        d.ellipse([c - 24, c - 24, c + 24, c + 24], fill=col)
    elif kind == "shield":
        d.polygon([(c, 12), (s - 18, 34), (s - 26, 92), (c, s - 10), (26, 92), (18, 34)], outline=col, width=wd)
        d.line([(c - 26, c), (c - 6, c + 20), (c + 30, c - 20)], fill=col, width=wd)
    elif kind == "chat":
        d.rounded_rectangle([12, 18, s - 12, s - 42], 22, outline=col, width=wd)
        d.polygon([(40, s - 44), (40, s - 12), (72, s - 44)], fill=col)
        for k in (-28, 0, 28):
            d.ellipse([c + k - 8, 54, c + k + 8, 70], fill=col)
    elif kind == "heart":
        d.ellipse([16, 26, c + 4, 86], fill=col)
        d.ellipse([c - 4, 26, s - 16, 86], fill=col)
        d.polygon([(18, 64), (s - 18, 64), (c, s - 14)], fill=col)
    return img


def hand_oval(text, w=520, h=190, col=BLACK, seed=4):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 14, w - 14, h - 10], outline=col, width=5)
    d.arc([18, 6, w - 6, h - 20], 190, 320, fill=col, width=4)
    f = F(CAVEAT, int(h * 0.48))
    d.text((w / 2, h / 2), text, font=f, fill=col, anchor="mm")
    return img.rotate(-6, expand=True, resample=Image.BICUBIC)


def hand_text(text, px, col=BLACK, rot=-8):
    im = text_img(text, F(CAVEAT, px), col)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def arrow_line(w, col=BLUE, wd=6, left=True):
    img = Image.new("RGBA", (w, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([(10, 30), (w - 6, 30)], fill=col, width=wd)
    tip = (10, 30) if left else (w - 6, 30)
    sgn = 1 if left else -1
    d.line([tip, (tip[0] + sgn * 40, 6)], fill=col, width=wd)
    d.line([tip, (tip[0] + sgn * 40, 54)], fill=col, width=wd)
    return img


def title_img(lines, px=150, gap=-10):
    """Тар қалың тақырып: [(мәтін, түс), ...]."""
    ims = [text_img(t.upper(), F(OSW, px), col) for t, col in lines]
    tw = max(i.width for i in ims)
    th = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    y = 0
    for i in ims:
        out.alpha_composite(i, (0, y))
        y += i.height + gap
    return out


# ---------- morph objects ----------
OBJ = {}


def obj(name, im):
    path = os.path.join(OUT_DIR, f"lead_{name}.png")
    im.save(path, optimize=True)
    OBJ[name] = (path, im.size)


def put(slide, key, x, y, w=None, h=None, name=None, rot=0):
    path, (pw, ph) = OBJ[key]
    if w is None and h is None:
        w = pw / PX
    if h is None:
        h = w * ph / pw
    if w is None:
        w = h * pw / ph
    sh = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.name = name or key
    if rot:
        sh.rotation = rot
    sh._element.nvPicPr.cNvPr.set("descr", "Декоративті коллаж элементі")
    return sh


def line_rows(c, x0, x1, ys, col=BLACK, num_w=0.55, wd=2):
    d = ImageDraw.Draw(c)
    for y in ys:
        d.line([(p(x0), p(y)), (p(x1), p(y))], fill=col, width=wd)
    d.line([(p(x0 + num_w), p(ys[0])), (p(x0 + num_w), p(ys[-1]))], fill=col, width=wd)
    d.line([(p(x0), p(ys[0])), (p(x0), p(ys[-1]))], fill=col, width=wd)
    d.line([(p(x1), p(ys[0])), (p(x1), p(ys[-1]))], fill=col, width=wd)


def side_caption(slide, x, y, lines, color=BLACK, align=PP_ALIGN.LEFT, w=1.6):
    add_text(slide, x, y, w, 0.18 * len(lines) + 0.1, lines, size=9, color=color, align=align, name="Side caption")
    dash_x = x if align == PP_ALIGN.LEFT else x + w - 0.22
    add_text(slide, dash_x, y + 0.18 * len(lines) + 0.05, 0.3, 0.2, "—", size=11, bold=True, color=color,
             align=align, name="Side dash")


# ---- build reusable pieces ----
tA, _ = torn_piece((2200, 700), [(40, 260), (2150, 40), (2160, 560), (60, 660)], BLUE, 101)
obj("tearA", tA)
tB, _ = torn_piece((900, 900), [(80, 60), (860, 80), (840, 820), (300, 700)], BLUE, 102)
obj("tearB", tB)
tK, _ = torn_piece((1400, 900), [(60, 80), (1340, 140), (1300, 840), (100, 780)], DARKP, 103, edge=(200, 198, 192))
obj("tearK", tK)
obj("scribble", scribble((900, 700), 7))
obj("star_w", starburst(420, 13, WHITE2, seed=3))
obj("star_b", starburst(420, 13, BLUE, seed=3))
obj("figure", figure_head())

# titles (Morph «!!title»)
obj("t1", title_img([("Көшбасшылық", BLACK), ("қасиеттерді дамыту", BLUE)], 170, -18))
obj("t2", title_img([("Көшбасшылық", BLACK), ("дегеніміз не?", BLUE)], 150, -14))
obj("t3", title_img([("Көшбасшының", WHITE2), ("негізгі қасиеттері", BLUE)], 150, -14))
obj("t4", title_img([("Көшбасшылық", BLACK), ("стильдері", BLUE)], 150, -14))
obj("t5", title_img([("Қалай", BLACK), ("дамытамыз?", BLUE)], 150, -14))
obj("t6", title_img([("Көшбасшыға", BLACK), ("не кедергі?", BLUE)], 150, -14))
obj("t7", title_img([("Басшы", BLACK), ("≠ Көшбасшы", BLUE)], 150, -14))
obj("t_ei", title_img([("Эмоциялық", BLACK), ("интеллект", BLUE)], 150, -14))
obj("t_week", title_img([("7 күндік", WHITE2), ("челлендж", BLUE)], 150, -14))
obj("t8", title_img([("Сен де көшбасшы", WHITE2), ("бола аласың", BLUE)], 190, -20))


# ======================================================================
#                              BACKGROUNDS
# ======================================================================
def bg_light(seed):
    return crumpled(PAPERL, seed)


def bg_dark(seed):
    return crumpled(DARKP, seed, strength=7)


def bg2():
    c = bg_light(202)
    port = Image.open(os.path.join(LD, "cameron_portrait.jpg")).convert("RGB")
    # көз аймағы
    w, h = port.size
    crop = port.crop((int(w * 0.2), int(h * 0.18), int(w * 0.82), int(h * 0.58)))
    ht = mixed_halftone(cover_fit(crop.convert("RGBA"), p(4.6), p(5.0), (0.5, 0.45)), cell=7)
    piece, _ = torn_piece((p(4.6) + 40, p(5.0) + 40), [(20, 30), (p(4.6) + 20, 10), (p(4.6) + 30, p(5.0) + 20), (30, p(5.0) + 10)],
                          PAPERL, 210, edge=WHITE2, amp=12)
    m = piece.split()[-1]
    ht2 = cover_fit(ht, piece.width, piece.height)
    ht2.putalpha(m)
    drop_shadow(c, ht2, (p(5.3), p(0.25)), blur=10, alpha=90)
    return c


def bg3():
    return bg_dark(203)


def bg4():
    c = bg_light(204)
    # кесте сызықтары
    line_rows(c, 0.6, 5.6, [1.95, 2.6, 3.25, 3.9, 4.55])
    head = Image.open(os.path.join(A, "cut", "apollo.png")).convert("RGBA")
    s = p(3.9) / head.height
    head = head.resize((int(head.width * s), p(3.9)), Image.LANCZOS)
    ht = mixed_halftone(head, cell=6)
    drop_shadow(c, ht, (p(6.3), p(1.15)), blur=12, alpha=90)
    return c


def bg5():
    c = bg_light(205)
    line_rows(c, 0.6, 5.4, [1.95, 2.55, 3.15, 3.75, 4.35, 4.95])
    sd = stairs_door()
    piece, _ = torn_piece((sd.width + 40, sd.height + 40), [(20, 20), (sd.width + 20, 30), (sd.width + 10, sd.height + 20), (30, sd.height + 10)],
                          PAPERL, 215, edge=WHITE2, amp=10)
    sd2 = cover_fit(sd, piece.width, piece.height)
    sd2.putalpha(piece.split()[-1])
    s = p(3.6) / sd2.height
    sd2 = sd2.resize((int(sd2.width * s), p(3.6)), Image.LANCZOS)
    drop_shadow(c, sd2, (p(7.15), p(1.55)), blur=10, alpha=90)
    return c


def bg6():
    c = bg_light(206)
    k, _ = torn_piece((p(5.0), p(4.2)), [(40, 60), (p(5.0) - 30, 20), (p(5.0) - 20, p(4.2) - 40), (60, p(4.2) - 20)],
                      DARKP, 216, edge=(205, 203, 197), amp=14)
    c.alpha_composite(k, (p(4.6), p(1.2)))
    d = ImageDraw.Draw(c)
    d.ellipse([p(7.05), p(0.55), p(8.35), p(1.85)], fill=BLUE)
    mt = Image.open(os.path.join(LD, "watkins_yosemite.jpg")).convert("RGB")
    w, h = mt.size
    mt = mt.crop((int(w * 0.2), int(h * 0.18), int(w * 0.86), int(h * 0.55)))
    mt = mt.resize((p(4.6), int(p(4.6) * mt.height / mt.width)), Image.LANCZOS)
    ht = mixed_halftone(mt.convert("RGBA"), cell=6)
    # таудың жоғарғы жиегін жырту
    m = Image.new("L", ht.size, 0)
    rnd = random.Random(9)
    top = [(0, ht.height * 0.35)]
    for x in np.linspace(0, ht.width, 14):
        top.append((x, ht.height * rnd.uniform(0.05, 0.42)))
    top += [(ht.width, ht.height), (0, ht.height)]
    ImageDraw.Draw(m).polygon(top, fill=255)
    ht.putalpha(m)
    drop_shadow(c, ht, (p(4.85), p(1.3)), blur=8, alpha=80)
    return c


def bg7():
    c = bg_light(207)
    hand = Image.open(os.path.join(LD, "cut_hand_reach.png")).convert("RGBA")
    hand = hand.transpose(Image.FLIP_LEFT_RIGHT)
    s = p(4.4) / hand.width
    hand = hand.resize((p(4.4), int(hand.height * s)), Image.LANCZOS)
    ht = mixed_halftone(hand, cell=6)
    drop_shadow(c, ht, (W - ht.width + p(0.3), p(3.35)), blur=10, alpha=80)
    k = Image.open(os.path.join(LD, "cut_chess_king.png")).convert("RGBA")
    s = p(2.6) / k.height
    k = k.resize((int(k.width * s), p(2.6)), Image.LANCZOS)
    drop_shadow(c, mixed_halftone(k, cell=5), (p(8.25), p(0.45)), blur=8, alpha=80)
    return c


def bg_ei():
    c = bg_light(209)
    d = ImageDraw.Draw(c)
    d.ellipse([p(0.75), p(1.05), p(4.15), p(4.45)], fill=BLUE)
    head = Image.open(os.path.join(A, "cut", "woman.png")).convert("RGBA")
    s_ = p(4.1) / head.height
    head = head.resize((int(head.width * s_), p(4.1)), Image.LANCZOS)
    ht = mixed_halftone(head, cell=6)
    drop_shadow(c, ht, (p(2.45) - ht.width // 2, H - ht.height - p(0.1)), blur=12, alpha=90)
    # тізім сызықтары
    for i in range(6):
        y = p(1.95 + i * 0.6)
        d.line([(p(5.0), y), (p(9.4), y)], fill=BLACK, width=2)
    return c


def bg_week():
    return bg_dark(210)


def bg8():
    c = bg_dark(208)
    st = Image.open(os.path.join(A, "art", "lesecq_staircase_chartres.jpg")).convert("RGB")
    st = st.crop((0, int(st.height * 0.05), st.width, int(st.height * 0.82)))
    s = p(3.0) / st.height
    st = st.resize((int(st.width * s), p(3.0)), Image.LANCZOS)
    ht = mixed_halftone(st.convert("RGBA"), cell=6)
    c.alpha_composite(ht, (p(0.2), H - ht.height))
    tw = Image.open(os.path.join(A, "art", "talbot_the_ladder.jpg")).convert("RGB")
    tw = tw.crop((int(tw.width * 0.1), int(tw.height * 0.1), int(tw.width * 0.9), int(tw.height * 0.9)))
    s = p(2.4) / tw.height
    tw = tw.resize((int(tw.width * s), p(2.4)), Image.LANCZOS)
    ht2 = mixed_halftone(tw.convert("RGBA"), cell=6)
    c.alpha_composite(ht2, (W - ht2.width - p(0.15), H - ht2.height))
    return c


# ======================================================================
#                                SLIDES
# ======================================================================
NAME_LINE = [[("Орындаған: ", {"bold": True}), ("Нүсіпжан Жансейіт", {}), ("   ·   Тобы: ", {"bold": True}),
              ("ИС-25-3К", {})]]

# ---------------- 1 ----------------
s = new_slide(1, lambda: bg_light(201), "Ашық басты қара силуэт, үстінде көк сызба; көк жыртылған қағаз жолақтары",
              "Сәлеметсіздер ме! Менің тақырыбым — көшбасшылық қасиеттерді дамыту. Көшбасшы болып туылмайды, "
              "көшбасшы болып қалыптасады. Бүгін соның жолдарын қарастырамыз.")
title_holder(s, "Көшбасшылық қасиеттерді дамыту")
put(s, "tearA", -0.6, 4.05, w=8.2, name="!!tearA", rot=-7)
put(s, "tearB", 8.3, -0.95, w=2.3, name="!!tearB", rot=10)
put(s, "star_w", 8.7, 0.05, w=1.05, name="!!star")
put(s, "figure", 0.15, 1.15, h=4.5, name="Figure")
put(s, "scribble", 0.55, -0.15, w=2.5, name="!!scribble")
put(s, "t1", 3.75, 1.0, w=5.7, name="!!title")
add_text(s, 4.6, 0.45, 2.0, 0.3, "2026", size=14, color=BLACK, name="Year")
add_text(s, 3.8, 3.12, 5.4, 0.7, ["өзіңді басқарудан —", "команданы жетелеуге дейін"], size=17, bold=True,
         color=BLACK, name="Subtitle")
add_text(s, 3.8, 3.95, 5.4, 0.3, NAME_LINE, size=11, color=BLACK, name="Name")
side_caption(s, 8.25, 4.35, ["кіші қадам —", "үлкен", "өзгеріс"])

# ---------------- 2 ----------------
s = new_slide(2, bg2, "Полутонды ақ-қара портреттің көз аймағы, үстінде көк сызба",
              "Көшбасшылық — бұл лауазым емес, адамдарды ортақ мақсатқа жетелей білу қабілеті. Оны туа біткен қасиет "
              "деп ойлау қате: көшбасшылық дағдыларын әр адам жаттығу арқылы дамыта алады.")
title_holder(s, "Көшбасшылық дегеніміз не?")
put(s, "tearA", -1.2, 4.45, w=6.8, name="!!tearA", rot=-4)
put(s, "tearB", 10.6, -1.5, w=2.4, name="!!tearB", rot=10)
put(s, "star_w", 11.0, 0.2, w=1.3, name="!!star")
put(s, "scribble", 5.9, 0.9, w=3.2, name="!!scribble", rot=-12)
put(s, "t2", 0.6, 0.5, w=4.5, name="!!title")
add_text(s, 0.6, 2.05, 4.4, 1.3,
         [[("Көшбасшылық — ", {"bold": True}), ("лауазым емес, адамдарды ", {}),
           ("ортақ мақсатқа жетелей білу", {"bold": True}), (" қабілеті.", {})],
          [("Ол туа бітпейді — жаттығу арқылы дамиды.", {})]],
         size=14, color=BLACK, name="Definition", line=1.05)
for i, (t, d) in enumerate([("БАҒЫТ", "мақсатты көрсетеді"), ("ШАБЫТ", "адамды жігерлендіреді"), ("ЖАУАП", "шешімге жауап береді")]):
    x = 0.6 + i * 1.5
    add_text(s, x, 3.45, 1.4, 0.55, [[(t, {"bold": True, "color": BLUE, "size": 13})], [(d, {})]],
             size=10, color=BLACK, name=f"Fact {t}")

# ---------------- 3 ----------------
s = new_slide(3, bg3, "Қара мыжылған қағаз фонындағы төрт ұяшық: көз, қалқан, сөйлесу және жүрек белгілері",
              "Көшбасшының төрт негізгі қасиеті бар. Көрегендік — болашақты көре білу. Жауапкершілік — шешімге жауап "
              "беру. Коммуникация — анық сөйлеп, тыңдай білу. Эмпатия — адамды түсіну.")
title_holder(s, "Көшбасшының негізгі қасиеттері")
put(s, "tearB", -1.3, -1.75, w=3.2, name="!!tearB", rot=-18)
put(s, "tearK", 6.9, -0.4, w=3.5, name="!!tearK", rot=6)
put(s, "tearA", -1.0, 6.2, w=8.2, name="!!tearA", rot=-7)
put(s, "star_w", 8.6, 0.45, w=0.95, name="!!star")
put(s, "scribble", 11.5, 1.0, w=2.5, name="!!scribble")
put(s, "t3", 0.6, 0.45, w=5.6, name="!!title")
cells = [("eye", "КӨРЕГЕНДІК", "болашақты көре білу"), ("shield", "ЖАУАПКЕРШІЛІК", "шешімге жауап беру"),
         ("chat", "КОММУНИКАЦИЯ", "анық сөйлеп, тыңдау"), ("heart", "ЭМПАТИЯ", "адамды түсіну")]
for i, (ic, t, d) in enumerate(cells):
    obj(f"ic_{ic}", icon(ic))
    x = 0.6 + i * 2.2
    put(s, f"ic_{ic}", x + 0.75, 2.45, w=0.7, name=f"Icon {t}")
    add_text(s, x + 0.15, 3.55, 1.9, 0.6, [[(t, {"bold": True, "size": 13})], [(d, {})]],
             size=10, color=WHITE2, name=f"Cell {t}")
# ұяшық сызықтары — мәтін рамкасы ретінде
for i in range(4):
    sh = s.shapes.add_shape(1, Inches(0.6 + i * 2.2), Inches(2.2), Inches(2.2), Inches(2.25))
    sh.fill.background()
    sh.line.color.rgb = RGBColor(*WHITE2)
    sh.line.width = Pt(0.75)
    sh.name = f"Cell frame {i + 1}"

# ---------------- 3b: эмоциялық интеллект ----------------
s = new_slide(31, bg_ei, "Көк дөңгелек аясындағы полутонды мүсін басы — эмоциялық интеллект",
              "Психолог Дэниел Гоулманның зерттеуі бойынша, табысты көшбасшылардың басты айырмашылығы — жоғары "
              "эмоциялық интеллект. Оның бес құрамдас бөлігі бар: өзін тану, өзін басқару, мотивация, эмпатия және "
              "әлеуметтік дағдылар.")
title_holder(s, "Эмоциялық интеллект")
put(s, "tearB", -0.5, -1.0, w=2.4, name="!!tearB", rot=14)
put(s, "tearA", -1.0, 6.2, w=8.2, name="!!tearA", rot=-7)
put(s, "tearK", 11.0, 6.0, w=3.5, name="!!tearK")
put(s, "star_w", 0.2, 0.05, w=0.95, name="!!star")
put(s, "scribble", 11.5, 1.0, w=2.5, name="!!scribble")
put(s, "t_ei", 5.0, 0.35, w=3.0, name="!!title")
add_text(s, 5.0, 1.55, 4.4, 0.35, [[("Д. Гоулман: ", {"bold": True}), ("табысты көшбасшының негізі — EQ", {})]],
         size=11, color=MID, name="Goleman")
eq = [("ӨЗІН-ӨЗІ ТАНУ", "сезіміңді түсіну"), ("ӨЗІН-ӨЗІ БАСҚАРУ", "эмоцияға ерік бермеу"),
      ("ІШКІ МОТИВАЦИЯ", "мақсатқа ұмтылу"), ("ЭМПАТИЯ", "басқаны сезіну"), ("ӘЛЕУМЕТТІК ДАҒДЫ", "сенім мен қарым-қатынас")]
for i, (t, d) in enumerate(eq):
    y = 1.95 + i * 0.6
    add_text(s, 5.0, y, 0.5, 0.6, f"{i + 1:02d}", size=12, bold=True, color=BLUE, anchor=MSO_ANCHOR.MIDDLE,
             name=f"EQ num {i + 1}")
    add_text(s, 5.55, y, 3.9, 0.6, [[(t, {"bold": True}), ("  —  " + d, {"size": 11, "color": MID})]],
             size=12, color=BLACK, anchor=MSO_ANCHOR.MIDDLE, name=f"EQ {i + 1}")

# ---------------- 4 ----------------
s = new_slide(4, bg4, "Аполлон мүсінінің полутонды басы, көздерінде көк жыртылған таспа; сол жақта нөмірленген кесте",
              "Көшбасшылықтың төрт негізгі стилі бар: авторитарлық, демократиялық, либералдық және трансформациялық. "
              "Жақсы көшбасшы бір стильде қалмайды — жағдайға қарай стилін өзгерте алады.")
title_holder(s, "Көшбасшылық стильдері")
put(s, "tearB", 6.0, 2.55, w=3.6, h=0.8, name="!!tearB", rot=-6)
put(s, "tearA", -1.0, 6.2, w=8.2, name="!!tearA", rot=-7)
put(s, "tearK", 6.6, 6.0, w=3.5, name="!!tearK", rot=6)
put(s, "star_w", 11.0, 0.2, w=1.3, name="!!star")
put(s, "t4", 0.6, 0.45, w=4.4, name="!!title")
styles = [("АВТОРИТАРЛЫҚ", "шешімді жалғыз қабылдайды"), ("ДЕМОКРАТИЯЛЫҚ", "команданың пікірін тыңдайды"),
          ("ЛИБЕРАЛДЫҚ", "еркіндік береді, аз араласады"), ("ТРАНСФОРМАЦИЯЛЫҚ", "үлгі көрсетіп, шабыттандырады")]
for i, (t, d) in enumerate(styles):
    y = 1.95 + i * 0.65
    add_text(s, 0.6, y, 0.55, 0.65, f"{i + 1:02d}", size=12, color=BLACK, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, name=f"Num {i + 1}")
    add_text(s, 1.3, y, 4.2, 0.65, [[(t, {"bold": True}), ("  —  " + d, {"size": 11})]],
             size=12, color=BLACK, anchor=MSO_ANCHOR.MIDDLE, name=f"Style {i + 1}")
side_caption(s, 7.9, 0.45, ["жағдайға қарай", "стилін өзгерт"], align=PP_ALIGN.RIGHT, w=1.5)

# ---------------- 5 ----------------
s = new_slide(5, bg5, "Көк жұлдыз фонындағы жарық есікке қарай баспалдақпен көтеріліп бара жатқан адам силуэті",
              "Көшбасшылықты дамытудың бес жолы: жауапкершілікті өзіңе ал, тыңдауды үйрен, шешім қабылдауға жаттық, "
              "кері байланыс сұра және үнемі оқы. Ең бастысы — бүгіннен бастап кішкентай қадам жасау.")
title_holder(s, "Көшбасшылықты қалай дамытамыз?")
put(s, "star_b", 6.0, 0.55, w=2.7, name="!!star")
put(s, "tearB", 10.6, 4.2, w=2.4, name="!!tearB", rot=10)
put(s, "tearA", -1.0, 6.2, w=8.2, name="!!tearA", rot=-7)
put(s, "t5", 0.6, 0.45, w=3.4, name="!!title")
steps = [("ЖАУАПКЕРШІЛІКТІ ӨЗІҢЕ АЛ", "шағын жобадан баста"), ("ТЫҢДАУДЫ ҮЙРЕН", "алдымен түсін, сосын сөйле"),
         ("ШЕШІМ ҚАБЫЛДАУҒА ЖАТТЫҚ", "уақыт шегін қой"), ("КЕРІ БАЙЛАНЫС СҰРА", "қатеңді көре біл"),
         ("ОҚЫ ЖӘНЕ ҮЙРЕН", "кітап, ментор, курстар")]
for i, (t, d) in enumerate(steps):
    y = 1.95 + i * 0.6
    add_text(s, 0.6, y, 0.55, 0.6, f"{i + 1:02d}", size=12, color=BLACK, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, name=f"Num {i + 1}")
    add_text(s, 1.3, y, 4.05, 0.6, [[(t, {"bold": True}), ("  ·  " + d, {"size": 10})]],
             size=11, color=BLACK, anchor=MSO_ANCHOR.MIDDLE, name=f"Step {i + 1}")

# ---------------- 6 ----------------
s = new_slide(6, bg6, "Қара жыртылған қағаздағы полутонды тау шыңдары және көк күн",
              "Көшбасшылыққа ең көп кедергі — ішкі кедергілер: қорқыныш, шешімсіздік, сынға төзбеу және эмоцияны "
              "басқара алмау. Әр кедергінің шешімі бар — шыңға апаратын жол әрқашан табылады.")
title_holder(s, "Көшбасшыға не кедергі?")
put(s, "tearB", 10.6, -1.5, w=2.4, name="!!tearB", rot=10)
put(s, "tearA", -1.0, 6.2, w=8.2, name="!!tearA", rot=-7)
put(s, "star_b", 11.0, 0.55, w=2.7, name="!!star")
put(s, "t6", 0.6, 0.45, w=3.7, name="!!title")
obj("arrow6", arrow_line(p(0.55), BLACK, 5, left=False))
put(s, "arrow6", 0.6, 2.05, w=0.55, name="Arrow")
obs = [("ҚОРҚЫНЫШ", "кішкентай қадамнан баста"), ("ШЕШІМСІЗДІК", "уақыт шегін қой"),
       ("СЫНҒА ТӨЗБЕУ", "кері байланысты өзің сұра"), ("ЭМОЦИЯ", "кідіріп, сосын шеш")]
add_text(s, 0.6, 2.35, 3.9, 2.6, [[(t, {"bold": True}), ("  →  " + d, {"size": 11, "color": MID})] for t, d in obs],
         size=12, color=BLACK, name="Obstacles", line=1.45)
obj("hand6", hand_text("шыңға жол бар", 70, WHITE2, rot=-10))
put(s, "hand6", 6.6, 4.1, w=2.2, name="Handwriting")

# ---------------- 7 ----------------
s = new_slide(7, bg7, "Роденнің созылған қолы мен шахмат фигурасы полутонда, ортасында көк сызба",
              "Басшы мен көшбасшы бір нәрсе емес. Басшы бұйырады, ал көшбасшы жетелейді. Басшы «мен» дейді, көшбасшы "
              "«біз» дейді. Адамдар басшыға міндетті болғандықтан, ал көшбасшыға сенгендіктен ереді.")
title_holder(s, "Басшы мен көшбасшының айырмасы")
put(s, "scribble", 5.55, 1.05, w=2.5, name="!!scribble", rot=8)
put(s, "tearA", -1.4, 4.75, w=7.2, name="!!tearA", rot=-3)
put(s, "tearB", 10.6, 4.2, w=2.4, name="!!tearB", rot=10)
put(s, "star_b", 11.0, 0.55, w=2.7, name="!!star")
put(s, "t7", 0.6, 0.45, w=3.6, name="!!title")
rows = [("бұйырады", "жетелейді"), ("«мен» дейді", "«біз» дейді"), ("қорқытады", "шабыттандырады"),
        ("нәтижені талап етеді", "үлгі көрсетеді")]
add_text(s, 0.6, 2.1, 2.2, 0.3, "БАСШЫ", size=12, bold=True, color=BLACK, name="Col boss")
add_text(s, 2.9, 2.1, 2.6, 0.3, "КӨШБАСШЫ", size=12, bold=True, color=BLUE, name="Col leader")
add_text(s, 0.6, 2.45, 2.2, 1.6, [r[0] for r in rows], size=12, color=MID, name="Boss list", line=1.3)
add_text(s, 2.9, 2.45, 2.6, 1.6, [r[1] for r in rows], size=12, bold=True, color=BLACK, name="Leader list", line=1.3)
add_text(s, 0.6, 4.3, 4.8, 0.4, "сенің үлгің — ең күшті сөз", size=13, bold=True, color=BLUE, name="Motto")

# ---------------- 7b: 7 күндік челлендж ----------------
s = new_slide(71, bg_week, "Қара фондағы жеті ұяшық — көшбасшылыққа арналған жеті күндік тапсырмалар",
              "Көшбасшылықты бір күнде үйрену мүмкін емес, бірақ күнде кішкентай қадам жасауға болады. Міне, жеті "
              "күндік челлендж: әр күні бір тапсырма. Апта соңында өзгерісті өзің байқайсың.")
title_holder(s, "7 күндік көшбасшылық челлендж")
put(s, "tearB", 7.6, -0.75, w=2.6, name="!!tearB", rot=-10)
put(s, "tearA", -1.0, 6.2, w=8.2, name="!!tearA", rot=-7)
put(s, "tearK", -0.8, -0.6, w=2.8, name="!!tearK", rot=8)
put(s, "star_w", 8.3, 0.25, w=1.0, name="!!star")
put(s, "scribble", 11.5, 1.0, w=2.5, name="!!scribble")
put(s, "t_week", 0.6, 0.45, w=3.4, name="!!title")
add_text(s, 4.3, 0.95, 3.2, 0.6, ["күн сайын — бір қадам", "апта соңында — жаңа сен"], size=11, color=WHITE2,
         name="Week caption")
days = ["Бір жиналысты немесе топтық жұмысты өзің жүргіз", "Біреуді соңына дейін тыңда, сөзін бөлме",
        "Бір шешімді 5 минутта қабылда", "Командадағы біреуге алғыс айт",
        "Достарыңнан кері байланыс сұра", "Бір қорқынышыңа қарсы қадам жаса", "Апта қорытындысын жазып ал"]
for i, t in enumerate(days):
    col, row = i % 4, i // 4
    x, y = 0.6 + col * 2.2, 1.95 + row * 1.6
    fr = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.2), Inches(1.6))
    fr.fill.background()
    fr.line.color.rgb = RGBColor(*WHITE2)
    fr.line.width = Pt(0.75)
    fr.name = f"Day frame {i + 1}"
    add_text(s, x + 0.15, y + 0.12, 1.9, 0.4, f"{i + 1}-КҮН", size=16, bold=True, color=BLUE, name=f"Day num {i + 1}")
    add_text(s, x + 0.15, y + 0.6, 1.9, 0.9, t, size=11, color=WHITE2, name=f"Day {i + 1}")
add_text(s, 7.45, 3.75, 1.9, 1.4, [[("ӘР КҮН —", {"bold": True, "color": BLUE, "size": 16})],
                                  [("бір кішкентай жеңіс", {"size": 12})]],
         size=12, color=WHITE2, anchor=MSO_ANCHOR.MIDDLE, name="Day motto")

# ---------------- 8 ----------------
s = new_slide(8, bg8, "Қара фонда «Сен де көшбасшы бола аласың» жазуы, төменде полутонды баспалдақ пен саты фотолары",
              "Қорытындылай келе: көшбасшылық — туа біткен дарын емес, күн сайын дамытуға болатын дағды. Бүгін кішкентай "
              "қадам жаса — ертең басқаларды жетелейсің. Назарларыңызға рахмет!")
title_holder(s, "Қорытынды: сен де көшбасшы бола аласың")
put(s, "tearA", 4.2, -0.75, w=7.0, name="!!tearA", rot=4)
put(s, "tearB", -0.9, -0.7, w=2.6, name="!!tearB", rot=-12)
put(s, "tearK", 11.0, 6.0, w=3.5, name="!!tearK")
put(s, "star_w", 11.0, 0.2, w=1.3, name="!!star")
put(s, "t8", 1.6, 1.05, w=6.8, name="!!title")
add_text(s, 1.6, 3.25, 6.8, 0.4, "бүгін баста — ертең жетеле", size=18, color=WHITE2, align=PP_ALIGN.CENTER,
         name="Subtitle")
obj("oval8", hand_oval("әрекет ет", col=WHITE2))
put(s, "oval8", 4.95, 3.8, w=2.0, name="Handwritten oval")
obj("arrow8", arrow_line(p(1.3), WHITE2, 5, left=True))
put(s, "arrow8", 3.45, 4.15, w=1.3, name="Arrow")
side_caption(s, 0.4, 0.35, ["ОЙЛА", "ШЕШ", "ЖЕТЕЛЕ", "ДАМЫ"], color=WHITE2, w=1.2)

finish("Koshbasshylyq_qasietter.pptx")
