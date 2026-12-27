# -*- coding: utf-8 -*-
"""大きな丸窓のうち、谷・火山・滝の型だと似て見えた所の、寄りの絵（2026-12-27）。月は置かず、山は低くし、その町のものを大きく1つだけ描く。
描くのは、ページに書いてあるものだけ（tabi.json の kei の h・h_moto と同じ話）。kei.py の kaku から呼ぶ。小さな丸（s-）はこれまでのまま。"""
import mono

INK = "#2b2118"


def _oku(g, m, x, y, z):
    g.o.append(f'<g transform="translate({x} {y}) scale({z})">{mono.MONO[m]()}</g>')


def _hikui(g, y=236, f=("#d2c8b2", "#b9ae96")):   # 遠くの、低い稜線
    g.yama(g.ne(y, 9), f[0], 330, .4)
    g.yama(g.ne(y + 26, 8), f[1], 340, .4)


def kinugawa(g):   # はるか下に川。上に、細いつり橋と、渡る人
    g.yama([(90, 214), (150, 196), (200, 206), (260, 192), (310, 212)], "#c4bca6", 330, .4)
    g.p("M-10 420V60L58 70L92 150L108 250L150 330V420Z", "#7d7763", INK, 1.4)
    g.p("M410 420V52L346 66L306 146L292 250L250 330V420Z", "#6f6a58", INK, 1.4)
    for x, y, d in ((30, 96, 1), (62, 130, 1), (82, 190, 1), (370, 90, -1), (336, 128, -1), (314, 196, -1)):
        g.p(f"M{x} {y}q{4 * d} 40 {10 * d} 84", "none", INK, 1.4, .35)
    g.p("M150 330Q190 262 196 222H206Q212 262 250 330Z", "#a9c8ca")
    g.nami(262, 306, 4)
    g.p("M-10 44Q200 176 410 40M-10 96Q200 170 410 92", "none", INK, 2.2)
    g.p("M-10 100Q200 176 410 96", "none", "#6b4a30", 7)
    for i in range(1, 25):
        t = i / 25
        x, v = -10 + 420 * t, 4 * t * (1 - t)
        g.p(f"M{x:.0f} {42 + 67 * v:.0f}V{98 + 38 * v:.0f}", "none", INK, 1)
    for x, f in ((168, "#a4512f"), (186, "#4f6a6a")):   # 渡る人
        g.p(f"M{x - 5} 134L{x - 3} 116H{x + 3}L{x + 5} 134Z", f, INK, 1)
        g.c(x, 110, 5, "#f1e2c2", 1, INK, 1)
    g.mori(66, 7, (24, 40), (-4, 52), "#3f3d30")
    g.mori(62, 7, (24, 40), (350, 404), "#3f3d30")


def natsuse(g):   # 赤い吊り橋に、立ったところ
    _hikui(g, 150)
    g.p("M-10 420V120L70 140L128 196L150 214V420ZM410 420V112L330 136L272 196L250 214V420Z", "#6f6a58", INK, 1.3)
    g.mori(0, 16, (30, 52), (-6, 110), "#3f3d30", lambda x: 128 + x * .5)
    g.mori(0, 16, (30, 52), (290, 406), "#3f3d30", lambda x: 128 + (400 - x) * .5)
    g.p("M128 214Q200 204 272 214L330 340H70Z", "#8fc0c6")
    g.nami(230, 300, 5)
    g.p("M176 200H224L330 420H70Z", "#d9bd8c", INK, 1.6)
    y, d = 206, 7
    while y < 330:
        w = 24 + (y - 200) * .48
        g.p(f"M{200 - w:.0f} {y:.0f}H{200 + w:.0f}", "none", "#8a6a45", 1.8)
        y, d = y + d, d * 1.22
    for m in (-1, 1):
        g.p(f"M{200 + 24 * m} 200L{200 + 150 * m} 420M{200 + 22 * m} 176L{200 + 190 * m} 250", "none", "#b0492c", 7)
        for i in range(6):
            t = i / 6
            x = 22 + 150 * t ** 1.5
            g.p(f"M{200 + m * x:.0f} {176 + (x - 22) * .44:.0f}V{200 + (x - 24) * 1.7:.0f}", "none", "#b0492c", 2.6 + 2 * t)
        g.p(f"M{200 + 22 * m} 200V120", "none", "#b0492c", 7)
    g.p("M172 128H228M174 146H226", "none", "#b0492c", 6)


