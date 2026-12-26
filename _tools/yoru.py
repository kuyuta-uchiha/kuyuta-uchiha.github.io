"""夜の場面の、丸い小さな絵（img/kei/y-*.svg）を描く。花火・蛍・灯籠・夕日。機械で描いた図で、色は夜の地色と灯りの色だけ。
直したら python3 _tools/yoru.py。どの町に出すかは tabi.py の _tsuki が、夜の見出しのことばで決める。"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AKARI, USU = "#fae2aa", "#f7f1e8"


def waku(naka, hi=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 230 230"><defs><radialGradient id="g"><stop offset="0" stop-color="#4a392b"/><stop offset="1" stop-color="#2a1b10"/></radialGradient>'
            f'<radialGradient id="h"><stop offset="0" stop-color="{AKARI}" stop-opacity=".6"/><stop offset="1" stop-color="{AKARI}" stop-opacity="0"/></radialGradient>{hi}</defs>'
            f'<rect width="230" height="230" fill="url(#g)"/>{naka}</svg>\n')


def nami(y0, n, r):
    o = ""
    for i in range(n):
        y, w = y0 + i * 13, r.uniform(16, 34)
        x = 115 + r.uniform(-46, 46)
        o += f'<path d="M{x - w:.0f} {y}q{w / 2:.0f}-4 {w:.0f} 0t{w:.0f} 0" fill="none" stroke="{USU}" stroke-width="1.2" stroke-linecap="round" opacity=".28"/>'
    return o


def hanabi():
    r, o = random.Random(3), ""
    for cx, cy, R, n in ((104, 78, 52, 22), (166, 112, 27, 14), (58, 128, 20, 12)):
        o += f'<circle cx="{cx}" cy="{cy}" r="{R * 1.2:.0f}" fill="url(#h)" opacity=".45"/>'
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = math.cos(a), math.sin(a)
            for k0, k1, w in ((.2, .52, 1.1), (.62, .9, 1.7)):
                o += f'<path d="M{cx + x * R * k0:.1f} {cy + y * R * k0 + 2 * k0:.1f}L{cx + x * R * k1:.1f} {cy + y * R * k1 + 5 * k1 * k1:.1f}" stroke="{AKARI}" stroke-width="{w}" stroke-linecap="round" opacity="{.6 if k0 < .5 else .95}"/>'
            o += f'<circle cx="{cx + x * R:.1f}" cy="{cy + y * R + 5:.1f}" r="1.5" fill="{USU}"/>'
    o += f'<path d="M0 172H230V230H0Z" fill="#1c1008" opacity=".45"/><path d="M0 172Q40 160 78 168T160 165T230 171" fill="none" stroke="{USU}" stroke-width="1" opacity=".35"/>'
    return waku(o + nami(186, 3, r))


def hotaru():
    r, o = random.Random(11), ""
    o += f'<path d="M-4 176Q60 150 112 170T234 160V234H-4Z" fill="#1c1008" opacity=".5"/>'
    for i in range(26):
        x = 6 + i * 8.8 + r.uniform(-3, 3)
        h, k = r.uniform(26, 62), r.uniform(-16, 16)
        o += f'<path d="M{x:.0f} 230Q{x + k * .3:.0f} {230 - h * .6:.0f} {x + k:.0f} {230 - h:.0f}" fill="none" stroke="{USU}" stroke-width="1.3" stroke-linecap="round" opacity=".34"/>'
    for x, y, R in ((70, 82, 4), (120, 58, 3), (158, 96, 4.4), (96, 126, 3.4), (182, 138, 3), (46, 134, 3.6), (138, 146, 3), (112, 100, 2.4)):
        o += f'<circle cx="{x}" cy="{y}" r="{R * 4.4:.0f}" fill="url(#h)"/><circle cx="{x}" cy="{y}" r="{R}" fill="#f3efb4"/>'
    return waku(o)


def akari():
    o = f'<path d="M0 178H230V230H0Z" fill="#1c1008" opacity=".45"/>'
    for x, y, k in ((115, 178, 1), (56, 172, .68), (176, 172, .68)):
        w, h = 32 * k, 58 * k
        o += f'<circle cx="{x}" cy="{y - h * .5:.0f}" r="{58 * k:.0f}" fill="url(#h)"/>'
        o += (f'<path d="M{x - w / 2:.1f} {y - h:.1f}H{x + w / 2:.1f}L{x + w / 2 - 3 * k:.1f} {y}H{x - w / 2 + 3 * k:.1f}Z" fill="{AKARI}" opacity=".9"/>'
              f'<path d="M{x} {y - h:.1f}V{y}M{x - w / 2 + 1:.1f} {y - h * .5:.1f}H{x + w / 2 - 1:.1f}" stroke="#6b5341" stroke-width="{1.4 * k:.1f}"/>'
              f'<path d="M{x - w * .72:.1f} {y - h:.1f}Q{x} {y - h * 1.12:.1f} {x} {y - h * 1.3:.1f}Q{x} {y - h * 1.12:.1f} {x + w * .72:.1f} {y - h:.1f}Z" fill="#1c1008" stroke="{USU}" stroke-width="1.2" stroke-linejoin="round" opacity=".95"/>'
              f'<path d="M{x - w * .5:.1f} {y}H{x + w * .5:.1f}" stroke="{USU}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>')
        o += "".join(f'<path d="M{x - w * q:.1f} {y + 12 + i * 9 * k:.1f}H{x + w * q:.1f}" stroke="{AKARI}" stroke-width="{2 * k:.1f}" stroke-linecap="round" opacity="{.5 - i * .13:.2f}"/>' for i, q in enumerate((.42, .28, .14)))
    return waku(o)


def yuhi():
    r = random.Random(5)
    hi = '<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a392b"/><stop offset=".6" stop-color="#8d5b3c"/><stop offset="1" stop-color="#c98a55"/></linearGradient>'
    o = f'<rect width="230" height="142" fill="url(#s)"/><circle cx="115" cy="128" r="74" fill="url(#h)"/><circle cx="115" cy="126" r="25" fill="{AKARI}"/><rect y="142" width="230" height="88" fill="#3a2a1e"/>'
    o += f'<path d="M0 142H230" stroke="{USU}" stroke-width="1" opacity=".5"/>'
    for i, w in enumerate((24, 19, 25, 15, 18, 10)):
        x = 115 + r.uniform(-4, 4)
        o += f'<path d="M{x - w:.0f} {151 + i * 10}H{x + w:.0f}" stroke="{AKARI}" stroke-width="2.6" stroke-linecap="round" opacity="{.8 - i * .1:.1f}"/>'
    o += "".join(f'<path d="M{x} {y}q6-6 11 0q5-6 11 0" fill="none" stroke="{USU}" stroke-width="1.4" stroke-linecap="round" opacity=".7"/>' for x, y in ((54, 70), (78, 58)))
    return waku(o, hi)


if __name__ == "__main__":
    for n, f in (("hanabi", hanabi), ("hotaru", hotaru), ("akari", akari), ("yuhi", yuhi)):
        open(os.path.join(ROOT, f"img/kei/y-{n}.svg"), "w").write(f())
