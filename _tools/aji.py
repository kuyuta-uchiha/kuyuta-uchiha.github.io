# -*- coding: utf-8 -*-
"""「この町の味」にそえる、小さな丸い絵（img/kei/a-種類.svg）。品名と説明から形が分かるものだけ。分からない町には付けない。
AJI に「町: 種類」を書く。E は種類ごとの絵。描き方は mono.py と同じ（足もとが (0,0)、高さ70くらい）。yz.py の build から kaku() を呼ぶ。"""
import os

import json

import kei
import mono
import mono2
from mono import AKA, C, KI, MIDORI, MONO, O, P, SHIRO, YUGE, wan

SARA = O(0, -3, 50, 10, SHIRO)
SASA = "#7c8f5c"


def manju(f, yuge=True, ura="#e9d8b8"):   # 皿に、まんじゅう3つ
    m = lambda x, y: P(f"M{x - 19} {y}Q{x - 20} {y - 25} {x} {y - 25}Q{x + 20} {y - 25} {x + 19} {y}Q{x} {y + 6} {x - 19} {y}Z", f) + P(f"M{x - 9} {y - 17}q5 -4 10 -4", w=1.6, st=ura)
    return SARA + m(0, -20) + m(-20, -6) + m(20, -6) + (YUGE(-14, -50) + YUGE(12, -52) if yuge else "")


def warimanju(f):   # 1つは割って、あんを見せる
    return (SARA + P("M-34 -8Q-35 -34 -14 -34Q7 -34 6 -8Q-14 -2 -34 -8Z", f) + P("M8 -8Q8 -32 27 -33Q37 -27 37 -8Q22 -2 8 -8Z", f) + P("M12 -10Q13 -26 27 -28Q32 -23 32 -10Q22 -6 12 -10Z", "#4a2f28", 1.2)
            + YUGE(-16, -44) + YUGE(16, -46))


def kamimanju(f):   # 紙に包んだ、できたての1つ
    return (P("M-27 -24Q-28 -56 0 -56Q28 -56 27 -24Q0 -14 -27 -24Z", f) + P("M-34 -28L-22 2H22L34 -28L18 -20L6 -30L-8 -20L-20 -30Z", SHIRO) + YUGE(-12, -66) + YUGE(10, -68))


def soba(f, w="#4b4438"):   # 器のそばと、はし
    return (wan(w, "#8a6a45") + "".join(P(f"M{x} {y}q7 -6 14 0t14 0t14 0", w=3.2, st=f) for x, y in ((-26, -30), (-20, -34), (-22, -27)))
            + C(20, -33, 5, "#7c8a56", 1) + P("M-44 -46L34 -40M-43 -42L35 -36", w=2.4, st="#7a4a30"))


def zaru(f):   # ざるのそばと、つゆ
    return (P("M-52 -8H18L12 2H-46Z", "#b98f55") + O(-17, -9, 35, 8, "#d9b878") + "".join(P(f"M{x} {y}q6 -8 13 -1t13 0t11 -1", w=3.2, st=f) for x, y in ((-40, -10), (-36, -15), (-33, -20)))
            + P("M24 -24H50L46 0H28Z", "#7d8d8a") + O(37, -24, 13, 4, "#4b3426"))


def ramen():
    return wan("#a4512f", "#c98a45") + "".join(P(f"M{x} {y}q7 -6 14 0t14 0", w=3, st="#f0d48a") for x, y in ((-26, -29), (-22, -33))) + O(12, -33, 9, 4.6, "#d9a7a0", 1.2) + P("M-4 -36L4 -50L14 -38", "#4f5a49", 1.2) + YUGE(-16, -46) + YUGE(24, -44)


def yakisoba():
    return SARA + P("M-34 -8Q-32 -26 -4 -28Q30 -28 34 -8Q0 2 -34 -8Z", "#b9742f") + "".join(P(f"M{x} {y}q7 -7 14 0t14 0", w=3, st="#dfae66") for x, y in ((-26, -11), (-16, -18), (-4, -10), (-10, -23))) + C(-10, -22, 4.4, "#c96f5a", 1) + C(14, -19, 4.4, "#c96f5a", 1) + YUGE(-8, -36) + YUGE(14, -36)


