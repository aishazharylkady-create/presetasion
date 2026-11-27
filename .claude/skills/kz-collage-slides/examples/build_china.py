"""«Ежелгі Қытай философиясы: Даосизм және Конфуций ілімі» — қытайлық стиль, Morph анимациясы.

Іске қосу:  python3 build_china.py
Стиль: қызыл қақпа + бұлттар, кең қалың қызыл тақырыптар, қағаз-қима толқындар, қызыл лента.
"""
from collage import *  # noqa: F401,F403

CH = os.path.join(A, "china")

RED = (222, 32, 28)
RED_D = (160, 18, 18)
RED_L = (238, 92, 78)
GOLD = (236, 176, 62)
GOLD_D = (190, 128, 36)
CREAM2 = (247, 240, 229)
CLOUD_SH = (226, 212, 194)
PINK = (246, 196, 194)
GRAY = (92, 88, 86)
INK = (38, 30, 30)
STONE = (196, 190, 182)
TEAL = (34, 112, 128)
TEAL_D = (20, 72, 88)

CJK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"


def cjk(size):
    return ImageFont.truetype(CJK, size) if os.path.exists(CJK) else None


# ---------- display type: кең қалың қаріп (Montserrat 800, көлденең созылған) ----------
def wide(text, px, color, stretch=1.28, spacing=0):
    im = text_img(text, F(MONT8, px), color, spacing=spacing)
    return im.resize((int(im.width * stretch), im.height), Image.LANCZOS)


# ---------- clouds ----------
def value_noise(h, w, scale, rng):
    gh, gw = max(2, h // scale + 2), max(2, w // scale + 2)
    g = rng.random((gh, gw)).astype(np.float32)
    return np.array(Image.fromarray(g).resize((w, h), Image.BICUBIC))


def clouds(seed, size=(W, H), sky=True, density=0.5):
    rng = np.random.default_rng(seed)
    w, h = size
    n = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for sc in (420, 210, 105, 52, 26):
        n += amp * value_noise(h, w, sc, rng)
        tot += amp
        amp *= 0.5
    n /= tot
    n = (n - n.min()) / (n.max() - n.min())
    yy = np.linspace(0, 1, h)[:, None]
    top = np.array((214, 228, 236) if sky else CREAM2, np.float32)
    bot = np.array(CREAM2, np.float32)
    base = top * (1 - yy[..., None]) + bot * yy[..., None]
    base = np.broadcast_to(base, (h, w, 3)).copy()
    a = np.clip((n - (0.62 - density * 0.3)) / 0.18, 0, 1)
    # тень: шумды төмен жылжыту
    shade = np.clip((np.roll(n, -18, axis=0) - n) * 6, 0, 1)
    cloud = np.array((252, 250, 246), np.float32) * (1 - shade[..., None]) + np.array(CLOUD_SH, np.float32) * shade[..., None]
    out = base * (1 - a[..., None]) + cloud * a[..., None]
    out += rng.normal(0, 2.0, (h, w, 1))
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).convert("RGBA")
    # пышные кучевые облака: шоғырланған дөңгелектер + астыңғы көлеңке
    rnd = random.Random(seed)
    for _ in range(int(7 * density + 3)):
        cx, cy = rnd.uniform(-0.1, 1.1) * w, rnd.uniform(0.15, 1.05) * h
        R0 = rnd.uniform(90, 190)
        m = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(m)
        for _k in range(rnd.randint(7, 12)):
            rr = R0 * rnd.uniform(0.45, 1.0)
            x = cx + rnd.uniform(-2.4, 2.4) * R0
            y = cy + rnd.uniform(-0.5, 0.25) * R0 + (abs(x - cx) / R0) * R0 * 0.18
            md.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(10))
        sh = Image.new("RGBA", (w, h), CLOUD_SH + (0,))
        sh.putalpha(m.point(lambda v: int(v * 0.9)))
        img.alpha_composite(sh)
        top = Image.new("RGBA", (w, h), (253, 251, 248, 0))
        top.putalpha(m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, 22)).filter(ImageFilter.GaussianBlur(14)))
        img.alpha_composite(top)
    return img


# ---------- architecture ----------
def roof(d, x0, x1, ytop, ybot, inset, curl, fill, line, tiles=True):
    w = x1 - x0
    pts = [(x0, ybot - curl)]
    for t in np.linspace(0, 1, 12):  # жоғары қайырылған шеті
        pts.append((x0 + w * 0.13 * t, ybot - curl * (1 - t) ** 2))
    pts += [(x1 - w * 0.13, ybot)]
    for t in np.linspace(0, 1, 12):
        pts.append((x1 - w * 0.13 * (1 - t), ybot - curl * t ** 2))
    # жоғарғы сызық: ойыс қисық
    rt = [(x1 - inset * t, ytop + (ybot - curl - ytop) * (1 - t) ** 1.8) for t in np.linspace(0, 1, 14)]
    lt = [(x0 + inset * t, ytop + (ybot - curl - ytop) * (1 - t) ** 1.8) for t in np.linspace(1, 0, 14)]
    pts += rt + lt
    d.polygon(pts, fill=fill)
    if tiles:
        for x in np.arange(x0 + w * 0.08, x1 - w * 0.08, 16):
            d.line([(x, ytop + 6), (x, ybot - 4)], fill=line, width=3)
    d.rectangle([x0 + inset - 6, ytop - 12, x1 - inset + 6, ytop + 4], fill=line)
    d.line([(x0 + w * 0.12, ybot + 3), (x1 - w * 0.12, ybot + 3)], fill=GOLD_D, width=5)


