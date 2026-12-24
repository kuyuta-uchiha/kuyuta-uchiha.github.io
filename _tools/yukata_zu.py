"""浴衣の着方（articles/yukata-kikata.html）の絵を描く道具。

python3 _tools/yukata_zu.py で、記事の <!--zu:名前--> 〜 <!--/zu:名前--> の間に絵を入れ直す。

絵の決まり
- 1枚に、動きは1つだけ。
- 向きは「かがみに映った自分」。絵の右が、着る人の右手になる。
  （向かい合わせの絵だと、まねしたときに左右が逆になるため）
- 帯は、右半分をくろ、左半分をしろに塗り分ける。どちらの端が動くかを目で追えるようにするため。
- 帯の重なり（上・下）は、実際に結べる順に描く。1回目は「くろが上」、2回目も「くろが上」。
  （これで結び目が横向きになる。2回目を逆にすると、たて結びになる）
- 図の中の文字は、スマホの幅でも15px以上に見える大きさ（18以上）にする。
"""
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, PAPER, CREAM, TAN, BROWN = "#1c1008", "#ffffff", "#f7f1e8", "#e6dac5", "#5a3e1a"


def nums(d):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", d)]


def tsugi(d, w):
    """くろい帯のつなぎ目の、細い白いすじを消す。"""
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w-1}"/>'


def cap(d, w, color):
    """帯の端。切り口の線を引く。"""
    n = nums(d)
    x0, y0, x1, y1 = n[-4:]
    a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    dx, dy = math.cos(a) * w / 2, math.sin(a) * w / 2
    return f'<path d="M{x1-dx:.1f} {y1-dy:.1f}L{x1+dx:.1f} {y1+dy:.1f}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'


def kuro(d, w=30, end=False):
    """くろい帯。まわりに白いふちを付けて、重なりを見分ける。"""
    return (f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="{w+7}"/>'
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"/>'
            + (cap(d, w - 4, INK) if end else ""))


def shiro(d, w=30, end=False):
    """しろい帯。墨のふち取り。"""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w+2}"/>'
            f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="{w-5}" stroke-linejoin="round"/>'
            + (cap(d, w - 2, INK) if end else ""))


def ya(d):
    """動きの矢印。"""
    n = nums(d)
    x0, y0, x1, y1 = n[-4:]
    a = math.atan2(y1 - y0, x1 - x0)
    p = lambda r, t: f"{x1+r*math.cos(a+t):.1f} {y1+r*math.sin(a+t):.1f}"
    head = f"M{p(14,0)}L{p(15,2.25)}L{p(15,-2.25)}Z"
    return (f'<g stroke-linejoin="round" stroke-linecap="round"><path d="{d}" fill="none" stroke="{CREAM}" stroke-width="15"/>'
            f'<path d="{head}" fill="{CREAM}" stroke="{CREAM}" stroke-width="9"/>'
            f'<path d="{d}" fill="none" stroke="{BROWN}" stroke-width="6" stroke-dasharray="1 11"/>'
            f'<path d="{head}" fill="{BROWN}" stroke="{BROWN}" stroke-width="3"/></g>')


def moji(x, y, t, size=20, anchor="middle", color=INK, halo=CREAM):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" text-anchor="{anchor}" fill="{color}" '
            f'stroke="{halo}" stroke-width="6" paint-order="stroke" stroke-linejoin="round">{t}</text>')


def svg(alt, body, h=330):
    return (f'<svg class="zu" viewBox="0 0 360 {h}" role="img" aria-label="{alt}">'
            f'<rect width="360" height="{h}" rx="18" fill="{CREAM}"/>{body}</svg>')


# ---- 帯（おなかの大写し） ----
def onaka(eri=True):
    """おなかのまわり。かがみに映った向きなので、左のえりが上から右下へ下りる。"""
    s = f'<path d="M62 0L58 330L302 330L298 0Z" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>'
    if eri:
        s += (f'<path d="M226 0L190 42M250 0L204 56" stroke="{INK}" stroke-width="3" fill="none"/>'
              f'<path d="M100 0L236 130M126 0L262 130" stroke="{INK}" stroke-width="3" fill="none"/>'
              f'<path d="M262 174L266 330" stroke="{INK}" stroke-width="3" fill="none"/>')
    return s