def nabe(shiru, *gu):   # 土鍋。gu は (x, y, r, 色)
    return O(0, -26, 36, 9, shiru) + "".join(C(x, y, r, f, 1.3) for x, y, r, f in gu) + mono.NABE + YUGE(-10, -46) + YUGE(14, -46)


def kiritanpo():
    return O(0, -26, 36, 9, "#d9a659") + "".join(P(f"M{x} -26L{x + 12} -48L{x + 20} -45L{x + 10} -23Z", "#efe0bd", 1.5) + P(f"M{x + 6} -35l8 3", w=2, st="#b08348") for x in (-24, -6)) + P("M14 -28Q18 -40 28 -34Q26 -26 14 -28Z", MIDORI, 1.2) + mono.NABE + YUGE(20, -46)


def don(gohan, *gu):   # どんぶり
    return wan("#4b6a78", gohan) + "".join(gu) + YUGE(-22, -46) + YUGE(22, -46)


def mushi():   # 蒸し器。中に野菜と卵
    return (P("M-46 -22H46V0H-46Z", "#caa771") + P("M-46 -15H46M-46 -8H46", w=1) + O(0, -22, 46, 11, "#e8dcc0") + O(-22, -27, 9, 11, SHIRO, 1.4) + P("M-6 -20L-12 -38Q-2 -44 6 -36L4 -20Z", "#d98a3c", 1.4)
            + C(20, -28, 9, "#7c8a56", 1.4) + C(30, -25, 7, "#8d9c66", 1.4) + YUGE(-26, -46) + YUGE(2, -50) + YUGE(26, -46))


def soft(f, ue=""):
    return (P("M-15 -30H15L4 2H-4Z", "#d9a05a") + P("M-10 -20L8 -8M-13 -28L12 -14M10 -20L-6 -6", w=1.1) + P("M-21 -30Q-24 -42 -13 -43Q-17 -54 -6 -56Q-6 -68 4 -72Q3 -62 9 -57Q17 -53 13 -44Q24 -42 21 -30Q0 -24 -21 -30Z", f)
            + P("M-13 -43Q2 -38 13 -44M-6 -56Q2 -52 9 -57", w=1.2) + ue)


def ice():
    return P("M-26 -34H26L18 0H-18Z", "#dfe5dd") + P("M-23 -22H23", w=1.2) + P("M-22 -34Q-24 -58 0 -58Q24 -58 22 -34Z", "#f1e3b8") + P("M14 -50L30 -74", w=4, st="#b98f55")


def pafe():
    return P("M-20 -64H20Q18 -30 5 -18V-4H18V0H-18V-4H-5V-18Q-18 -30 -20 -64Z", "#f4efe2") + P("M-18 -48H18Q15 -34 9 -26H-9Q-15 -34 -18 -48Z", "#d7c08f", 1) + P("M-18 -64Q-16 -82 0 -82Q16 -82 18 -64Z", SHIRO) + C(6, -84, 5, AKA, 1.3)


def sakazuki():   # 甘酒
    return P("M-26 -34H26Q26 -4 14 0H-14Q-26 -4 -26 -34Z", "#7d8d8a") + O(0, -34, 26, 7, SHIRO) + YUGE(-8, -46) + YUGE(10, -48)


def iwanazake():   # 焼いた岩魚に、熱い酒
    return P("M-54 -26Q-50 0 -20 2H20Q50 0 54 -26Z", "#5b4630") + O(0, -26, 54, 11, "#e3cf9c") + P("M-34 -27Q-10 -39 18 -29L34 -36L31 -20L18 -26Q-8 -17 -34 -27Z", "#8d7a58", 1.6) + C(-24, -28, 1.8, "#2c211b") + YUGE(-14, -44) + YUGE(14, -46)


