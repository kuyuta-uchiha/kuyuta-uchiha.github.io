# -*- coding: utf-8 -*-
"""大きな丸窓のうち、谷・火山・滝の型だと似て見えた所の、寄りの絵（2026-12-27）。月は置かず、山は低くし、その町のものを大きく1つだけ描く。
描くのは、ページに書いてあるものだけ（tabi.json の kei の h・h_moto と同じ話）。kei.py の kaku から呼ぶ。小さな丸（s-）はこれまでのまま。"""
import math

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
    n = len(g.o)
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
    g.o[n:] = ['<g transform="translate(34 74) scale(.76)">' + "".join(g.o[n:]) + "</g>"]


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


def iizaka(g):   # 上から見た、お皿いっぱいの円盤餃子
    g.p("M-10 -10H410V410H-10Z", "#8a6a48")
    for y in range(20, 410, 46):
        g.p(f"M-10 {y}Q200 {y + 6} 410 {y - 3}", "none", "#745738", 1.6)
    g.c(204, 212, 168, "#5c4329", .45)
    g.o.append(f'<circle cx="200" cy="200" r="166" fill="#fbf7ee" stroke="{INK}" stroke-width="2"/><circle cx="200" cy="200" r="142" fill="#f1e8d4" stroke="#7d96a3" stroke-width="3"/>')

    def gyo(x, y, a, z=1):
        g.o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f}) scale({z})"><path d="M-31 11Q-29 -19 0 -21Q29 -19 31 11Q0 21 -31 11Z" fill="#e2ad62" stroke="{INK}" stroke-width="1.7"/>'
                   '<path d="M-24 7Q-20 -10 0 -12Q20 -10 24 7Q0 13 -24 7Z" fill="#b9742f"/><path d="M-20 -13l3 7M-10 -18l2 7M0 -20v7M10 -18l-2 7M20 -13l-3 7" fill="none" stroke="#8a5a2a" stroke-width="1.5"/></g>')
    for n, r, z in ((13, 112, 1), (7, 62, 1)):
        for i in range(n):
            t = math.tau * i / n - 1.5
            gyo(200 + r * math.cos(t), 200 + r * math.sin(t), math.degrees(t) + 90, z)
    gyo(200, 202, 0, 1.05)
    for x, h in ((130, 70), (204, 96), (268, 74)):
        g.kemuri(x, 130, h, .7, 13)


def yamashiro(g):   # 九谷焼のタイルをはった、湯殿の壁
    g.p("M-10 -10H410V410H-10Z", "#e9dfc6")
    iro = ("#2f6b57", "#c89a2e", "#6a3d5c", "#2d5475", "#a4512f")
    for r in range(4):
        for c in range(6):
            x, y, f = 8 + c * 65, 12 + r * 65, iro[(c * 2 + r * 3) % 5]
            g.p(f"M{x} {y}h60v60h-60Z", "#fbf7ee", INK, 1.3)
            if (r + c) % 2:
                g.p(f"M{x + 6} {y + 6}h48v48h-48Z", f)
                g.p(f"M{x + 30} {y + 12}L{x + 48} {y + 30}L{x + 30} {y + 48}L{x + 12} {y + 30}Z", "#fbf7ee")
                g.c(x + 30, y + 30, 7, iro[(c + r) % 5])
            else:
                for a, b in ((0, -13), (12, -4), (8, 11), (-8, 11), (-12, -4)):
                    g.c(x + 30 + a, y + 30 + b, 9, f)
                g.c(x + 30, y + 30, 6, "#c89a2e" if f != "#c89a2e" else "#a4512f")
    g.p("M-10 276H410V304H-10Z", "#b9ab8c", INK, 1.6)
    g.p("M-10 304H410V410H-10Z", "#a9c9c4")
    g.nami(316, 372, 5)
    for x, h in ((96, 90), (206, 124), (312, 96)):
        g.kemuri(x, 300, h, .9, 15)


def yuda(g):   # お寺の池に、足をひたす白い狐
    _hikui(g, 150)
    g.mori(196, 16, (46, 84), (0, 400), "#5d5a46")
    g.p("M-10 232Q200 214 410 232V410H-10Z", "#a9a077")
    g.o.append(f'<ellipse cx="206" cy="332" rx="196" ry="52" fill="#b9d5cf" stroke="{INK}" stroke-width="1.8"/>')
    for x, y, r in ((26, 318, 20), (66, 294, 17), (330, 290, 19), (372, 312, 22), (24, 350, 18)):
        g.maru(x, y, r, "#8d8672")
    g.p("M262 236Q326 220 330 160Q334 126 306 112Q350 118 356 166Q356 232 284 268Z", "#fbf7ee", INK, 2)
    g.p("M306 112Q330 116 340 138Q326 130 310 132Z", "#d9c9ad")
    for x in (246, 268):
        g.p(f"M{x} 250L{x + 2} 306H{x + 14}L{x + 20} 248Z", "#fbf7ee", INK, 1.8)
    g.p("M134 214Q176 186 236 192Q286 198 290 240Q286 272 240 268Q190 270 158 262Z", "#fbf7ee", INK, 2)
    for x in (146, 170):
        g.p(f"M{x} 244L{x + 2} 330H{x + 13}L{x + 20} 250Z", "#fbf7ee", INK, 1.8)
    g.p("M148 262Q124 236 122 196L160 186Q196 214 190 254Z", "#fbf7ee")
    g.p("M104 176L108 122L132 146H152L176 120L178 176Q172 206 128 226Q100 204 104 176Z", "#fbf7ee", INK, 2)
    g.p("M111 134L113 152L124 147ZM171 132L168 152L158 147Z", "#d9a98c")
    g.p("M118 180q8 -7 15 1M150 181q8 -7 15 0", "none", INK, 2.4)
    g.c(130, 220, 4.6, INK)
    for x in (152, 178, 252, 276):
        g.o.append(f'<ellipse cx="{x}" cy="{330 if x < 200 else 306}" rx="17" ry="4.5" fill="none" stroke="#fbf7ee" stroke-width="2"/>')
    for x, h in ((66, 84), (214, 60), (330, 90)):
        g.kemuri(x, 322, h, .95, 13)