def namari(g):   # 三階建ての、木の宿
    _hikui(g, 130, ("#cfc4ad", "#a89d85"))
    g.mori(196, 14, (40, 70), (0, 90), "#4c4a3a")
    g.mori(190, 6, (40, 66), (360, 404), "#4c4a3a")
    for i, (x, w) in enumerate(((74, 270), (74, 270), (74, 270))):
        y = 312 - i * 62
        g.p(f"M{x} {y}V{y - 62}H{x + w}V{y}Z", "#d9c19a", INK, 1.4)
        for j in range(6):
            a = x + 12 + j * 43
            f = "#f6cf80" if g.r.random() < .75 else "#8b7a62"
            g.p(f"M{a} {y - 14}V{y - 50}H{a + 32}V{y - 14}Z", f, INK, 1.2)
            g.p(f"M{a + 16} {y - 14}V{y - 50}M{a} {y - 32}H{a + 32}", "none", INK, 1)
        g.p(f"M{x - 8} {y - 4}H{x + w + 8}", "none", "#5b4630", 7)
        g.p(f"M{x - 8} {y - 18}H{x + w + 8}", "none", "#5b4630", 2)
    g.p("M40 132L104 66H314L378 132Z", "#4a4034", INK, 1.6)
    for i in range(1, 9):
        g.p(f"M{104 + i * 23} 68L{40 + i * 37} 130", "none", "#6b5f4e", 1.4)