def coppu(f):
    return P("M-20 -58H20L15 0H-15Z", "#f4f1e6") + P("M-18.500 -44H18.500L15 -2H-15Z", f, 1) + P("M6 -46L16 -74", w=3, st=SHIRO) + P("M6 -46L16 -74", w=1)


def sakana():   # 塩焼き。串にさした川魚を、皿に横たえる（2026-12-29 立てた形は、つるした魚に見えた）
    return SARA + "".join(f'<g transform="translate({x} {y}) rotate({a})">' + P("M-44 2L46 -2", w=2.8, st="#9a7448") + P("M-34 0Q-26 -13 -4 -12Q14 -10 24 -2L36 -10L33 0L36 9L24 3Q12 11 -6 11Q-26 11 -34 0Z", "#b59a6c")
                          + C(-25, -2.5, 1.9, "#2c211b") + P("M-17 -8q5 8 0 16M-6 -7l5 12M4 -7l5 11", w=1.6, st="#6d4b2c") + "</g>" for x, y, a in ((3, -31, -4), (-3, -13, -4)))


def tempura():
    return P("M-46 -6L-30 -14H40L48 -4L30 4H-38Z", SHIRO) + "".join(P(f"M{x - 17} {y}Q{x - 20} {y - 13} {x - 8} {y - 15}Q{x} {y - 22} {x + 9} {y - 14}Q{x + 20} {y - 12} {x + 16} {y}Q{x} {y + 6} {x - 17} {y}Z", "#e0b266") for x, y in ((-16, -8), (18, -8), (1, -20))) + YUGE(-6, -44)


def dengaku():   # みそをつけた、くし3本
    return "".join(f'<g transform="rotate({a})">' + P("M0 4V-80", w=3, st="#9a7448") + P("M-9 -78H9V-62H-9Z", SHIRO) + C(0, -50, 10, "#8d7f6b", 1.8) + P("M-10 -36Q0 -42 10 -36Q12 -20 0 -18Q-12 -20 -10 -36Z", "#c9a26a") + P("M-9 -72Q0 -66 9 -72M-9 -50Q0 -44 9 -50M-9 -31Q0 -25 9 -31", w=4, st="#7a4a30") + "</g>" for a in (-24, 0, 24))


def mochi(f, ko=None):   # 皿に、もち
    m = lambda x, y: P(f"M{x - 21} {y}Q{x - 24} {y - 20} {x} {y - 22}Q{x + 24} {y - 20} {x + 21} {y}Q{x} {y + 6} {x - 21} {y}Z", f) + ("".join(C(x + a, y + b, 1.5, ko) for a, b in ((-10, -8), (-3, -15), (6, -9), (12, -14), (1, -4))) if ko else "")
    return SARA + m(-22, -6) + m(22, -6) + m(0, -18)


def shiratama():
    return wan("#4b6a78", "#e6d3a8") + "".join(C(x, y, 9, SHIRO, 1.5) for x, y in ((-16, -33), (4, -35), (20, -31), (-6, -29)))


def kuridango():
    return wan("#6b4a33", "#c08a45") + C(-13, -34, 13, SHIRO, 1.6) + C(14, -33, 12, SHIRO, 1.6) + P("M-10 -36Q-10 -54 2 -58Q14 -54 14 -36Q2 -30 -10 -36Z", KI) + YUGE(26, -46)


def sasamaki():   # 笹で巻いて、ひもで結ぶ
    return "".join(P(f"M{x - 22} {y}L{x} {y - 44}L{x + 22} {y}Q{x} {y + 7} {x - 22} {y}Z", SASA) + P(f"M{x} {y - 42}L{x - 6} {y + 1}M{x} {y - 42}L{x + 9} {y + 1}", w=1, st="#54633f") + P(f"M{x - 15} {y - 14}Q{x} {y - 8} {x + 15} {y - 14}M{x} {y - 11}l-8 9M{x} {y - 11}l8 9", w=2.6, st="#d9c08a") for x, y in ((-18, -4), (20, 0)))


