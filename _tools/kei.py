# -*- coding: utf-8 -*-
"""絵の無い温泉地の、丸窓の景色（img/kei/<slug>.svg）を描く。
tabi.json の kei（k=景色の型, t=下に出す言葉, moto=ページにある根拠の文）と iro（湯の色）から、毎回おなじ絵になる。
その土地の写しではなく、地形のめやす。ページに書いてある地形だけを描く。"""
import json
import math
import random
import re

import mono
import mono2
import mono3
import yori

YU = {"hai": ("#dcdad3", "#aeaba1"), "shiro": ("#f4f2e8", "#d5d6c6"), "aojiro": ("#e6efee", "#b5c8c9"), "tetsu": ("#cb8a55", "#93532a"),
      "midori": ("#c6dfca", "#78a78b"), "sumi": ("#dfe9e4", "#a9c1bb"), "": ("#ece6d6", "#cbc3ae")}
INK = "#2b2118"


def _f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


class E:
    """1枚の絵。400×400。"""
    def __init__(s, slug, yu):
        s.r = random.Random("kei-" + slug)
        s.o, s.yu, s.tsuki_nashi, s.mado, s.tomo = [], yu, False, [], []

    def p(s, d, fill="none", st="", w=0, op=1, x=""):
        s.o.append(f'<path d="{d}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{_f(w)}" stroke-linecap="round" stroke-linejoin="round"' if st else "") + (f' opacity="{op}"' if op != 1 else "") + x + "/>")

    def c(s, x, y, r, fill, op=1, st="", w=0):
        s.o.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{_f(w)}"' if st else "") + (f' opacity="{op}"' if op != 1 else "") + "/>")

    def sora(s, a="", b=""):
        s.o.clear()
        if not a:
            a, b = s.r.choice((("#f6eddd", "#e3d4ba"), ("#f3eee2", "#cdd3cd"), ("#f7e6d2", "#dfc0a4"), ("#f5efdf", "#d7d3bd")))
        s.o.append(f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{b}"/><stop offset=".55" stop-color="{a}"/></linearGradient>'
                   f'<linearGradient id="y" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{YU[s.yu][0]}"/><stop offset="1" stop-color="{YU[s.yu][1]}"/></linearGradient>'
                   '<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6eddd" stop-opacity="0"/><stop offset="1" stop-color="#f6eddd" stop-opacity=".85"/></linearGradient><filter id="b" filterUnits="userSpaceOnUse" x="-40" y="-80" width="480" height="540"><feGaussianBlur stdDeviation="6.5"/></filter></defs>'
                   '<rect width="400" height="400" fill="url(#s)"/>')

    def hi(s, x, y, r=26):
        if not s.tsuki_nashi:
            s.c(x, y, r, "#fbf5e9")

    def kiri(s, y, h=46):
        s.o.append(f'<rect y="{_f(y)}" width="400" height="{_f(h)}" fill="url(#k)"/>')

    def _une(s, pts, n=4, k=.5):
        """点の間を、手でちぎったような線にする。"""
        for _ in range(n):
            q = [pts[0]]
            for (a, b), (c, d) in zip(pts, pts[1:]):
                L = math.hypot(c - a, d - b)
                q += [((a + c) / 2 + s.r.uniform(-.1, .1) * L * k, (b + d) / 2 + s.r.uniform(-.16, .16) * L * k), (c, d)]
            pts = q
        return pts

    def yama(s, pts, fill, base=400, k=.5, sen=0, yuki=0):
        q = s._une(pts, 4, k)
        d = "M" + "L".join(f"{_f(a)} {_f(b)}" for a, b in q)
        s.p(d + f"L{_f(q[-1][0])} {base}L{_f(q[0][0])} {base}Z", fill)
        if yuki:
            # 頂の雪。山の線から下へ、ぎざぎざに
            t = min(b for _, b in q)
            top = [(a, b) for a, b in q if b < t + yuki]
            if len(top) > 3:
                sita = [(a, b + (t + yuki - b) * (.55 if i % 2 else 1)) for i, (a, b) in enumerate(top[::3])][::-1]
                s.p("M" + "L".join(f"{_f(a)} {_f(b)}" for a, b in top + sita) + "Z", "#fbf7ee")
        if sen:
            s.p(d, "none", INK, sen, .55)
        return q

    def ne(s, y, a, n=5, x0=-20, x1=420):
        """ゆるい稜線の点。"""
        w = (x1 - x0) / n
        return [(x0 + i * w + (s.r.uniform(-.25, .25) * w if 0 < i < n else 0), y + s.r.uniform(-a, a)) for i in range(n + 1)]

    def sugi(s, x, y, h, fill="#3f3a2e"):
        """杉。細い三角を重ねる。"""
        w = h * .3
        d = ""
        for i in range(3):
            t, b, v = y - h + h * .22 * i, y - h + h * (.44 + .25 * i), w * (.5 + .25 * i)
            d += f"M{_f(x)} {_f(t)}L{_f(x + v)} {_f(b)}L{_f(x - v)} {_f(b)}Z"
        s.p(d + f"M{_f(x - 1)} {_f(y - h * .1)}h2V{_f(y + 3)}h-2Z", fill)

    def mori(s, y, n, h=(18, 34), x=(0, 400), fill="#3f3a2e", yf=None):
        for _ in range(n):
            a = s.r.uniform(*x)
            s.sugi(a, (yf(a) if yf else y) + s.r.uniform(-2, 5), s.r.uniform(*h), fill)

    def maru(s, x, y, r, fill):
        """まるい木。"""
        s.p(f"M{_f(x - r)} {_f(y)}q{_f(-r * .3)} {_f(-r)} {_f(r * .5)} {_f(-r * 1.1)}q{_f(r * .5)} {_f(-r * .7)} {_f(r)} 0q{_f(r * .9)} {_f(r * .1)} {_f(r * .5)} {_f(r * 1.1)}Z", fill)

    def matsu(s, x, y, h, m=1):
        """海べの松。風で片方へかしぐ。"""
        s.p(f"M{_f(x)} {_f(y)}q{_f(-6 * m)} {_f(-h * .5)} {_f(10 * m)} {_f(-h)}", "none", INK, 4.5)
        for dx, dy, w in ((10, -1, 44), (-8, -.72, 34), (22, -.62, 38)):
            a, b = x + dx * m, y + h * dy
            s.p(f"M{_f(a - w / 2)} {_f(b + 5)}q{_f(w * .1)} -13 {_f(w * .34)} -10q{_f(w * .2)} -9 {_f(w * .36)} 0q{_f(w * .22)} 0 {_f(w * .3)} 10Z", "#3f4638")

    def nami(s, y0, y1, n, st="#fbf7ee", op=.75):
        for _ in range(n):
            y = s.r.uniform(y0, y1)
            x, w = s.r.uniform(-10, 370), s.r.uniform(22, 70)
            s.p(f"M{_f(x)} {_f(y)}q{_f(w / 4)} -4 {_f(w / 2)} 0t{_f(w / 2)} 0", "none", st, 1.8, op)

    def taki(s, x, y0, y1, w=20):
        s.p(f"M{_f(x - w * .4)} {_f(y0)}L{_f(x + w * .4)} {_f(y0)}Q{_f(x + w * .7)} {_f((y0 + y1) / 2)} {_f(x + w * .8)} {_f(y1)}L{_f(x - w * .8)} {_f(y1)}Q{_f(x - w * .6)} {_f((y0 + y1) / 2)} {_f(x - w * .4)} {_f(y0)}Z", "#fbf7ee")
        for i in (-.3, .05, .4):
            s.p(f"M{_f(x + w * i * .7)} {_f(y0 + 8 + 10 * abs(i))}Q{_f(x + w * i)} {_f((y0 + y1) / 2)} {_f(x + w * i * 1.4)} {_f(y1 - 14)}", "none", "#a9b3ad", 1.6, .8)
        for i in range(5):
            s.c(x + (i - 2) * w * .5, y1 + s.r.uniform(-3, 4), w * .34, "#fbf7ee", .85)

    def kawa(s, x0, y0, x1, y1, w0, w1, m=40, fill="#d3dcd6"):
        """奥から手前へ、広がりながら曲がる川。"""
        a = (y0 + y1) / 2
        s.p(f"M{_f(x0 - w0)} {_f(y0)}C{_f(x0 - w0 + m)} {_f(a)} {_f(x1 - w1 - m)} {_f(a)} {_f(x1 - w1)} {_f(y1)}L{_f(x1 + w1)} {_f(y1)}C{_f(x1 + w1 - m * .6)} {_f(a)} {_f(x0 + w0 + m)} {_f(a)} {_f(x0 + w0)} {_f(y0)}Z", fill)

    def ie(s, x, y, w, h, yane="#4a4034", kabe="#e9dcc4", akari=1):
        """切妻の家。"""
        s.p(f"M{_f(x)} {_f(y)}v{_f(-h)}h{_f(w)}v{_f(h)}Z", kabe)
        s.p(f"M{_f(x - w * .13)} {_f(y - h + 1)}L{_f(x + w * .14)} {_f(y - h - w * .3)}H{_f(x + w * .86)}L{_f(x + w * 1.13)} {_f(y - h + 1)}Z", yane)
        n = max(1, int(w / 15))
        for i in range(n):
            d, t = f"M{_f(x + w * (i + .5) / n - 3.6)} {_f(y - h * .66)}h7.2v{_f(h * .42)}h-7.2Z", akari and s.r.random() < .72
            s.p(d, "#f0c877" if t else "#8b7a62")
            if t:
                s.mado.append(d)

    def kurasu(s):
        """夜。景色に墨色をかけ、窓と灯りだけを、上から描きなおす。"""
        s.o.append('<rect width="400" height="400" fill="#2a221b" opacity=".5"/>')
        if s.mado:
            s.p("".join(s.mado), "#f6cf80")
        for x, y, r, w in s.tomo:
            s.c(x, y, r * 3, w, .22)
            s.c(x, y, r, w)

    def kemuri(s, x, y, h=60, op=.6, w=9):
        a = s.r.choice((-1, 1))
        d = f"M{_f(x)} {_f(y)}c{_f(9 * a)} {_f(-h * .13)} {_f(9 * a)} {_f(-h * .2)} 0 {_f(-h * .33)}s{_f(-9 * a)} {_f(-h * .2)} 0 {_f(-h * .33)}s{_f(8 * a)} {_f(-h * .18)} {_f(3 * a)} {_f(-h * .3)}"
        s.p(d, "none", INK, 4.4, .5)   # 湯けむりは、線画と同じ細い波の線。ぼかさない
        s.p(d, "none", "#fffaf0", 2.6)

    def yubune(s, y=316):
        """手前の湯船。ふちと、湯の色と、波。"""
        s.p(f"M-10 {y}Q200 {y - 26} 410 {y}V410H-10Z", "#6d563c")
        s.p(f"M-10 {y + 1}Q200 {y - 25} 410 {y + 1}", "none", INK, 2)
        s.p(f"M-10 {y + 13}Q200 {y - 13} 410 {y + 13}V410H-10Z", "url(#y)")
        s.p(f"M-10 {y + 13}Q200 {y - 13} 410 {y + 13}", "none", INK, 1.6, .7)
        for dx, dy, w in ((-52, 32, 74), (28, 44, 92), (-14, 60, 58)):
            s.p(f"M{_f(200 + dx - w / 2)} {y + dy}q{_f(w / 4)} -5 {_f(w / 2)} 0t{_f(w / 2)} 0", "none", "#fffdf6", 2.4, .85)
        for x in (104, 206, 300):
            s.r.uniform(-16, 16), s.r.uniform(80, 120), s.r.choice((-1, 1))   # 手前の湯けむりは、主役の体にかぶるので描かない。ほかの絵の並びを変えないよう、数だけ引く

    def svg(s, mado="0 0 400 400"):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{mado}" width="400" height="400">' + "".join(s.o) + "</svg>\n")