def lattice(d, box, color, step=26):
    x0, y0, x1, y1 = box
    d.rectangle(box, outline=color, width=6)
    for x in range(int(x0) + step, int(x1), step):
        d.line([(x, y0), (x, y1)], fill=color, width=3)
    for y in range(int(y0) + step, int(y1), step):
        d.line([(x0, y), (x1, y)], fill=color, width=3)


def lantern(img, cx, top, scale=1.0):
    d = ImageDraw.Draw(img)
    w, h = 110 * scale, 130 * scale
    cy = top + 90 * scale
    d.line([(cx, top), (cx, cy - h / 2)], fill=INK, width=3)
    d.rectangle([cx - w * 0.28, cy - h / 2 - 10 * scale, cx + w * 0.28, cy - h / 2 + 6 * scale], fill=GOLD)
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=RED)
    for k in (-0.3, 0, 0.3):
        d.arc([cx - w / 2 * abs(k) * 2.2 - 4, cy - h / 2, cx + w / 2 * abs(k) * 2.2 + 4, cy + h / 2], 0, 360, fill=RED_D, width=3)
    d.rectangle([cx - w * 0.28, cy + h / 2 - 6 * scale, cx + w * 0.28, cy + h / 2 + 10 * scale], fill=GOLD)
    for k in range(-3, 4):
        d.line([(cx + k * 4 * scale, cy + h / 2 + 10 * scale), (cx + k * 5 * scale, cy + h / 2 + 70 * scale)], fill=RED_D, width=3)
    cf = cjk(int(46 * scale))
    if cf:
        d.text((cx, cy), "福", font=cf, fill=GOLD, anchor="mm")