def sasazushi():
    return "".join(P(f"M{x - 34} {y}Q{x} {y - 17} {x + 36} {y - 3}Q{x} {y + 13} {x - 34} {y}Z", SASA) + P(f"M{x - 16} {y - 4}Q{x} {y - 15} {x + 17} {y - 5}Q{x} {y + 5} {x - 16} {y - 4}Z", SHIRO, 1.4) + P(f"M{x - 8} {y - 8}l12 -3M{x - 3} {y - 4}l12 -3", w=3, st=KI) + C(x - 6, y - 5, 2.6, MIDORI) + C(x + 8, y - 8, 2.6, "#b9742f") for x, y in ((-10, -38), (8, -12)))


def touka():   # 笹の葉に、三つ並ぶ餅と黄色い米
    return P("M-60 -6Q-10 -38 60 -12Q10 16 -60 -6Z", SASA) + P("M-56 -7Q0 -12 56 -12", w=1, st="#54633f") + "".join(P(f"M{x - 15} {y}Q{x - 16} {y - 17} {x} {y - 18}Q{x + 16} {y - 17} {x + 15} {y}Q{x} {y + 5} {x - 15} {y}Z", SHIRO) + "".join(O(x + a, y - 15 + b, 2.6, 1.6, KI, .8) for a, b in ((-4, 1), (1, -2), (5, 1))) for x, y in ((-27, -10), (2, -12), (31, -13)))


def mehari():
    return SARA + "".join(P(f"M{x - 21} {y}Q{x - 24} {y - 30} {x} {y - 31}Q{x + 24} {y - 30} {x + 21} {y}Q{x} {y + 6} {x - 21} {y}Z", "#5f6f45") + P(f"M{x - 13} {y - 2}Q{x - 9} {y - 18} {x + 2} {y - 30}M{x + 12} {y - 2}Q{x + 11} {y - 16} {x + 2} {y - 30}", w=1.2, st="#a7b184") for x, y in ((-22, -6), (22, -6)))


def onigiri():
    return SARA + "".join(P(f"M{x} {y - 36}Q{x + 8} {y - 35} {x + 22} {y - 6}Q{x + 21} {y + 2} {x} {y + 2}Q{x - 21} {y + 2} {x - 22} {y - 6}Q{x - 8} {y - 35} {x} {y - 36}Z", SHIRO) + P(f"M{x - 9} {y - 13}H{x + 9}V{y + 2}H{x - 9}Z", "#3d3a32", 1) for x, y in ((-22, -8), (22, -8))) + YUGE(0, -44)


def yakko():
    return O(0, -4, 48, 11, "#7d8d8a") + P("M-26 -10V-34L4 -42L30 -34V-10L4 0Z", SHIRO) + P("M-26 -34L4 -24L30 -34M4 -24V0", w=1.6) + C(2, -36, 4, MIDORI, 1)


def kuri():
    k = lambda x, y, z: f'<g transform="translate({x} {y}) scale({z})">' + P("M0 -44Q8 -34 20 -28Q28 -10 18 0Q0 5 -18 0Q-28 -10 -20 -28Q-8 -34 0 -44Z", "#7a4a30") + P("M-20 -7Q0 -13 20 -7Q22 -2 18 0Q0 5 -18 0Q-22 -2 -20 -7Z", "#c9a26a") + "</g>"
    return k(18, -10, .9) + k(-20, 0, 1) + k(20, 4, .82)


def yakigashi(f):   # 丸く平たい焼き菓子
    return "".join(O(x, y, 25, 9, "#efd9ae") + P(f"M{x - 25} {y - 3}Q{x - 24} {y - 17} {x} {y - 17}Q{x + 24} {y - 17} {x + 25} {y - 3}Q{x} {y + 5} {x - 25} {y - 3}Z", f) for x, y in ((-20, -6), (22, -4), (1, -24)))


def imo():   # いもの形
    return SARA + "".join(P(f"M{x - 31} {y}Q{x - 30} {y - 14} {x - 6} {y - 17}Q{x + 24} {y - 18} {x + 32} {y - 6}Q{x + 24} {y + 5} {x - 4} {y + 5}Q{x - 26} {y + 6} {x - 31} {y}Z", "#a86c38") + P(f"M{x - 14} {y - 8}q8 -4 18 -3", w=2, st="#d9a565") for x, y in ((-10, -8), (10, -25)))