# ── 景色の型 ──
def umi(g, a):
    """海。a: shima（島）, matsu（砂浜と松）, machi（町）"""
    g.hi(284, 92)
    g.yama([(-20, 190), (60, 168), (150, 186), (230, 196)], "#c9bfa9", 210, .4)
    g.o.append('<rect y="196" width="400" height="140" fill="#b3c4c1"/>')
    g.nami(210, 300, 16)
    if "shima" in a:
        g.yama([(214, 214), (246, 172), (282, 160), (318, 184), (344, 214)], "#596051", 216, .5)
        g.mori(0, 9, (10, 18), (244, 318), "#474d3f", lambda x: 186 + abs(x - 282) * .5)
        g.nami(214, 222, 4)
    if "awa" in a:
        for x, y, r in ((112, 246, 5), (124, 236, 3.4), (102, 232, 2.6), (134, 250, 3), (118, 224, 2)):
            g.c(x, y, r, "none", .95, "#fffdf6", 1.6)
    if "matsu" in a:
        g.p("M-10 252Q90 214 200 246T410 262V410H-10Z", "#e2d2b2")
        g.p("M-10 276Q110 244 230 272T410 284", "none", "#c8b48e", 1.8)
        for x, y, h, m in ((58, 256, 78, 1), (96, 252, 56, 1), (336, 268, 84, -1), (372, 272, 60, -1)):
            g.matsu(x, y, h, m)
    if "machi" in a:
        g.yama([(-20, 236), (50, 206), (120, 236), (156, 268), (176, 330)], "#7d7663", 400, .4)
        for x, y, w, h in ((8, 270, 34, 22), (48, 278, 40, 30), (94, 284, 32, 20)):
            g.ie(x, y, w, h)
    if "saka" in a:   # 坂に重なる家なみ
        g.yama([(-20, 126), (40, 122), (96, 154), (150, 206), (186, 262), (206, 330)], "#77715e", 400, .35)
        for i, (x, y) in enumerate(((2, 162), (42, 168), (-12, 192), (28, 196), (72, 200), (8, 224), (52, 228), (98, 232), (-14, 256), (30, 260), (76, 264), (122, 266))):
            g.ie(x, y, 32 + i % 3 * 3, 19 + i % 2 * 4, ("#4a4034", "#6b4a3a", "#55503f")[i % 3])
    if "minato" in a:   # 港の舟と、山ぎわの登り窯
        g.yama([(400 - x, y) for x, y in ((206, 330), (180, 262), (140, 214), (84, 170), (30, 150), (-20, 146))], "#77715e", 400, .35)
        for i in range(4):
            x, y = 286 + i * 27, 270 - i * 19
            g.p(f"M{x} {y}v-13q17 -17 34 0v13Z", "#b0764e", INK, 1.4)
            g.p(f"M{x + 12} {y}v-9h10v9Z", "#3a3028")
        g.kemuri(398, 196, 80, .9, 12)
        for x, y, z in ((150, 262, 1), (214, 240, .7)):
            g.p(f"M{x} {y}q{30 * z} {9 * z} {62 * z} 0l{-9 * z} {13 * z}h{-44 * z}Z", "#5b4630", INK, 1.2)
            g.p(f"M{x + 31 * z} {y + 2}v{-46 * z}M{x + 33 * z} {y - 42 * z}h{20 * z}v{32 * z}h{-20 * z}Z", "#f3e8d2", INK, 1.4)
    if "yama" in a:
        g.yama([(-20, 200), (40, 168), (96, 196), (140, 226), (160, 330)], "#6d6a58", 400, .5)