def gate():
    """Қызыл қытай қақпасы; ортасындағы арка мөлдір (Morph арқылы ішіне «кіру» үшін)."""
    S = 1400
    img = Image.new("RGBA", (S, 1320), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # тас негіз
    d.rectangle([250, 1200, 1150, 1260], fill=STONE)
    d.rectangle([210, 1250, 1190, 1310], fill=(176, 170, 162))
    # қабырға
    d.rectangle([300, 560, 1100, 1210], fill=RED)
    d.rectangle([300, 560, 340, 1210], fill=RED_D)
    d.rectangle([1060, 560, 1100, 1210], fill=RED_D)
    lattice(d, (365, 640, 560, 1120), GOLD)
    lattice(d, (840, 640, 1035, 1120), GOLD)
    # арка жиегі
    d.rounded_rectangle([522, 610, 878, 1215], radius=178, fill=GOLD)
    d.rounded_rectangle([540, 628, 860, 1215], radius=160, fill=RED_D)
    # маңдайша
    d.rectangle([250, 500, 1150, 565], fill=RED_D)
    for x in range(270, 1140, 36):
        d.rectangle([x, 520, x + 20, 545], fill=GOLD)
    d.rectangle([600, 470, 800, 590], fill=GOLD)
    d.rectangle([612, 482, 788, 578], fill=RED_D)
    cf = cjk(78)
    if cf:
        d.text((700, 530), "道德", font=cf, fill=GOLD, anchor="mm")
    roof(d, 170, 1230, 395, 492, 230, 70, RED, RED_D)
    # жоғарғы қабат
    d.rectangle([470, 255, 930, 400], fill=RED)
    lattice(d, (500, 280, 900, 385), GOLD, step=30)
    roof(d, 360, 1040, 140, 262, 170, 62, RED, RED_D)
    d.ellipse([680, 92, 720, 132], fill=GOLD)
    for x in (480, 920):
        d.ellipse([x - 18, 112, x + 18, 148], fill=GOLD)
    lantern(img, 245, 450, 1.0)
    lantern(img, 1155, 450, 1.0)
    # арканы мөлдір ету
    hole = Image.new("L", img.size, 0)
    ImageDraw.Draw(hole).rounded_rectangle([548, 636, 852, 1250], radius=152, fill=255)
    a = np.array(img.split()[-1])
    a[np.array(hole) > 0] = 0
    img.putalpha(Image.fromarray(a))
    return img, (548, 636, 852, 1210)


def pagoda(w, tiers, seed=0):
    tier_h = int(w * 0.42)
    hgt = tier_h * tiers + int(w * 0.5)
    img = Image.new("RGBA", (int(w * 1.3), hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = img.width / 2
    y = hgt
    bw = w * 0.62
    for t in range(tiers):
        body_h = tier_h * 0.55
        d.rectangle([cx - bw / 2, y - body_h, cx + bw / 2, y], fill=RED)
        for k in range(1, 4):
            xx = cx - bw / 2 + bw * k / 4
            d.line([(xx, y - body_h), (xx, y)], fill=RED_D, width=4)
        d.rectangle([cx - bw / 2, y - body_h, cx + bw / 2, y - body_h + 10], fill=GOLD_D)
        y -= body_h
        rw = bw * 1.55
        roof(d, cx - rw / 2, cx + rw / 2, y - tier_h * 0.45, y + 4, rw * 0.3, tier_h * 0.22, RED_D, (120, 12, 12))
        y -= tier_h * 0.45
        bw *= 0.86
    d.line([(cx, y), (cx, y - w * 0.35)], fill=GOLD_D, width=8)
    for k in range(3):
        d.ellipse([cx - 14 + k * 2, y - 40 - k * 34, cx + 14 - k * 2, y - 12 - k * 34], fill=GOLD)
    return img


def temple_of_heaven(w):
    hgt = int(w * 1.05)
    img = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w / 2
    # мәрмәр террасалар
    for k, (ww, yy) in enumerate([(1.0, 0.94), (0.86, 0.88), (0.72, 0.82)]):
        d.rectangle([cx - w * ww / 2, hgt * yy, cx + w * ww / 2, hgt * (yy + 0.06)], fill=(240, 236, 228))
        for x in np.arange(cx - w * ww / 2, cx + w * ww / 2, 14):
            d.line([(x, hgt * yy), (x, hgt * (yy + 0.025))], fill=STONE, width=2)
    y = hgt * 0.82
    for k, (bw, rw, rh) in enumerate([(0.5, 0.78, 0.13), (0.42, 0.62, 0.12), (0.32, 0.46, 0.13)]):
        bh = hgt * 0.09
        d.rectangle([cx - w * bw / 2, y - bh, cx + w * bw / 2, y], fill=RED)
        for x in np.arange(cx - w * bw / 2 + 10, cx + w * bw / 2, 22):
            d.line([(x, y - bh), (x, y)], fill=RED_D, width=4)
        d.rectangle([cx - w * bw / 2, y - bh, cx + w * bw / 2, y - bh + 10], fill=(70, 150, 120))
        y -= bh
        top = y - hgt * rh
        d.polygon([(cx - w * rw / 2, y), (cx - w * rw * 0.18, top), (cx + w * rw * 0.18, top), (cx + w * rw / 2, y)], fill=TEAL)
        d.ellipse([cx - w * rw / 2, y - 14, cx + w * rw / 2, y + 14], fill=TEAL_D)
        for x in np.arange(cx - w * rw * 0.45, cx + w * rw * 0.45, 12):
            d.line([(x, y - 2), (cx + (x - cx) * 0.38, top + 4)], fill=TEAL_D, width=2)
        d.rectangle([cx - w * rw * 0.18, top - 4, cx + w * rw * 0.18, top + 6], fill=GOLD_D)
        y = top
    d.ellipse([cx - 22, y - 56, cx + 22, y - 12], fill=GOLD)
    d.line([(cx, y - 12), (cx, y)], fill=GOLD_D, width=8)
    return img


# ---------- ornaments ----------
def flower(r, color=RED, petals=5):
    S = int(r * 2.3)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S / 2
    for k in range(petals):
        a = 2 * math.pi * k / petals - math.pi / 2
        px, py = c + r * 0.52 * math.cos(a), c + r * 0.52 * math.sin(a)
        d.ellipse([px - r * 0.52, py - r * 0.52, px + r * 0.52, py + r * 0.52], fill=color)
    d.ellipse([c - r * 0.2, c - r * 0.2, c + r * 0.2, c + r * 0.2], fill=GOLD)
    for k in range(8):
        a = 2 * math.pi * k / 8
        d.line([(c, c), (c + r * 0.34 * math.cos(a), c + r * 0.34 * math.sin(a))], fill=GOLD, width=max(2, int(r / 40)))
    return img


def plum_branch(w, h, seed=3):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    br = (74, 50, 44)

    def branch(x, y, ang, ln, wd, depth):
        if depth == 0 or ln < 20:
            return
        x2, y2 = x + ln * math.cos(ang), y + ln * math.sin(ang)
        d.line([(x, y), (x2, y2)], fill=br, width=max(2, int(wd)))
        for _ in range(rnd.randint(1, 3)):
            bx = x + (x2 - x) * rnd.uniform(0.4, 1)
            by = y + (y2 - y) * rnd.uniform(0.4, 1)
            branch(bx, by, ang + rnd.uniform(-0.8, 0.8), ln * 0.6, wd * 0.6, depth - 1)
        if depth <= 3:
            for _ in range(3):
                fx, fy = x2 + rnd.uniform(-8, 8), y2 + rnd.uniform(-8, 8)
                fl = flower(rnd.randint(9, 15), color=rnd.choice([PINK, (250, 222, 220), RED_L]))
                img.alpha_composite(fl, (int(fx - fl.width / 2), int(fy - fl.height / 2)))

    branch(-10, 40, 0.28, w * 0.45, 18, 5)
    branch(-10, 15, 0.05, w * 0.5, 13, 5)
    branch(w * 0.15, 0, 0.9, h * 0.6, 10, 4)
    return img


def scallop_hills(w, h, seed=5):
    """Қағаз-қима «сянъюнь» толқындары (қызыл және крем қатарлар)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rows = [(0.18, RED_D, 120), (0.32, RED, 110), (0.46, CREAM2, 100), (0.58, RED, 95),
            (0.72, (250, 236, 224), 90), (0.84, RED_D, 85)]
    rnd = random.Random(seed)
    for k, (yf, col, r) in enumerate(rows):
        y = h * yf
        line = tuple(max(0, c - 40) for c in col) if col[0] > 200 and col[1] < 100 else (
            RED_L if col == RED_D else (232, 200, 180))
        off = rnd.uniform(0, r)
        x = -r + off
        while x < w + r:
            rr = r * rnd.uniform(0.85, 1.15)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
            for q in (0.72, 0.46):
                d.arc([x - rr * q, y - rr * q, x + rr * q, y + rr * q], 180, 360, fill=line, width=5)
            x += rr * 1.55
        d.rectangle([0, y, w, h], fill=col)
    return img


def bonsai(h, color=RED, seed=7):
    rnd = random.Random(seed)
    w = int(h * 0.9)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(w * 0.5, h), (w * 0.45, h * 0.75), (w * 0.6, h * 0.55), (w * 0.4, h * 0.35), (w * 0.55, h * 0.18)]
    d.line(pts, fill=RED_D, width=int(h * 0.06), joint="curve")
    for (px, py) in [(w * 0.25, h * 0.42), (w * 0.72, h * 0.5), (w * 0.5, h * 0.16), (w * 0.2, h * 0.7), (w * 0.8, h * 0.28)]:
        pw, ph = w * rnd.uniform(0.28, 0.38), h * 0.12
        for k in range(4):
            cx = px - pw / 2 + pw * k / 3
            d.ellipse([cx - ph * 0.6, py - ph * 0.6, cx + ph * 0.6, py + ph * 0.5], fill=color)
        d.rectangle([px - pw / 2, py, px + pw / 2, py + ph * 0.35], fill=color)
    return img


def ribbon(w, h, pts, width, seed=11):
    """Қызыл толқынды лента (кубтық Безье осі бойымен)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    P = np.array(pts, np.float32)
    ts = np.linspace(0, 1, 160)
    B = ((1 - ts) ** 3)[:, None] * P[0] + (3 * (1 - ts) ** 2 * ts)[:, None] * P[1] + \
        (3 * (1 - ts) * ts ** 2)[:, None] * P[2] + (ts ** 3)[:, None] * P[3]
    dB = np.gradient(B, axis=0)
    nrm = np.stack([-dB[:, 1], dB[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    wv = width * (0.75 + 0.35 * np.sin(ts * math.pi * 1.6))
    left = B + nrm * wv[:, None] / 2
    right = B - nrm * wv[:, None] / 2
    poly = [tuple(p) for p in left] + [tuple(p) for p in right[::-1]]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    tex = Image.new("RGBA", (w, h), RED + (255,))
    td = ImageDraw.Draw(tex)
    rnd = random.Random(seed)
    for _ in range(90):  # бұлт өрнегі
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.randrange(18, 46)
        td.arc([x - r, y - r, x + r, y + r], 200, 340, fill=(205, 26, 24), width=4)
        td.arc([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55], 200, 340, fill=(205, 26, 24), width=3)
    tex.putalpha(m)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh.putalpha(m.point(lambda v: v * 70 // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(sh, (10, 14))
    out.alpha_composite(tex)
    return out


def gold_cloud(r):
    S = int(r * 4)
    img = Image.new("RGBA", (S, int(r * 2.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k, (dx, rr) in enumerate([(0.7, 0.6), (1.4, 0.85), (2.3, 0.75), (3.1, 0.55)]):
        cx, cy = r * dx + r * 0.3, r * 1.25
        d.ellipse([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr], fill=GOLD)
        d.arc([cx - r * rr * 0.55, cy - r * rr * 0.55, cx + r * rr * 0.55, cy + r * rr * 0.55], 150, 390, fill=GOLD_D, width=5)
    d.rectangle([r * 0.3, r * 1.25, r * 3.6, r * 1.85], fill=GOLD)
    return img


def yin_yang(r):
    S = 2 * r
    img = Image.new("RGBA", (S + 24, S + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    o = 12
    d.ellipse([o - 10, o - 10, o + S + 10, o + S + 10], fill=GOLD)
    d.ellipse([o, o, o + S, o + S], fill=CREAM2)
    d.pieslice([o, o, o + S, o + S], 90, 270, fill=RED)
    d.ellipse([o + r / 2, o, o + r * 1.5, o + r], fill=RED)
    d.ellipse([o + r / 2, o + r, o + r * 1.5, o + S], fill=CREAM2)
    d.ellipse([o + r - r / 7, o + r / 2 - r / 7, o + r + r / 7, o + r / 2 + r / 7], fill=CREAM2)
    d.ellipse([o + r - r / 7, o + 1.5 * r - r / 7, o + r + r / 7, o + 1.5 * r + r / 7], fill=RED)
    return img


def frame(img, w, h, bw=10, focus=(0.5, 0.5)):
    t = cover_fit(img.convert("RGBA"), w - 2 * bw, h - 2 * bw, focus)
    out = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    out.alpha_composite(t, (bw, bw))
    return out


def ch_img(name):
    return Image.open(os.path.join(CH, name)).convert("RGBA")


# ======================================================================
#                    MORPH OBJECTS (slide-independent PNG)
# ======================================================================
OBJ = {}


def obj(name, im):
    path = os.path.join(OUT_DIR, f"china_{name}.png")
    im.save(path, optimize=True)
    OBJ[name] = (path, im.size)
    return path


def put(slide, key, x, y, w=None, h=None, name=None):
    """Суретті дюйммен орналастыру (слайдтан тыс та болады) — Morph үшін."""
    path, (pw, ph) = OBJ[key]
    if w is None and h is None:
        w = pw / PX
    if h is None:
        h = w * ph / pw
    if w is None:
        w = h * pw / ph
    sh = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.name = name or key
    sh._element.nvPicPr.cNvPr.set("descr", "Декоративті элемент")
    return sh


gate_img, hole = gate()
obj("gate", gate_img)
obj("flower", flower(700))
obj("hills", scallop_hills(W + 40, 560))
obj("ribbon", ribbon(1500, 1500, [(80, -60), (820, 380), (300, 860), (1060, 1560)], 620))
obj("sun", Image.new("RGBA", (10, 10)))
sun = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
ImageDraw.Draw(sun).ellipse([0, 0, 599, 599], fill=PINK + (255,))
obj("sun", sun.filter(ImageFilter.GaussianBlur(2)))
obj("yy", yin_yang(330))

# titles (Morph «!!title»)
TITLES = {
    3: ["ДАОСИЗМ АҒЫМЫ"],
    4: ["ДАО — ДҮНИЕНІҢ", "ҚАЙНАР КӨЗІ"],
    5: ["ҚАРАМА-ҚАРСЫЛЫҚ ЖӘНЕ ТАНЫМ"],
    6: ["МОРАЛЬ ЖӘНЕ", "САЯСАТ"],
    7: ["КОНФУЦИЙ", "ІЛІМІ"],
}
for k, lines in TITLES.items():
    ims = [wide(t, 64, RED) for t in lines]
    tw = max(i.width for i in ims)
    th = sum(i.height for i in ims) + 22 * (len(ims) - 1)
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    y = 0
    for i in ims:
        im.alpha_composite(i, (0, y))
        y += i.height + 22
    obj(f"title{k}", im)


# ======================================================================
#                              BACKGROUNDS
# ======================================================================
def bg1():
    return clouds(1, sky=True, density=0.55)


def bg2():
    c = clouds(2, sky=True, density=0.5)
    pl = pagoda(400, 3)
    drop_shadow(c, pl, (-110, H - pl.height + 30), blur=12, alpha=60)
    pr = pagoda(430, 3, seed=2)
    drop_shadow(c, pr, (W - pr.width + 120, H - pr.height + 40), blur=12, alpha=60)
    tp = temple_of_heaven(640)
    drop_shadow(c, tp, (W // 2 - tp.width // 2, H - tp.height + 160), blur=14, alpha=70)
    return c


def bg3():
    c = clouds(3, sky=False, density=0.45)
    # коллаж (оң жақ)
    land = ch_img("liu_yanchong_landscape.jpg")
    wall = ch_img("thomson_great_wall.jpg")
    wall = wall.crop((int(wall.width * 0.27), int(wall.height * 0.18), int(wall.width * 0.9), int(wall.height * 0.62)))
    a = frame(land, p(3.55), p(1.75), focus=(0.15, 0.5))
    b = frame(wall, p(1.7), p(1.7))
    e = frame(land, p(1.7), p(1.7), focus=(0.85, 0.5))
    drop_shadow(c, a, (p(5.9), p(1.4)), blur=12, alpha=70)
    drop_shadow(c, b, (p(5.9), p(3.35)), blur=12, alpha=70)
    drop_shadow(c, e, (p(7.75), p(3.35)), blur=12, alpha=70)
    return c


def bg4():
    c = Image.new("RGBA", (W, H), (251, 247, 242, 255))
    c.alpha_composite(clouds(4, sky=False, density=0.25))
    veil = Image.new("RGBA", (W, H), (252, 249, 245, 150))
    c.alpha_composite(veil)
    br = plum_branch(p(3.6), p(1.6))
    c.alpha_composite(br, (0, p(0.05)))
    lz = Image.open(os.path.join(CH, "cut_laozi_gilt.png")).convert("RGBA")
    s = p(3.7) / lz.height
    lz = lz.resize((int(lz.width * s), p(3.7)), Image.LANCZOS)
    disc(c, (p(8.05), p(3.55)), p(1.45), (250, 224, 218))
    drop_shadow(c, lz, (p(8.05) - lz.width // 2, H - lz.height + p(0.05)), blur=14, alpha=90)
    return c


def bg5():
    c = Image.new("RGBA", (W, H), (251, 247, 242, 255))
    veil = clouds(5, sky=False, density=0.2)
    veil.putalpha(120)
    c.alpha_composite(veil)
    return c


def bg6():
    c = clouds(6, sky=False, density=0.4)
    veil = Image.new("RGBA", (W, H), (252, 249, 245, 120))
    c.alpha_composite(veil)
    return c


def bg7():
    c = Image.new("RGBA", (W, H), (251, 247, 242, 255))
    return c


def bg8():
    c = Image.new("RGBA", (W, H), (251, 247, 242, 255))
    veil = clouds(8, sky=False, density=0.25)
    veil.putalpha(90)
    c.alpha_composite(veil)
    return c


# ======================================================================
#                                SLIDES
# ======================================================================
GW, GH = OBJ["gate"][1]
G_IN_W = 5.5                       # 1-слайдтағы қақпа ені (дюйм)
G_X, G_Y = 5.0 - G_IN_W / 2, 5.625 - G_IN_W * GH / GW + 0.05


def gate_zoom(slide):
    """Қақпаны арка бүкіл слайдты жабатындай етіп үлкейту (Morph «кіру» әсері)."""
    hx0, hy0, hx1, hy1 = hole
    scale_in = 1.18 * max(10 / ((hx1 - hx0) / PX), 5.625 / ((hy1 - hy0) / PX))  # дюйм/дюйм
    w = GW / PX * scale_in
    hcx = (hx0 + hx1) / 2 / PX * scale_in
    hcy = (hy0 + hy1) / 2 / PX * scale_in
    put(slide, "gate", 5.0 - hcx, 2.81 - hcy, w=w, name="!!gate")


BODY = GRAY

# ---------------- 1 ----------------
s = new_slide(1, bg1, "Аспандағы бұлттар фонында қызыл қытай қақпасы мен шамдар",
              "Сәлеметсіздер ме! Бүгін Ежелгі Қытайдың екі ұлы ілімі — даосизм мен Конфуций ілімі туралы айтамын. "
              "Қақпадан өтіп, ежелгі философия әлеміне кірейік.")
title_holder(s, "Ежелгі Қытай философиясы")
put(s, "gate", G_X, G_Y, w=G_IN_W, name="!!gate")
add_text(s, 0.6, 0.45, 3.2, 0.3, "ФИЛОСОФИЯ", size=11, bold=True, color=RED, name="Corner left")
add_text(s, 6.2, 0.45, 3.2, 0.3, "ҮЙ ТАПСЫРМАСЫ · 2026", size=11, bold=True, color=RED, align=PP_ALIGN.RIGHT,
         name="Corner right")

# ---------------- 2 ----------------
s = new_slide(2, bg2, "Қызыл пагодалар мен Аспан храмы бұлттар арасында",
              "Тақырыбымыз — Ежелгі Қытай философиясы: даосизм және Конфуций ілімі. Бұл екі ілім екі мың жылдан "
              "астам уақыт бойы Қытай мәдениеті мен мемлекетінің негізі болып келеді.")
title_holder(s, "Ежелгі Қытай философиясы: Даосизм және Конфуций ілімі")
t_top = wide("ЕЖЕЛГІ ҚЫТАЙ", 150, RED)
t_bot = wide("ФИЛОСОФИЯСЫ", 150, RED)
obj("title2a", t_top)
obj("title2b", t_bot)
put(s, "title2a", 5.0 - 6.0 / 2, 0.45, w=6.0, name="!!title")
put(s, "title2b", 5.0 - 6.9 / 2, 1.32, w=6.9, name="Title line 2")
add_text(s, 1.5, 2.25, 7.0, 0.4, "Даосизм және Конфуций ілімі", size=18, bold=True, color=INK,
         align=PP_ALIGN.CENTER, name="Subtitle")
add_text(s, 1.0, 2.68, 8.0, 0.3,
         [[("Орындаған: ", {"bold": True}), ("Нүсіпжан Жансейіт", {}), ("     Тобы: ", {"bold": True}), ("ИС-25-3К", {}),
           ("     2026", {"bold": True, "color": RED})]],
         size=12, color=INK, align=PP_ALIGN.CENTER, name="Info line")
gate_zoom(s)

# ---------------- 3 ----------------
s = new_slide(3, bg3, "Коллаж: Лю Яньчунның тау пейзажы және Ұлы Қытай қорғаны (Дж. Томсон суреті)",
              "Даосизмнің негізін қалаған — Лао-Цзы, ол біздің заманымызға дейінгі VI–V ғасырларда өмір сүрген. "
              "Оның ойларын шәкірттері «Даодэцзин» кітабына жинақтады. Негізгі ұғымдар — Дао, Де, инь-ян және у-вэй.")
title_holder(s, "Даосизм ағымы")
put(s, "flower", -5.5, 0.2, w=4.6, name="!!flower")
put(s, "title3", 0.95, 0.72, h=0.42, name="!!title")
fl_small = flower(60)
obj("flower_small", fl_small)
put(s, "flower_small", 0.55, 0.75, w=0.36, name="Bullet flower")
add_text(s, 0.6, 1.45, 4.7, 1.1,
         [[("Негізін қалаушы — ", {}), ("Лао-Цзы", {"bold": True, "color": INK}), (" (б.з.д. VI–V ғ.).", {})],
          [("Ойларын шәкірттері б.з.д. IV ғасырда ", {}), ("«Даодэцзин»", {"bold": True, "color": INK}),
           (" кітабына жинақтаған.", {})]],
         size=13, color=BODY, name="Intro", line=1.1)
add_bullets(s, 0.6, 2.75, 4.8, 2.4, [
    [("Дао", {"bold": True, "color": RED}), (" — Дүниенің бастауы әрі заңы", {})],
    [("Де", {"bold": True, "color": RED}), (" — Дао тудырған заттар әлемі", {})],
    [("Инь мен Ян", {"bold": True, "color": RED}), (" — заттарды қалыптастыратын күштер", {})],
    [("У-вэй", {"bold": True, "color": RED}), (" — табиғи жолға кедергі жасамау", {})],
], size=13, color=BODY, bullet_color=RED, space=8, name="Concepts")

# ---------------- 4 ----------------
s = new_slide(4, bg4, "Алхоры бұтағы, қызғылт күн және Лао-Цзының алтындалған мүсіні",
              "Лао-Цзы бойынша Дао — мәңгілік, өзгермейтін және атауы жоқ бастау, ол — бейболмыс. "
              "Дао заттарды тудырады, Де оларды асырайды. Барлық заттар ақырында Даоға қайта оралады.")
title_holder(s, "Даосизмнің онтологиясы: Дао — Дүниенің қайнар көзі")
put(s, "sun", 0.35, 0.2, w=1.45, name="!!sun")
put(s, "flower", 11.0, 0.2, w=4.6, name="!!flower")
put(s, "hills", -0.1, 5.75, w=10.2, name="!!hills")
put(s, "title4", 0.6, 1.85, h=0.86, name="!!title")
add_bullets(s, 0.6, 2.95, 5.4, 1.9, [
    "Мәңгілік, өзгермейді, бітімсіз, танылмайды — оның аты жоқ",
    [("Ол — «ешнәрсе, ", {}), ("бейболмыс", {"bold": True, "color": INK}), ("», бүкіл өмірдің терең қақпасы", {})],
    "Нақты заттар қозғалыста, ақырында Даоға айналады",
    [("Дао заттарды тудырады, ", {}), ("Де", {"bold": True, "color": INK}), (" оларды асырайды", {})],
], size=13, color=BODY, bullet_color=RED, space=7, name="Ontology")
add_text(s, 0.6, 4.85, 5.6, 0.6,
         [[("«Адам — жерге, жер — аспанға, аспан — Даоға, Дао — өзіне бағынады»", {"italic": True, "bold": True})]],
         size=13, color=RED, name="Quote")

# ---------------- 5 ----------------
s = new_slide(5, bg5, "Төменде қағаз-қима қызыл толқындар мен бонсай ағаштары",
              "Даосизмде қарама-қайшылықтар бірін-бірі тудырады: сұлулық пен түрсіздік, болмыс пен бейболмыс. "
              "Ұлы нәрсе кішіден басталады. Ал Даоны сезім арқылы тани алмаймыз — адам тыныштыққа жеткенде ғана Дүниеге тереңдейді.")
title_holder(s, "Даосизмдегі қарама-қарсылық және таным")
put(s, "hills", -0.1, 3.3, w=10.2, name="!!hills")
put(s, "sun", 11.5, -2.0, w=1.9, name="!!sun")
tr = bonsai(p(2.0))
obj("tree", tr)
obj("tree_r", tr.transpose(Image.FLIP_LEFT_RIGHT))
put(s, "tree", 0.1, 2.0, h=2.0, name="Tree left")
put(s, "tree_r", 8.25, 1.9, h=2.0, name="Tree right")
put(s, "title5", 5.0 - 7.2 / 2, 0.55, w=7.2, name="!!title")
add_text(s, 1.7, 1.18, 6.6, 0.85,
         [[("Сұлулық пен түрсіздік, жақсылық пен жамандық, болмыс пен бейболмыс ", {}),
           ("бірін-бірі тудырады.", {"bold": True, "color": INK})],
          [("«Қарама-қарсылыққа айналу — даоның қозғалысы»", {"bold": True, "color": RED, "italic": True})]],
         size=13, color=BODY, align=PP_ALIGN.CENTER, name="Dialectic", line=1.1)
add_text(s, 1.9, 2.25, 6.2, 0.85,
         [[("Таным: ", {"bold": True, "color": INK}),
           ("Даоны сезім арқылы тануға болмайды; іңкәрліктен арылып, тыныштыққа жеткенде ғана Дүниеге тереңдейміз.", {})],
          [("Ұлы нәрсе кішіден басталады; кім өз шегін білсе, қауіптен құтылады.", {})]],
         size=12, color=BODY, align=PP_ALIGN.CENTER, name="Knowledge", line=1.1)

# ---------------- 6 ----------------
s = new_slide(6, bg6, "Қызыл-крем инь-ян белгісі бұлттар арасында",
              "Даосизмнің этикалық идеалы — жақсылық жасауға ұмтылмау, «күреспей-ақ жеңіске жету». Ел у-вэй, яғни "
              "әрекетсіздік арқылы басқарылуы керек. Даостар байлыққа, тәкаппарлыққа және соғысқа қарсы болған.")
title_holder(s, "Даосизмнің моральдық, әлеуметтік-саяси көзқарастары")
put(s, "hills", -0.1, 5.75, w=10.2, name="!!hills")
put(s, "ribbon", -8.5, -8.0, w=7.8, name="!!ribbon")
put(s, "yy", 0.75, 1.3, w=3.3, name="Yin yang")
put(s, "title6", 4.6, 0.5, h=0.86, name="!!title")
add_bullets(s, 4.6, 1.6, 4.9, 3.7, [
    [("Этикалық идеал: ", {"bold": True, "color": INK}), ("жақсылық жасауға ұмтылмау — «Күреспей-ақ жеңіске жетеді»", {})],
    [("У-вэй: ", {"bold": True, "color": INK}), ("ел ешнәрсе жасамау арқылы, табиғи жолмен басқарылады", {})],
    [("Ең жақсы билеуші ", {"bold": True, "color": INK}), ("— халық тек оның бар екенін ғана біледі", {})],
    [("Байлық пен тәкаппарлыққа қарсы: ", {"bold": True, "color": INK}), ("«Ең бақытсыздық — өз іңкәрінің шегін білмеуде»", {})],
    [("Соғысқа қарсы: ", {"bold": True, "color": INK}), ("дауды бейбіт жолмен шешу, соғысты бірінші бастамау", {})],
], size=13, color=BODY, bullet_color=RED, space=8, name="Moral")

# ---------------- 7 ----------------
s = new_slide(7, bg7, "Сол жақта қызыл толқынды лента, үстінде «孔子» иероглифтері мен алтын бұлттар",
              "Конфуций — б.з.д. 551–479 жылдары өмір сүрген ұлы ойшыл, негізгі еңбегі — «Лунь-юй». Оның ілімінің өзегі — "
              "бес тұрақтылық және «Өзіңе тілемейтінді басқаға да жасама» деген алтын ереже. Ізгі адам талапты өзіне қояды.")
title_holder(s, "Конфуций ілімі — Қытайдың моральдық философиясы")
put(s, "ribbon", -1.6, -1.4, w=7.8, name="!!ribbon")
art7 = Image.new("RGBA", (p(4.0), p(4.6)), (0, 0, 0, 0))
cf = cjk(p(1.25))
if cf:
    ImageDraw.Draw(art7).text((p(2.0), p(1.0)), "孔", font=cf, fill=GOLD, anchor="mm")
    ImageDraw.Draw(art7).text((p(2.0), p(2.35)), "子", font=cf, fill=GOLD, anchor="mm")
gc = gold_cloud(60)
art7.alpha_composite(gc, (p(0.2), p(3.4)))
art7.alpha_composite(gold_cloud(45), (p(2.4), p(3.75)))
obj("art7", art7)
put(s, "art7", 0.55, 0.45, w=4.0, name="Confucius characters")
put(s, "title7", 5.3, 0.45, h=0.86, name="!!title")
add_text(s, 5.3, 1.5, 4.2, 0.6,
         [[("Конфуций", {"bold": True, "color": INK}), (" (б.з.д. 551–479) — ұлы ойшыл, тәрбиеші. Негізгі еңбегі — ", {}),
           ("«Лунь-юй»", {"bold": True, "color": INK})]],
         size=12, color=BODY, name="Bio")
add_text(s, 5.3, 2.12, 4.2, 0.3, "БЕС ТҰРАҚТЫЛЫҚ (У-ЧАН)", size=11, bold=True, color=RED, name="Label")
consts = [("仁", "жэнь", "адамгершілік"), ("义", "и", "әділеттілік"), ("礼", "ли", "әдеттілік"),
          ("智", "чжи", "даналық"), ("信", "синь", "сенімділік")]
for i, (hz, py, kz) in enumerate(consts):
    ci = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(ci).ellipse([0, 0, 159, 159], fill=RED)
    f = cjk(90)
    if f:
        ImageDraw.Draw(ci).text((80, 78), hz, font=f, fill=WHITE, anchor="mm")
    obj(f"c{i}", ci)
    x = 5.3 + i * 0.86
    put(s, f"c{i}", x + 0.12, 2.48, w=0.52, name=f"Const {py}")
    add_text(s, x - 0.08, 3.05, 0.92, 0.42, [[(py, {"bold": True, "color": INK})], [(kz, {"size": 10})]],
             size=11, color=BODY, align=PP_ALIGN.CENTER, name=f"Const text {py}")
add_text(s, 5.3, 3.65, 4.2, 0.55,
         [[("Алтын ереже: ", {"bold": True, "color": RED}),
           ("«Өзіңе тілемейтінді басқаға да жасама»", {"bold": True, "italic": True, "color": INK})]],
         size=12, color=BODY, name="Golden rule")
add_text(s, 5.3, 4.3, 4.2, 0.9,
         [[("Цзюнь-цзы", {"bold": True, "color": INK}), (" (ізгі адам) талапты өзіне қояды, ", {}),
           ("сяо-жэнь", {"bold": True, "color": INK}), (" (ұсақ адам) — басқаға. Ата-ананы сыйлау, «алтын орта», "
                                                       "дәстүрді сақтау — ілімнің өзегі.", {})]],
         size=12, color=BODY, name="Junzi")

# ---------------- 8 ----------------
s = new_slide(8, bg8, "Ақ фондағы «Рақмет!» жазуы, қызыл лента слайдтан шығып барады",
              "Қорытындылай келе, даосизм табиғи жолмен өмір сүруге, ал Конфуций ілімі мораль мен тәртіпке шақырады. "
              "Екеуі де бүгінгі адамға даналық сабақ береді. Назарларыңызға рахмет!")
title_holder(s, "Қорытынды. Рақмет!")
put(s, "ribbon", 10.6, 6.0, w=7.8, name="!!ribbon")
obj("thanks1", wide("РАҚМЕТ!", 150, RED))
obj("thanks2", wide("НАЗАРЛАРЫҢЫЗҒА", 80, INK))
put(s, "thanks1", 1.2, 1.25, w=4.9, name="!!title")
obj("branch8", plum_branch(p(3.4), p(1.5), seed=8).transpose(Image.FLIP_LEFT_RIGHT))
put(s, "branch8", 6.6, 0.0, w=3.4, name="Plum branch")
put(s, "flower", 8.3, 3.9, w=2.6, name="Flower corner")
put(s, "thanks2", 2.35, 2.2, w=5.8, name="Thanks line 2")
add_text(s, 1.2, 3.35, 3.7, 1.3,
         [[("ДАОСИЗМ", {"bold": True, "color": RED, "size": 12})],
          [("Табиғи жол, әрекетсіздік (у-вэй), тыныштық пен қарапайымдылық", {})]],
         size=12, color=BODY, name="Sum Dao")
add_text(s, 5.1, 3.35, 3.7, 1.3,
         [[("КОНФУЦИЙ ІЛІМІ", {"bold": True, "color": RED, "size": 12})],
          [("Мораль, тәртіп, дәстүр; бес тұрақтылық және алтын ереже", {})]],
         size=12, color=BODY, name="Sum Confucius")

finish("Ezhelgi_Qytai_filosofiyasy.pptx")