def oigami(g):   # 地面に突き立てた矢と、湧く湯。大きな蛇
    _hikui(g, 176)
    g.p("M-10 268Q200 246 410 268V410H-10Z", "#b8a77f")
    g.p("M300 280L318 120", "none", "#8a6a45", 6)
    g.p("M318 120L306 100L312 84L322 104ZM318 120L332 104L330 86L322 104Z", "#fbf7ee", INK, 1.4)
    for x, h in ((286, 60), (306, 84), (326, 56)):
        g.kemuri(x, 284, h, .95, 13)
    g.o.append(f'<ellipse cx="304" cy="288" rx="56" ry="11" fill="#dcebe4" stroke="{INK}" stroke-width="1.6"/>')
    # とぐろを巻いた、白い大蛇
    for x, y, a, b in ((140, 282, 98, 26), (138, 254, 78, 23), (136, 229, 58, 19)):
        g.o.append(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#fbf7ee" stroke="{INK}" stroke-width="2.4"/>')
        for i in range(-3, 4):
            g.p(f"M{x + i * a * .24:.0f} {y + b * .42 - abs(i) * 1.6:.0f}q7 7 14 0", "none", "#c9bfa6", 2)
    d = "M140 226C196 214 186 172 160 158S130 120 162 106S214 104 226 112"
    g.p(d, "none", INK, 38)
    g.p(d, "none", "#fbf7ee", 33.5)
    g.p("M190 88Q222 82 244 108Q236 130 200 128Q176 118 190 88Z", "#fbf7ee", INK, 2.2)
    g.p("M184 91Q180 108 188 124L176 122V92Z", "#fbf7ee")
    g.c(216, 102, 4, INK)
    g.p("M242 110l18 4M260 114l9 -5M260 114l7 7", "none", "#a4512f", 2.6)


def myoken(g):   # 木の駅舎と、弁当
    _hikui(g, 160)
    g.mori(214, 18, (36, 64), (0, 400), "#5d5a46")
    g.p("M56 306V196H344V306Z", "#8a7659", INK, 1.6)
    for x in range(68, 344, 14):
        g.p(f"M{x} 198V304", "none", "#6f5d43", 1.2)
    g.p("M30 200L92 128H308L370 200Z", "#5a5148", INK, 1.6)
    for i in range(1, 9):
        g.p(f"M{92 + i * 24} 130L{30 + i * 38} 198", "none", "#756b5e", 1.4)
    g.p("M150 306V222H250V306Z", "#3d3225", INK, 1.6)
    g.p("M136 224L200 176L264 224Z", "#5a5148", INK, 1.6)
    for x in (76, 112, 262, 298):
        g.p(f"M{x} 270V226H{x + 28}V270Z", "#f0c877", INK, 1.4)
        g.p(f"M{x + 14} 270V226M{x} 248H{x + 28}", "none", INK, 1.1)


def sakunami(g):   # 山はだをななめにおりる、屋根つきの長い階段
    _hikui(g, 120)
    g.p("M-10 420V70L60 82L210 214L300 292L410 306V420Z", "#7d7763", INK, 1.4)
    g.mori(0, 20, (28, 50), (0, 210), "#3f3d30", lambda x: 78 + max(0, x - 50) * .82)
    g.p("M300 300Q360 268 410 262V340H290Z", "#b9d0cf")
    g.nami(280, 306, 3)
    x, y, d = 40, 126, "M40 126"
    for _ in range(17):
        d += "h15v10"
    g.p(d + "V420H40Z", "#8f8568", INK, 1.8)
    g.p(d, "none", "#f3e6c6", 5)
    g.p("M28 86L300 262L292 278L20 102Z", "#4a4034", INK, 1.5)
    for i in range(7):
        a = 54 + i * 36
        g.p(f"M{a} {110 + i * 23.5:.0f}V{134 + i * 24:.0f}", "none", "#5b4630", 4)
        g.c(a, 122 + i * 23.5, 5, "#f6cf80")


def okuhida(g):   # 湯だまりに入る、白い猿。まわりは雪
    g.yama([(-20, 210), (60, 150), (120, 176), (190, 104), (250, 160), (320, 128), (420, 206)], "#a89d88", 320, .4, 1.2, yuki=46)
    g.p("M-10 246Q90 222 200 240T410 236V410H-10Z", "#fbf7ee")
    g.mori(250, 9, (36, 62), (0, 110), "#5d5a46")
    g.mori(248, 9, (36, 62), (300, 400), "#5d5a46")


def okuhida_ato(g):
    _oku(g, "saru", 200, 352, 2.5)
    g.p("M116 356Q200 336 284 356Q290 384 200 384T116 356Z", g.o and "#ece6d6", "#fffdf6", 2.4)
    for _ in range(26):
        g.c(g.r.uniform(20, 380), g.r.uniform(20, 300), g.r.uniform(2, 4.4), "#fffdf6", .95)


def asahidake(g):   # 大きなロープウェイ。下は針葉樹の海
    g.yama([(-20, 236), (70, 212), (170, 150), (222, 128), (270, 158), (350, 206), (420, 226)], "#b3a994", 320, .4, 1, yuki=34)
    g.p("M-10 268Q200 236 410 262V410H-10Z", "#5d5746")
    g.mori(0, 34, (30, 58), (0, 400), "#3f3d30", lambda x: 286)
    g.p("M-10 146L410 52", "none", INK, 3)
    g.o.append(f'<g transform="translate(176 306) scale(2.15)">{mono.MONO["ropeway"]().split("/>", 1)[1]}</g>')


def tokachidake(g):   # 雲の海の上の湯と、雪をのせた紅葉
    for y, f in ((168, "#d9cfba"), (200, "#efe6d4"), (232, "#f6efe0"), (262, "#fbf6ea")):
        d, x = f"M-20 {y + 20}", -20
        while x < 420:
            w = g.r.uniform(56, 104)
            d += f"q{w / 2:.1f} {-g.r.uniform(22, 40):.1f} {w:.1f} 0"
            x += w
        g.p(d + "V340H-20Z", f)
    g.o.append(f'<g transform="translate(262 196) scale(-3.1 3.1)">{mono.MONO["yukimomiji"]()}</g>')


def manza(g):   # 低い稜線の上は、ぜんぶ星
    for _ in range(150):
        t = g.r.random()
        x, y = g.r.uniform(0, 400), g.r.uniform(8, 250)
        g.c(x, y, .8 + 2.1 * t ** 4, "#fbf5e9", .55 + .45 * t)
    for _ in range(170):   # うすい星の帯
        x = g.r.uniform(-10, 410)
        g.c(x, 236 - x * .5 + g.r.gauss(0, 17), g.r.uniform(.6, 1.5), "#fbf0d8", .7)
    g.yama(g.ne(262, 12), "#4a4035", 340, .4)
    g.mori(298, 24, (18, 36), (0, 400), "#2f2820")


def jigoku(g):   # 草原の馬
    _hikui(g, 168, ("#cfc7b0", "#b5ad8c"))
    g.p("M-10 226Q110 206 220 224T410 218V410H-10Z", "#a9a17c")
    g.p("M20 252q60 -14 132 0q-62 18 -132 0Z", "#cfdad4", INK, 1)
    U = ("M-52 0L-50 -30Q-60 -46 -56 -60Q-48 -72 -26 -69Q-6 -66 12 -70Q22 -74 28 -90L36 -106Q38 -112 42 -118L46 -110Q56 -106 64 -92Q70 -86 68 -80Q62 -74 54 -80Q46 -84 44 -80"
         "Q42 -62 34 -50Q30 -42 29 -30L30 0H20L18 -32L12 -38Q-10 -32 -28 -38L-36 -28L-40 0Z")
    for x, y, z, m, f in ((316, 262, .85, -1, "#7d5a3c"), (150, 306, 1.55, 1, "#5b4331")):
        g.o.append(f'<g transform="translate({x} {y}) scale({z * m} {z})"><path d="M-44 0L-40 -36H-28L-30 0ZM8 0L10 -40H24L20 0Z" fill="#453122"/><path d="{U}" fill="{f}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
                   f'<path d="M42 -116Q28 -108 20 -90Q16 -78 6 -70Q18 -70 26 -80Q34 -96 44 -106ZM-55 -62Q-70 -54 -68 -26Q-60 -32 -56 -48Z" fill="{INK}"/><circle cx="51" cy="-98" r="1.8" fill="#fbf7ee"/></g>')
    for _ in range(40):
        x, y = g.r.uniform(0, 400), g.r.uniform(248, 304)
        g.p(f"M{x:.0f} {y:.0f}l3 -10M{x + 4:.0f} {y:.0f}l4 -8", "none", "#6e6848", 1.6)


def yugawara(g):   # 山の斜面いちめんの、紅白の梅
    g.yama([(-20, 60), (90, 96), (210, 156), (320, 206), (420, 236)], "#a9a386", 340, .3, 1.2)
    for i in range(70):
        x = g.r.uniform(-6, 406)
        y = 76 + x * .42 + g.r.uniform(12, 210)
        if y < 300:
            r = 8 + (y - 70) * .055
            g.p(f"M{x:.0f} {y + r * 1.5:.0f}v{-r:.0f}", "none", "#6b5a45", 2)
            g.maru(x, y, r, g.r.choice(("#f6ece4", "#e3a9a2", "#d58c8a", "#f3dcd6", "#fbf7ee")))
    g.o.append(f'<g transform="translate(118 330) scale(2.6)">{mono.MONO["ume"]()}</g>')


def namerikawa(g):   # いくつも重なる山の奥に、明かりのついた一軒
    for y, f in ((92, "#d9d0bc"), (132, "#bfb59d"), (174, "#9b927c"), (214, "#77705d")):
        g.yama(g.ne(y, 26, 4), f, 340, .5)
    g.mori(262, 60, (34, 66), (0, 400), "#4c4a3a")
    g.mori(312, 26, (40, 70), (0, 150), "#3a382c")
    g.mori(312, 26, (40, 70), (256, 400), "#3a382c")
    g.p("M128 312Q200 262 272 312Z", "#d9cba8")
    g.p("M158 300V258H242V300Z", "#e9dcc4", INK, 1.4)
    for x in (168, 192, 216):
        g.p(f"M{x} 290V268H{x + 16}V290Z", "#f6c866", INK, 1.2)
    g.p("M142 262L166 230H234L258 262Z", "#8a5a3a", INK, 1.5)
    g.kemuri(262, 256, 110, .9, 13)


def akiu(g):   # 見上げる大きさの滝と、紅葉
    g.p("M-10 -10H410V320H-10Z", "#7d7763")
    for x in (24, 56, 92, 300, 338, 376):
        g.p(f"M{x} {g.r.uniform(0, 40):.0f}q8 90 -4 {g.r.uniform(150, 230):.0f}", "none", INK, 1.6, .35)
    g.p("M-10 -10H410V34Q300 20 262 44L250 30H150L136 46Q80 22 -10 38Z", "#5d5746")
    g.p("M152 30H250L286 292H112Z", "#fbf7ee")
    for i in range(13):
        a = 160 + i * 7
        g.p(f"M{a} 38Q{a + (i - 6) * 3} 160 {a + (i - 6) * 7} 284", "none", "#b4beb8", 1.8, .85)
    for i in range(9):
        g.c(104 + i * 24, 292 + g.r.uniform(-6, 6), g.r.uniform(14, 24), "#fbf7ee", .92)
    for _ in range(44):
        m = g.r.random() < .5
        x = g.r.uniform(-6, 92) if m else g.r.uniform(308, 406)
        g.maru(x, g.r.uniform(30, 300) if (x < 50 or x > 350) else g.r.uniform(190, 300), g.r.uniform(13, 24), g.r.choice(("#b5673a", "#c98a45", "#a4512f", "#d2a45c", "#8d6a3c")))


E = {f.__name__: f for f in (kinugawa, natsuse, namari, oigami, myoken, sakunami, okuhida, asahidake, tokachidake, manza, jigoku, yugawara, namerikawa, akiu)}
ATO = {"okuhida": okuhida_ato}   # 湯船の上にかさねるもの
SOETE = {"myoken", "sakunami"}   # いまの小物（弁当・お団子）を、手前にそえる所