def hobapan():
    return P("M-58 -8Q-30 -44 10 -40Q44 -36 58 -14Q30 8 -10 6Q-44 4 -58 -8Z", "#d9a05a") + P("M-52 -9Q0 -20 52 -14M-22 -14L-10 -34M-4 -16L10 -36M14 -16L28 -32", w=1.6) + P("M-34 -13Q-6 -30 34 -19Q8 -4 -34 -13Z", "#8a5a2a", 1.2) + "".join(C(x, y, 2.6, "#8d9c66") for x, y in ((-14, -17), (0, -20), (12, -15), (20, -20)))


def uzumaki():
    return C(0, -32, 32, "#d9a05a", 1.8) + P("M0 -32Q6 -40 11 -32Q12 -20 -1 -20Q-16 -21 -15 -35Q-12 -50 3 -49Q21 -46 21 -30Q18 -9 -2 -9Q-26 -12 -25 -36", w=4, st="#8a5a2a")


def burger():
    return P("M-38 -14H38Q38 0 26 0H-26Q-38 0 -38 -14Z", "#d9a05a") + P("M-42 -20Q-30 -12 -20 -20T0 -20T20 -20T42 -20L38 -12H-38Z", "#8d9c66", 1.4) + P("M-38 -30H38V-20H-38Z", "#7a5230") + P("M-36 -31Q-36 -60 0 -60Q36 -60 36 -31Z", "#cf9450") + "".join(O(x, y, 2.4, 1.3, SHIRO, 0) for x, y in ((-16, -46), (-4, -53), (10, -47), (20, -40)))


def korokke():
    return SARA + "".join(P(f"M{x - 25} {y - 4}Q{x - 24} {y - 24} {x} {y - 24}Q{x + 26} {y - 24} {x + 25} {y - 4}Q{x} {y + 5} {x - 25} {y - 4}Z", "#c98a45") + "".join(C(x + a, y + b, 1.5, "#f0d7a2") for a, b in ((-14, -8), (-6, -17), (3, -9), (10, -18), (16, -8), (-1, -2))) for x, y in ((-19, -6), (21, -7))) + YUGE(2, -38)


def choux():
    return P("M-32 -22Q0 -8 32 -22Q30 0 0 0Q-30 0 -32 -22Z", "#d9a05a") + P("M-34 -26Q-22 -36 0 -34Q22 -36 34 -26Q30 -12 0 -12Q-30 -12 -34 -26Z", SHIRO) + P("M-32 -31Q-36 -52 -14 -54Q0 -64 14 -54Q36 -52 32 -31Q0 -24 -32 -31Z", "#cf9450") + P("M-14 -42q6 -6 12 -2M6 -46q6 -2 10 4", w=1.4)


def yokan():
    return P("M-50 0L-40 -10H50L42 0Z", "#5b4630") + "".join(P(f"M{x} -8V-30L{x + 10} -36H{x + 28}V-14L{x + 18} -8Z", "#5c3b36") + P(f"M{x} -30H{x + 18}V-8M{x + 18} -30L{x + 28} -36", w=1.3, st="#9b746a") for x in (-38, 4))


def yubeshi():   # 柚子の形と、薄い切り口
    return P("M-44 -4Q-50 -40 -20 -42Q10 -40 6 -4Q-20 6 -44 -4Z", "#7a4a26") + P("M-26 -41q6 -8 12 0", "#8d9c66", 1.4) + "".join(O(x, y, 14, 16, "#b9742f") + O(x, y, 9.500, 11, "#8a5226", 1) for x, y in ((16, -15), (34, -14)))