def konpira(g):   # 見上げる、長い石段。両わきに石灯籠
    g.mori(250, 20, (90, 150), (-10, 150), "#5d5a46")
    g.mori(250, 20, (90, 150), (250, 410), "#4f4d3b")
    g.p("M152 66H248L356 420H44Z", "#cfc4ad", INK, 1.6)
    y, i = 66.0, 0
    while y < 420:
        w = 48 + (y - 66) * .305
        g.p(f"M{200 - w:.0f} {y:.0f}H{200 + w:.0f}", "none", INK, 1 + (y - 66) * .006)
        g.p(f"M{200 - w:.0f} {y + 1.5:.1f}H{200 + w:.0f}V{y + 3 + i * .42:.1f}H{200 - w:.0f}Z", "#f1e8d4")
        y += 5 + i * 1.02
        i += 1
    g.p("M150 68V40H250V68Z", "#7a5b3d", INK, 1.4)
    g.p("M130 42Q166 36 200 12Q234 36 270 42Q240 48 200 46Q160 48 130 42Z", "#4a4034", INK, 1.6)
    g.p("M184 68V48H216V68Z", "#3d3225")
    for x, y, z in ((122, 128, .5), (278, 128, .5), (92, 216, .85), (308, 216, .85), (46, 344, 1.4), (354, 344, 1.4)):
        g.o.append(f'<g transform="translate({x} {y}) scale({z})" stroke="{INK}" stroke-width="1.8"><path d="M-7 0V-34H7V0Z" fill="#b9ab8c"/><path d="M-20 0H20V9H-20Z" fill="#a1957a"/><path d="M-16 -34H16V-42H-16Z" fill="#a1957a"/>'
                   '<path d="M-12 -42V-64H12V-42Z" fill="#f0c877"/><path d="M-26 -64Q-10 -70 0 -84Q10 -70 26 -64Z" fill="#a1957a"/></g>')


def yamaga(g):   # 頭にのせる、和紙の灯籠。夜の明かり
    g.p("M-10 -10H410V410H-10Z", "#3b3a46")
    g.c(200, 190, 168, "#57505a")
    g.c(200, 190, 122, "#7a6a5e", .8)
    for x, y in ((40, 120), (70, 64), (336, 70), (366, 132), (30, 212), (374, 214)):
        g.c(x, y, 11, "#f0c877", .28)
        g.c(x, y, 5, "#f6cf80")
    g.p("M96 330Q200 372 304 330L290 296H110Z", "#c89a2e", INK, 2)
    g.p("M110 296Q200 326 290 296L282 274H118Z", "#fbf7ee", INK, 2)
    for i in range(7):
        g.c(128 + i * 24, 300 + 7 * (1 - abs(i - 3) / 3), 5, "#a4512f")
    g.p("M136 276V176H264V276Z", "#fdf0cc", INK, 2)
    for x in (136, 178, 222, 264):
        g.p(f"M{x} 276V176", "none", "#c89a2e", 5)
    for y in (204, 246):
        g.p(f"M136 {y}H264", "none", "#c89a2e", 3)
    g.c(200, 226, 30, "#fff8e2", .6)
    g.p("M92 182Q128 176 144 156Q170 122 200 120Q230 122 256 156Q272 176 308 182Q300 196 278 190H122Q100 196 92 182Z", "#c89a2e", INK, 2.2)
    g.p("M136 172Q170 138 200 136Q230 138 264 172Z", "#fbf7ee", INK, 1.6)
    g.p("M168 122Q184 100 200 72Q216 100 232 122Z", "#fbf7ee", INK, 2)
    g.p("M200 72V44", "none", "#c89a2e", 5)
    g.c(200, 40, 10, "#c89a2e")
    for x in (98, 302):
        g.p(f"M{x} 190V232", "none", "#a4512f", 2.6)
        g.p(f"M{x - 6} 232H{x + 6}L{x + 9} 262H{x - 9}Z", "#a4512f", INK, 1.2)


def yudanaka(g):   # 手もとに、実ったりんごの枝。遠くに湯けむりの町
    _hikui(g, 176)
    g.p("M-10 268Q200 250 410 272V410H-10Z", "#a9a077")
    for x, w in ((60, 44), (112, 52), (176, 46), (234, 56), (300, 46)):
        g.p(f"M{x} 286V258H{x + w}V286Z", "#d9c19a", INK, 1.2)
        g.p(f"M{x - 7} 260L{x + 9} 244H{x + w - 9}L{x + w + 7} 260Z", "#5a5148", INK, 1.2)
        g.p(f"M{x + w / 2 - 5:.0f} 280v-12h10v12Z", "#f0c877")
    for x, h in ((104, 66), (222, 84), (322, 62)):
        g.kemuri(x, 246, h, .95, 11)
    g.p("M410 20Q300 34 214 66Q130 96 70 84", "none", INK, 13)
    g.p("M410 20Q300 34 214 66Q130 96 70 84", "none", "#6b4f35", 9.5)
    for d in ("M300 38Q286 66 284 92", "M206 70Q204 92 196 108", "M118 90Q112 106 108 118"):
        g.p(d, "none", "#6b4f35", 4)
    for x, y, a in ((330, 62, 20), (262, 34, -30), (240, 84, 30), (168, 62, -24), (150, 104, 24), (90, 66, -30), (66, 104, 30), (366, 44, 200), (346, 12, -20), (22, 78, 10)):
        g.o.append(f'<path transform="translate({x} {y}) rotate({a})" d="M-24 0Q0 -17 26 0Q0 17 -24 0ZM-24 0H20" fill="#6f7a4d" stroke="{INK}" stroke-width="1.4"/>')
    for x, y, r in ((284, 134, 47), (192, 146, 43), (104, 154, 40)):
        g.p(f"M{x} {y - r * .72:.0f}Q{x + r * .5:.0f} {y - r * 1.12:.0f} {x + r:.0f} {y - r * .3:.0f}Q{x + r * 1.04:.0f} {y + r * .6:.0f} {x + r * .34:.0f} {y + r * .98:.0f}Q{x} {y + r * .86:.0f} {x - r * .34:.0f} {y + r * .98:.0f}Q{x - r * 1.04:.0f} {y + r * .6:.0f} {x - r:.0f} {y - r * .3:.0f}Q{x - r * .5:.0f} {y - r * 1.12:.0f} {x} {y - r * .72:.0f}Z", "#b04a35", INK, 2)
        g.p(f"M{x - r * .62:.0f} {y - r * .3:.0f}q-6 {r * .4:.0f} 4 {r * .7:.0f}", "none", "#eab99f", 5)
        g.p(f"M{x} {y - r * .7:.0f}q3 -10 -1 -20", "none", INK, 3)


