"""«Портфолио дизайнерлерге: жинақтау және көрсету мысалдары» — коллаж-стиль презентация.

Іске қосу:  python3 build_deck.py
"""
from collage import *  # noqa: F401,F403


# ======================================================================
#                              SLIDES (art)
# ======================================================================
VANGOGH = "vangogh_selfportrait.jpg"
VERMEER = "vermeer_pitcher.jpg"
DURER = "durer_melencolia.jpg"
WAVE = "hokusai_wave.jpg"
REMBRANDT = "rembrandt_selfportrait.jpg"
ARISTOTLE = "rembrandt_aristotle.jpg"
DEGAS = "degas_dance_class.jpg"
WHEAT = "vangogh_wheatfield.jpg"
STUDIO = "bartz_artist_studio.jpg"
TOOLS = "drawing_instruments.jpg"


def slide1():
    c = paper(CREAM, 1)
    # big rust block with rounded corners + bump
    rounded_rect(c, (p(1.85), p(2.78), p(9.45), p(5.3)), 48, RUST, seed=21, shadow=True)
    disc(L("!!sun"), (p(1.85), p(4.05)), p(0.62), RUST, seed=22)
    halftone_circle(L("!!dots"), (p(9.05), p(2.62)), p(0.42), RUST_D, bg=BEIGE, step=12)
    # left collage column
    framed_circle(c, art(VANGOGH), (p(1.05), p(3.25)), p(0.52), focus=(0.5, 0.35))
    framed_circle(c, art(WAVE), (p(1.12), p(4.6)), p(0.36), ring=MUSTARD, ring_w=7, focus=(0.3, 0.5))
    dotted(c, [(p(1.05), p(3.9)), (p(1.05), p(4.15))], ESPRESSO, r=3)
    plus(c, (p(0.45), p(2.55)), 12, ESPRESSO)
    plus(c, (p(0.62), p(2.55)), 12, ESPRESSO)
    plus(c, (p(0.79), p(2.55)), 12, ESPRESSO)
    # vertical label
    lab = text_img("ҮЙ ТАПСЫРМАСЫ  ·  2026", F(MONT7, 22), ESPRESSO, spacing=3).rotate(90, expand=True)
    place(c, lab, p(0.28), p(0.35))
    # giant title
    big = text_img("ПОРТФОЛИО", fit_font(OSWALD, "ПОРТФОЛИО", p(8.4), 520), MUSTARD, RUST_D, 9)
    big = big.resize((p(8.55), int(big.height * p(8.55) / big.width)), Image.LANCZOS)
    place(L("!!title"), big, p(0.6), p(0.22))
    # Vermeer card + head cutout overlapping the title (collage)
    framed_rect(c, art(VERMEER), (p(5.95), p(2.5), p(7.05), p(3.9)), rot=-7, focus=(0.4, 0.3))
    head = cutout("woman.png", p(3.05))
    drop_shadow(L("!!head"), head, (p(7.05), p(1.25)), blur=16, off=(8, 14), alpha=120)
    dotted(c, [(p(6.9), p(4.6)), (p(7.5), p(4.6)), (p(7.5), p(4.95))], MUSTARD, r=3)
    ring(c, (p(9.0), p(4.55)), p(0.28), MUSTARD, 4)
    barcode(c, p(8.45), p(0.08), 22, ESPRESSO)
    # block typography
    t1 = text_img("ДИЗАЙНЕРЛЕРГЕ:", F(OSWALD, 66), CREAM, spacing=2)
    ct = L("Cover text")  # «күн» дискісінің үстінде тұруы үшін жеке қабат
    place(ct, t1, p(2.25), p(3.0))
    f = fit_font(PLAYI, "жинақтау және көрсету", p(3.5), 54)
    place(ct, text_img("жинақтау және көрсету", f, MUSTARD), p(2.25), p(3.52))
    place(ct, text_img("мысалдары", f, MUSTARD), p(2.25), p(3.9))
    return c