Y = 152  # 帯のまん中の高さ
OBI_L, OBI_R = 58, 302


def dou():
    """胴に巻いた帯。動かないので、うすい色にして目立たせない。"""
    return (f'<rect x="{OBI_L}" y="{Y-22}" width="{OBI_R-OBI_L}" height="44" fill="{TAN}" stroke="{INK}" stroke-width="3.5"/>')


def te(x, y, r=19):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>'


def obi1():
    b = onaka() + shiro(f"M180 {Y}L14 {Y}", 44) + kuro(f"M180 {Y}L346 {Y}", 44)
    b += f'<path d="M180 {Y-34}L180 {Y+34}" stroke="{BROWN}" stroke-width="4" stroke-dasharray="2 8" stroke-linecap="round"/>'
    b += te(30, Y, 22) + te(330, Y, 22) + moji(180, 222, "まんなか", 24, halo=PAPER)
    b += moji(12, 206, "しろ", 20, "start") + moji(348, 206, "くろ", 20, "end")
    return svg("帯のまんなかを、おなかに当てた絵。左がしろ、右がくろ", b)


def obi2():
    # 自分のせなか側。右から来たくろが左へ、左から来たしろが右へ
    b = (f'<path d="M62 0L58 330L302 330L298 0Z" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>'
         f'<path d="M180 0L180 330" stroke="{INK}" stroke-width="3"/>')
    b += shiro("M60 128C120 128 250 176 330 176", 38) + kuro("M300 128C240 128 110 176 30 176", 38)
    b += te(30, 178, 22) + te(330, 178, 22)
    b += moji(180, 48, "せなか", 24, halo=PAPER) + moji(180, 236, "ばってん", 24, halo=PAPER)
    return svg("せなかで帯をばってんに交差させ、左右の手を持ちかえた絵", b)


def obi3():
    b = onaka() + dou()
    b += kuro(f"M52 {Y}C96 {Y} 112 164 114 200L114 292", 34, True) + shiro(f"M308 {Y}C264 {Y} 248 164 246 200L246 292", 34, True)
    b += moji(30, 200, "くろ", 22) + moji(330, 200, "しろ", 22)
    return svg("帯の両はしが、せなかからおなかに戻ってきた絵。左にくろ、右にしろ", b)


def obi4():
    b = onaka() + dou()
    b += shiro(f"M302 {Y}C240 {Y} 205 160 180 184C150 212 122 240 104 288", 32, True)
    b += kuro(f"M58 {Y}C120 {Y} 155 160 180 184C210 212 238 240 256 288", 32, True)
    b += moji(180, 316, "くろが 上", 22, halo=PAPER) + ya("M96 214C130 250 170 262 206 258")
    return svg("くろをしろの上に重ねて、ばってんにした絵", b)


def obi5():
    b = onaka() + dou()
    b += kuro("M212 222C250 226 262 178 232 150C214 132 204 104 200 44", 30, True)
    b += shiro(f"M302 {Y}C262 {Y} 224 158 186 184C152 208 124 240 108 290", 30, True)
    b += kuro(f"M58 {Y}C110 {Y} 142 160 166 182C184 200 196 220 217 222", 30) + tsugi("M206 220L224 222", 30)
    b += ya("M286 236C306 190 290 110 248 62") + moji(330, 66, "上へ", 22)
    return svg("くろを、しろの下からくぐらせて、上に出した絵", b)


KNOT = '<path d="M166 138L196 138Q204 154 194 172L168 172Q158 154 166 138Z" fill="{c}" stroke="{s}" stroke-width="3.5"/>'


WAKKA = "M184 169L120 169C96 204 24 204 24 158C24 112 96 112 120 147L184 147"   # しろのわっか（左）
# わっかの根もと。布が2枚重なっている所
NEMOTO = (f'<rect x="116" y="136" width="70" height="44" fill="{PAPER}"/><rect x="122" y="126" width="62" height="10" fill="{PAPER}"/>'
          f'<path d="M113 135L186 135M113 181L186 181" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>'
          f'<path d="M121 158L186 158" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')