def shibu(g):   # 外湯の木の戸と、手もとの湯鍵
    g.p("M-10 -10H410V410H-10Z", "#4a3a2a")
    for x in range(-6, 410, 34):
        g.p(f"M{x} -10V410", "none", "#33281c", 2.4)
        g.p(f"M{x + 16} -10V410", "none", "#574634", 1.4)
    g.c(74, 88, 92, "#f0c877", .22)
    g.p("M44 56H104V126H44Z", "#f6cf80", INK, 2.4)
    g.p("M36 58L74 32L112 58Z", "#33281c", INK, 2)
    g.p("M74 56V126M44 90H104", "none", INK, 2)
    g.p("M244 40H262V80H244Z", "#8f8568", INK, 2)
    g.p("M252 78Q226 96 208 128", "none", "#d9c9ad", 5)
    g.o.append(f'<g transform="translate(222 214) rotate(16)"><path d="M-58 -96H58V104H-58Z" fill="#dcb67e" stroke="{INK}" stroke-width="2.6"/><path d="M-44 -96V104M-22 -96Q-14 0 -26 104M8 -96Q0 10 14 104M38 -96V104" fill="none" stroke="#c49a5f" stroke-width="2"/>'
               f'<circle cx="0" cy="-72" r="10" fill="#4a3a2a" stroke="{INK}" stroke-width="2"/>'
               '<g fill="none" stroke="#3d2c1c" stroke-width="9" stroke-linecap="round"><path d="M-30 34Q-34 66 0 68Q34 66 30 34"/><path d="M-16 40Q-26 14 -14 -4T-16 -38M2 40Q-8 14 4 -8T2 -46M20 40Q10 14 22 -4T20 -38"/></g></g>')
    g.p("M208 130Q150 160 118 214", "none", "#d9c9ad", 5)
    g.o.append(f'<g transform="translate(108 232) rotate(28)" fill="#a9a596" stroke="{INK}" stroke-width="2.4"><path fill-rule="evenodd" d="M0 -30a28 28 0 1 1 0 56a28 28 0 1 1 0 -56ZM0 -16a14 14 0 1 0 0 28a14 14 0 1 0 0 -28Z"/><path d="M-6 24H7V122H-6Z"/><path d="M7 88H28V100H7ZM7 108H34V121H7Z"/></g>')


def _kawa(g):   # 手前の川と、むこう岸の木立
    _hikui(g, 150)
    g.mori(204, 18, (40, 72), (0, 400), "#5d5a46")
    g.p("M-10 226Q200 212 410 226V410H-10Z", "#a9c9c4")
    g.nami(238, 290, 5)


def nagayu(g):   # 川べりの石の上の、湯のみ。中身は温泉
    _kawa(g)
    g.p("M30 330Q40 282 120 280H290Q370 284 378 332V410H30Z", "#8d8672", INK, 2)
    g.p("M126 130H274L262 276Q200 292 138 276Z", "#dcebe4", INK, 2.6)
    g.p("M130 186H270L268 208H132ZM133 220H267L266 228H134Z", "#5f8793")
    g.o.append(f'<ellipse cx="200" cy="130" rx="74" ry="19" fill="#fbf7ee" stroke="{INK}" stroke-width="2.4"/><ellipse cx="200" cy="133" rx="61" ry="13" fill="#cfe3dd" stroke="{INK}" stroke-width="1.4"/>')
    for x, y, r in ((176, 134, 4), (206, 130, 5), (226, 136, 3.4), (190, 128, 2.6)):
        g.c(x, y, r, "#fbf7ee")
    for x, h in ((172, 74), (202, 104), (232, 78)):
        g.kemuri(x, 126, h, .95, 13)