def slide2():
    c = paper(CREAM, 2)
    # stacked ghost words (AERIS style)
    fghost = F(OSWALD, 150)
    for i in range(4):
        g = text_img("ПОРТФОЛИО", fghost, (0, 0, 0, 0), stroke=2, stroke_fill=BEIGE + (255,))
        place(c, g, p(-0.1), p(0.15) + i * p(1.02))
    disc(L("!!sun"), (p(1.75), p(3.4)), p(1.15), RUST, seed=31)
    halftone_circle(L("!!dots"), (p(3.0), p(1.4)), p(0.35), MUSTARD, step=11)
    head = cutout("herakles.png", p(3.0))
    drop_shadow(L("!!head"), head, (p(0.65), p(1.95)), blur=16, off=(8, 14), alpha=120)
    plus(c, (p(3.35), p(4.6)), 12, ESPRESSO)
    # title
    place(L("!!title"), text_img("ДИЗАЙНЕРЛІК ПОРТФОЛИОНЫҢ", F(MONT8, 30), ESPRESSO, spacing=2), p(3.95), p(0.42))
    place(L("!!title"), text_img("ЕРЕКШЕЛІГІ", F(OSWALD, 118), RUST, RUST_D, 5), p(3.9), p(0.68))
    # torn band with steps
    torn_band(L("!!band"), p(4.05), p(5.32), RUST, 33, x0=p(3.6), x1=W + 30, amp=9)
    return c


