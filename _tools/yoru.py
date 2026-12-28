"""夜の場面の、丸い小さな絵（img/kei/y-*.svg）を描く。花火・蛍・灯籠・夕日と、月か星の下の宿の灯り（山・海や湖・町）。機械で描いた図で、色は夜の地色と灯りの色だけ。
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


def _hoshi(r, n, y1, tsuki=None):
    o = ""
    for i in range(n):
        x, y, R = r.uniform(22, 208), r.uniform(18, y1), r.choice((1, 1.2, 1.5, 2.1))
        if tsuki and math.hypot(x - tsuki[0], y - tsuki[1]) < 44:
            continue
        if R > 2:
            o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="url(#h)" opacity=".7"/>'
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{R}" fill="{USU}" opacity="{.95 if R > 1.4 else .6}"/>'
    return o


def _tsuki(x, y, R=17):
    return f'<circle cx="{x}" cy="{y}" r="{R * 2.6:.0f}" fill="url(#h)"/><circle cx="{x}" cy="{y}" r="{R}" fill="{AKARI}"/>'


def _yado(x, y, k, mado=3):
    """灯りのともった宿。屋根と、窓だけの影絵（どの宿かは描き分けない）"""
    w, h = 26 * mado * k, 25 * k
    o = f'<ellipse cx="{x}" cy="{y - h * .4:.0f}" rx="{w * .95:.0f}" ry="{h * 1.7:.0f}" fill="url(#h)" opacity=".75"/>'
    o += (f'<path d="M{x - w / 2:.1f} {y - h:.1f}H{x + w / 2:.1f}V{y}H{x - w / 2:.1f}Z" fill="#1a0f07"/>'
          f'<path d="M{x - w / 2 - 9 * k:.1f} {y - h + 1:.1f}L{x - w / 2 + 11 * k:.1f} {y - h - 17 * k:.1f}H{x + w / 2 - 11 * k:.1f}L{x + w / 2 + 9 * k:.1f} {y - h + 1:.1f}Z" fill="#1a0f07" stroke="{USU}" stroke-width="1.1" stroke-linejoin="round" stroke-opacity=".6"/>')
    for i in range(mado):
        a = x - w / 2 + 6 * k + i * 26 * k
        o += f'<rect x="{a:.1f}" y="{y - h + 7 * k:.1f}" width="{14 * k:.1f}" height="{12 * k:.1f}" fill="{AKARI}"/><path d="M{a + 7 * k:.1f} {y - h + 7 * k:.1f}v{12 * k:.1f}" stroke="#6b5341" stroke-width="{1.2 * k:.1f}"/>'
    return o


def _yuge(x, y, k=1):
    return "".join(f'<path d="M{x + d * k:.0f} {y}q{-7 * k:.0f} {-10 * k:.0f} 0 {-19 * k:.0f}t0 {-19 * k:.0f}" fill="none" stroke="{USU}" stroke-width="1.6" stroke-linecap="round" opacity=".42"/>' for d in (-9, 0, 9))


def _yama(tane):
    r = random.Random(tane)
    a, b = r.uniform(-10, 10), r.uniform(-8, 8)
    return (f'<path d="M-4 150L{52 + a:.0f} 92L{84 + a:.0f} 118L{138 + b:.0f} 76L{182 + b:.0f} 116L234 98V234H-4Z" fill="#33241a" stroke="{USU}" stroke-width="1" stroke-opacity=".3" stroke-linejoin="round"/>'
            f'<path d="M-4 172Q46 142 104 158T234 142V234H-4Z" fill="#21140b"/>')


def yama_hoshi():
    r = random.Random(4)
    return waku(_hoshi(r, 34, 84) + _yama(2) + _yuge(166, 150) + _yado(108, 186, 1) + f'<path d="M0 187H230V230H0Z" fill="#170d06"/>' + nami(199, 2, r))


def yama_tsuki():
    r = random.Random(9)
    return waku(_tsuki(164, 54) + _hoshi(r, 16, 80, (164, 54)) + _yama(7) + _yuge(62, 152) + _yado(122, 186, 1) + f'<path d="M0 187H230V230H0Z" fill="#170d06"/>' + nami(199, 2, r))


def umi_tsuki():
    r = random.Random(6)
    o = _tsuki(118, 62) + _hoshi(r, 15, 100, (118, 62)) + f'<path d="M0 138H230V230H0Z" fill="#1d120a"/><path d="M0 138H230" stroke="{USU}" stroke-width="1" opacity=".4"/>'
    o += "".join(f'<path d="M{118 - w + d} {147 + i * 9}H{118 + w + d}" stroke="{AKARI}" stroke-width="2.2" stroke-linecap="round" opacity="{.75 - i * .1:.2f}"/>' for i, (w, d) in enumerate(((21, 0), (15, 3), (19, -3), (10, 2), (13, -1), (6, 1))))
    o += '<path d="M-4 140Q22 112 60 126L82 140Z" fill="#2b1d12"/>' + _yado(42, 139, .55, 2)
    return waku(o + nami(206, 2, r))


def suna_akari():   # 灯りに照らされた夜の砂浜と、波打ちぎわ（熱海）
    o = _tsuki(62, 56, 12)
    o += f'<path d="M0 104Q34 88 70 100T132 98L230 104V110H0Z" fill="#1c1008" opacity=".5"/><path d="M0 104Q34 88 70 100T132 98" fill="none" stroke="{USU}" stroke-width="1" opacity=".35"/>'
    o += '<path d="M0 106H230V230H0Z" fill="#3a3a3a" opacity=".35"/>' + "".join(f'<path d="M{x} {y}q{w / 2} -4 {w} 0t{w} 0" fill="none" stroke="{USU}" stroke-width="1.2" stroke-linecap="round" opacity=".32"/>' for x, y, w in ((34, 118, 22), (120, 122, 26), (18, 134, 18), (84, 138, 24)))
    hama = "M230 124Q168 130 132 156T36 196Q14 204 0 206V230H230Z"
    o += f'<path d="{hama}" fill="#cdb384"/><path d="{hama}" fill="url(#h)" opacity=".9"/>'
    o += f'<path d="M230 124Q168 130 132 156T36 196Q14 204 0 206" fill="none" stroke="{USU}" stroke-width="3.4" stroke-linecap="round" opacity=".95"/><path d="M226 116Q160 122 122 148T28 186" fill="none" stroke="{USU}" stroke-width="1.3" stroke-linecap="round" opacity=".55"/>'
    o += f'<path d="M206 176V66" stroke="{USU}" stroke-width="2.4" stroke-linecap="round" opacity=".7"/><path d="M194 66H212" stroke="{USU}" stroke-width="5" stroke-linecap="round"/><path d="M194 70L64 206L230 196L212 70Z" fill="{AKARI}" opacity=".2"/>'
    o += '<path d="M150 196q10 -4 20 0M108 212q9 -4 18 0M178 214q8 -3 16 0" fill="none" stroke="#7a6038" stroke-width="1.3" stroke-linecap="round" opacity=".6"/>'
    return waku(o)


def machi_tsuki():
    r = random.Random(8)
    o = _tsuki(70, 52) + _hoshi(r, 15, 84, (70, 52))
    o += f'<path d="M-4 130Q60 96 120 116T234 104V234H-4Z" fill="#33241a"/>'
    for x, y, k, m in ((38, 168, .8, 2), (196, 170, .85, 2), (118, 182, 1.05, 3)):
        o += _yado(x, y, k, m)
    return waku(o + f'<path d="M0 183H230V230H0Z" fill="#170d06"/>' + nami(198, 2, r))


def irori():
    """囲炉裏か暖炉の火。炉のふちと、組んだ薪と、炎"""
    o = '<circle cx="115" cy="120" r="104" fill="url(#h)" opacity=".8"/>'
    o += f'<path d="M34 168L62 138H168L196 168Z" fill="#33241a" stroke="{USU}" stroke-width="1.3" stroke-linejoin="round" stroke-opacity=".6"/><path d="M34 168H196V186H34Z" fill="#1a0f07" stroke="{USU}" stroke-width="1.3" stroke-linejoin="round" stroke-opacity=".6"/><path d="M58 163L76 144H154L172 163Z" fill="#5a4636"/>'
    o += '<path d="M115 62C122 84 146 96 143 124C141 143 129 152 115 152C101 152 88 143 87 124C86 108 97 104 101 90C106 98 108 100 110 104C117 92 117 78 115 62Z" fill="#e9b05e"/>'
    o += f'<path d="M116 96C120 110 131 117 130 131C129 144 123 151 115 151C107 151 101 144 101 133C101 124 107 121 109 113C112 117 113 118 114 121C118 113 118 105 116 96Z" fill="{AKARI}"/>'
    for a, b, c, d in ((80, 158, 142, 146), (150, 158, 88, 146)):
        o += f'<path d="M{a} {b}L{c} {d}" stroke="#1a0f07" stroke-width="9" stroke-linecap="round"/><path d="M{a} {b - 4}L{c} {d - 4}" stroke="{USU}" stroke-width="1" opacity=".4" stroke-linecap="round"/>'
    for x, y in ((92, 74), (140, 82), (131, 56), (101, 48)):
        o += f'<circle cx="{x}" cy="{y}" r="1.7" fill="{AKARI}" opacity=".85"/>'
    return waku(o)


def danro():
    """壁の暖炉。石積みの囲いと、薪の炎"""
    s = f'stroke="{USU}" stroke-width="1.3" stroke-opacity=".6" stroke-linejoin="round"'
    o = '<circle cx="115" cy="140" r="104" fill="url(#h)" opacity=".7"/>'
    o += f'<path d="M30 58H200V72H30Z" fill="#5a4636" {s}/><path d="M42 72H188V192H42Z" fill="#33241a" {s}/><path d="M66 190V128Q66 98 115 98T164 128V190Z" fill="#150c05" {s}/><path d="M26 190H204V202H26Z" fill="#5a4636" {s}/>'
    o += f'<path d="M42 100H70M42 130H66M42 160H66M188 100H160M188 130H164M188 160H164M56 72V100M174 72V100M54 130V160M176 130V160" stroke="{USU}" stroke-width="1" opacity=".35" fill="none"/>'
    o += '<path d="M115 116C120 130 138 138 136 158C134 172 126 178 115 178C104 178 95 171 94 158C93 146 102 142 105 132C109 138 110 140 112 143C117 134 117 126 115 116Z" fill="#e9b05e"/>'
    o += f'<path d="M116 142C119 151 126 155 125 164C124 173 120 177 115 177C109 177 105 173 105 166C105 160 109 158 111 153C113 156 114 157 115 158C117 153 117 148 116 142Z" fill="{AKARI}"/>'
    for a, b, c, d in ((86, 184, 138, 175), (144, 184, 92, 175)):
        o += f'<path d="M{a} {b}L{c} {d}" stroke="#6b4a30" stroke-width="7" stroke-linecap="round"/>'
    o += f'<path d="M70 58V40H84V58ZM140 58L144 34H160L164 58Z" fill="#7a6753" {s}/>'
    return waku(o)


def _sen(d, w=1.3, a=.8, f="none"):
    return f'<path d="{d}" fill="{f}" stroke="{USU}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{a}"/>'


def yu_tsuki():
    """月の下の露天風呂。生成りの線だけで描き、明かりは月ひとつ"""
    r = random.Random(12)
    o = _tsuki(152, 54, 13) + _hoshi(r, 9, 74, (152, 54)) + _sen("M-4 122Q30 96 70 110T140 104T234 92", 1, .5)
    for x, h in ((20, 40), (38, 54), (56, 36), (196, 46), (213, 60)):   # 岸の杉
        o += _sen(f"M{x} 136V{136 - h}" + "".join(f"M{x - 3 - i * 2.2:.1f} {136 - h + 9 + i * h / 6:.1f}L{x} {136 - h + 3 + i * h / 6:.1f}L{x + 3 + i * 2.2:.1f} {136 - h + 9 + i * h / 6:.1f}" for i in range(5)), 1, .55)
    q = [(28, 176, 24, 19), (58, 156, 21, 15), (92, 147, 18, 12), (128, 146, 19, 12), (164, 153, 21, 15), (198, 172, 25, 20), (182, 202, 30, 21), (42, 206, 30, 22), (138, 213, 27, 15), (92, 214, 25, 14)]
    for x, y, a, b in q:   # 角のある岩
        k = [r.uniform(.82, 1.08) for _ in range(6)]
        P = [(x - a * k[0], y + b * .5), (x - a * .8 * k[1], y - b * .3), (x - a * .2, y - b * .8 * k[2]), (x + a * .55 * k[3], y - b * .62), (x + a * k[4], y + b * .1), (x + a * .8 * k[5], y + b * .6)]
        o += _sen("M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in P) + "Z", 1.3, .8, "#2a1b10") + _sen(f"M{x - a * .1:.1f} {y - b * .5:.1f}L{x + a * .08:.1f} {y - b * .05:.1f}L{x - a * .02:.1f} {y + b * .3:.1f}", .8, .4)
    o += "".join(_sen(f"M{x - w} {y}q{w / 2} -3 {w} 0t{w} 0", 1, .45) for x, y, w in ((92, 172, 13), (126, 184, 17), (84, 190, 11)))
    o += "".join(f'<path d="M{138 - w} {166 + i * 5}H{138 + w}" stroke="{AKARI}" stroke-width="1.8" stroke-linecap="round" opacity="{.85 - i * .2:.1f}"/>' for i, w in enumerate((11, 7, 4)))
    return waku(o + _yuge(98, 152, 1.1))


def yuya():
    """町の湯屋。のれんの奥に、明かりがひとつ"""
    r = random.Random(21)
    o = _hoshi(r, 12, 58) + '<circle cx="115" cy="152" r="70" fill="url(#h)" opacity=".7"/>'
    o += _sen("M52 104L78 62H152L178 104Z", 1.4, .85, "#2a1b10") + "".join(_sen(f"M{82 + i * 9.4:.1f} 64L{60 + i * 15.8:.1f} 103", .7, .4) for i in range(8)) + _sen("M46 104H184", 1.6, .85)
    o += _sen("M62 104V196M168 104V196M88 122V196M142 122V196M62 122H168", 1.3, .8) + f'<rect x="89" y="123" width="52" height="73" fill="{AKARI}" opacity=".8"/>'
    o += "".join(f'<path d="M{88 + i * 18} 121H{106 + i * 18}V150Q{97 + i * 18} 153 {88 + i * 18} 150Z" fill="#3a2a1e" stroke="{USU}" stroke-width="1" stroke-opacity=".8"/>' for i in range(3)) + _sen("M115 131V143M110 137Q115 133 120 137", 1.1, .8)
    o += _sen("M67 134H83V160H67ZM75 134V160M67 147H83M147 134H163V160H147ZM155 134V160M147 147H163", 1, .6) + _sen("M22 196H208", 1.4, .8) + _sen("M97 206H133M103 215H127", 1, .4)
    o += _sen("M136 62V44H150V62M133 44H153", 1.2, .7) + _yuge(143, 40, .7)
    return waku(o)


if __name__ == "__main__":
    for n, f in (("hanabi", hanabi), ("hotaru", hotaru), ("akari", akari), ("yuhi", yuhi),
                 ("yama-hoshi", yama_hoshi), ("yama-tsuki", yama_tsuki), ("umi-tsuki", umi_tsuki), ("suna-akari", suna_akari), ("machi-tsuki", machi_tsuki), ("irori", irori), ("danro", danro), ("yu-tsuki", yu_tsuki), ("yuya", yuya)):
        open(os.path.join(ROOT, f"img/kei/y-{n}.svg"), "w").write(f())