def hijiori(g):   # 朝市の台の、山菜のかご
    _hikui(g, 120)
    g.p("M-10 -10H410V46H-10Z", "#a4512f")
    for x in range(-10, 410, 48):
        g.p(f"M{x} 46Q{x + 24} 76 {x + 48} 46Z", "#a4512f" if (x // 48) % 2 else "#fbf7ee", INK, 1.2)
    for i, x in enumerate((112, 148, 184, 220, 256, 290)):
        h = (118, 96, 82, 90, 78, 112)[i]
        d = f"M{x} 226Q{x - 5} {h + 60} {x + 3} {h + 24}Q{x + 7} {h - 10} {x - 13} {h - 8}Q{x - 28} {h} {x - 19} {h + 14}Q{x - 8} {h + 20} {x - 8} {h + 6}"
        g.p(d, "none", INK, 13)
        g.p(d, "none", ("#6f7a4d", "#8a9360", "#5f6a42")[i % 3], 9.5)
    for x, y, a in ((96, 188, -36), (128, 200, -14), (280, 200, 18), (312, 190, 38), (206, 204, 4), (244, 206, 8), (166, 206, -6)):
        g.o.append(f'<path transform="translate({x} {y}) rotate({a})" d="M0 28Q-24 6 0 -36Q24 6 0 28ZM0 28V-22" fill="#8a9360" stroke="{INK}" stroke-width="1.6"/>')
    g.p("M66 210H334L306 306H94Z", "#c79a5e", INK, 2.4)
    for i in range(1, 5):
        g.p(f"M{66 + i * 6} {210 + i * 20}H{334 - i * 6}", "none", "#8a6a45", 2)
    for i in range(1, 12):
        g.p(f"M{66 + i * 22} 212L{94 + i * 17.6:.0f} 304", "none", "#8a6a45", 1.6)
    g.p("M60 200H340V216H60Z", "#b0834a", INK, 2)
    g.p("M-10 300H410V410H-10Z", "#8f7350", INK, 1.8)


def semi(g):   # 川の岩に立てた、大きな薙刀。岩かげから湯けむり
    _kawa(g)
    g.p("M196 330Q206 250 262 238Q330 232 372 270Q398 300 400 340Z", "#8d8672", INK, 2)
    g.p("M-10 336Q10 280 66 274Q124 272 140 334Z", "#a39c8a", INK, 2)
    for x, h in ((166, 150), (192, 108), (148, 92)):
        g.kemuri(x, 322, h, .95, 17)
    g.p("M296 262L176 88", "none", INK, 12)
    g.p("M296 262L176 88", "none", "#8a4a34", 8.5)
    for z in (0, 9, 18):
        g.p(f"M{186 + z * .57:.1f} {103 + z * .82:.1f}l9 -7", "none", "#c89a2e", 4)
    g.p("M182 98L168 78Q128 44 116 -2Q160 14 188 66L194 90Z", "#e9efec", INK, 2.4)
    g.p("M176 80Q142 48 124 10", "none", "#8fb0b6", 2.6)
    g.p("M160 100L198 72", "none", INK, 9)
    g.p("M160 100L198 72", "none", "#c89a2e", 6)


def sakihana(g):   # 川べりに立つ、大きな一本の桜
    _hikui(g, 176)
    g.p("M-10 246Q200 232 410 246V410H-10Z", "#a9c9c4")
    g.nami(262, 296, 4)
    g.p("M-10 300Q60 252 200 258Q260 262 300 300V410H-10Z", "#a9a077", INK, 1.6)
    g.p("M116 272Q134 216 124 170L98 128L106 122L134 156L148 96L158 98L152 164L200 128L206 136L156 186Q152 236 172 274Z", "#5b4630", INK, 2)
    for i in range(74):
        a, d = g.r.uniform(0, math.tau), g.r.random() ** .5
        g.maru(150 + math.cos(a) * d * 128, 96 + math.sin(a) * d * 78, g.r.uniform(17, 29), g.r.choice(("#f3d5cf", "#eec4bf", "#f8e6e0", "#f3d5cf")))
    for x, y in ((290, 150), (318, 196), (270, 214), (344, 236), (300, 262), (356, 170), (248, 268), (330, 280)):
        g.o.append(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="4" transform="rotate({x % 60} {x} {y})" fill="#eec4bf" stroke="#c99a94" stroke-width=".8"/>')


def shimobe(g):   # 川をながめる席の、ほうとうの鍋
    _kawa(g)
    g.p("M-10 278H410V410H-10Z", "#a07a50", INK, 1.8)
    for x in range(-60, 460, 64):
        g.p(f"M{x} 412L{120 + x * .4:.0f} 280", "none", "#7c5c3a", 1.6)
    g.p("M80 188H320Q322 268 268 298H132Q78 268 80 188Z", "#4a4034", INK, 2.6)
    g.p("M58 180H342V196H58Z", "#5a5148", INK, 2.2)
    g.o.append(f'<ellipse cx="200" cy="180" rx="142" ry="34" fill="#5a5148" stroke="{INK}" stroke-width="2.4"/><ellipse cx="200" cy="180" rx="124" ry="26" fill="#d2a45c" stroke="{INK}" stroke-width="1.6"/>')
    for y, w in ((168, 74), (178, 96), (189, 82)):
        d = f"M{200 - w} {y}q14 -9 28 0t28 0t28 0t28 0t28 0"
        g.p(d, "none", "#8a6a45", 10)
        g.p(d, "none", "#fbf1d8", 7.5)
    for x, y, f in ((132, 184, "#d9803a"), (264, 172, "#d9803a"), (238, 192, "#d9803a"), (168, 164, "#6f7a4d"), (286, 186, "#6f7a4d"), (196, 194, "#6f7a4d")):
        g.p(f"M{x - 14} {y}Q{x} {y - 15} {x + 14} {y}Q{x} {y + 9} {x - 14} {y}Z", f, INK, 1.3)
    for x, h in ((140, 92), (200, 132), (262, 98)):
        g.kemuri(x, 170, h, .95, 16)


def hitoyoshi(g):   # 冬の川を行く舟の中の、こたつ
    _kawa(g)
    g.p("M34 236H366L336 326H66Z", "#8a6a45", INK, 2.4)
    g.p("M12 220Q200 252 388 220L380 244Q200 272 20 244Z", "#a98558", INK, 2.2)
    g.p("M96 232L118 166H282L304 232Q200 252 96 232Z", "#a4512f", INK, 2.2)
    for x in (136, 168, 200, 232, 264):
        g.p(f"M{x} 170L{200 + (x - 200) * 1.28:.0f} 238", "none", "#e6c9a4", 2.2)
    g.p("M103 210Q200 230 297 210M110 190Q200 206 290 190", "none", "#e6c9a4", 2.2)
    g.p("M104 156H296V172H104Z", "#5b4630", INK, 2)
    g.p("M176 130H212L208 156H180Z", "#dcebe4", INK, 1.8)
    for x, y in ((236, 146), (256, 147), (246, 135)):
        g.c(x, y, 9.5, "#d9803a")
        g.c(x, y - 7, 2, "#6f7a4d")
    g.kemuri(194, 128, 60, .95, 10)
    for x in (40, 360):
        g.p(f"M{x} 228V70", "none", "#5b4630", 7)
    g.p("M20 76Q200 34 380 76L372 58Q200 14 28 58Z", "#7d7763", INK, 2)


def asamushi(g):   # 島のむこうに沈む、大きな夕日
    for i, f in enumerate(("#efc9a0", "#ecb98c", "#e8a878", "#e39a6a")):
        g.p(f"M-10 {i * 62 - 10}H410V260H-10Z", f)
    g.c(214, 196, 116, "#f6d9a8", .5)
    g.c(214, 196, 92, "#d9683a")
    g.p("M-10 226H410V410H-10Z", "#8f8a8a")
    for y, a, b in ((238, 128, 300), (250, 150, 274), (264, 120, 312), (279, 160, 268), (293, 138, 288)):
        g.p(f"M{a} {y}H{b}", "none", "#f0b98c", 4.5)
    g.p("M96 228Q120 196 148 176Q178 146 204 152Q240 160 262 194Q280 214 300 228Z", "#3b3a34", INK, 1.6)
    g.p("M128 196l8 -20 8 16 9 -26 9 20 10 -26 9 18 10 -24 10 22 10 -20 8 24 10 -14 6 22", "#3b3a34", "#3b3a34", 2)
    for x, y in ((62, 84), (92, 66), (330, 96)):
        g.p(f"M{x - 13} {y}q7 -9 13 0q6 -9 13 0", "none", INK, 2.4)


def wakura(g):   # 海に立つ、一羽のシラサギ
    g.p("M-10 176Q90 160 200 172T410 166V210H-10Z", "#b9ae96")
    g.p("M-10 194H410V410H-10Z", "#a9c9c4")
    g.nami(214, 300, 7)
    for x, h in ((60, 84), (92, 60), (346, 90)):
        g.kemuri(x, 300, h, .95, 15)
    for x in (196, 222):
        g.p(f"M{x} 232L{x - 3} 262L{x + 2} 306", "none", INK, 4)
        g.o.append(f'<ellipse cx="{x}" cy="304" rx="20" ry="5" fill="none" stroke="#fbf7ee" stroke-width="2.4"/>')
    g.p("M312 268Q258 262 204 244Q158 222 164 180Q170 152 200 158Q262 170 288 214Q300 240 312 268Z", "#fbf7ee", INK, 2.4)
    for a, b in ((206, 186), (222, 206), (240, 224)):
        g.p(f"M{a} {b}Q{a + 34} {b + 12} {a + 58} {b + 34}", "none", "#c9bfa6", 2)
    d = "M182 190Q148 168 176 130Q202 96 176 70"
    g.p(d, "none", INK, 23)
    g.p(d, "none", "#fbf7ee", 18.5)
    g.p("M196 62Q184 44 162 50Q146 58 150 72Q162 86 186 82Q198 76 196 62Z", "#fbf7ee", INK, 2.2)
    g.p("M170 80Q188 88 190 74L184 70Z", "#fbf7ee")
    g.p("M152 62L92 74L152 74Z", "#c89a2e", INK, 1.8)
    g.p("M192 58Q222 62 240 86M190 52Q222 50 246 66", "none", INK, 2)
    g.c(168, 62, 3.4, INK)


def hirayama(g):   # 竹やぶの水たまりに、鶴
    g.p("M-10 -10H410V410H-10Z", "#c9cba6")
    for x, w, f in ((14, 15, "#8a9a66"), (52, 11, "#a3ae7e"), (84, 17, "#7d8d5a"), (128, 10, "#a3ae7e"), (262, 11, "#a3ae7e"), (300, 17, "#7d8d5a"), (340, 12, "#a3ae7e"), (374, 17, "#8a9a66")):
        g.p(f"M{x} -10V276H{x + w}V-10Z", f, INK, 1.4)
        for y in range(22 + x % 34, 276, 58):
            g.p(f"M{x - 2} {y}H{x + w + 2}", "none", INK, 2.2)
    for x, y, a in ((40, 60, 20), (112, 40, -24), (150, 84, 30), (250, 52, -30), (290, 100, 24), (356, 66, -20), (330, 160, 30), (72, 150, -30)):
        for q in (-26, 0, 26):
            g.o.append(f'<path transform="translate({x} {y}) rotate({a + q})" d="M0 0Q8 22 0 46Q-8 22 0 0Z" fill="#6f7f4c"/>')
    g.p("M-10 268Q200 246 410 268V410H-10Z", "#a08f66")
    g.o.append(f'<ellipse cx="204" cy="300" rx="152" ry="32" fill="#cfe3dd" stroke="{INK}" stroke-width="1.8"/>')
    for x, h in ((96, 90), (312, 100), (270, 64)):
        g.kemuri(x, 296, h, .95, 14)
    for x in (198, 218):
        g.p(f"M{x} 232L{x - 2} 300", "none", INK, 4)
    g.p("M286 232Q236 256 186 236Q150 216 162 186Q182 166 222 182Q262 196 286 232Z", "#fbf7ee", INK, 2.4)
    g.p("M242 190Q296 196 312 246Q284 236 262 244Q256 222 232 212Z", INK)
    d = "M176 200Q148 158 168 120Q180 96 164 74"
    g.p(d, "none", INK, 18)
    g.p(d, "none", "#fbf7ee", 14)
    g.p("M175 140Q176 112 166 88", "none", INK, 9)
    g.c(162, 68, 14, "#fbf7ee")
    g.p("M150 60Q162 46 175 60Q162 66 150 60Z", "#a4512f", INK, 1.4)
    g.p("M150 66L104 80L151 76Z", "#8a9360", INK, 1.6)
    g.c(158, 69, 2.8, INK)


def sujiyu(g):   # 高原の夜。空へ向けた、宿の望遠鏡
    g.p("M-10 -10H410V410H-10Z", "#3b3a46")
    g.p("M40 -20Q190 90 420 210V120Q260 40 150 -20Z", "#5b5866", None, 0)
    for _ in range(80):
        g.c(g.r.uniform(6, 394), g.r.uniform(6, 226), g.r.uniform(1.1, 3), "#f8ecd0", g.r.uniform(.6, 1))
    for x, y, r in ((292, 62, 7), (330, 110, 5), (246, 34, 5)):
        g.p(f"M{x} {y - r * 2.4}L{x + r * .5} {y - r * .5}L{x + r * 2.4} {y}L{x + r * .5} {y + r * .5}L{x} {y + r * 2.4}L{x - r * .5} {y + r * .5}L{x - r * 2.4} {y}L{x - r * .5} {y - r * .5}Z", "#f6cf80")
    g.p("M-10 258Q110 222 220 244T410 236V410H-10Z", "#55543f", INK, 1.6)
    for x in range(-4, 410, 15):
        g.p(f"M{x} 262q3 -14 -2 -24M{x + 5} 264q4 -10 7 -18", "none", "#7a7756", 1.8)
    for x in (104, 160, 214):
        g.p(f"M160 196L{x} 312", "none", INK, 9)
        g.p(f"M160 196L{x} 312", "none", "#a07a50", 5.5)
    g.o.append(f'<g transform="translate(160 184) rotate(-34)" stroke="{INK}" stroke-width="2.4"><path d="M-72 -17H70V17H-72Z" fill="#fbf7ee"/><path d="M70 -24H122V24H70Z" fill="#dcd3bd"/><path d="M-100 -10H-72V10H-100Z" fill="#8a7a62"/><path d="M-114 -14H-100V14H-114Z" fill="#4a4034"/><path d="M-40 -28H20V-19H-40Z" fill="#8a7a62"/><path d="M-20 17H20V30H-20Z" fill="#8a7a62"/><path d="M40 -17V17" fill="none"/></g>')


def amihara(g):   # 幹のならぶ森と、小さな吊り橋
    g.p("M-10 -10H410V410H-10Z", "#c9cba6")
    for _ in range(30):
        g.maru(g.r.uniform(-10, 410), g.r.uniform(-10, 84), g.r.uniform(26, 44), g.r.choice(("#8a9360", "#a3ae7e", "#7d8d5a")))
    for x, w in ((66, 13), (128, 10), (186, 12), (246, 10), (306, 13)):
        g.p(f"M{x} 40V262H{x + w}V40Z", "#a89d85", INK, 1.2)
    g.p("M-10 256Q80 238 118 266L168 410H-10ZM410 252Q320 238 286 266L238 410H410Z", "#8a9360", INK, 1.6)
    g.p("M118 268Q200 300 286 268L240 410H166Z", "#a9c9c4")
    a, b = "M40 196Q200 262 366 192", "M40 238Q200 302 366 234"
    for i in range(1, 16):
        t = i / 16
        x = 40 + 326 * t
        y = (1 - t) ** 2 * 238 + 2 * t * (1 - t) * 302 + t * t * 234
        g.p(f"M{x:.0f} {y - 42:.0f}V{y + 3:.0f}", "none", INK, 1.8)
    g.p(b, "none", INK, 13)
    g.p(b, "none", "#c79a5e", 9)
    g.p(a, "none", INK, 3.4)
    for x in (38, 366):
        g.p(f"M{x - 6} 250V166H{x + 6}V250Z", "#7a5b3d", INK, 2)
    for x, w in ((-14, 44), (352, 60)):
        g.p(f"M{x} -10Q{x + 8} 200 {x - 6} 410H{x + w + 8}Q{x + w - 8} 200 {x + w} -10Z", "#6d5a42", INK, 2)
        g.p(f"M{x + 14} 0Q{x + 20} 200 {x + 10} 400M{x + 28} 0Q{x + 32} 200 {x + 26} 400", "none", "#54452f", 2)


def hinoemata(g):   # 石の神さまの前に、供えたはさみ
    _hikui(g, 130)
    g.mori(206, 14, (50, 86), (0, 400), "#5d5a46")
    g.p("M-10 236Q200 220 410 236V410H-10Z", "#a9a077")
    g.p("M118 306V150Q120 74 200 70Q280 74 282 150V306Z", "#a39c8a", INK, 2.4)
    g.p("M138 296V154Q142 94 200 90Q258 94 262 154V296", "none", "#857d69", 2.4)
    g.p("M112 122Q200 160 288 122", "none", INK, 13)
    g.p("M112 122Q200 160 288 122", "none", "#dcc896", 9.5)
    for x, y in ((150, 140), (200, 146), (250, 140)):
        g.p(f"M{x} {y}l-9 10h12l-9 12h12l-9 12", "none", "#fbf7ee", 5)
    for x, a, z, f, h in ((200, 0, 1.55, "#e9efec", "#3d3225"), (92, -16, 1.05, "#c98a5a", "#8a4a34"), (312, 14, 1.05, "#e9efec", "#3d3225")):
        g.o.append(f'<g transform="translate({x} {250 if x == 200 else 268}) rotate({a}) scale({z})" stroke="{INK}" stroke-width="1.7"><path d="M-3 8L-15 -46L-6 -50L6 6ZM3 8L15 -46L6 -50L-6 6Z" fill="{f}"/><path d="M-3 4Q-12 14 -20 16M3 4Q12 14 20 16" fill="none" stroke-width="5"/>'
                   f'<g fill="none" stroke="{h}" stroke-width="5.4"><ellipse cx="-17" cy="27" rx="10" ry="13"/><ellipse cx="17" cy="27" rx="10" ry="13"/></g><circle cx="0" cy="0" r="3" fill="#c89a2e"/></g>')


def _mado(g):   # 部屋の中から見た、大きな窓。外の景色を先に描いてから呼ぶ
    g.p("M-10 -10H410V410H-10ZM52 40V262H348V40Z", "#cdb48c", INK, 0, 1, ' fill-rule="evenodd"')
    g.p("M52 40H348V262H52Z", "none", "#6b4a30", 9)
    g.p("M200 40V262", "none", "#6b4a30", 6)
    g.p("M-10 262H410V286H-10Z", "#8a6a45", INK, 2)


def _dai(g, y=262, f="#a98256"):   # 手前の、木の台
    g.p(f"M-10 {y}H410V410H-10Z", f, INK, 2)
    g.p(f"M-10 {y + 16}H410M-10 {y + 38}H410", "none", "#80603c", 1.6)


def _yuki(g, n=34, y=250):   # 降る雪
    for i in range(n):
        g.c(g.r.uniform(0, 400), (i + g.r.random()) * y / n, 1.8 + i % 3, "#fffdf8", .95)


def totsukawa(g):   # 冬の湖を行く、二羽のおしどり
    _hikui(g, 96)
    g.p("M-10 138H410V410H-10Z", "#a9c9c4")
    g.nami(156, 300, 10)
    _oku(g, "oshidori", 306, 206, .95)
    g.p("M250 214Q306 226 366 212", "none", "#fbf7ee", 2.4)
    _oku(g, "oshidori", 168, 300, 2.05)
    g.p("M34 300Q160 332 310 296M60 316Q170 340 280 314", "none", "#fbf7ee", 3)


def masutomi(g):   # 岩のとがった山を背に、岩へ置いた、かぶと
    _hikui(g, 176)
    for x, h, w in ((40, 96, 40), (84, 130, 38), (128, 84, 36), (290, 90, 40), (332, 122, 36), (372, 78, 40)):
        g.p(f"M{x - w} 236L{x - w * .5} {206 - h * .6}L{x - 5} {200 - h}L{x + 9} {206 - h}L{x + w * .6} {214 - h * .5}L{x + w} 236Z", "#b3a88e", INK, 1.4)
    g.mori(240, 16, (28, 52), (0, 400), "#5d5a46")
    g.p("M14 410Q30 296 104 276H300Q374 296 388 410Z", "#8d8672", INK, 2.2)
    _oku(g, "kabuto", 200, 292, 2.35)


def shikotsu(g):   # 湖の見える窓辺。お皿のヒメマス
    g.p("M40 150Q120 128 200 146T360 138V190H40Z", "#b9ae96")
    g.p("M96 176Q170 148 214 106Q232 88 252 92Q272 88 288 110Q318 148 372 176Z", "#8f9a93", INK, 1.2)
    g.p("M184 132Q206 114 214 106Q232 88 252 92Q272 88 288 110L306 134L290 126L278 142L264 124L248 146L232 126L214 144L204 128Z", "#fdfaf3")
    g.p("M40 176H360V270H40Z", "#9fc4c6")
    g.nami(190, 250, 5)
    _mado(g)
    _dai(g, 270)
    _oku(g, "sakana", 200, 308, 2.5)


def shirahone(g):   # つららの下がる窓辺。湯気の立つ、温泉粥
    g.p("M40 190Q110 120 180 176T370 150V270H40Z", "#c4bca6")
    g.mori(256, 9, (50, 90), (50, 350), "#6c6a58")
    _yuki(g, 40, 256)
    _mado(g)
    for x, h in ((74, 40), (102, 62), (132, 34), (164, 52), (232, 58), (262, 32), (294, 66), (324, 40)):
        g.p(f"M{x - 7} 45H{x + 7}L{x} {45 + h}Z", "#eef5f4", "#9fb9bb", 1.4)
    _dai(g, 270)
    _oku(g, "kayu", 200, 312, 2.3)


def matsunoyama(g):   # 雪野原と、裸の木。かごいっぱいの湯治玉子
    g.p("M-10 176Q100 130 210 168T410 150V410H-10Z", "#e3e0d4")
    for x, h in ((52, 120), (100, 90), (318, 110), (362, 84)):
        g.p(f"M{x} 226V{226 - h}M{x} {226 - h * .45}L{x - 22} {226 - h * .8}M{x} {226 - h * .55}L{x + 20} {226 - h * .9}M{x} {226 - h * .75}L{x - 12} {226 - h * .98}", "none", "#5d4f3d", 4)
    g.p("M-10 224Q120 200 240 220T410 212V410H-10Z", "#fbf8ef", "#cfc7b2", 1.6)
    _yuki(g, 46, 300)
    _oku(g, "tamago_cha", 200, 308, 2.7)


def kirishima(g):   # 湯けむりの噴く岩場と、蒸した卵
    g.yama([(0, 150), (90, 96), (160, 134), (250, 84), (330, 130), (400, 104)], "#b7bfa6", 330, .4)
    g.p("M-10 214Q80 176 180 206T410 190V410H-10Z", "#9a9079", INK, 1.6)
    for x, h, w in ((66, 190, 26), (142, 150, 18), (268, 170, 22), (342, 196, 28)):
        g.kemuri(x, 226, h, .95, w)
    g.p("M-10 280Q200 262 410 280V410H-10Z", "#857d69", INK, 1.6)
    _oku(g, "tamago", 200, 310, 2.6)


def ureshino(g):   # 茶畑を背に、煮えていく湯どうふの鍋
    g.p("M-10 128Q100 84 220 116T410 96V300H-10Z", "#8fa07c")
    for i in range(7):
        y = 122 + i * 22
        g.p(f"M-10 {y + 14}Q100 {y - 22} 210 {y + 6}T410 {y - 12}", "none", "#5f7354", 11)
        g.p(f"M-10 {y + 10}Q100 {y - 26} 210 {y + 2}T410 {y - 16}", "none", "#a9b98f", 3)
    _dai(g, 262)
    _oku(g, "tofu", 200, 310, 2.4)


def yachi(g):   # 食事処の窓。雪の中から、こちらを見るテン
    g.mori(190, 11, (70, 120), (40, 360), "#7b7a68")
    g.p("M40 190Q130 172 220 188T360 180V270H40Z", "#fbf8ef")
    _yuki(g, 44, 250)
    _oku(g, "ten", 192, 252, 2.15)
    g.p("M-10 -10H410V410H-10ZM34 34V266H366V34Z", "#cdb48c", INK, 0, 1, ' fill-rule="evenodd"')
    g.p("M34 34H366V266H34Z", "none", "#6b4a30", 9)
    g.p("M-10 266H410V290H-10Z", "#8a6a45", INK, 2)
    g.p("M39 260Q90 244 140 258T260 254T361 258V262H39Z", "#fffdf8")


def nakanosawa(g):   # 棚にならんだ、三人のこけし
    g.p("M-10 -10H410V410H-10Z", "#e6d3ae")
    for y in (60, 128, 196):
        g.p(f"M-10 {y}H410", "none", "#d3bd92", 2)
    g.p("M-10 30H410V46H-10Z", "#8a6a45", INK, 2)
    _dai(g, 268, "#8a6a45")
    _oku(g, "kokeshi", 82, 292, 1.75)
    _oku(g, "kokeshi", 318, 292, 1.75)
    _oku(g, "kokeshi", 200, 304, 2.65)


def fukiage(g):   # 夏の夜の浜。海から上がってきた、ウミガメ
    g.p("M-10 -10H410V410H-10Z", "#39424a")
    for i in range(30):
        g.c((i * 83 + 22) % 400, (i * 37 + 12) % 110, 1.2 + i % 3 * .6, "#f6ecd0", .9)
    g.p("M-10 122H410V230H-10Z", "#4f6b74")
    g.nami(134, 196, 6)
    g.p("M-10 206Q70 186 160 204T410 192V410H-10Z", "#c9b48a", INK, 1.6)
    g.p("M-10 208Q70 188 160 206T410 194", "none", "#fbf7ee", 5)
    for i in range(6):
        g.p(f"M{292 + i * 17} {262 - i * 9}q8 -9 17 -3M{306 + i * 17} {284 - i * 9}q8 -9 17 -3", "none", "#99845b", 3)
    _oku(g, "kame", 180, 300, 2.35)


def kakeyu(g):   # 岩のあいだに湧く湯と、鹿。遠くに屋根のある橋
    g.p("M-10 90Q60 60 130 100T270 96T410 74V260H-10Z", "#a9ad92")
    g.mori(196, 14, (60, 104), (0, 400), "#6b6d58")
    g.p("M-10 232Q120 210 230 228T410 220V410H-10Z", "#b8b08e")
    g.p("M250 410Q240 330 292 288Q330 258 410 262V410Z", "#bcd6d6", INK, 1.6)
    for x, y, a, b in ((272, 292, 26, 18), (322, 262, 22, 14), (376, 260, 26, 16), (250, 326, 24, 20)):
        g.o.append(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#8d8672" stroke="{INK}" stroke-width="1.8"/>')
    for x, h in ((312, 130), (352, 160), (386, 110)):
        g.kemuri(x, 288, h, .95, 16)
    _oku(g, "shika", 150, 308, 2.2)


def dokusawa(g):   # 田のそばの草地にすわる、大きな石仏
    _hikui(g, 150)
    g.mori(214, 9, (40, 76), (0, 96), "#5d5a46")
    g.mori(214, 9, (40, 76), (306, 400), "#5d5a46")
    g.p("M-10 214H410V410H-10Z", "#b3b183")
    _oku(g, "sekibutsu", 200, 300, 2.5)
    for i in range(22):
        x = i * 19 + 4
        g.p(f"M{x} 316L{x - 5} {290 - i % 3 * 6}M{x + 4} 316L{x + 9} {292 - i % 4 * 5}", "none", "#6f7a4c", 3)


def hanamaki(g):   # 皿にのせた、うさぎのまんじゅう
    g.p("M-10 -10H410V410H-10Z", "#c9b9a4")
    for x in range(20, 400, 60):
        g.p(f"M{x} -10V240", "none", "#b8a58d", 2)
    _dai(g, 222, "#a98256")
    g.o.append(f'<ellipse cx="200" cy="292" rx="184" ry="42" fill="#5f7480" stroke="{INK}" stroke-width="2.4"/><ellipse cx="200" cy="286" rx="164" ry="33" fill="#74909b"/>')
    _oku(g, "usagi", 104, 260, 1.35)
    _oku(g, "usagi", 296, 260, 1.35)
    _oku(g, "usagi", 196, 304, 1.95)


def yunotsu(g):   # 山はだをのぼる登り窯と、焼きあがった壺
    g.p("M-10 150Q120 40 410 66V410H-10Z", "#a5a888")
    g.mori(120, 7, (30, 56), (150, 400), "#5d6350")
    for i in range(5):
        x, y = 40 + i * 74, 226 - i * 30
        g.p(f"M{x - 50} {y + 42}V{y + 6}Q{x - 48} {y - 36} {x} {y - 36}Q{x + 48} {y - 36} {x + 50} {y + 6}V{y + 42}Z", "#b0764f", INK, 2)
        g.p(f"M{x - 14} {y + 42}V{y + 16}Q{x} {y} {x + 14} {y + 16}V{y + 42}Z", "#3b2a20", INK, 1.6)
        g.p(f"M{x - 9} {y + 42}Q{x - 6} {y + 22} {x} {y + 24}Q{x + 7} {y + 24} {x + 9} {y + 42}Z", "#e39a45")
    _dai(g, 270)
    _oku(g, "tsubo", 262, 306, 2.1)
    _oku(g, "tsubo", 112, 304, 1.35)


def nakabusa(g):   # 地熱の地面に置いた、目玉焼きのフライパン
    g.yama([(0, 130), (110, 70), (190, 120), (290, 60), (400, 116)], "#b9ae96", 330, .4)
    g.p("M-10 176Q110 142 230 166T410 154V410H-10Z", "#d9c79c", INK, 1.6)
    for x, y in ((60, 214), (150, 196), (330, 206), (366, 262), (30, 270)):
        g.p(f"M{x - 16} {y}q8 -7 16 0t16 0", "none", "#b39a66", 3)
    for x, h, w in ((52, 160, 22), (120, 130, 16), (292, 140, 18), (354, 176, 26)):
        g.kemuri(x, 210, h, .95, w)
    _oku(g, "medama", 188, 306, 2.7)


def sukawa(g):   # 目の高さに咲く、高原の花
    _hikui(g, 168)
    g.p("M-10 226Q120 204 240 222T410 212V410H-10Z", "#a3aa7c")
    for i in range(26):
        x, y = (i * 67 + 13) % 400, 232 + (i * 29) % 70
        g.c(x, y, 4 + i % 3, "#fbf7ee", .9)
        g.c(x, y, 1.8, "#e3b75c")
    _oku(g, "hana", 92, 320, 1.8)
    _oku(g, "hana", 306, 322, 1.7)
    _oku(g, "hana", 200, 326, 2.7)


E = {f.__name__: f for f in (kinugawa, natsuse, namari, oigami, myoken, sakunami, okuhida, asahidake, tokachidake, manza, jigoku, yugawara, namerikawa, akiu, iizaka, yamashiro, yuda, konpira, yamaga, yudanaka, shibu, nagayu, hijiori, semi, sakihana, shimobe, hitoyoshi, asamushi, wakura, hirayama, sujiyu, amihara, hinoemata, totsukawa, masutomi, shikotsu, shirahone, matsunoyama, kirishima, ureshino, yachi, nakanosawa, fukiage, kakeyu, dokusawa, hanamaki, yunotsu, nakabusa, sukawa)}
ATO = {"okuhida": okuhida_ato}   # 湯船の上にかさねるもの
SOETE = {"myoken", "sakunami"}   # いまの小物（弁当・お団子）を、手前にそえる所