def slide3():
    c = paper(CREAM, 3)
    torn_band(L("!!band"), p(-0.2), p(1.48), RUST, 41, top=False, amp=11)
    place(L("!!title"), text_img("ПОРТФОЛИОНЫҢ", F(MONT8, 26), CREAM, spacing=4), p(0.6), p(0.25))
    w = stagger_word("ҚҰРЫЛЫМЫ", F(OSWALD, 112), MUSTARD, RUST_D, 6, seed=4, jitter=10)
    place(L("!!title"), w, p(0.55), p(0.5))
    place(L("!!title"), text_img("мен стильдік бірлігі", F(LOBSTER, 66), CREAM), p(4.75), p(0.66))
    # four circles
    xs = [1.55, 3.85, 6.15, 8.45]
    imgs = [None, None, DURER, None]
    for i, x in enumerate(xs):
        cx, cy, r = p(x), p(2.38), p(0.62)
        if i == 0:
            disc(c, (cx, cy), r + 10, WHITE)
            disc(c, (cx, cy), r, BEIGE, seed=51)
            h = cutout("apollo.png", int(r * 1.75), outline=None)
            m = Image.new("L", c.size, 0)
            ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
            lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
            lay.alpha_composite(h, (cx - h.width // 2, cy - int(r * 0.78)))
            lay.putalpha(Image.fromarray(np.minimum(np.array(lay.split()[-1]), np.array(m))))
            c.alpha_composite(lay)
        elif i == 1:
            disc(c, (cx, cy), r + 10, WHITE)
            disc(c, (cx, cy), r, PAPER2, seed=52)
            thumbs = [VERMEER, WAVE, VANGOGH, DEGAS, WHEAT, REMBRANDT]
            for k, t in enumerate(thumbs):
                tx = cx - p(0.47) + (k % 3) * p(0.32)
                ty = cy - p(0.3) + (k // 3) * p(0.32)
                tile = warm(cover_fit(art(t), p(0.28), p(0.28)), 0.25)
                c.alpha_composite(tile, (int(tx), int(ty)))
        elif i == 2:
            framed_circle(c, art(DURER), (cx, cy), r, focus=(0.5, 0.3))
        else:
            disc(c, (cx, cy), r + 10, WHITE)
            disc(c, (cx, cy), r, MUSTARD, seed=54)
            # envelope / contact mark
            d = ImageDraw.Draw(c)
            ew, eh = p(0.6), p(0.4)
            d.rectangle([cx - ew // 2, cy - eh // 2, cx + ew // 2, cy + eh // 2], outline=ESPRESSO, width=6)
            d.line([(cx - ew // 2, cy - eh // 2), (cx, cy + 4), (cx + ew // 2, cy - eh // 2)], fill=ESPRESSO, width=6)
            plus(c, (cx + r - 6, cy - r + 10), 12, ESPRESSO)
        # pill
        rounded_rect(c, (cx - p(0.95), p(3.13), cx + p(0.95), p(3.47)), p(0.17), ESPRESSO)
        plus(c, (cx - p(0.95) - 18, p(3.3)), 7, RUST, 3)
    # unity strip
    torn_patch(c, (p(0.45), p(4.55), p(9.55), p(5.2)), WHITE, 61, amp=6)
    return c


def slide4():
    c = paper(CREAM, 4)
    torn_band(L("!!band"), p(2.85), p(6.2), ESPRESSO, 71, bottom=False, edge_color=BEIGE, amp=12)
    # title
    t = text_img("ОНЛАЙН", F(OSWALD, 104), ESPRESSO, SEPIA, 4)
    b = place(L("!!title"), t, p(0.6), p(0.28))
    place(L("!!title"), text_img("платформалар", F(PLAYI, 70), RUST), b[2] + p(0.15), p(0.47))
    plus(c, (p(9.2), p(0.45)), 12, ESPRESSO)
    halftone_circle(L("!!dots"), (p(8.7), p(0.62)), p(0.3), MUSTARD, step=11)
    # arches
    arch(L("Arches"), art(VERMEER), (p(0.95), p(1.55), p(2.95), p(3.75)), focus=(0.45, 0.25))
    arch(L("Arches"), art(DEGAS), (p(3.75), p(1.3), p(6.25), p(3.75)), focus=(0.5, 0.3))
    arch(L("Arches"), art(WAVE), (p(7.05), p(1.55), p(9.05), p(3.75)), focus=(0.3, 0.5))
    # plates under arches
    for (x0, x1) in [(0.75, 3.15), (3.55, 6.45), (6.85, 9.25)]:
        rounded_rect(L("Arches"), (p(x0), p(3.55), p(x1), p(4.42)), 18, RUST, seed=72, shadow=True)
    return c


def slide5():
    c = paper((150, 132, 116), 5, dark=True)
    # soft sepia artwork wash in background
    bg = warm(cover_fit(art(STUDIO), W, H, (0.5, 0.5)), 0.7)
    bg.putalpha(55)
    c.alpha_composite(bg)
    # search pill
    rounded_rect(c, (p(0.6), p(0.32), p(9.4), p(0.92)), p(0.3), WHITE, shadow=True)
    search_icon(c, (p(0.98), p(0.58)), 13, ESPRESSO)
    # funnel strips (left)
    torn_patch(c, (p(0.5), p(1.2), p(3.7), p(2.35)), WHITE, 81, amp=6)
    torn_patch(c, (p(0.8), p(2.55), p(3.4), p(3.55)), BEIGE, 82, amp=6)
    torn_patch(c, (p(1.15), p(3.75), p(3.05), p(4.7)), MUSTARD, 83, amp=6)
    th = [VERMEER, WAVE, VANGOGH, DEGAS, WHEAT, REMBRANDT, DURER, ARISTOTLE, STUDIO, TOOLS]
    for k, t in enumerate(th):
        tile = warm(cover_fit(art(t), p(0.27), p(0.27)), 0.3)
        c.alpha_composite(tile, (p(0.68) + k * p(0.3), p(1.32)))
    for k, t in enumerate([VERMEER, VANGOGH, WAVE, DURER]):
        tile = warm(cover_fit(art(t), p(0.38), p(0.38)), 0.25)
        c.alpha_composite(tile, (p(1.15) + k * p(0.48), p(2.67)))
    tile = warm(cover_fit(art(VANGOGH), p(0.5), p(0.5), (0.5, 0.3)), 0.2)
    fr = Image.new("RGBA", (tile.width + 10, tile.height + 10), WHITE + (255,))
    fr.alpha_composite(tile, (5, 5))
    c.alpha_composite(fr, (p(1.27), p(3.88)))
    for y in (2.42, 3.63):
        dotted(c, [(p(2.1), p(y)), (p(2.1), p(y + 0.08))], WHITE, r=3, gap=10)
    # rust panel
    rounded_rect(c, (p(4.0), p(1.2), p(8.15), p(4.75)), 26, RUST, seed=84, shadow=True)
    # sculpture on the right
    head = cutout("apollo.png", p(2.7))
    drop_shadow(L("!!head"), head, (p(8.0), p(2.35)), blur=16, off=(8, 14), alpha=130)
    # torn paper "clouds" at bottom
    torn_band(L("!!band"), p(4.95), p(6.0), WHITE, 85, bottom=False, edge_color=BEIGE, amp=14)
    return c


def slide6():
    c = paper(CREAM, 6)
    # big faded paper sheet
    torn_patch(c, (p(4.75), p(0.25), p(9.6), p(5.35)), WHITE, 91, amp=7)
    place(L("!!title"), text_img("Ситуациялық", F(PLAYI, 92), ESPRESSO), p(0.55), p(0.2))
    t = text_img("ТАПСЫРМА 1", F(OSWALD, 96), MUSTARD, RUST_D, 5)
    place(L("!!title"), t, p(0.95), p(0.88))
    # price-tag problem label
    rounded_rect(c, (p(0.6), p(1.78), p(4.4), p(2.55)), 14, RUST, seed=92, shadow=True)
    disc(c, (p(0.78), p(2.165)), 9, CREAM)
    # before / after
    framed_rect(c, art(VERMEER), (p(0.6), p(2.95), p(1.95), p(4.6)), rot=-4, focus=(0.4, 0.3), gray=True)
    framed_rect(c, art(VERMEER), (p(2.6), p(2.8), p(4.4), p(5.0)), rot=3, focus=(0.4, 0.3), warmth=0.1)
    d = ImageDraw.Draw(c)
    d.line([(p(2.05), p(3.8)), (p(2.45), p(3.8))], fill=RUST, width=6)
    d.polygon([(p(2.5), p(3.8)), (p(2.4), p(3.73)), (p(2.4), p(3.87))], fill=RUST)
    halftone_circle(L("!!dots"), (p(4.35), p(2.85)), p(0.22), RUST, step=10)
    # leader dots for solutions
    for i in range(5):
        y = p(1.18) + i * p(0.8)
        dotted(c, [(p(5.65), y + p(0.16)), (p(5.9), y + p(0.16))], MUSTARD, r=3, gap=10)
    return c


def slide7():
    c = bg7 = paper(CREAM, 7)
    rounded_rect(c, (p(0.6), p(0.3), p(2.55), p(0.58)), 8, RUST)
    place(L("!!title"), text_img("Ситуациялық", F(PLAYI, 76), ESPRESSO), p(0.55), p(0.62))
    w = stagger_word("ТАПСЫРМА 2", F(OSWALD, 96), MUSTARD, RUST_D, 6, seed=9, jitter=8, rot=5)
    place(L("!!title"), w, p(0.5), p(1.15))
    # problem card + collage
    rounded_rect(c, (p(5.2), p(0.45), p(8.0), p(1.95)), 20, ESPRESSO, seed=101, shadow=True)
    framed_rect(c, art(ARISTOTLE), (p(8.15), p(0.3), p(9.5), p(2.0)), rot=5, focus=(0.4, 0.3))
    halftone_circle(L("!!dots"), (p(5.25), p(2.15)), p(0.25), MUSTARD, step=10)
    # rust band with step circles
    c = L("!!band")  # жолақ пен қадам дөңгелектері бір қабатта
    torn_band(c, p(2.75), p(3.65), RUST, 103, amp=9)
    xs = [1.25, 3.13, 5.0, 6.87, 8.75]
    dotted(c, [(p(xs[0]), p(3.2)), (p(xs[-1]), p(3.2))], CREAM, r=3, gap=14)
    for i, x in enumerate(xs):
        disc(c, (p(x), p(3.2)), p(0.33) + 8, CREAM)
        disc(c, (p(x), p(3.2)), p(0.33), MUSTARD if i < 4 else ESPRESSO, seed=104 + i)
        n = text_img(str(i + 1), F(OSWALD, 64), ESPRESSO if i < 4 else CREAM)
        place(c, n, p(x), p(3.2), "mm")
    return bg7


def slide8():
    c = paper(ESPRESSO, 8, dark=True)
    b = place(L("!!title"), text_img("КЕРІ БАЙЛАНЫС", F(OSWALD, 98), MUSTARD, RUST_D, 5), p(0.55), p(0.22))
    place(L("!!title"), text_img("және қорытынды", F(PLAYI, 64), CREAM), b[2] + p(0.2), p(0.45))
    # cycle
    cx, cy, R = p(2.6), p(2.6), p(0.95)
    ring(c, (cx, cy), R, SEPIA, 3)
    for a in range(0, 360, 6):
        x = cx + R * math.cos(math.radians(a))
        y = cy + R * math.sin(math.radians(a))
        ImageDraw.Draw(c).ellipse([x - 3, y - 3, x + 3, y + 3], fill=MUSTARD)
    framed_circle(c, art(REMBRANDT), (cx, cy), p(0.62), ring=CREAM, ring_w=8, focus=(0.5, 0.3))
    for k, ang in enumerate([-90, 0, 90, 180]):
        x = cx + R * math.cos(math.radians(ang))
        y = cy + R * math.sin(math.radians(ang))
        disc(c, (int(x), int(y)), p(0.2) + 6, ESPRESSO)
        disc(c, (int(x), int(y)), p(0.2), RUST if k else MUSTARD, seed=111 + k)
        place(c, text_img(str(k + 1), F(OSWALD, 44), CREAM if k else ESPRESSO), int(x), int(y), "mm")
    # conclusion strip
    torn_band(L("!!band"), p(4.2), p(5.15), CREAM, 121, x0=p(0.3), x1=p(9.7), edge_color=BEIGE, amp=8)
    place(L("!!band"), text_img("Рақмет!", F(LOBSTER, 80), RUST), p(9.35), p(4.68), "rm")
    return c


# ---------------- 1 ----------------
s = new_slide(1, slide1,
              "Коллаж: «Портфолио» алып жазуы, мүсін басы, Ван Гог пен Вермеер суреттері",
              "Сәлеметсіздер ме! Бүгін дизайнерге арналған портфолионы қалай жинақтау және тиімді көрсету "
              "керектігі туралы айтамын. Презентация теориядан және екі ситуациялық тапсырмадан тұрады.")
title_holder(s, "Портфолио дизайнерлерге: жинақтау және көрсету мысалдары")
add_text(s, 2.25, 4.42, 4.6, 0.3, "Креативті мамандарға арналған визуалды портфолио", size=13, color=CREAM, name="Subtitle")
add_text(s, 2.25, 4.85, 6.9, 0.3,
         [[("Аты-жөні: ", {"bold": True}), ("____________     ", {}), ("Тобы: ", {"bold": True}), ("________     ", {}),
           ("Оқытушы: ", {"bold": True}), ("____________     ", {}), ("2026", {"bold": True, "color": MUSTARD})]],
         size=11, color=CREAM, name="Info line")

# ---------------- 2 ----------------
s = new_slide(2, slide2,
              "Геракл мүсінінің басы терракота дөңгелек аясында; астында «Міндет – Процесс – Нәтиже» схемасы",
              "Дизайнер үшін портфолио — түйіндемеден де маңызды, өйткені жұмыс берушіні нақты нәтиже қызықтырады. "
              "Әр жобаны міндеттен нәтижеге дейінгі кейс ретінде көрсеткен дұрыс. Ойлау процесін көрсету кәсіби деңгейді дәлелдейді.")
title_holder(s, "Дизайнерлік портфолионың ерекшелігі")
add_bullets(s, 4.0, 1.55, 5.4, 2.4, [
    [("Басты түйіндеме: ", {"bold": True}), ("сөз емес, жұмыс сөйлейді", {})],
    [("Визуалды: ", {"bold": True}), ("нәтиже бірден көрінеді", {})],
    [("Процесс те көрінеді: ", {"bold": True}), ("эскиз → концепция → финал", {})],
    [("Әр жоба — кейс: ", {"bold": True}), ("міндет → шешім → нәтиже", {})],
    [("Портфолионың өзі — ", {"bold": True}), ("біліктілік дәлелі", {})],
], size=15, space=7, name="Bullets")
steps = [("01", "Міндет", "бриф, мақсат"), ("02", "Процесс", "эскиз, идея"), ("03", "Нәтиже", "финал, әсер")]
for i, (n, t, sub) in enumerate(steps):
    x = 4.05 + i * 1.85
    add_text(s, x, 4.32, 0.6, 0.6, n, size=26, bold=True, color=MUSTARD, name=f"Step num {n}")
    add_text(s, x + 0.62, 4.33, 1.2, 0.3, t, size=15, bold=True, color=CREAM, name=f"Step {t}")
    add_text(s, x + 0.62, 4.63, 1.2, 0.3, sub, size=11, color=BEIGE, name=f"Step sub {t}")
    if i < 2:
        add_text(s, x + 1.55, 4.38, 0.3, 0.4, "→", size=18, bold=True, color=CREAM, name=f"Arrow {i}")

# ---------------- 3 ----------------
s = new_slide(3, slide3,
              "Төрт дөңгелек: мүсін (мұқаба), жұмыстар торы, Дюрер гравюрасы (кейс), конверт (байланыс)",
              "Логикалық құрылым көрерменге жұмыстарды оңай шолуға көмектеседі. Ең күшті жобаларды басына және соңына "
              "қою — есте қалудың тиімді тәсілі. Бірыңғай тор, шрифт және палитра портфолионы біртұтас етеді.")
title_holder(s, "Портфолионың құрылымы мен стильдік бірлігі")
cols = [("1. Мұқаба", "Кім және қандай бағыт"),
        ("2. Үздік 6–12 жоба", "Ең күштісі — басында және соңында"),
        ("3. Кейс", "Клиент, міндет, шешім, нәтиже"),
        ("4. Байланыс", "Контактілер мен әлеуметтік желілер")]
for i, (t, d) in enumerate(cols):
    x = [1.55, 3.85, 6.15, 8.45][i]
    add_text(s, x - 0.95, 3.13, 1.9, 0.34, t, size=12, bold=True, color=CREAM, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, name=f"Pill {i + 1}")
    add_text(s, x - 1.05, 3.6, 2.1, 0.75, d, size=13, color=ESPRESSO, align=PP_ALIGN.CENTER, name=f"Desc {i + 1}")
add_text(s, 0.75, 4.62, 8.6, 0.5,
         [[("Стильдік бірлік:  ", {"bold": True, "color": RUST}),
           ("бірыңғай тор (grid)  ·  1–2 шрифт  ·  тұрақты түс палитрасы  ·  бірдей мокаптар мен сурет форматы", {})]],
         size=13, color=ESPRESSO, anchor=MSO_ANCHOR.MIDDLE, name="Unity")

# ---------------- 4 ----------------
s = new_slide(4, slide4,
              "Үш арка: Вермеер, Дега және Хокусай суреттері — платформалар карточкалары",
              "Behance толық кейстерге, ал Dribbble қысқа визуалды шоттарға ыңғайлы. Бағытқа қарай ArtStation немесе "
              "жеке сайт конструкторларын пайдалануға болады. Бірақ бір платформамен шектелмей, жеке сайт немесе PDF дайындаған жөн.")
title_holder(s, "Онлайн платформалар")
plates = [(0.75, 3.15, "Behance", "Толық кейстер, жоба тарихы, Adobe экожүйесі"),
          (3.55, 6.45, "Dribbble", "Қысқа «шоттар»: UI/UX және иллюстрация"),
          (6.85, 9.25, "ArtStation", "3D және концепт-арт")]
for x0, x1, n, d in plates:
    add_text(s, x0 + 0.15, 3.6, x1 - x0 - 0.3, 0.8,
             [[(n, {"bold": True, "size": 15, "color": MUSTARD})], [(d, {})]],
             size=12, color=CREAM, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name=f"Plate {n}")
add_text(s, 0.6, 4.58, 8.8, 0.3,
         [[("Сонымен қатар:  ", {"bold": True, "color": MUSTARD}),
           ("Adobe Portfolio  ·  Tilda / Readymag  ·  Instagram  ·  Pinterest", {})]],
         size=13, color=CREAM, name="Other platforms")
add_text(s, 0.6, 4.93, 8.8, 0.35,
         [[("Кеңес:  ", {"bold": True, "color": MUSTARD}),
           ("платформаға қоса міндетті түрде жеке сайт немесе PDF-портфолио", {})]],
         size=13, color=CREAM, name="Tip")

# ---------------- 5 ----------------
s = new_slide(5, slide5,
              "Іріктеу воронкасы: көп жұмыс → үздіктері → портфолио; оң жақта Аполлон мүсіні",
              "Іріктеудің басты қағидасы — сан емес, сапа: бір әлсіз жұмыс бүкіл әсерді төмендетеді. Жұмыс беруші "
              "алғашқы пікірді бірнеше секундта қалыптастырады. Сондықтан портфолионың өз дизайны да талғамды көрсетеді.")
title_holder(s, "Визуалды материалдарды іріктеу және портфолио дизайнының маңызы")
add_text(s, 1.3, 0.32, 8.0, 0.6, "Визуалды материалдарды іріктеу және портфолио дизайнының маңызы",
         size=15, bold=True, color=ESPRESSO, anchor=MSO_ANCHOR.MIDDLE, name="Search title")
add_text(s, 0.68, 1.72, 2.9, 0.5, [[("Барлық жұмыстар", {"bold": True})]], size=12, color=ESPRESSO, name="Funnel 1")
add_text(s, 1.15, 3.12, 2.2, 0.35, [[("Үздіктері", {"bold": True})]], size=12, color=ESPRESSO, name="Funnel 2")
add_text(s, 1.95, 4.05, 1.05, 0.5, [[("Портфолио", {"bold": True})], [("6–12 жоба", {})]], size=11, color=ESPRESSO, name="Funnel 3")
add_text(s, 4.3, 1.4, 3.6, 0.3, "ІРІКТЕУ ҚАҒИДАЛАРЫ", size=11, bold=True, color=MUSTARD, name="Label select")
add_bullets(s, 4.3, 1.72, 3.65, 1.6, [
    "Сан емес — сапа",
    "Мақсатты клиентке сай жобалар",
    "Әртүрлі, бірақ бір бағытта",
    "Ескі, әлсіз жұмыстар — алып тастау",
], size=14, color=CREAM, bullet_color=MUSTARD, space=5, name="Select bullets")
add_text(s, 4.3, 3.3, 3.6, 0.3, "ДИЗАЙН НЕЛІКТЕН МАҢЫЗДЫ", size=11, bold=True, color=MUSTARD, name="Label design")
add_text(s, 4.3, 3.58, 1.6, 0.6, "5–10 сек", size=24, bold=True, color=MUSTARD, name="Stat")
add_text(s, 5.85, 3.62, 2.15, 0.55, "алғашқы әсер қалыптасатын уақыт", size=11, color=CREAM, name="Stat caption")
add_bullets(s, 4.3, 4.18, 3.7, 0.5, ["Портфолио — талғам мен кәсібиліктің дәлелі"],
            size=13, color=CREAM, bullet_color=MUSTARD, name="Design bullet")

# ---------------- 6 ----------------
s = new_slide(6, slide6,
              "Дейін/кейін: сұр түсті оқу жобасы және түрлі түсті кәсіби кейс (Вермеер картинасы)",
              "Тәжірибесі аз студенттердің жиі мәселесі — портфолиода тек оқу жобаларының болуы. Шағын нақты тапсырыстар, "
              "конкурстар мен концепт-жобалар бұл олқылықты тез толтырады. Ең бастысы — әр жұмысты толыққанды кейс етіп рәсімдеу.")
title_holder(s, "Ситуациялық тапсырма 1")
add_text(s, 1.0, 1.78, 3.3, 0.77,
         [[("МӘСЕЛЕ", {"bold": True, "size": 10, "color": MUSTARD})],
          [("Портфолиода тек оқу жобалары. Қалай кәсіби етеміз?", {"bold": True})]],
         size=13, color=CREAM, anchor=MSO_ANCHOR.MIDDLE, name="Problem")
add_text(s, 0.6, 4.75, 1.4, 0.3, "Дейін: оқу жобасы", size=10, color=SEPIA, name="Before caption")
add_text(s, 2.65, 5.1, 1.8, 0.3, [[("Кейін: кәсіби кейс", {"bold": True})]], size=10, color=RUST, name="After caption")
add_text(s, 5.1, 0.55, 4.2, 0.3, "ШЕШІМДЕР", size=11, bold=True, color=RUST, name="Label solutions")
sol = [("Нақты тапсырыс", "таныстар, шағын бизнес, ҮЕҰ"),
       ("Фриланс", "алғашқы ақылы тапсырыстар"),
       ("Конкурстар", "Daily UI, 36 Days of Type"),
       ("Қайта рәсімдеу", "оқу жобасы → кейс: бриф, процесс, нәтиже"),
       ("Концепт-редизайн", "белгілі бренд, «Concept» белгісімен")]
for i, (t, d) in enumerate(sol):
    y = 1.18 + i * 0.8
    add_text(s, 5.1, y, 0.55, 0.4, f"{i + 1:02d}", size=20, bold=True, color=MUSTARD, name=f"Sol num {i + 1}")
    add_text(s, 6.0, y - 0.02, 3.3, 0.7, [[(t, {"bold": True, "size": 14})], [(d, {})]],
             size=13, color=ESPRESSO, name=f"Solution {i + 1}")

# ---------------- 7 ----------------
s = new_slide(7, slide7,
              "Терракота жолақтағы 1–5 қадам және Рембрандттың «Аристотель» картинасы",
              "Клиентке барлық жұмысты емес, оның саласына сай жобаларды ғана көрсету керек. Әр жобаны клиенттің пайдасы "
              "тұрғысынан қысқа әңгіме түрінде түсіндірген тиімді. Таныстырылым нақты ұсыныспен аяқталуы тиіс.")
title_holder(s, "Ситуациялық тапсырма 2")
add_text(s, 0.6, 0.3, 1.95, 0.28, "ҚАДАМ-ҚАДАММЕН", size=10, bold=True, color=CREAM,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name="Tag")
add_text(s, 5.45, 0.5, 2.4, 1.4,
         [[("МӘСЕЛЕ", {"bold": True, "size": 10, "color": MUSTARD})],
          [("Клиентке портфолионы қалай ұсыну керек?", {"bold": True, "size": 16})]],
         size=14, color=CREAM, anchor=MSO_ANCHOR.MIDDLE, name="Problem")
st = [("Іріктеу", "Клиент саласына сай жобалар"),
      ("Формат", "PDF (5–10 жоба), сайт немесе жеке таныстыру"),
      ("Пайда тілі", "Қандай мәселе шешілді, қандай нәтиже"),
      ("Сторителлинг", "Міндеттен нәтижеге дейін қысқа әңгіме"),
      ("Ұсыныс", "Нақты ұсыныс және байланыс деректері")]
for i, (t, d) in enumerate(st):
    x = [1.25, 3.13, 5.0, 6.87, 8.75][i]
    add_text(s, x - 0.85, 3.92, 1.7, 1.4, [[(t, {"bold": True, "size": 15, "color": RUST})], [(d, {})]],
             size=13, color=ESPRESSO, align=PP_ALIGN.CENTER, name=f"Step {i + 1}")

# ---------------- 8 ----------------
s = new_slide(8, slide8,
              "Цикл: Жариялау, Пікір алу, Жақсарту, Қайта жариялау; ортасында Рембрандт автопортреті",
              "Кері байланыс әлсіз тұстарды көруге және портфолионы үнемі жетілдіруге көмектеседі. Жариялау, пікір алу, "
              "жақсарту, қайта жариялау — үздіксіз цикл. Жақсы портфолио — іріктелген, құрылымды және үнемі жаңартылатын. Рақмет!")
title_holder(s, "Кері байланыс және қорытынды")
for t, x, y in [("Жариялау", 2.92, 1.52), ("Пікір алу", 3.87, 2.47), ("Жақсарту", 2.92, 3.42)]:
    add_text(s, x, y, 1.2, 0.3, t, size=12, bold=True, color=CREAM, name="Cycle " + t)
add_text(s, 0.35, 2.36, 1.0, 0.5, ["Қайта", "жариялау"], size=12, bold=True, color=CREAM, align=PP_ALIGN.RIGHT, name="Cycle relaunch")
add_text(s, 5.0, 1.3, 4.4, 0.3, "КЕРІ БАЙЛАНЫС НЕ ҮШІН ҚАЖЕТ", size=11, bold=True, color=MUSTARD, name="Label feedback")
add_bullets(s, 5.0, 1.65, 4.4, 2.4, [
    "Әлсіз тұстарды «сырттан көзбен» көру",
    "Портфолионы жүйелі жаңарту",
    "Қоғамдастықта көріну: Behance, Dribbble, менторлар",
    "Клиент пікірі — кейске дайын отзыв",
], size=14, color=CREAM, bullet_color=MUSTARD, space=8, name="Feedback bullets")
add_text(s, 0.75, 4.3, 6.6, 0.75,
         [[("Қорытынды: ", {"bold": True, "color": RUST}),
           ("жақсы портфолио — іріктелген, құрылымды, стилі біртұтас және үнемі жаңартылатын жұмыстар жиынтығы", {})]],
         size=14, color=ESPRESSO, anchor=MSO_ANCHOR.MIDDLE, name="Conclusion")

finish("Portfolio_dizainerlerge.pptx")