def mizuumi(g, a):
    """湖。a: shima, kazan（けむりの山）, yuki, taka（高台から）"""
    g.hi(96, 86, 24)
    if "kazan" in a:
        g.yama([(150, 214), (214, 150), (252, 118), (282, 122), (330, 168), (420, 208)], "#a69a82", 230, .45)
        g.kemuri(266, 120, 74, .95, 20)
    if "iwa" in a:   # 岩の峰
        g.yama([(110, 222), (150, 170), (166, 176), (178, 120), (190, 134), (204, 92), (218, 128), (230, 104), (246, 150), (258, 138), (276, 184), (330, 222)], "#a59b87", 230, .35, 1.3)
        for x, y, h in ((180, 138, 40), (205, 112, 60), (231, 124, 48), (258, 156, 34), (166, 188, 24)):
            g.p(f"M{x} {y}l4 {h}M{x + 9} {y + 10}l2 {h - 14}", "none", INK, 1.3, .35)
    g.yama(g.ne(196 if "iwa" in a else 180, 8 if "iwa" in a else 16), "#c4b9a1", 230, .5, yuki=14 if "yuki" in a else 0)
    if "yukiyama" in a:   # 雪の峰
        g.yama([(120, 220), (180, 160), (226, 122), (262, 140), (310, 176), (400, 218)], "#9b9382", 230, .45, 1.1, yuki=44)
    if "kazan" in a:
        g.yama([(150, 216), (214, 152), (252, 120), (282, 124), (330, 170), (420, 210)], "#978a72", 230, .45)
    g.yama([(-20, 178), (40, 190), (104, 208), (160, 218)], "#7f7a66", 230, .5)
    g.o.append('<rect y="214" width="400" height="130" fill="#bccbca"/>')
    g.nami(226, 300, 13)
    if "shima" in a:
        g.yama([(122, 236), (150, 206), (176, 196), (204, 210), (232, 236)], "#5a5f4f", 238, .5)
        g.mori(0, 8, (9, 15), (146, 206), "#474d3f", lambda x: 214 + abs(x - 176) * .4)
    g.yama([(270, 300), (316, 262), (360, 246), (420, 238)], "#4f4a3a", 400, .4)
    g.mori(0, 8, (26, 46), (318, 400), "#3a382c", lambda x: 262 - (x - 318) * .2)