def obi6():
    b = onaka() + dou()
    b += kuro("M186 152C206 122 226 84 232 34", 28, True)
    b += shiro("M184 156C196 190 200 240 200 296", 26, True) + shiro(WAKKA, 26) + NEMOTO
    b += KNOT.format(c=INK, s=PAPER)
    b += moji(112, 246, "わっか", 24, halo=PAPER) + ya("M170 268C130 290 50 286 30 224")
    return svg("下に出たしろで、左にわっかを1つ作った絵", b)


def sukima(x, y, r=17):
    """すきまの目印。"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CREAM}" stroke="{BROWN}" stroke-width="4" stroke-dasharray="1 8" stroke-linecap="round"/>'


KABUSE = "M192 146C222 26 108 26 108 116"   # くろが、しろのわっかの上をまたぐ所


def obi7():
    b = onaka() + dou()
    b += shiro("M186 156C204 190 212 240 212 296", 26, True) + shiro(WAKKA, 26) + NEMOTO
    b += sukima(155, 104, 20)
    b += kuro(KABUSE + "C108 170 112 240 112 296", 26, True)
    b += KNOT.format(c=INK, s=PAPER)
    b += ya("M252 120C262 -14 104 -22 66 70")
    return svg("くろを、しろのわっかの上からかぶせて、前にたらした絵。くろと結び目のあいだに、すきまができる", b)


def obi8():
    b = onaka() + dou()
    b += kuro("M172 150L166 296", 22, True) + kuro("M108 176C108 230 140 230 140 190L140 150", 26)
    b += shiro("M186 156C204 190 222 240 222 296", 26, True) + shiro(WAKKA, 26) + NEMOTO
    b += kuro(KABUSE + "L108 186", 26) + tsugi("M108 174L108 192", 26)
    b += kuro("M138 134C138 86 172 86 172 134", 21)
    b += KNOT.format(c=INK, s=PAPER)
    b += ya("M60 226C70 268 122 276 138 246")
    return svg("たらしたくろを、しろのわっかのうしろへ回して、すきまから頭を出した絵", b)


def obi9():
    b = onaka() + dou()
    b += kuro("M172 150L166 296", 22, True) + kuro("M108 176C108 230 140 230 140 190L140 150", 26)
    b += shiro("M186 156C204 190 222 240 222 296", 26, True) + shiro(WAKKA, 26) + NEMOTO
    b += kuro(KABUSE + "L108 186", 26) + tsugi("M108 174L108 192", 26)
    b += kuro("M138 134C140 76 216 74 262 82C346 96 340 164 266 148C226 138 206 112 188 110C174 109 172 118 172 134", 21)
    b += KNOT.format(c=INK, s=PAPER)
    b += ya("M256 196C296 198 322 184 336 158")
    return svg("すきまから出したくろを、わっかのまま右へひっぱった絵", b)


def chou(cx=180, cy=152, s=1.0):
    """できあがったちょうちょ結び。"""
    g = kuro("M172 160C162 200 146 240 138 292", 26, True) + shiro("M188 160C198 200 214 240 222 292", 26, True)
    g += shiro("M176 158C130 208 48 204 48 154C48 104 130 102 176 148", 26)
    g += kuro("M184 158C230 208 312 204 312 154C312 104 230 102 184 148", 26)
    g += f'<rect x="162" y="132" width="36" height="42" rx="10" fill="{INK}" stroke="{PAPER}" stroke-width="3.5"/>'
    return f'<g transform="translate({cx-180*s} {cy-152*s}) scale({s})">{g}</g>'


def obi10():
    b = onaka() + dou() + chou()
    b += ya("M120 60C96 64 76 72 56 86") + ya("M240 60C264 64 284 72 304 86")
    return svg("左右のわっかをひっぱって、ちょうちょ結びができた絵", b)


# ---- 着る手順（かがみの中の自分） ----
MIGI_IRO, HIDARI_IRO = TAN, PAPER   # みぎの布はうすい茶、ひだりの布は白


def kagami(alt, body, h=430, name="かがみ"):
    """かがみの枠。向かい合わせの人の絵だと思われないように、必ず枠と名前を付ける。"""
    return (f'<svg class="zu" viewBox="0 0 360 {h}" role="img" aria-label="{alt}">'
            f'<rect x="4" y="4" width="352" height="{h-8}" rx="26" fill="{CREAM}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M26 74L70 30M26 104L56 74" stroke="{PAPER}" stroke-width="7" stroke-linecap="round"/>'
            f'{body}{moji(336, 38, name, 18, "end", BROWN)}</svg>')


def hito(k, x, y, w):
    """人の絵（本人がAIで作った線画に、_tools/yukata_nuri.js で色を付けたもの。元は 880×1890 の割合）。"""
    return f'<image href="../img/yukata/{k}.webp" x="{x}" y="{y}" width="{w}" height="{w*1890/880:.1f}"/>'


def kiri(k, h, body):
    """かがみの枠の中だけに見せる。"""
    return (f'<clipPath id="k-{k}"><rect x="8" y="8" width="344" height="{h-16}" rx="22"/></clipPath>'
            f'<g clip-path="url(#k-{k})">{body}</g>')


def ki1():
    b = kiri("ki1", 500, hito("ki1", 72, 24, 216)) + moji(312, 250, "みぎ", 24) + moji(48, 250, "ひだり", 24)
    return kagami("浴衣をはおって、前を開けている絵。右手側の布はベージュ、左手側の布は白", b, 500)


def ki2():
    b = kiri("ki2", 460, hito("ki2", 34, 22, 292))
    b += moji(212, 372, "みぎ", 26, halo=MIGI_IRO) + ya("M226 312C200 326 166 328 136 316")
    return kagami("右手に持った布を、先におなかへ持っていく絵", b, 460)


def ki3():
    b = kiri("ki3", 460, hito("ki3", 34, 22, 292))
    b += moji(168, 384, "ひだり", 26, halo=PAPER) + ya("M122 330C146 346 184 350 218 340")
    return kagami("左の布を、右の布の上に重ねた絵", b, 460)


def ki4():
    b = kiri("ki4", 430, hito("ki4", -18, 14, 396)) + moji(318, 176, "スッ", 28) + ya("M312 200C304 226 284 242 254 248")
    return kagami("右手が、胸の前の、布と布のあいだにスッと入った絵", b)


def ki5():
    b = kiri("ki5", 460, hito("ki5", 34, 22, 292))
    b += ya("M184 372C240 386 292 366 304 312") + moji(180, 414, "うしろへ", 24, halo=PAPER)
    return kagami("おなかのちょうちょ結びを、右のわきを通して背中へ回す絵", b, 460)


def ki6():
    """ほかの人から見た姿（鏡の絵とは左右が逆。えりが y の形）。"""
    b = hito("ki6", 72, 22, 216) + moji(306, 170, "y", 64, color=BROWN)
    return svg("ほかの人から見た、できあがりの絵。えりがアルファベットの小文字のyの形に見える", b, 500)


ZU = {f"obi{i}": globals()[f"obi{i}"] for i in range(1, 11)}
ZU.update({f"ki{i}": globals()[f"ki{i}"] for i in range(1, 7)})


def main():
    p = os.path.join(ROOT, "articles", "yukata-kikata.html")
    s = open(p, encoding="utf-8").read()
    for k, f in ZU.items():
        s, n = re.subn(rf"<!--zu:{k}-->.*?<!--/zu:{k}-->", lambda m: f"<!--zu:{k}-->{f()}<!--/zu:{k}-->", s, flags=re.S)
        assert n == 1, f"{k} の入れ場所が {n} か所"
    open(p, "w", encoding="utf-8").write(s)
    print(f"yukata_zu: 絵 {len(ZU)} 枚")


if __name__ == "__main__":
    main()