def niku():   # 焼いた肉と野菜
    return P("M-54 -12H54L44 2H-44Z", "#4b4438") + "".join(P(f"M{x - 16} {y}Q{x - 18} {y - 13} {x} {y - 13}Q{x + 18} {y - 12} {x + 16} {y}Q{x} {y + 5} {x - 16} {y}Z", "#96543c") + P(f"M{x - 8} {y - 8}l4 8M{x + 1} {y - 9}l4 9", w=1.6, st="#5b3326") for x, y in ((-26, -13), (4, -15), (-10, -23))) + C(32, -17, 7, "#d98a3c", 1.3) + C(24, -23, 6, "#8d9c66", 1.3) + YUGE(-16, -40) + YUGE(10, -40)


def tsukemono():
    return wan("#8a5a3c", "#efe6cf") + "".join(P(f"M{x} -30Q{x + 2} -44 {x + 12} -46Q{x + 14} -36 {x + 9} -28Z", f, 1.3) for x, f in ((-26, "#6f8450"), (-14, "#8d9c66"), (-3, "#6f8450"), (9, "#b9c391"), (19, "#7c8f5c")))


def monaka():   # 灯籠の形のもなか
    return P("M-20 -4H20L26 4H-26Z", "#cf9f5c") + P("M-16 -4L-22 -34H22L16 -4Z", "#e3bd7c") + P("M-30 -34H30L16 -48H-16Z", "#cf9f5c") + P("M-7 -48H7V-58H-7Z", "#e3bd7c") + P("M-8 -5L-11 -33M8 -5L11 -33M-20 -19H20", w=1.3)


def kinoko():   # きのこをかたどった、小さなお菓子
    return "".join(P(f"M{x - 7} {y - 12}V{y}Q{x} {y + 4} {x + 7} {y}V{y - 12}Z", SHIRO) + P(f"M{x - 19} {y - 12}Q{x - 18} {y - 34} {x} {y - 34}Q{x + 18} {y - 34} {x + 19} {y - 12}Q{x} {y - 7} {x - 19} {y - 12}Z", "#f1e6d0") + "".join(C(x + a, y + b, 1.6, "#7a5230") for a, b in ((-8, -20), (0, -28), (7, -19), (2, -17))) for x, y in ((-24, -4), (24, -4), (0, 2)))


def kawara():   # 熱い瓦に、茶そばと錦糸卵
    return P("M-56 -8Q-28 -24 0 -14T56 -18V-4Q28 12 0 0T-56 6Z", "#6d716c") + P("M-38 -14Q-30 -30 2 -30Q34 -30 38 -16Q6 -2 -38 -14Z", "#7c8f5c") + "".join(P(f"M{x} -16q6 -7 13 -1", w=2, st="#4f5f3c") for x in (-28, -14, 4, 18)) + P("M-18 -28l14 -6M-8 -25l16 -7M4 -24l14 -6", w=3.4, st=KI) + C(6, -35, 5.6, "#e9d27a", 1.3) + YUGE(-20, -40) + YUGE(24, -40)


def ohagi():
    m = lambda x, y, f: P(f"M{x - 23} {y}Q{x - 26} {y - 23} {x} {y - 25}Q{x + 26} {y - 23} {x + 23} {y}Q{x} {y + 6} {x - 23} {y}Z", f) + P(f"M{x - 12} {y - 12}q4 -4 8 0M{x + 1} {y - 17}q4 -4 8 0M{x + 4} {y - 7}q4 -4 8 0", w=1.4, st="#a07a6c")
    return SARA + m(-24, -6, "#5c3b36") + m(24, -6, "#c79a55") + m(0, -20, "#5c3b36")


def usagiyaki():
    return MONO["usagi"]().replace(SHIRO, "#d9a05a").replace(AKA, "#5b4331")


