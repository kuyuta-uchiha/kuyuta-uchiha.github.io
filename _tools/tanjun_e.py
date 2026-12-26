# -*- coding: utf-8 -*-
"""単純温泉の絵（img/tanjun-iwa.svg）を描く。岩で囲んだ、底の小石が見える透明な湯。
トップと一覧に並ぶ泉質の絵のうち、これだけ写真の調子だったので、ほかの5枚の絵にそろえるために描いた。python3 _tools/tanjun_e.py"""
import math
import os
import random

r = random.Random(7)
o = []


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def iwa(x, y, w, h, a):
    """岩。ごつごつした輪かくと、上の明るい面、右の暗い面、すじ"""
    n = 11
    pt = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = r.uniform(.88, 1.08)
        pt.append((x + w * k * math.cos(t), y + h * k * math.sin(t) * (1 if math.sin(t) < 0 else .72)))
    d = "M" + "L".join(f"{f(p)} {f(q)}" for p, q in pt) + "Z"
    ue = [p for p in pt if p[1] < y - h * .1]
    ue.sort()
    m = "M" + "L".join(f"{f(p)} {f(q)}" for p, q in ue) + f"L{f(x + w * .45)} {f(y - h * .22)}L{f(x + w * .05)} {f(y - h * .02)}L{f(x - w * .5)} {f(y - h * .2)}Z"
    o.append(f'<path d="{d}" fill="{a[0]}" stroke="{a[0]}" stroke-width="6" stroke-linejoin="round"/><path d="{m}" fill="{a[1]}"/>'
             f'<path d="M{f(x + w * .05)} {f(y)}L{f(x + w * .2)} {f(y + h * .5)}M{f(x - w * .5)} {f(y - h * .16)}L{f(x - w * .42)} {f(y + h * .34)}" stroke="{a[2]}" stroke-width="3" fill="none" opacity=".6"/>')


IRO = [("#5d6b60", "#8b9a8c", "#414d44"), ("#6b776b", "#9aa798", "#4b564c"), ("#525f55", "#7e8d80", "#3a453d")]
# 奥の植えこみ
for x, y, a in ((150, 210, 58), (215, 186, 66), (290, 176, 58), (520, 178, 60), (600, 190, 66), (668, 216, 54)):
    o.append(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{a * .62:.0f}" fill="#7f9a80"/><ellipse cx="{x - 10}" cy="{y - 12}" rx="{a * .66:.0f}" ry="{a * .34:.0f}" fill="#9ab39a"/>')
# 奥の岩
for i, t in enumerate(range(200, 345, 18)):
    a = math.radians(t)
    iwa(400 + 300 * math.cos(a), 372 + 136 * math.sin(a), r.uniform(46, 62), r.uniform(36, 48), IRO[i % 3])
# 湯。底の小石が透けて見える
o.append('<ellipse cx="400" cy="384" rx="296" ry="122" fill="#d3e4da"/><ellipse cx="400" cy="396" rx="262" ry="100" fill="#dfece4"/>')
for _ in range(74):
    t, k = r.uniform(0, 6.28), math.sqrt(r.uniform(0, 1))
    x, y, w = 400 + 250 * k * math.cos(t), 398 + 88 * k * math.sin(t), r.uniform(8, 21)
    o.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(w)}" ry="{f(w * .5)}" fill="{r.choice(("#b4c6ba", "#a5b8ac", "#c4d2c6", "#bcc5b4"))}" opacity=".8"/>')
for x, y, w in ((300, 340, 120), (470, 364, 150), (250, 406, 130), (420, 428, 170), (560, 404, 90)):
    o.append(f'<path d="M{x - w / 2} {y}q{w / 4} -9 {w / 2} 0t{w / 2} 0" stroke="#fffef8" stroke-width="5" fill="none" stroke-linecap="round" opacity=".9"/>')
# 竹の樋から、湯が落ちる
o.append('<path d="M700 236L560 268" stroke="#8a8a56" stroke-width="26" stroke-linecap="round"/><path d="M700 230L562 262" stroke="#b5b27a" stroke-width="10" stroke-linecap="round"/><path d="M640 236l5 26" stroke="#6b6b40" stroke-width="4"/>'
         '<path d="M556 272Q538 292 538 352" stroke="#f7fcf8" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M552 276Q536 296 535 350" stroke="#b9d4c8" stroke-width="3" fill="none"/>'
         '<ellipse cx="538" cy="356" rx="36" ry="10" fill="none" stroke="#fffef8" stroke-width="4"/><ellipse cx="538" cy="357" rx="62" ry="17" fill="none" stroke="#fffef8" stroke-width="3" opacity=".7"/>')
# 手前の岩
for i, t in enumerate((186, 168, 150, 131, 112, 92, 72, 52, 34, 16, -2)):
    a = math.radians(t)
    iwa(400 + 312 * math.cos(a), 392 + 124 * math.sin(a), r.uniform(56, 72), r.uniform(42, 54), IRO[(i + 1) % 3])
# 湯けむり
for x, y, h in ((330, 330, 210), (440, 320, 250)):
    o.append(f'<path d="M{x} {y}C{x - 50} {y - h * .3:.0f} {x + 56} {y - h * .45:.0f} {x + 6} {y - h * .75:.0f}C{x - 8} {y - h * .88:.0f} {x + 14} {y - h:.0f} {x + 30} {y - h:.0f}C{x + 22} {y - h * .86:.0f} {x + 62} {y - h * .6:.0f} {x + 40} {y - h * .4:.0f}C{x + 26} {y - h * .24:.0f} {x + 30} {y - h * .1:.0f} {x + 34} {y}Z" fill="#efe9d8" opacity=".72"/>')
s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" width="800" height="600"><rect width="800" height="600" fill="#fff"/>' + "".join(o) + "</svg>\n"
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img/tanjun-iwa.svg"), "w", encoding="utf-8").write(s)