def tani(g, a):
    """渓谷。両がわの崖と、川。a: taki, hashi（橋）, yane（屋根の橋）, gake（切り立つ崖）, kaidan（下りる階段）, tsuri（つり橋）"""
    k = "gake" in a
    g.hi(210, 84, 22)
    g.yama(g.ne(150, 20, 4), "#cfc4ad", 300, .5)
    g.yama([(90, 220), (150, 150), (206, 132), (262, 158), (330, 220)], "#b3a78f", 330, .5)
    g.kiri(190, 60)
    if "taki" in a:
        g.taki(204, 158, 252, 18)
    g.kawa(204, 246, 196, 330, 12, 74, 26, "#7fb3bd" if "ao" in a else "#f1efe4" if "shiro" in a else "#d3dcd6")
    g.nami(268, 304, 6)
    L = [(-20, 70 if k else 120), (54, 88 if k else 150), (104, 104 if k else 186), (134, 200), (150, 262), (120, 320)]
    R = [(420, 62 if k else 112), (346, 82 if k else 146), (300, 112 if k else 188), (268, 206), (256, 262), (288, 320)]
    for pts, x in ((L, (0, 128)), (R, (274, 400))):
        g.yama(pts, "#6f6a58", 330, .5 if not k else .7, 1.4)
        c, d = (0, 1) if pts is L else (400, -1)
        for i in range(6 if k else 3):
            u = c + d * (22 + i * 17)
            g.p(f"M{_f(u)} {_f(150 + i * 12)}q{_f(3 * d)} 34 {_f(-4 * d)} {_f(62 + i * 5)}", "none", INK, 1.5, .35)
        f = (lambda x: 104 + x * .32) if k and pts is L else (lambda x: 104 + (400 - x) * .32) if k else (lambda x: 150 + x * .5) if pts is L else (lambda x: 146 + (400 - x) * .5)
        g.mori(0, 12, (22, 42), x, "#3f3d30", f)
        g.mori(0, 7, (24, 40), x, "#4c4a3a", lambda x, f=f: f(x) + 66)
    if "momiji" in a:
        for _ in range(30):
            m = g.r.random() < .5
            x = g.r.uniform(0, 118) if m else g.r.uniform(282, 400)
            y = (150 + x * .5 if m else 146 + (400 - x) * .5) + g.r.uniform(8, 96)
            g.maru(x, y, g.r.uniform(8, 14), g.r.choice(("#b5673a", "#c98a45", "#a4512f", "#d2a45c", "#8d6a3c")))
    if "yuki" in a:
        for _ in range(60):
            g.c(g.r.uniform(10, 390), g.r.uniform(30, 290), g.r.uniform(1.8, 4), "#fffdf6", .95)
    if "tsurara" in a:   # 上の岩から下がる、氷柱
        g.p("M-10 -10H410V40Q360 62 300 40Q240 24 190 44T70 46Q30 60 -10 44Z", "#6f6a58")
        for i in range(17):
            x = 14 + i * 23
            h = g.r.uniform(26, 72)
            g.p(f"M{x - 5} 34L{x} {_f(38 + h)}L{x + 5} 34Z", "#f3f7f6", "#b5c6c8", 1)
    if "kawaburo" in a:   # 川がそのまま、お風呂。広い川の中に、石で囲った湯だまり
        g.p("M150 236Q204 226 252 236Q330 262 420 300V340H-20V304Q80 262 150 236Z", "#b5d3cc", INK, 1.2)
        g.nami(246, 262, 5)
        g.p("M92 296Q100 268 200 266Q304 268 312 296Q300 318 200 318Q100 318 92 296Z", "#d5e8e0")
        for i in range(19):
            u = math.pi * 2 * i / 19
            x, y, r = 202 + 110 * math.cos(u), 292 + 26 * math.sin(u), g.r.uniform(9, 15)
            g.p(f"M{_f(x - r)} {_f(y + r * .5)}q{_f(r * .2)} {_f(-r)} {_f(r)} {_f(-r)}t{_f(r)} {_f(r)}Z", g.r.choice(("#7c7565", "#6a6455", "#8b8473")), INK, 1.2)
        for x, y in ((150, 292), (186, 286), (224, 294), (258, 288)):
            g.kemuri(x, y, 104, .85, 20)
    if "ooroten" in a:   # 川ぞいの、大きな露天風呂。湯船がいくつも並ぶ
        g.p("M-10 250Q90 236 210 246T410 252V340H-10Z", "#8b8473", INK, 1.4)
        for x, y, w, h in ((92, 266, 58, 11), (206, 262, 44, 9), (304, 268, 56, 12), (62, 296, 52, 13), (172, 294, 48, 13), (276, 300, 50, 13), (366, 298, 40, 12)):
            g.o.append(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="#dcebe4" stroke="{INK}" stroke-width="1.6"/>')
            g.p(f"M{x - w * .5} {y}q{_f(w * .25)} -4 {_f(w * .5)} 0t{_f(w * .5)} 0", "none", "#fffdf6", 1.8, .9)
        for x, y in ((92, 262), (206, 256), (304, 262), (172, 290)):
            g.kemuri(x, y, 78, .75, 17)
    if "yuge" in a:
        for x, y in ((176, 286), (204, 268), (236, 290), (214, 300)):
            g.kemuri(x, y, 66, .8, 18)
    if "yado" in a:
        g.p("M258 262L330 252V300H258Z", "#5b4d39")
        g.ie(268, 262, 58, 34)
    if "hashi" in a or "yane" in a or "tsuri" in a:
        y = 226
        if "tsuri" in a:
            g.p(f"M112 {y - 26}Q203 {y + 34} 292 {y - 26}", "none", INK, 2.6)
            g.p(f"M112 {y - 6}Q203 {y + 46} 292 {y - 6}", "none", "#a4512f" if "aka" in a else INK, 6 if "aka" in a else 4)
            for i in range(1, 12):
                t = i / 12
                x = 112 + 180 * t
                v = 4 * t * (1 - t)
                g.p(f"M{_f(x)} {_f(y - 26 + 30 * v)}V{_f(y - 6 + 26 * v)}", "none", INK, 1.2)
        else:
            g.p(f"M108 {y + 6}Q203 {y - 14} 296 {y + 6}V{y + 14}Q203 {y - 5} 108 {y + 14}Z", "#5b4630", INK, 1.2)
            for x in (140, 172, 204, 236, 266):
                g.p(f"M{x} {_f(y - (3 if x in (172, 204, 236) else 0))}v{-26 if 'yane' in a else -13}", "none", INK, 2)
            if "yane" in a:
                g.p(f"M120 {y - 22}Q203 {y - 42} 286 {y - 22}L270 {y - 40}Q203 {y - 58} 136 {y - 40}Z", "#473c30")
            else:
                g.p(f"M112 {y - 6}Q203 {y - 26} 292 {y - 6}", "none", INK, 2)
    if "kaidan" in a:
        d = "M268 176"
        for i in range(12):
            d += "l-6 0l0 10" if i % 1 == 0 else ""
        g.p(d, "none", "#efe3cb", 3)


def takiba(g, a):
    """滝。a: hiroi（広い岩を分かれて落ちる）, san（三段）, ao（乳青色）"""
    g.hi(84, 78, 20)
    g.yama(g.ne(120, 22, 4), "#c8bda5", 330, .5)
    g.kiri(120, 60)
    if "hiroi" in a:
        g.yama([(-20, 150), (60, 142), (120, 158), (280, 156), (340, 140), (420, 148)], "#77715e", 330, .5, 1.3)
        g.p("M92 170Q200 156 310 168L330 268Q200 286 74 268Z", "#5e5848")
        for i in range(8):
            x = 104 + i * 27
            g.p(f"M{x} {166 + abs(i - 3.5)}q{g.r.randint(-9, 9)} 46 {_f((i - 3.5) * 5)} 104", "none", "#fbf7ee", g.r.choice((5, 8, 11)), .95)
    elif "san" in a:
        g.yama([(-20, 132), (70, 124), (150, 136), (196, 150), (240, 136), (330, 122), (420, 134)], "#77715e", 330, .5, 1.3)
        for x, y0, y1, w in ((200, 144, 180, 22), (194, 188, 222, 32), (202, 230, 268, 42)):
            g.p(f"M{x - w * 1.9} {y0 + 2}h{w * 3.8}l10 {y1 - y0 + 6}h{-w * 3.8 - 20}Z", "#5e5848")
            g.taki(x, y0, y1, w)
    else:
        s = -74 if "hidari" in a else 84 if "migi" in a else 0   # 滝の落ちる場所。町ごとに変える
        g.yama([(-20, 96), (70 + s * .3, 84), (150 + s, 96), (190 + s, 116), (230 + s, 100), (320 + s * .4, 80), (420, 92)], "#77715e", 330, .55, 1.3)
        g.p(f"M{150 + s} 116Q{190 + s} 108 {236 + s} 112L{262 + s} 270Q{200 + s} 284 {132 + s} 268Z", "#544e3f")
        g.taki(196 + s, 116, 262, 26 if "hoso" not in a else 13 if not s else 20)
    if "makuiwa" in a:   # 黒い岩を、幕のように流れる
        g.p("M96 120Q200 104 304 118L330 270Q200 286 70 270Z", "#3f3a31", INK, 1.4)
        for i in range(15):
            x = 106 + i * 14
            g.p(f"M{x} {_f(122 - 6 * math.sin(math.pi * i / 14))}q{g.r.randint(-8, 8)} 70 {_f((i - 7) * 3)} 146", "none", "#fbf7ee", g.r.choice((2.4, 4, 6)), .92)
    if "ao" in a:
        g.p("M184 118H208Q216 190 214 262H178Q178 190 184 118Z", "#8fcbd0", op=.55)
    w = "#93cdd2" if "ao" in a else "#cdd8d2"
    g.p("M40 276Q200 252 360 276L420 330H-20Z", w)
    g.nami(278, 300, 7)
    for x, y, r in ((66, 288, 24), (108, 296, 15), (342, 290, 26), (300, 298, 14)):
        g.p(f"M{x - r} {y + 8}q{_f(r * .2)} {-r} {r} {-r}t{r} {r}Z", "#5a5446", INK, 1.2)
    if "yado" in a:
        g.ie(252, 288, 62, 34)
    t = 150 if "hiroi" in a else 136 if "san" in a else 96
    if "umebatake" in a:   # 斜面いっぱいの、紅白の梅
        for m in (0, 1):
            for _ in range(26):
                x = g.r.uniform(-4, 128)
                y = g.r.uniform(112, 262)
                x = 400 - x if m else x
                k = g.r.uniform(9, 15)
                g.p(f"M{_f(x)} {_f(y + k * 1.5)}v{_f(-k)}", "none", INK, 2)
                c = g.r.choice(("#f6ebe4", "#e9bfb8", "#d99a97", "#f3dcd6"))
                for dx, dy in ((-.5, .1), (.5, .1), (0, -.45), (0, .2)):
                    g.c(x + dx * k, y + dy * k, k * .55, c)
        return
    if "komichi" in a:   # 滝へ登る、山の小道
        g.p("M272 330C214 300 344 262 300 238S244 212 214 168C236 208 300 214 322 234S262 292 306 330Z", "#e2d3b3")
    if "momiji" in a:
        for _ in range(26):
            x = g.r.uniform(4, 214)
            g.maru(x, g.r.uniform(128, 250), g.r.uniform(8, 14), g.r.choice(("#b5673a", "#c98a45", "#a4512f", "#d2a45c", "#8d6a3c")))
    g.mori(0, 9, (26, 46), (-4, 118) if "hidari" not in a else (-4, 50), "#3f3d30", lambda x: t + 8)
    g.mori(0, 9, (26, 46), (282, 404) if "migi" not in a else (350, 404), "#3f3d30", lambda x: t + 6)
    g.mori(0, 6, (34, 56), (-4, 60), "#4c4a3a", lambda x: 206)
    g.mori(0, 6, (34, 56), (340, 404), "#4c4a3a", lambda x: 206)


def kazan(g, a):
    """けむりの上がる山。a: kumo（雲海）, uma（草原）, yuki, futatsu"""
    g.hi(312, 88, 22)
    g.yama(g.ne(186, 14), "#d0c5ae", 300, .5)
    q = [(20, 262), (96, 196), (150, 138), (178, 112), (196, 118), (214, 110), (244, 142), (300, 196), (380, 256)]
    g.yama(q, "#8d8370", 320, .42, 1.3, yuki=40 if "yuki" in a else 0)
    for x, h, w in ((190, 92, 24), (206, 70, 20), (198, 40, 15)):
        g.kemuri(x, 122, h, .95, w)
    for x, y, d in ((150, 176, -14), (184, 160, -6), (220, 166, 9), (252, 196, 16)):
        g.p(f"M{x} {y}q{d} 30 {d * 2} 62", "none", INK, 1.4, .32)
    if "kumo" in a:
        for y, o in ((236, .7), (254, .85), (276, .95)):
            d = f"M-20 {y + 20}"
            x = -20
            while x < 420:
                w = g.r.uniform(40, 78)
                d += f"q{_f(w / 2)} {_f(-g.r.uniform(16, 30))} {_f(w)} 0"
                x += w
            g.p(d + "V340H-20Z", "#fbf6ea", op=o)
    elif "uma" in a:
        g.p("M-10 246Q110 224 220 244T410 240V410H-10Z", "#a9a17c")
        g.p("M150 258q42 -9 92 0q-44 12 -92 0Z", "#cfdad4")
        for x, y, m in ((92, 264, 1), (292, 262, -1)):
            g.o.append(f'<path transform="translate({x} {y}) scale({m} 1)" d="M-13 0v-13q0 -7 7 -7h13l7 -9l6 3l-3 5l-5 1l-2 8v12h-3v-10h-13v10Z" fill="{INK}"/>')
        for _ in range(14):
            x, y = g.r.uniform(0, 400), g.r.uniform(256, 296)
            g.p(f"M{_f(x)} {_f(y)}l3 -8M{_f(x + 3)} {_f(y)}l4 -7", "none", "#6e6848", 1.4)
    else:
        g.kiri(214, 50)
        g.yama(g.ne(258, 9), "#5d5746", 330, .5)
        g.mori(0, 26, (22, 44), (0, 400), "#3f3d30", lambda x: 272)


def yama(g, a):
    """山あい。a: yuki（雪の山と、雪の積もる木）, kogen（高原）, ta（田）, ike"""
    y = "yuki" in a
    g.hi(98, 84, 22)
    g.yama(g.ne(150, 24, 4), "#d2c8b2", 320, .5, yuki=26 if y else 0)
    s = g.r.uniform(-40, 40)
    g.yama([(-20, 226), (90 + s, 160), (170 + s, 112), (206 + s, 104), (262 + s, 154), (420, 220)], "#a0957e", 330, .5, 1.2, yuki=54 if y else 0)
    g.kiri(196, 60)
    if "kogen" in a:
        g.p("M-10 240Q120 212 230 238T410 230V410H-10Z", "#aaa27e")
        for _ in range(26):
            x, v = g.r.uniform(0, 400), g.r.uniform(250, 300)
            g.p(f"M{_f(x)} {_f(v)}q2 -9 6 -13M{_f(x + 3)} {_f(v)}q1 -8 -2 -13", "none", "#6e6848", 1.4)
        for x in (52, 78, 330, 356, 376):
            g.sugi(x, 252, g.r.uniform(26, 42), "#4a4a3a")
    elif "ta" in a:
        g.p("M-10 236Q200 222 410 236V410H-10Z", "#b3aa84")
        for v in (246, 260, 278, 300):
            g.p(f"M-10 {v}Q200 {v - 12} 410 {v}", "none", "#7a7354", 1.6)
        for x in (-60, 40, 130, 200, 270, 360, 460):
            g.p(f"M{_f(200 + (x - 200) * .5)} 232L{_f(200 + (x - 200) * 1.5)} 320", "none", "#7a7354", 1.4)
        for x, w in ((64, 30), (104, 24), (300, 34)):
            g.ie(x, 246, w, 16)
    elif "sato" in a:
        g.p("M-10 238Q100 214 210 240T410 232V410H-10Z", "#a9a580")
        g.p("M-10 268Q150 244 290 272T410 268V410H-10Z", "#98936c")
        for x, y, w in ((46, 250, 32), (128, 262, 36), (252, 252, 30), (326, 268, 40)):
            g.maru(x - 12, y - 2, 13, "#5f6248")
            g.ie(x, y, w, w * .55)
            g.maru(x + w + 14, y, 11, "#6d6d50")
            g.kemuri(x + w * .5, y - w * .8, 40, .8, 9)
    else:
        q = [(-20, 246), (100, 232), (200, 250), (300, 234), (420, 244)]
        g.yama(q, "#ece4d3" if y else "#6a6452", 340, .3)
        g.mori(0, 26, (28, 60), (0, 400), "#54503f" if y else "#3f3d30", lambda x: 262 + 10 * math.sin(x / 40))
        if y:
            for _ in range(34):
                g.c(g.r.uniform(20, 380), g.r.uniform(40, 270), g.r.uniform(1.6, 3.4), "#fffdf6", .95)
    if "gerende" in a:   # 雪の斜面と、すべった跡
        g.p("M182 150Q196 136 214 148Q236 200 300 236Q340 256 352 292H52Q70 250 116 228Q160 200 182 150Z", "#fbf7ee")
        for d in ("M196 152q22 16 4 36t10 36t-26 60", "M202 152q-16 22 14 40t18 34t30 56"):
            g.p(d, "none", "#b3c0c0", 2.2)
        g.p("M96 262L188 148", "none", INK, 1.6)
        for x, y in ((104, 252), (134, 215), (164, 178)):
            g.p(f"M{x} {y}v8M{x - 6} {y + 8}h12v8h-12Z", "#a4512f", INK, 1.2)
        g.mori(0, 12, (26, 50), (0, 96), "#54503f", lambda x: 276)
        g.mori(0, 12, (26, 50), (314, 400), "#54503f", lambda x: 276)
    if "jigoku" in a:   # 湯気の上がる、焼けた斜面
        g.p("M96 262Q150 214 214 220T330 268L340 300H80Z", "#c9b48e", INK, 1.2)
        for x, y, h in ((138, 250, 96), (176, 234, 120), (214, 240, 104), (252, 246, 124), (288, 262, 90)):
            g.p(f"M{x - 9} {y + 6}q9 -10 18 0Z", "#7a684c")
            g.kemuri(x, y, h, .95, 16)
    if "nigorigawa" in a:   # 白くにごる川と、桜
        g.p("M196 236Q240 250 176 268T120 330H300Q250 296 262 274T214 236Z", "#f6f6ef", "#c9d3cd", 1.4)
        g.nami(262, 304, 5, "#c3d1cb")
        for x, y, r in ((52, 244, 25), (104, 250, 20), (314, 246, 24), (362, 252, 26), (270, 240, 14)):
            g.p(f"M{x} {_f(y + r * 1.4)}V{y}", "none", INK, 3)
            for dx, dy in ((-.62, .1), (.62, .1), (0, -.6), (0, .2), (-.3, -.3)):
                g.c(x + dx * r, y + dy * r, r * .58, g.r.choice(("#ecd3cc", "#f4e3dc", "#e4bdb6")), .96)
    if "hanabatake" in a:   # 花の咲く原
        for _ in range(74):
            t = g.r.random() ** .7
            x, y, k = g.r.uniform(-4, 404), 244 + t * 58, 1.6 + t * 3.4
            c = g.r.choice(("#fbf7ee", "#e8c65c", "#c98fa0", "#fbf7ee"))
            g.p(f"M{_f(x)} {_f(y)}v{_f(k * 2.4)}", "none", "#6e7a4c", 1.3)
            for dx, dy in ((-.7, 0), (.7, 0), (0, -.7), (0, .7)):
                g.c(x + dx * k, y + dy * k, k * .55, c)
    if "yado" in a:
        g.ie(168, 284, 66, 28)
    if "toro" in a:
        for x, y, r_ in ((70, 292, 11), (116, 284, 9), (158, 294, 12), (206, 284, 9), (250, 293, 12), (298, 284, 9), (340, 292, 11)):
            g.c(x, y - 4, r_ * 1.9, "#f6d68c", .4)
            g.p(f"M{x - r_} {y + 6}q2 {-r_ * 2} {r_} {-r_ * 2}t{r_} {r_ * 2}Z", "#fffaf0", "#b9ad95", 1.2)
            g.c(x, y - 2, r_ * .42, "#f1b95a")
            g.tomo.append((x, y - 3, r_ * .62, "#f7c96a"))


def kawa(g, a):
    """川ぞいの町。a: hotaru（蛍）, sakura（桜）, yanagi, yuka（川の上の床）, fune, akari, shiro（にごる）"""
    g.hi(300, 82, 22)
    g.yama(g.ne(156, 20, 4), "#cbc0a8", 320, .5)
    g.yama(g.ne(188, 14, 5), "#a2977f", 320, .5)
    g.kiri(180, 44)
    g.p("M-10 222H410V340H-10Z", "#6f6853")
    for x, w, h in ((-6, 44, 34), (46, 36, 26), (90, 46, 38), (142, 30, 22), (252, 38, 28), (296, 48, 38), (350, 40, 28), (394, 30, 24)):
        g.ie(x, 236, w, h)
    g.kawa(206, 214, 200, 340, 12, 150, 10)
    g.p("M184 214Q150 260 50 340M224 214Q262 260 352 340", "none", INK, 2.4, .6)
    g.nami(236, 302, 11)
    g.p("M150 238Q206 214 262 238V245Q206 222 150 245Z", "#5b4630", INK, 1.2)
    if "asaichi" in a:   # 川べりに並ぶ、朝市
        for x, y, w, c in ((26, 262, 62, "#b9674c"), (104, 254, 46, "#7f9488"), (252, 254, 46, "#c98a45"), (312, 262, 62, "#8a6f86")):
            g.p(f"M{x + 5} {y}v{_f(w * .5)}M{x + w - 5} {y}v{_f(w * .5)}", "none", INK, 2.4)
            g.p(f"M{x + 3} {_f(y + w * .3)}h{w - 6}v{_f(w * .2)}h{6 - w}Z", "#d9c29a", INK, 1.2)
            for i in range(5):
                g.c(x + 9 + i * (w - 18) / 4, y + w * .28, w * .075, ("#6f8355", "#b8543a", "#e3d6a8")[i % 3])
            g.p(f"M{x - 3} {y + 3}L{x + 5} {_f(y - w * .24)}H{x + w - 5}L{x + w + 3} {y + 3}Z", c, INK, 1.2)
            for i in (1, 3):
                g.p(f"M{_f(x + i * w / 5)} {_f(y - w * .24)}L{_f(x - 1 + i * w / 5)} {y + 3}h{_f(w / 5)}L{_f(x + (i + 1) * w / 5)} {_f(y - w * .24)}Z", "#f3e8d2")
    elif "hiroi" in a:   # 木を置かず、川を広く
        g.p("M-10 262Q110 236 203 240T410 262V340H-10Z", "#c3d5d1")
        g.nami(250, 300, 14)
    elif "ganiyu" in a:   # 橋の下の、川の中の湯
        g.p("M96 276Q104 256 150 256T206 276Q198 296 150 296T96 276Z", "#8d8371", INK, 1.6)
        g.p("M108 275Q116 263 150 263T194 275Q186 287 150 287T108 275Z", "#e6e2cf", INK, 1.2)
        for x in (130, 150, 170):
            g.kemuri(x, 270, 54, .8, 11)
        for x, y, r in ((44, 236, 20), (76, 246, 15), (338, 238, 21), (372, 248, 17)):
            g.p(f"M{x} {y + 26}v-20", "none", INK, 3)
            for dx, dy in ((-.6, 0), (.6, 0), (0, -.6), (0, .2)):
                g.c(x + dx * r, y + dy * r, r * .62, g.r.choice(("#ecd3cc", "#f4e3dc", "#e4c5bd")), .95)
    elif "yakken" in a:   # 川べりの岩のあいだから、湯気
        for x, y, r in ((60, 286, 34), (112, 294, 22), (330, 288, 32), (286, 296, 19), (366, 296, 24)):
            g.p(f"M{x - r} {y + 10}q{_f(r * .15)} {_f(-r * 1.2)} {_f(r * .9)} {_f(-r * 1.1)}t{_f(r * 1.1)} {_f(r * 1.1)}Z", "#7d7565", INK, 1.4)
        for x in (76, 98, 122):
            g.kemuri(x, 270, 110, .95, 17)
    elif "sakura" in a:
        for x, y, r in ((52, 226, 26), (92, 238, 20), (26, 246, 24), (342, 228, 26), (306, 240, 19), (376, 246, 24)):
            g.p(f"M{x} {y + 34}q2 -18 0 -30", "none", INK, 3.6)
            for _ in range(5):
                g.c(x + g.r.uniform(-r, r) * .7, y + g.r.uniform(-r, r) * .5, r * .56, g.r.choice(("#ecd3cc", "#f4e3dc", "#e4c5bd")), .95)
    else:
        for x, m in ((58, 1), (344, -1)):
            g.p(f"M{x} 286q{4 * m} -40 {-4 * m} -78", "none", INK, 4.6)
            for i in range(11):
                u = x - 4 * m + (i - 5) * 6.4
                g.p(f"M{x - 4 * m} 210Q{_f(u)} {_f(192 + abs(i - 5) * 2)} {_f(u)} {_f(246 + g.r.uniform(-12, 12) - abs(i - 5) * 3)}", "none", "#5d6650", 2.4, .9)
    if "akari" in a:
        for x, y in ((92, 268), (126, 250), (286, 250), (320, 268)):
            g.c(x, y - 14, 14, "#f6d68c", .4)
            g.p(f"M{x} {y}v-8M{x - 6} {y - 8}h12v-13h-12Z", "#f4cf80", INK, 1.4)
    if "hotaru" in a:
        for _ in range(13):
            x, y = g.r.uniform(80, 320), g.r.uniform(238, 296)
            g.c(x, y, 6, "#f3dc8a", .35)
            g.c(x, y, 2.3, "#f7e48f")
            g.tomo.append((x, y - g.r.uniform(0, 70), 3, "#f9e79a"))
    if "fune" in a:
        g.o.append(f'<g transform="translate(204 300) scale(1.15)">{mono.CHIISA["hitoyoshi"]()}</g>')


def yuya(g, a):
    """通りのつきあたりの、湯屋。a: yuya（切妻と、屋根の上の湯気抜き）, nikai（二階建て）, karahafu（まるい唐破風の玄関）"""
    K, Y = "#e6d6b8", "#4a4034"
    noren = lambda x, y, w, f="#5f7377": g.p(f"M{x} {y}h{w}v17h{-w}Z", f, INK, 1.2) or [g.p(f"M{_f(x + w * k / 4)} {y + 5}v12", "none", INK, 1) for k in (1, 2, 3)]
    if "nikai" in a:
        g.p("M146 272V214H260V272Z", K, INK, 1.4)
        g.p("M160 200V166H246V200Z", K, INK, 1.4)
        g.p("M128 218L150 196H256L278 218Z", Y, INK, 1.4)
        g.p("M144 168L172 138H234L262 168Z", Y, INK, 1.4)
        for x in range(168, 240, 9):
            g.p(f"M{x} 176v18", "none", "#a4512f", 2.4)
        for x in list(range(154, 180, 7)) + list(range(230, 256, 7)):
            g.p(f"M{x} 226v36", "none", "#a4512f", 2.4)
        g.p("M186 272V236H220V272Z", "#f0c877", INK, 1.2)
        noren(184, 232, 38)
    elif "karahafu" in a:
        g.p("M120 270V206H286V270Z", K, INK, 1.4)
        g.p("M100 210L136 168H270L306 210Z", Y, INK, 1.4)
        g.p("M184 168V152H222V168M178 154L203 138L228 154Z", Y, INK, 1.4)
        for x in (130, 146, 246, 262):
            g.p(f"M{x} 222h11v24h-11Z", "#f0c877", INK, 1.1)
        g.p("M150 214Q160 212 170 200Q184 184 203 184T236 200Q246 212 256 214L250 222Q240 220 230 210Q218 196 203 196T176 210Q166 220 156 222Z", "#5d5140", INK, 1.4)
        g.p("M164 222V270M242 222V270", "none", "#6d563c", 6)
        g.p("M174 270V226H232V270Z", "#d9b98a", INK, 1.2)
        noren(174, 222, 58, "#8a5a44")
    else:
        g.p("M138 270V206L203 164L268 206V270Z", K, INK, 1.4)
        g.p("M122 214L203 154L284 214L276 222L203 170L130 222Z", Y, INK, 1.4)
        g.p("M186 164V146H220V164Z", K, INK, 1.2)
        g.p("M176 150L203 130L230 150Z", Y, INK, 1.4)
        g.kemuri(203, 140, 50, .9, 10)
        for x in (150, 240):
            g.p(f"M{x} 226h16v26h-16Z", "#f0c877", INK, 1.1)
            g.p(f"M{x + 5.3} 226v26M{x + 10.6} 226v26", "none", INK, 1)
        g.p("M182 270V232H224V270Z", "#d9b98a", INK, 1.2)
        noren(180, 228, 46)


def machi(g, a):
    """温泉街。石畳と家なみ。a: kaidan（石段）, kitsune（白狐）, toro, garasu（足湯の色ガラス）, wagasa（和傘の灯り）, yuya・nikai・karahafu（湯屋）, kajuen（果樹園の丘）, yoru（夜）, semai（せまい通り）"""
    y_ = "yoru" in a
    g.sora(*(("#a18f7a", "#463c34") if y_ else ("#efe0c6", "#cbb594")))
    if "wagasa" not in a:
        g.hi(206, 86, 24)
    if y_:
        for _ in range(16):
            g.c(g.r.uniform(30, 370), g.r.uniform(24, 130), g.r.uniform(1, 2.2), "#fbf5e9", .8)
    g.yama(g.ne(150, 18, 4), "#6f6454" if y_ else "#b9ac92", 320, .5)
    g.yama(g.ne(180, 12, 5), "#574d40" if y_ else "#8f856f", 320, .5)
    if "kajuen" in a:   # 果樹園の丘
        g.yama([(-20, 186), (80, 142), (190, 158), (300, 136), (420, 180)], "#9a9b72", 320, .25)
        for x, y, r in ((70, 152, 9), (104, 150, 9), (140, 156, 9), (178, 162, 9), (216, 160, 9), (254, 152, 9), (292, 146, 9), (330, 152, 9),
                        (84, 180, 13), (126, 184, 13), (168, 190, 13), (240, 190, 13), (282, 182, 13), (324, 180, 13)):
            g.p(f"M{x} {_f(y + r * 1.5)}v{-r}", "none", INK, 2.4)
            g.maru(x, y, r, "#5f6b45")
            for dx, dy in ((-.55, -.3), (.35, -.6), (.75, .15), (0, .3)):
                g.c(x + dx * r, y + dy * r, r * .22, "#b8432f")
    else:
        g.mori(0, 14, (18, 32), (90, 310), "#3a342b" if y_ else "#5c5746", lambda x: 194)
    g.p("M-10 200H410V410H-10Z", "#51463a" if y_ else "#8b7c63")
    g.p("M190 200H216L300 340H106Z" if "semai" in a else "M184 200H222L330 340H70Z", "#a3927a" if y_ else "#d9c9a9")
    if "kaidan" in a:
        for i in range(15):
            t = (i / 14) ** 1.5
            y = 170 + t * 150
            w = 13 + t * 92
            g.p(f"M{_f(203 - w)} {_f(y)}h{_f(w * 2)}", "none", "#7c6c52", 1.4 + t * 2)
        g.p("M190 170H216L308 322H98Z", "none", INK, 1.4, .5)
        g.p("M182 170v-20h42v20", "#6d563c", INK, 1.4)
        g.p("M164 152q14 -4 20 -18h38q6 14 20 18Z", "#473c30")
    elif "semai" in a:   # 四角い石を敷いた、せまい通り
        for i in range(10):
            t = (i / 9) ** 1.5
            y, w = 206 + t * 118, 14 + t * 80
            g.p(f"M{_f(203 - w)} {_f(y)}H{_f(203 + w)}", "none", "#6d5f4c", 1.6)
            for k in range(-2, 3):
                x = 203 + (k + (.5 if i % 2 else 0)) * w * .42
                if abs(x - 203) < w:
                    g.p(f"M{_f(x)} {_f(y)}l{_f((x - 203) * .1)} {_f(4 + t * 14)}", "none", "#6d5f4c", 1.4)
    else:
        for i in range(8):
            t = (i / 7) ** 1.5
            g.p(f"M{_f(182 - t * 98)} {_f(206 + t * 118)}H{_f(224 + t * 92)}", "none", "#a8956f", 1.3)
        for x in (-.55, -.2, .2, .55):
            g.p(f"M{_f(203 + x * 34)} 202L{_f(200 + x * 226)} 330", "none", "#a8956f", 1.3)
    kabe = "#b8a586" if y_ else "#e9dcc4"
    yane = "#2f2821" if y_ else "#4a4034"
    if set(a) & {"yuya", "nikai", "karahafu", "kajuen"}:   # つきあたりに湯屋か丘。家なみは両わきの手前だけ
        if "kajuen" not in a:
            yuya(g, a)
        for x, y, w, h in ((52, 246, 50, 48), (-30, 282, 78, 84)):
            g.ie(x, y, w, h)
            g.ie(406 - x - w, y, w, h)
        tomoshi = ((116, 236, 7), (62, 256, 9), (290, 236, 7), (344, 256, 9))
    elif "semai" in a:   # 背の高い家が、せまい通りにせまる
        for x, y, w, h in ((134, 214, 40, 62), (84, 238, 58, 96), (-8, 276, 96, 146)):
            for X in (x, 406 - x - w):
                g.ie(X, y, w, h, yane, kabe)
                g.p(f"M{_f(X - 4)} {_f(y - h * .5)}h{_f(w + 8)}l3 7h{_f(-w - 14)}Z", yane)
        tomoshi = ((178, 196, 4), (150, 214, 6), (98, 238, 9), (228, 196, 4), (256, 214, 6), (308, 238, 9))
    else:
        for x, y, w, h in ((122, 212, 40, 40), (58, 234, 66, 66), (-34, 268, 92, 96)):
            g.ie(x, y, w, h, yane, kabe)
            g.ie(406 - x - w, y, w, h, yane, kabe)
        tomoshi = ((160, 190, 4), (134, 208, 6), (76, 236, 9), (246, 190, 4), (272, 208, 6), (330, 236, 9))
    for x, y, r in tomoshi:
        g.c(x, y, r * (3 if y_ else 2.1), "#f6d68c", .32)
        g.p(f"M{x - r * .7} {_f(y - r)}h{_f(r * 1.4)}q{_f(r * .7)} {r} 0 {r * 2}h{_f(-r * 1.4)}q{_f(-r * .7)} {-r} 0 {-r * 2}Z", "#f4cf80", INK, 1)
    if "wagasa" in a:   # 開いた和傘に、灯り
        for x, y, r, c in ((92, 116, 40, "#c9785a"), (200, 84, 46, "#e2b45c"), (308, 118, 40, "#8fb0a0"), (146, 176, 27, "#e8d3a0"), (262, 178, 27, "#b9674c")):
            g.c(x, y, r * 1.5, "#f6d68c", .22)
            pt = [(x + r * math.cos(math.pi * k / 6), y + r * .72 * math.sin(math.pi * k / 6)) for k in range(12)]
            g.p("M" + "L".join(f"{_f(u)} {_f(v)}" for u, v in pt) + "Z", c, INK, 1.6)
            g.p("M" + "L".join(f"{_f(x + (u - x) * .45)} {_f(y + (v - y) * .45)}" for u, v in pt) + "Z", "#f8e3ab", "", 0, .75)
            g.p("".join(f"M{_f(x)} {_f(y)}L{_f(u)} {_f(v)}" for u, v in pt), "none", INK, 1, .6)
            g.c(x, y, r * .1, INK)
    if "toro" in a:
        for x, y, z in ((150, 302, 1), (206, 292, .8), (258, 302, 1)):
            g.c(x, y - 14 * z, 24 * z, "#f6d68c", .35)
            g.p(f"M{x - 12 * z} {y}h{24 * z}l-4 {-8 * z}h{-24 * z + 8}ZM{x - 9 * z} {y - 8 * z}v{-14 * z}h{18 * z}v{14 * z}ZM{x - 15 * z} {y - 22 * z}h{30 * z}l{-9 * z} {-9 * z}h{-12 * z}Z", "#d9b25a", INK, 1.2)
    if "garasu" in a:   # 屋根のある足湯と、灯りのともる色ガラス
        g.c(203, 236, 96, "#f6d68c", .28)
        for i, c in enumerate(("#8fb9b0", "#e8b766", "#c4705a", "#d9cf8f", "#86a0b8", "#e8b766", "#b9674c", "#8fb9b0")):
            for k in range(3):
                g.p(f"M{131 + i * 18} {206 + k * 24}h18v24h-18Z", ("#8fb9b0", "#e8b766", "#c4705a", "#e9dfa4", "#86a0b8")[(i * 2 + k * 3) % 5], INK, 1.5)
        g.p("M102 208L132 170H274L304 208Z", "#2f2821", INK, 1.6)
        g.p("M120 208V292M286 208V292", "none", "#3a3028", 7)
        g.p("M124 282H282V296H124Z", "#cfe0da", INK, 1.5)
    if "kitsune" in a:
        g.p("M120 300Q203 278 286 300T330 326H76Z", "#bcd0ca", INK, 1.2)
        g.o.append(f'<g transform="translate(206 300) scale(.92)">{mono.CHIISA["yuda"]()}</g>')


KATA = {"umi": umi, "mizuumi": mizuumi, "tani": tani, "taki": takiba, "kazan": kazan, "yama": yama, "kawa": kawa, "machi": machi}


# 小さな丸（一覧など）では、町のものに寄る。大きさは、ふつう 2.1 倍。町のものが景色の中にある所は、景色のほうを切り出す（左, 上, 幅）
JIMEN = ('<rect width="400" height="400" fill="#f4ecdc"/><path d="M-10 318Q200 304 410 318V410H-10Z" fill="#e2d5bb"/>'
         f'<path d="M-10 318Q200 304 410 318" fill="none" stroke="{INK}" stroke-width="3" opacity=".55"/>')
YOKO, TATE = {}, {}   # 小さな丸での置き場所の直し
MARU = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">' + JIMEN + '<g transform="translate(200 326) scale(2.45)">{}</g></svg>\n'
YORI = {"kame": 2, "shika": 1.75, "nobori": 1.9, "naginata": 1.75, "sagi": 1.9, "tsuru": 1.9, "tsuribashi": 1.8}
KIRI = {"kinugawa": (90, 90, 220), "jigoku": (60, 40, 300), "natsuse": (90, 90, 220), "namerikawa": (150, 90, 240), "aone": (40, 90, 230), "shiriaki": (80, 90, 240),
        "okukinu": (90, 90, 220), "sakihana": (0, 120, 240), "awara": (90, 130, 220), "nagato-yumoto": (110, 110, 240), "yuda": (120, 170, 165), "yamaga": (100, 170, 190),
        "hitoyoshi": (110, 140, 190), "akiu": (0, 90, 260), "asamushi": (180, 90, 200), "manza": (90, 0, 300), "toyako": (90, 0, 300), "sujiyu": (40, 0, 300)}


def kaku(slug, v, chiisai=False):
    k, *a = v["kei"]["k"].split()
    g = E(slug, (v.get("iro") or {}).get("k", ""))
    m = v["kei"].get("mono", "")
    if "yoru" in a and k != "machi":
        g.sora("#9a8d7f", "#4d4238")
        for _ in range(26):
            g.c(g.r.uniform(20, 380), g.r.uniform(16, 130), g.r.uniform(1, 2.2), "#fbf5e9", .85)
    elif m in ("hoshi", "hanabi"):   # 夜空
        g.sora("#9a8d7f", "#4d4238")   # 紺は浮くので、うすい墨色の夜
        g.tsuki_nashi = m == "hanabi"
        g.o.append(mono.sora(m, g.r))
    else:
        g.sora()
    if slug in yori.E and not chiisai:   # 似た型が並ぶ所は、寄りの絵
        yori.E[slug](g)
        g.yubune()
        yori.ATO.get(slug, lambda _: None)(g)
        if slug in yori.SOETE:
            g.o.append(mono.oku(m, True))
        return g.svg()
    KATA[k](g, a)
    if "yoru" in a and k != "machi":
        g.kurasu()
    g.yubune()
    if chiisai and slug in mono.CHIISA:   # 大きな丸窓では景色の所も、小さな丸では町のものを1つだけ
        g.o.clear()
        g.o.append(JIMEN + f'<g transform="translate(200 326) scale(2.55)">{mono.CHIISA[slug]()}</g>')
        return g.svg()
    if m in mono.MONO:
        migi = g.r.random() < .6
        if chiisai:   # 小さな丸では、背景の山と月を外して、その町のものを大きく1つだけ置く（どの丸も似て見えるため）
            z = YORI.get(m, 2.1) * 1.36
            g.o.clear()
            g.o.append(JIMEN +
                       f'<g transform="translate({200 + YOKO.get(m, 0)} {TATE.get(m, 330)}) scale({_f(z)})">{mono.MONO[m]()}</g>')
        else:
            g.o.append(mono.oku(m, migi))
    if chiisai and slug in KIRI:
        x, y, w = KIRI[slug]
        return g.svg(f"{x} {y} {w} {w}")
    return g.svg()


def rel(slug, chiisai=False):
    return f"img/kei/{'s-' if chiisai else ''}onsen-{slug}.svg"


def sumi(s):
    """本人の線画36枚と手をそろえる仕上げ。色を少しだけ落とし、ふちの線が無い景色の面に、細い墨の線を足す（2026-12-27）"""
    import re

    def iro(m):
        v = [int(m[0][i:i + 2], 16) for i in (1, 3, 5)]
        l = .3 * v[0] + .59 * v[1] + .11 * v[2]
        if l < 62:
            return m[0]
        w = .12 * min(1, (l - 40) / 110)
        v = [(l + (c - l) * .8) * (1 - w) + k * w for c, k in zip(v, (247, 241, 232))]
        return "#%02x%02x%02x" % tuple(max(0, min(255, round(c))) for c in v)

    def sen(m):
        t, c = m[0], re.search(r'fill="#([0-9a-fA-F]{6})"', m[0])
        if not c or "stroke" in t or "filter" in t or "opacity" in t:
            return t
        l = .3 * int(c[1][:2], 16) + .59 * int(c[1][2:4], 16) + .11 * int(c[1][4:], 16)
        return t if l < 70 or l > 238 else t.replace(c[0], c[0] + ' stroke="#2b2118" stroke-width="1" stroke-linejoin="round" stroke-opacity=".6"')
    return re.sub(r"<path[^>]*>", sen, re.sub(r"#[0-9a-fA-F]{6}\b", iro, s))


def hoso(t):
    """小さな丸の線を少し細くして、扉の線画に近づける（2026-12-28）"""
    return re.sub(r'stroke-width="([\d.]+)"', lambda m: 'stroke-width="%s"' % _f(float(m[1]) * .78), t)


def build(yz):
    """絵の無い温泉地の分だけ描く。絵が足された所の分は消す。"""
    import glob
    import os
    d = json.loads(yz.read("_tools/tabi.json"))
    os.makedirs(os.path.join(yz.ROOT, "img/kei"), exist_ok=True)
    aru = set()
    for x in yz.onsen_entries():
        k = x["url"][len("onsen-"):-len(".html")]
        if os.path.exists(os.path.join(yz.ROOT, f"img/hero/onsen-{k}.webp")) and k not in yz.ONSEN_E_IMG:   # 本人の絵がある所は、小さな丸だけ
            assert k in mono2.CHIISA2, f"_tools/mono2.py に {k} の小さな丸が無い"
            aru.add(rel(k, True))
            t = hoso(MARU.format(mono2.CHIISA2[k]()))
            p = os.path.join(yz.ROOT, rel(k, True))
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
                open(p, "w", encoding="utf-8").write(t)
            continue
        assert d[k].get("kei"), f"tabi.json の {k} に kei（丸窓の景色）が無い"
        for s in (False, True):
            aru.add(rel(k, s))
            t = kaku(k, d[k], s)
            if not s:
                t = sumi(t)
            if s:
                t = hoso(t)
            p = os.path.join(yz.ROOT, rel(k, s))
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
                open(p, "w", encoding="utf-8").write(t)
    for r, f in [(f"img/kei/f-onsen-{k}.svg", f) for k, f in {**mono2.FUYU, **mono3.FUYU3}.items()] + [(f"img/kei/k-{k}.svg", f) for k, f in mono3.KIJI.items()]:   # 冬の記事だけの丸（f-）と、読みものの丸（k-）
        aru.add(r)
        p, t = os.path.join(yz.ROOT, r), hoso(MARU.format(f()))
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
            open(p, "w", encoding="utf-8").write(t)
    for p in glob.glob(os.path.join(yz.ROOT, "img/kei/*.svg")):
        if os.path.relpath(p, yz.ROOT) not in aru and not os.path.basename(p).startswith(("y-", "a-")):   # y- は夜の絵（yoru.py）、a- は町の味の絵（aji.py）
            os.remove(p)
    return sum("/s-" in a for a in aru)