E = {
    "chamanju": lambda: manju("#a87443"), "manju_yu": lambda: manju("#b8743a", False), "manju_kuro": lambda: manju("#5f3d26", False), "manju_wari": lambda: warimanju("#c58d45"), "manju_wari2": lambda: warimanju("#80522f"), "manju_kami": lambda: kamimanju("#b98a55"), "shiromanju": lambda: manju("#f3e6cc", ura="#cbb48a"), "agemanju": lambda: manju("#b9742f"), "mankoban": lambda: manju("#8a5a35", False),
    "yakimanju": lambda: mono2._yakiman(),
    "soba": lambda: soba("#a3937a"), "ageoroshi": lambda: soba("#a3937a") + O(-12, -36, 9, 5, "#5b4a5e", 1.3) + C(4, -36, 6, SHIRO, 1.3), "zaru": lambda: zaru("#a3937a"), "midorisoba": lambda: zaru("#93a070"),
    "ramen": ramen, "yakisoba": yakisoba, "kawara": kawara, "hoto": lambda: MONO["hoto"](),
    "imonabe": lambda: nabe("#b98a55", (-14, -31, 8, "#e6dcc8"), (6, -33, 8, "#e6dcc8"), (22, -29, 5, "#7c8a56")), "sakananabe": lambda: nabe("#e3d3a4", (-16, -31, 7, SHIRO), (0, -33, 7, SHIRO), (16, -30, 6, "#7c8a56")),
    "nikunabe": lambda: nabe("#dcc48e", (-16, -31, 7, "#d9a7a0"), (0, -33, 7, "#d9a7a0"), (16, -30, 6, "#7c8a56")), "kiritanpo": kiritanpo, "yudofu": lambda: MONO["tofu"](), "kayu": lambda: MONO["kayu"](),
    "tamagodon": lambda: don(SHIRO, O(-10, -34, 11, 6, "#96543c", 1.3), O(8, -36, 11, 7, SHIRO, 1.4), C(8, -37, 4.6, KI, 1), C(20, -31, 4, "#8d9c66", 1)), "magurodon": lambda: don(SHIRO, *(P(f"M{x} -30l7 -9h9l-5 10Z", f, 1.3) for x, f in ((-26, "#b5493f"), (-13, "#c46a5a"), (0, "#b5493f"), (12, "#8f4a3c")))),
    "kurimeshi": lambda: don("#f1e3c0", *(P(f"M{x - 7} {y}Q{x - 6} {y - 12} {x} {y - 13}Q{x + 6} {y - 12} {x + 7} {y}Z", KI, 1.3) for x, y in ((-14, -30), (4, -32), (18, -29)))),
    "taimeshi": lambda: nabe("#f1e3c0") + P("M-26 -29Q-8 -40 12 -31L24 -37L22 -24L12 -28Q-8 -20 -26 -29Z", "#d08d7c", 1.5) + C(-18, -30, 1.7, "#2c211b"),
    "mushi": mushi, "tamago": lambda: MONO["tamago"](), "tamago_cha": lambda: MONO["tamago_cha"](), "medama": lambda: MONO["medama"](),
    "soft": lambda: soft(SHIRO), "softtama": lambda: soft(SHIRO, O(0, -48, 9, 7, "#f7efdc", 1.3) + C(0, -48, 4, KI, 1)), "ice": ice, "pafe": pafe,
    "amazake": sakazuki, "iwanazake": iwanazake, "ringojiru": lambda: coppu("#d9a94e"), "senbei": lambda: SARA + C(-20, -22, 20, "#e0b878", 1.6) + C(20, -21, 20, "#d9ab68", 1.6) + C(0, -28, 21, "#e6c288", 1.6),
    "sakana": sakana, "yakizakana": lambda: MONO["sakana"](), "nodoguro": lambda: MONO["sakana"]().replace("#a9b7b4", "#c9705a"), "tempura": tempura, "dango": lambda: "".join(P(f"M{x} 2L{x + 14} -66", w=2.6, st="#9a7448") + "".join(C(x + 3 + i * 3.4, -14 - i * 17, 9.5, f, 1.8) for i, f in enumerate(("#7d4a3c", KI, "#8d9c66"))) for x in (-20, 10)),
    "dengaku": dengaku, "kibimochi": lambda: mochi("#e3c07a", "#b98f45"), "tochimochi": lambda: mochi("#a88763"), "daifuku": lambda: mochi(SHIRO), "kurumimochi": lambda: mochi("#e3d3b8", "#8a5a2a"), "ohagi": ohagi, "shiratama": shiratama, "kuridango": kuridango,
    "sasamaki": sasamaki, "sasazushi": sasazushi, "touka": touka, "mehari": mehari, "onigiri": onigiri, "yakko": yakko, "kuri": kuri, "bento": lambda: MONO["bento"](), "gyoza": lambda: MONO["gyoza"](),
    "dorayaki": lambda: yakigashi("#b9742f"), "imo": imo, "hobapan": hobapan, "uzumaki": uzumaki, "burger": burger, "korokke": korokke, "choux": choux, "yokan": yokan, "yubeshi": yubeshi, "niku": niku, "tsukemono": tsukemono, "monaka": monaka, "kinoko": kinoko, "usagimanju": lambda: MONO["usagi"](), "usagiyaki": usagiyaki,
}
# 町: 絵の種類。形が分からない品（修善寺の十三夜焼き、宇奈月の越路の旅まくら など）は書かない
AJI = dict(x.split(":") for x in """kusatsu:chamanju noboribetsu:yakisoba yufuin:dorayaki hakone:amazake arima:senbei beppu:mushi nyuto:imonabe zao:touka nagayu:sakana ikaho:manju_yu atami:manju_kami gero:soft manza:niku shirahone:kayu
nozawa:tsukemono totsukawa:yubeshi toyako:imo jozankei:manju_wari sounkyo:ramen hanamaki:usagimanju iizaka:gyoza nasu:midorisoba kinugawa:manju_kuro yugawara:kibimochi okuhida:hobapan matsunoyama:tamago_cha misasa:tochimochi kinosaki:nodoguro
shirahama:sakananabe dogo:dango kurokawa:shiratama ibusuki:tamagodon kirishima:tamago ureshino:yudofu unzen:senbei jigoku:onigiri masutomi:hoto asahidake:korokke tokachidake:niku niseko:choux shikotsu:yakizakana sukayu:soba yachi:sakana
furofushi:magurodon amihara:yakko namari:nikunabe natsuse:kuri tamagawa:kiritanpo hijiori:sasamaki ginzan:ageoroshi namerikawa:daifuku semi:tamago naruko:kuridango aone:zaru nakanosawa:sasamaki hinoemata:zaru takayu:zaru shima:yakimanju hoshi:iwanazake
oigami:tsukemono shiriaki:soft okukinu:tempura nakabusa:medama shibu:uzumaki bessho:shiromanju seki:sasazushi sakihana:bento yamashiro:softtama yamanaka:mankoban wakura:tamago awara:kinoko yunomi:tamago kawayu:mehari ryujin:burger
yunotsu:mushi nagato-yumoto:kawara yuda:pafe iya:dengaku okudogo:taimeshi hirayama:kuri yamaga:monaka yuhira:ice sujiyu:tamago hitoyoshi:kurimeshi myoken:bento obama:mushi takeo:nikunabe akiu:ohagi asamushi:kurumimochi kakeyu:manju_wari2
sakunami:agemanju shimobe:hoto tsukioka:usagiyaki yudanaka:ringojiru dokusawa:yokan""".split())


def img(slug):
    """町のページの「この町の味」に入れる絵。無い町は空"""
    k = AJI.get(slug)
    return f'<img src="img/kei/a-{k}.svg{yose(k)}" alt="" width="208" height="208" loading="lazy" decoding="async">' if k else ""


def kaku(yz):
    for k in sorted(set(AJI.values())):
        p, t = os.path.join(yz.ROOT, f"img/kei/a-{k}.svg"), kei.hoso(kei.hoso(kei.MARU.format(E[k]())))   # 町のページで大きく見せるので、線はさらに細く
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
            open(p, "w", encoding="utf-8").write(t)


def yose(k):
    """丸の中で食べ物を大きく見せるための、切り取る所（#svgView）。絵のファイルは変えない。
    元は _tools/aji_hako.json（[左, 上, 一辺]。食べ物の大きさから計算した。新しい絵で無いときは、全体を出す）"""
    v = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aji_hako.json"), encoding="utf-8")).get(k)
    return f"#svgView(viewBox({v[0]},{v[1]},{v[2]},{v[2]}))" if v else ""
