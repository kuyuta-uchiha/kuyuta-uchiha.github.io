"""町の丸い絵（img/kei/s-onsen-*.svg）。形は1つ、色もほぼ1つ。輪かく線・地面・影は描かない（2026-12-31 本人が見本から B を選んだ）。
描くのは、その町のページに書いてあるものだけ。200,200 を中心に、80〜320 の中へ描く。"""
import math

W = "#ffffff"
SUMI, KI, MIDORI, KUSA, AO, KOORI = "#4b4a45", "#7d6a55", "#56685f", "#7f9b6a", "#4d7a86", "#86a6b4"
KANI, AKARI, YUHI, MOMO, ISHI, YOI = "#a65f48", "#e0a13f", "#dd9a5b", "#c98a94", "#868b89", "#4a5870"


def F(d, c, x=""):
    return f'<path d="{d}" fill="{c}"{x}/>'


def S(d, w, c, x=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{x}/>'


def C(x, y, r, c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def E(x, y, a, b, c, k=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}"' + (f' transform="rotate({k} {x} {y})"' if k else "") + "/>"


def R(x, y, w, h, c, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"' + (f' rx="{r}"' if r else "") + "/>"


def G(k, *a):
    return f'<g transform="rotate({k} 200 200)">' + "".join(a) + "</g>"


def M(*a):
    """左右に同じ形を置く。"""
    s = "".join(a)
    return s + f'<g transform="translate(400 0) scale(-1 1)">{s}</g>'


def yuge(xs=(160, 200, 240), y=96, h=70, c=KOORI, w=12):
    return "".join(S(f"M{x} {y+h}q-14 {-h/4:g} 0 {-h/2:g}t0 {-h/2:g}", w, c) for x in xs)


def nami(y, c=AO, w=15, x=84):
    return S(f"M{x} {y}H{400-x}", w, c)


def hana(n, r, a, b, c, naka, x=200, y=200, nr=22):
    return "".join(f'<ellipse cx="{x}" cy="{y-r}" rx="{a}" ry="{b}" fill="{c}" transform="rotate({360/n*i:g} {x} {y})"/>' for i in range(n)) + C(x, y, nr, naka)


def hoshi(x, y, r, c, q=.3):
    p = [(x + (r if i % 2 == 0 else r * q) * math.sin(math.pi * i / 4), y - (r if i % 2 == 0 else r * q) * math.cos(math.pi * i / 4)) for i in range(8)]
    return F("M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in p) + "Z", c)


def momiji(x, y, r, c):
    q = [(0, -1), (.17, -.6), (.36, -.7), (.3, -.26), (.62, -.54), (.7, -.36), (1, -.38), (.86, -.1), (.98, .06), (.52, .34), (.56, .54), (.05, .44)]
    p = q + [(-a, b) for a, b in q[:0:-1]]
    return S(f"M{x} {y}V{y+r:g}", 12, c) + F("M" + "L".join(f"{x+r*a:.0f} {y+r*b:.0f}" for a, b in p) + "Z", c, f' stroke="{c}" stroke-width="7" stroke-linejoin="round"')


def zenmai(x, y0, y1, r, c, w=17):
    return S(f"M{x} {y0}V{y1}a{r} {r} 0 1 1 {r} {r}a{r*.5:g} {r*.5:g} 0 0 1 {-r*.5:g} {-r*.5:g}", w, c)


def wan(c, y=190, hi=1):
    """どんぶり。"""
    return F(f"M88 {y}H312Q306 {y+84} 246 {y+98}H154Q94 {y+84} 88 {y}Z", c) + R(160, y + 104, 80, 14, c, 4)


E_ = {
    "akiu": lambda: M(F("M78 262V150Q84 104 150 100L158 262Z", MIDORI)) + R(166, 104, 68, 158, AO) + S("M188 104V262M212 104V262", 9, W, ' style="stroke-linecap:butt"') + nami(290),
    "amihara": lambda: F("M82 212L148 108L196 176L236 132L318 212Z", MIDORI) + S("M92 240H308", 14, KUSA) + S("M104 270H296", 14, KUSA) + S("M126 300H274", 14, KUSA),
    "aone": lambda: F("M118 160Q200 58 282 160Z", KOORI) + R(140, 172, 120, 112, KOORI) + F("M174 284V230A26 26 0 0 1 226 230V284Z", AKARI) + R(112, 294, 176, 18, KOORI, 9),
    "arima": lambda: C(200, 200, 112, YUHI) + S("M200 116a84 84 0 1 1 -.1 0", 9, W) + yuge((170, 200, 230), 166, 68, W, 12),
    "asahidake": lambda: S("M80 138L320 98", 10, SUMI) + S("M200 120V166", 12, SUMI) + R(112, 164, 176, 126, KANI, 26) + R(136, 188, 56, 44, W, 8) + R(208, 188, 56, 44, W, 8),
    "asamushi": lambda: C(258, 148, 44, YUHI) + F("M82 240Q112 136 180 136Q250 136 282 240Z", W, ' stroke="#fff" stroke-width="16"') + F("M82 240Q112 136 180 136Q250 136 282 240Z", MIDORI) + nami(266) + nami(298, x=124),
    "atami": lambda: F("M134 92H266Q300 200 266 308H134Q100 200 134 92Z", KI) + S("M108 142H292M108 258H292", 13, W) + S("M176 172V228M224 172V228", 9, W),
    "awara": lambda: F("M92 316V200A108 108 0 0 1 308 200V316Z", AO) + F("M200 92A108 108 0 0 1 308 200H200Z", AKARI) + R(92, 200, 108, 116, KANI) + R(200, 200, 108, 116, KOORI) + F("M200 144L252 204L200 264L148 204Z", YUHI) + S("M200 86V144M200 264V322M86 204H148M252 204H314M200 144L252 204L200 264L148 204Z", 10, W),
    "beppu": lambda: yuge(y=92, h=84) + R(96, 194, 208, 50, KI, 8) + R(96, 254, 208, 50, KI, 8) + S("M118 219H282M118 279H282", 9, W),
    "bessho": lambda: S("M200 78V110", 10, MIDORI) + F("M200 98L266 146H134Z", MIDORI) + R(168, 152, 64, 18, MIDORI) + F("M156 176H244L284 212H116Z", MIDORI) + R(158, 218, 84, 18, MIDORI) + F("M144 242H256L304 280H96Z", MIDORI) + R(142, 286, 116, 28, MIDORI) + R(186, 294, 28, 20, W),
    "dogo": lambda: S("M128 84L258 158M272 84L142 158", 13, KI) + M(C(128, 84, 14, KI)) + F("M106 178H294Q316 244 294 310H106Q84 244 106 178Z", KANI) + S("M112 206H288M112 282H288", 10, W, ' stroke-dasharray="1 25"'),
    "dokusawa": lambda: F("M200 78Q286 182 286 226A86 86 0 0 1 114 226Q114 182 200 78Z", KANI) + F("M200 78V312A86 86 0 0 1 114 226Q114 182 200 78Z", "#c3d2d7") + S("M200 66V324", 10, W),
    "fukiage": lambda: E(306, 208, 34, 25, MIDORI, -16) + E(128, 258, 40, 18, MIDORI, -24) + E(256, 258, 40, 18, MIDORI, 24) + F("M78 236Q92 116 184 116Q276 116 290 236Q184 262 78 236Z", W, ' stroke="#fff" stroke-width="14"') + F("M78 236Q92 116 184 116Q276 116 290 236Q184 262 78 236Z", KUSA) + S("M184 160L224 184V214L184 230L144 214V184Z", 10, W) + C(318, 202, 5, W),
    "furofushi": lambda: C(270, 122, 40, YUHI) + S("M84 176q29 -20 58 0t58 0t58 0t58 0", 15, AO) + E(200, 254, 112, 50, KANI) + S("M152 246H214M194 272H246", 9, W) + F("M66 288Q68 234 110 232Q148 238 146 288Q106 304 66 288Z", ISHI) + F("M250 302Q254 256 294 254Q336 258 334 302Q292 316 250 302Z", ISHI),
    "gero": lambda: F("M200 96L318 256H82Z", KI) + F("M126 268H274V308H222V282H178V308H126Z", KI) + R(180, 186, 40, 36, W),
    "ginzan": lambda: F("M144 142Q200 74 256 142Z", SUMI) + R(190, 236, 20, 60, SUMI) + F("M158 316Q200 288 242 316Z", SUMI) + F("M160 154H240L224 226H176Z", AKARI),
    "hakone": lambda: F("M78 286L172 132Q200 92 228 132L322 286Z", MIDORI) + S("M156 206H244M200 162V206Q196 244 158 264M200 206Q204 244 242 264", 14, W),
    "hanamaki": lambda: E(178, 140, 22, 56, "#a7bcc5", 36) + E(226, 144, 22, 56, "#a7bcc5", 50) + F("M86 262Q84 176 194 176Q312 176 314 262Q314 290 286 290H114Q86 290 86 262Z", "#a7bcc5") + C(128, 226, 9, W) + S("M100 252Q108 260 118 254", 7, W),
    "hijiori": lambda: zenmai(196, 312, 144, 34, KUSA) + zenmai(134, 312, 208, 25, KUSA, 14) + zenmai(262, 312, 226, 25, KUSA, 14),
    "hinoemata": lambda: M(F("M186 214L232 84Q256 130 214 226L196 250Z", SUMI)) + M(S("M154 240a32 32 0 1 0 .1 0", 16, SUMI)) + C(200, 208, 8, W),
    "hirayama": lambda: S("M184 236V314M214 236V314", 9, SUMI) + S("M150 208Q108 170 142 118", 20, KOORI) + F("M136 200Q190 146 268 196L298 228Q214 270 164 244Q134 226 136 200Z", KOORI) + F("M230 192L318 226Q286 262 224 246Z", SUMI) + S("M136 112L92 124", 9, SUMI) + C(146, 110, 17, KOORI) + F("M132 100Q146 84 162 100Z", KANI),
    "hitoyoshi": lambda: S("M104 128Q200 100 296 128", 22, KI) + S("M126 136V240M274 136V240", 10, KI) + F("M148 236L160 190H240L252 236Z", KANI) + F("M76 240H324Q306 294 272 294H128Q94 294 76 240Z", KI) + nami(314, w=10, x=120),
    "hoshi": lambda: S("M132 190Q132 88 200 88Q268 88 268 190", 14, SUMI) + F("M272 216L326 180L318 226L280 250Z", SUMI) + F("M108 234Q108 170 200 170Q292 170 292 234Q286 282 200 282Q114 282 108 234Z", SUMI) + C(200, 162, 13, SUMI) + S("M132 214H268", 9, W) + S("M150 308H250", 13, AKARI),
    "ibusuki": lambda: G(14, S("M200 100V290", 12, SUMI), F("M82 186Q94 84 200 80Q306 84 318 186Z", YUHI), F("M160 186Q160 120 200 80Q240 120 240 186Z", W)) + F("M74 312Q130 240 200 262Q276 236 326 312Z", SUMI),
    "iizaka": lambda: yuge(y=66, h=56) + F("M66 262Q70 212 98 196Q108 164 140 160Q164 136 200 138Q236 136 260 160Q292 164 302 196Q330 212 334 262Q200 304 66 262Z", "#dcb273") + S("M98 196Q118 200 126 212M140 160Q152 172 154 188M200 138V170M260 160Q248 172 246 188M302 196Q282 200 274 212", 9, W) + S("M72 254Q200 294 328 254", 8, W) + S("M106 312Q200 330 294 312", 11, SUMI),
    "ikaho": lambda: F("M200 74L244 112H156Z", KANI) + "".join(R(200 - w / 2, y, w, 30, ISHI, 3) for w, y in ((84, 122), (126, 160), (168, 198), (210, 236), (248, 274))),
    "iya": lambda: S("M200 78V322", 9, KI) + C(200, 128, 37, YUHI) + R(162, 174, 76, 50, KOORI, 8) + F("M156 234H244L228 288H172Z", SUMI),
    "jigoku": lambda: F("M118 314Q104 204 172 134L182 84L214 118Q272 152 304 218Q310 246 284 252Q262 254 246 236Q226 232 212 240Q238 276 236 314Z", KI) + C(222, 164, 8, W) + S("M160 178Q134 226 142 290", 10, W),
    "jozankei": lambda: C(200, 214, 94, KUSA) + F("M108 190Q116 112 200 112Q284 112 292 190L268 170L246 190L222 170L200 190L178 170L154 190L132 170Z", SUMI) + E(200, 116, 62, 17, KOORI) + F("M156 242Q200 210 244 242Q200 278 156 242Z", AKARI) + C(158, 214, 8, W) + C(242, 214, 8, W),
    "kakeyu": lambda: M(S("M180 184Q142 158 142 88M144 138L104 112", 14, KI) + E(140, 198, 32, 14, KI, 24)) + F("M158 200Q158 170 200 170Q242 170 242 200Q240 268 220 302Q200 318 180 302Q160 268 158 200Z", KI) + M(C(182, 220, 7, W)) + E(200, 298, 13, 9, W),
    "kawayu": lambda: G(28, S("M168 72H232M200 72V200", 15, KI), F("M148 194H252V250Q244 296 200 312Q156 296 148 250Z", SUMI), S("M200 218V262", 9, W)) + S("M210 300H318", 15, AO),
    "kinosaki": lambda: M(S("M126 160L146 192M128 256L98 284M150 276L132 306", 15, KANI) + F("M128 158A34 34 0 1 1 122 94L112 124L146 118A34 34 0 0 1 128 158Z", KANI)) + E(200, 232, 82, 53, KANI) + M(C(172, 222, 8, W)),
    "kinugawa": lambda: S("M290 84L276 296", 10, KI) + F("M192 132L236 86L280 132Z", AKARI) + F("M218 142H256L270 232H204Z", YOI) + S("M244 166L282 176", 13, YOI) + F("M74 232Q200 262 326 220Q310 290 266 290H136Q96 288 74 232Z", KI) + nami(314, w=11, x=116),
    "kirishima": lambda: yuge(y=70, h=54) + '<g transform="translate(40 66) scale(.8)">' + F("M200 82C254 82 290 166 290 220A90 90 0 0 1 110 220C110 166 146 82 200 82Z", "#c3d2d7") + C(200, 218, 46, AKARI) + "</g>",
    "konpira": lambda: S("M176 116V196M200 112V196M224 108V196", 11, AKARI) + S("M120 124L306 92M124 146L306 116", 9, KI) + wan(KANI, 196) + S("M112 222H288", 8, W),
    "kurokawa": lambda: S("M154 160Q150 84 200 84Q250 84 246 160", 11, KANI) + C(200, 226, 92, KI) + yuge((164, 200, 236), 182, 88, W, 13),
    "kusatsu": lambda: yuge((123, 200, 277), 66, 50, KOORI, 11) + "".join(R(x, 132, 62, 112, KI, 4) + S(f"M{x+31} 132V276", 30, W, ' style="stroke-linecap:butt"') + S(f"M{x+31} 140V270", 19, AO) for x in (92, 169, 246)) + S("M84 304q29 -20 58 0t58 0t58 0t58 0", 14, AO),
    "manza": lambda: hoshi(252, 126, 50, AKARI) + F("M74 298L158 152L206 224L238 182L326 298Z", YOI),
    "masutomi": lambda: F("M118 226Q122 122 200 122Q278 122 282 226Z", SUMI) + M(F("M194 186Q116 170 108 76Q152 104 194 154Z", AKARI)) + F("M104 238H296L316 270H84Z", KANI) + F("M92 280H308L316 306H84Z", KANI),
    "matsunoyama": lambda: F("M200 82C254 82 290 166 290 220A90 90 0 0 1 110 220C110 166 146 82 200 82Z", "#a8744d") + S("M118 206L146 186L172 212L200 186L228 212L254 186L282 206", 10, W),
    "misasa": lambda: M(C(142, 146, 40, KUSA)) + E(200, 226, 116, 78, KUSA) + M(C(142, 144, 19, W) + C(144, 146, 9, SUMI)) + S("M136 236Q200 282 264 236", 11, W),
    "myoken": lambda: R(80, 132, 240, 144, KI, 16) + R(98, 150, 98, 108, W, 6) + C(147, 204, 17, KANI) + R(208, 150, 94, 48, YUHI, 6) + R(208, 208, 42, 50, KUSA, 6) + R(260, 208, 42, 50, AKARI, 6) + S("M96 304H304", 9, KI),
    "nagato-yumoto": lambda: S("M124 314Q124 240 92 194M156 314Q152 278 140 250M276 314Q276 240 308 194M244 314Q248 278 260 250", 11, KUSA) + C(200, 206, 40, AKARI) + E(200, 154, 36, 52, W) + E(200, 152, 31, 48, SUMI) + S("M200 126V198", 6, W) + C(200, 100, 16, KANI),
    "nagayu": lambda: yuge(y=78, h=70) + F("M116 172H284V250Q282 304 236 304H164Q118 304 116 250Z", AO) + R(156, 308, 88, 12, AO, 4) + S("M138 200H262", 10, W),
    "nakabusa": lambda: S("M262 262L318 312", 24, SUMI) + C(186, 186, 104, SUMI) + F("M116 192Q108 142 160 138Q196 108 230 140Q272 158 252 204Q246 250 196 240Q136 254 116 192Z", W) + C(186, 186, 27, AKARI),
    "nakanosawa": lambda: F("M154 196H246L256 312H144Z", "#d1a574") + S("M150 236H250M148 282H252", 12, AO) + C(200, 142, 62, "#d1a574") + F("M146 122Q150 78 200 78Q250 78 254 122Q200 98 146 122Z", SUMI) + M(C(178, 146, 6, SUMI)) + S("M190 174Q200 180 210 174", 6, KANI),
    "namari": lambda: F("M116 90H284L314 130H86Z", SUMI) + "".join(R(100, y, 200, 48, KI) + "".join(R(x, y + 13, 32, 22, W) for x in (120, 184, 248)) for y in (138, 194, 250)) + R(184, 270, 32, 28, W),
    "namerikawa": lambda: F("M76 288L170 98Q184 80 198 98L300 288Z", MIDORI) + F("M176 224L246 162L320 224Z", W, ' stroke="#fff" stroke-width="18"') + F("M172 230L246 164L320 230Z", SUMI) + R(190, 230, 112, 62, SUMI) + R(230, 244, 32, 30, AKARI),
    "naruko": lambda: F("M150 196H250Q236 250 256 312H144Q164 250 150 196Z", "#d1a574") + C(200, 142, 62, "#d1a574") + F("M142 124Q148 78 200 78Q252 78 258 124Q226 100 200 124Q174 100 142 124Z", SUMI) + M(S("M170 146Q178 140 186 146", 6, SUMI)) + S("M194 172Q200 176 206 172", 6, KANI) + "".join(S("M200 278V232", 11, KANI, f' transform="rotate({k} 200 284)"') for k in (-60, -30, 0, 30, 60)),
    "nasu": lambda: S("M194 142Q186 112 210 80M202 116L166 92M222 146Q246 126 258 88M246 122L282 112", 12, KOORI) + F("M236 314Q246 236 222 206Q184 222 134 230Q104 230 106 208Q150 180 180 150Q196 134 222 140L264 128Q262 154 240 164Q302 226 300 314Z", KOORI) + C(190, 176, 7, W),
    "natsuse": lambda: F("M76 118H116V306H76Z", ISHI) + F("M284 118H324V306H284Z", ISHI) + S("M116 128Q200 230 284 128", 12, KANI) + S("M116 232H284", 16, KANI) + S("M142 156V226M171 176V226M200 180V226M229 176V226M258 156V226", 7, KANI) + S("M140 290H260", 13, AO),
    "niseko": lambda: F("M80 232L172 104Q200 80 228 104L320 232Z", AO) + S("M136 156L164 174L186 152L208 174L232 152L264 172", 10, W) + nami(258, KOORI, 14) + C(140, 292, 17, AKARI) + C(202, 296, 17, AKARI) + C(262, 290, 17, AKARI),
    "noboribetsu": lambda: M(F("M126 142Q104 112 112 72Q152 88 172 122Z", AKARI)) + F("M200 108Q302 108 296 212Q288 316 200 316Q112 316 104 212Q98 108 200 108Z", KANI) + M(S("M138 172L176 188", 11, W) + C(160, 208, 10, W)) + F("M146 250H254Q244 286 200 286Q156 286 146 250Z", W) + M(F("M164 250H184L174 270Z", KANI)),
    "nozawa": lambda: S("M200 200V316", 12, KUSA) + E(158, 280, 44, 14, KUSA, 28) + E(242, 262, 44, 14, KUSA, -28) + f'<g transform="rotate(45 200 154)">{hana(4, 42, 34, 40, AKARI, W, 200, 154, 13)}</g>',
    "nyuto": lambda: F("M76 232Q128 190 142 112H258Q272 190 324 232Z", KI) + R(130, 92, 140, 24, SUMI, 8) + R(112, 242, 176, 62, SUMI) + R(134, 258, 40, 46, W) + R(226, 258, 40, 30, AKARI),
    "obama": lambda: C(154, 160, 74, YUHI) + yuge((130, 154, 178), 134, 52, W, 10) + F("M232 312C136 248 164 184 206 190Q226 194 232 212Q240 194 260 190C306 186 326 250 232 312Z", W, ' stroke="#fff" stroke-width="16"') + F("M232 312C136 248 164 184 206 190Q226 194 232 212Q240 194 260 190C306 186 326 250 232 312Z", "#b97f49") + yuge((216, 236, 256), 218, 42, W, 8),
    "oigami": lambda: S("M120 296H270a34 34 0 0 0 0 -68H150a32 32 0 0 1 0 -64H204", 34, MIDORI) + F("M196 164Q196 104 252 100Q314 102 314 140Q312 176 252 180Q214 182 196 164Z", MIDORI) + C(266, 130, 8, W) + S("M312 146L336 150", 7, KANI),
    "okudogo": lambda: E(200, 228, 118, 64, AO) + S("M150 214H214M190 244H250", 10, W) + F("M70 262Q70 196 116 196Q158 200 156 262Q112 284 70 262Z", ISHI) + F("M236 290Q240 236 286 232Q334 238 330 290Q284 304 236 290Z", ISHI) + yuge((180, 232), 84, 64),
    "okuhida": lambda: C(200, 196, 104, "#a7bcc5") + M(C(100, 200, 26, "#a7bcc5")) + F("M200 158Q222 128 250 146Q274 168 258 206Q264 262 200 264Q136 262 142 206Q126 168 150 146Q178 128 200 158Z", MOMO) + M(S("M160 194Q172 184 184 194", 8, W)) + S("M184 234Q200 244 216 234", 8, W),
    "okukinu": lambda: F("M82 98H318V138L300 218L280 146L252 262L228 150L200 318L172 150L148 262L120 146L100 218L82 138Z", KOORI) + S("M112 118H288", 9, W),
    "ryujin": lambda: M(F("M76 128Q142 104 194 136V300Q142 270 76 290Z", AO) + S("M104 168Q140 158 168 172M104 206Q140 196 168 210M104 244Q140 234 168 248", 9, W)),
    "sakihana": lambda: S("M200 84V262", 11, KI) + F("M78 184Q200 40 322 184Z", KANI) + S("M200 92L146 184M200 92L254 184", 7, W) + S("M92 268H308M128 300H272", 15, "#6fa58d"),
    "sakunami": lambda: G(38, S("M200 66V336", 9, KI), C(200, 112, 37, "#b97f49"), C(200, 188, 37, MOMO), C(200, 264, 37, KUSA)),
    "seki": lambda: S("M132 78V322", 13, SUMI) + S("M132 96H268", 11, SUMI) + F("M148 106H268V270L238 252L208 270L178 252L148 270Z", KANI) + C(208, 176, 32, W),
    "semi": lambda: G(32, S("M200 196V334", 16, KI), R(174, 178, 52, 16, AKARI, 5), F("M184 170Q184 96 236 52Q240 116 216 170Z", ISHI), S("M200 160Q202 116 222 84", 6, W)),
    "shibu": lambda: G(35, S("M200 78a40 40 0 1 1 -.1 0", 20, SUMI), S("M200 160V314", 20, SUMI), S("M200 262H246M200 306H236", 20, SUMI)) + S("M230 96Q276 76 298 120", 7, KANI),
    "shikotsu": lambda: F("M270 200L324 144Q312 200 324 256Z", AO) + F("M74 204Q140 122 220 146Q268 162 290 200Q268 240 220 256Q140 280 74 204Z", AO) + C(124, 194, 8, W) + S("M158 160Q178 202 158 246", 9, W) + S("M196 200H252", 8, W),
    "shima": lambda: G(-24, S("M200 66V336", 9, KI), *[E(200, y, 62, 32, "#b97f49") + S(f"M170 {y+4}Q200 {y-12} 230 {y+4}", 8, W) for y in (114, 188, 262)]),
    "shimobe": lambda: yuge(y=78, h=58) + F("M124 184Q130 146 172 148Q196 152 200 184Z", AKARI) + F("M204 184Q210 140 246 146Q276 152 278 184Z", KUSA) + R(78, 186, 244, 20, SUMI, 10) + F("M96 212H304Q300 300 232 304H168Q100 300 96 212Z", SUMI) + S("M136 238H264", 8, W),
    "shirahama": lambda: F("M76 254Q82 186 118 174Q130 126 186 124Q232 104 270 142Q308 162 324 254Z", MIDORI) + nami(284) + C(200, 204, 34, W) + C(200, 204, 22, YUHI),
    "shirahone": lambda: yuge(y=74, h=58) + F("M108 186Q200 118 292 186Z", "#c3d2d7") + C(200, 164, 12, KANI) + wan(AO, 192),
    "shiriaki": lambda: yuge((148, 200, 252), 86, 118, KOORI, 15) + S("M84 250q29 -20 58 0t58 0t58 0t58 0", 15, AO) + S("M106 290q23 -18 47 0t47 0t47 0t47 0", 15, AO),
    "shuzenji": lambda: "".join("".join(R(x, y, 40, h, KUSA, 4) for y, h in q) for x, q in ((108, ((112, 76), (194, 112))), (180, ((84, 108), (198, 76), (280, 34))), (252, ((104, 64), (174, 92), (272, 36))))) + E(306, 144, 34, 10, KUSA, 24) + E(94, 172, 34, 10, KUSA, -24),
    "sounkyo": lambda: F("M74 102Q200 128 326 102L316 138Q200 156 84 138Z", KOORI) + R(98, 172, 204, 22, KOORI) + F("M122 146H150V306H118Z", KOORI) + F("M250 146H278L282 306H250Z", KOORI) + R(190, 150, 20, 24, KOORI),
    "sujiyu": lambda: S("M196 210L144 314M196 210L200 314M196 210L252 314", 11, KI) + '<g transform="rotate(-32 200 190)">' + R(120, 164, 116, 50, YOI, 6) + R(242, 156, 66, 66, YOI, 6) + R(92, 174, 22, 30, YOI, 4) + "</g>" + hoshi(136, 112, 34, AKARI),
    "sukawa": lambda: S("M200 200Q206 260 196 316", 12, KUSA) + E(236, 278, 42, 14, KUSA, -30) + hana(5, 46, 30, 42, KOORI, AKARI, 200, 162, 22),
    "sukayu": lambda: yuge((146, 200, 254), 78, 90, KOORI, 14) + F("M70 186H330V214H70Z", KI) + F("M86 224H314V306H86Z", KI) + S("M162 236V294M238 236V294", 8, W),
    "takayu": lambda: "".join(F("M200 194C150 160 156 104 184 86L200 102L216 86C244 104 250 160 200 194Z", MOMO, f' transform="rotate({72*i} 200 206)"') for i in range(5)) + "".join(S("M200 190V156", 7, W, f' transform="rotate({72*i} 200 206)"') for i in range(5)),
    "takeo": lambda: F("M140 96H260L292 128H108Z", MIDORI) + R(142, 134, 116, 26, KANI) + F("M104 166H296L322 198H78Z", MIDORI) + F("M96 206H304V308H232V270A32 32 0 0 0 168 270V308H96Z", KANI),
    "tamagawa": lambda: S("M200 262V86", 18, KOORI) + M(S("M178 262Q176 128 128 128Q100 130 94 164", 16, KOORI) + S("M190 200Q188 96 160 94", 12, KOORI)) + F("M72 310Q80 256 134 254Q176 258 190 310Z", ISHI) + F("M210 310Q224 258 266 254Q320 256 328 310Z", ISHI),
    "tokachidake": lambda: momiji(200, 204, 122, KANI),
    "totsukawa": lambda: F("M250 216Q244 140 300 128Q322 176 296 232Z", YUHI) + F("M84 214Q150 232 210 208Q270 196 318 218Q300 292 212 292Q100 292 84 214Z", KI) + F("M92 226Q84 116 158 112Q214 122 208 206Q160 240 92 226Z", MIDORI) + F("M118 166Q150 146 188 176Q156 196 118 180Z", W) + C(134, 148, 7, W) + F("M102 160L66 178L100 188Z", KANI) + nami(314, w=11, x=116),
    "toyako": lambda: "".join(S("M200 128V84", 12, KANI if i % 2 else AKARI, f' transform="rotate({30*i} 200 178)"') for i in range(12)) + "".join(S("M200 158V146", 12, AKARI, f' transform="rotate({60*i} 200 178)"') for i in range(6)) + nami(306, w=14, x=104),
    "tsukioka": lambda: C(200, 200, 114, YUHI) + S("M130 156Q160 118 206 116", 11, W) + R(140, 196, 120, 130, W, 10) + R(150, 206, 100, 112, SUMI, 8),
    "unazuki": lambda: R(78, 102, 244, 22, SUMI, 6) + S("M98 124V170M200 124V170M302 124V170", 11, SUMI) + F("M80 170H320V262H80Z", YUHI) + S("M104 214H296", 10, W) + M(C(136, 280, 28, SUMI) + C(136, 280, 9, W)),
    "unzen": lambda: yuge((132, 200, 268), 74, 156, KOORI, 18) + F("M66 306Q80 244 140 244Q180 246 196 274Q228 238 272 246Q324 256 334 306Z", ISHI),
    "ureshino": lambda: yuge(y=76, h=58) + R(122, 154, 58, 34, "#c3d2d7", 6) + R(188, 146, 64, 42, "#c3d2d7", 6) + F("M66 192H334L326 220H74Z", SUMI) + F("M94 226H306Q298 302 232 304H168Q102 302 94 226Z", SUMI),
    "wakura": lambda: S("M206 240L212 300", 9, SUMI) + S("M250 208Q184 184 226 146Q256 122 238 104", 19, KOORI) + F("M86 268Q120 196 190 178Q264 176 268 214Q258 256 186 252Q134 252 86 268Z", KOORI) + C(240, 102, 18, KOORI) + S("M252 100L306 114", 10, AKARI) + S("M228 90Q200 86 184 100", 7, KOORI) + nami(312, w=13, x=112),
    "yachi": lambda: S("M262 262Q342 270 316 164", 32, "#b98347") + F("M104 140Q100 96 146 84Q188 80 200 122Q206 158 238 178Q296 208 292 272Q290 304 256 304H142Q122 304 128 286L148 270Q118 220 130 170Q102 164 104 140Z", "#b98347") + C(176, 88, 17, "#b98347") + F("M140 170Q172 166 184 150Q186 182 206 206Q222 236 196 262Q168 270 156 250Q132 214 140 170Z", W) + C(144, 122, 8, SUMI) + C(103, 134, 8, SUMI),
    "yamaga": lambda: C(200, 92, 14, AKARI) + F("M88 184Q176 162 200 104Q224 162 312 184Z", AKARI) + R(134, 194, 132, 84, AKARI, 4) + F("M176 278V238A24 24 0 0 1 224 238V278Z", W) + F("M112 288H288L268 314H132Z", AKARI),
    "yamanaka": lambda: S("M82 262Q200 158 318 262", 20, KI) + S("M82 208Q200 104 318 208", 12, KI) + S("M104 196V240M152 168V212M200 158V200M248 168V212M296 196V240", 10, KI) + S("M124 304H276", 14, AO),
    "yamashiro": lambda: F("M72 150H328Q318 262 244 280H156Q82 262 72 150Z", MIDORI) + R(154, 288, 92, 20, MIDORI, 4) + C(200, 212, 36, AKARI) + C(200, 212, 13, W) + M(C(120, 194, 20, KANI)),
    "yuda": lambda: M(F("M94 78Q160 92 184 146L108 186Z", KOORI) + F("M116 108Q144 116 160 142L122 162Z", KANI)) + F("M200 132Q276 132 304 196Q276 258 218 302Q200 314 182 302Q124 258 96 196Q124 132 200 132Z", KOORI) + M(S("M138 204Q154 188 172 204", 9, W)) + M(F("M100 210Q152 214 188 284Q132 262 100 210Z", W)) + E(200, 290, 14, 11, SUMI),
    "yudanaka": lambda: C(200, 186, 98, KI) + M(C(106, 190, 25, KI)) + F("M200 150Q222 122 248 138Q272 160 256 196Q262 250 200 252Q138 250 144 196Q128 160 152 138Q178 122 200 150Z", "#cf8d74") + M(S("M160 184Q172 174 184 184", 8, W)) + S("M184 222Q200 232 216 222", 8, W) + S("M70 266q32.5 -20 65 0t65 0t65 0t65 0", 30, W) + S("M84 276q29 -20 58 0t58 0t58 0t58 0", 16, AO) + S("M128 306H272", 12, AO),
    "yufuin": lambda: '<g transform="rotate(-34 200 180)">' + F("M116 180L68 130Q76 180 68 230Z", AKARI) + F("M100 180Q124 134 186 122Q264 126 316 184Q264 238 186 238Q124 226 100 180Z", AKARI) + C(272, 172, 8, W) + S("M238 142Q222 182 238 222M202 148Q186 182 202 214M166 156Q154 182 166 206", 9, W) + "</g>" + S("M92 308H308", 15, AO),
    "yugawara": lambda: F("M78 78H322V126Q300 142 250 140H150Q100 142 78 126Z", MIDORI) + R(158, 112, 84, 118, AO) + S("M186 112V230M214 112V230", 9, W, ' style="stroke-linecap:butt"') + F("M82 240H318L302 312H98Z", KI) + S("M112 266H288", 9, W),
    "yuhira": lambda: S("M200 66V88", 8, SUMI) + R(152, 86, 96, 22, SUMI, 6) + R(152, 290, 96, 22, SUMI, 6) + F("M156 114H244Q304 150 304 199Q304 248 244 284H156Q96 248 96 199Q96 150 156 114Z", KANI) + S("M122 156H278M106 199H294M122 242H278", 9, W),
    "yunomi": lambda: S("M200 70V128", 10, KANI) + F("M200 112Q268 170 262 208Q252 244 200 244Q148 244 138 208Q132 170 200 112Z", AKARI) + S("M164 156L238 232M236 156L162 232M200 124V120", 8, W) + R(82, 256, 236, 24, ISHI, 5) + R(104, 288, 192, 26, ISHI, 5),
    "yunotsu": lambda: R(154, 84, 92, 24, "#8a5a3c", 8) + F("M168 112H232Q240 138 274 158Q312 186 306 232Q298 298 254 312H146Q102 298 94 232Q88 186 126 158Q160 138 168 112Z", "#8a5a3c") + F("M168 112H232Q240 138 274 158Q306 180 306 216Q288 246 268 212Q246 184 226 222Q206 252 186 212Q162 178 140 212Q118 238 94 216Q94 180 126 158Q160 138 168 112Z", SUMI),
    "zao": lambda: F("M74 306Q80 222 100 190Q116 170 132 190Q152 222 158 306Z", KOORI) + F("M242 306Q248 214 270 182Q286 164 302 182Q320 214 326 306Z", KOORI) + F("M128 306Q136 174 172 104Q200 62 228 104Q264 174 272 306Z", KOORI, ' stroke="#fff" stroke-width="10"') + S("M176 158L200 136L224 158M168 208L200 180L232 208M160 260L200 226L240 260", 11, W),
}


USUI, UME, KOGE = "#c3d2d7", "#d3a0a9", "#6b4a3d"


def oke(yu):
    """湯をはった木の桶。"""
    return yuge(y=74, h=62) + E(200, 186, 118, 30, KI) + E(200, 184, 98, 19, yu) + F("M82 204Q200 242 318 204L298 306H102Z", KI) + S("M94 262H306", 9, W)


def kori(sen=0):
    """氷や結晶の柱。"""
    s = F("M154 306V126L200 74L246 126V306Z", KOORI) + F("M86 306V204L114 168L142 204V306Z", KOORI) + F("M258 306V186L286 150L314 186V306Z", KOORI)
    return s + (S("M200 100V290M114 190V290M286 172V290", 8, W) if sen else S("M154 176L246 140M154 256L246 220", 8, W))


def ume_(x, y, r, c=UME):
    return "".join(f'<circle cx="{x}" cy="{y-r*.92:.0f}" r="{r*.62:.0f}" fill="{c}" transform="rotate({72*i} {x} {y})"/>' for i in range(5)) + C(x, y, round(r * .36), AKARI)


def sai(d, x, y, k):
    return f'<g transform="translate({x} {y}) scale({k})">{d}</g>'


TAMAGO = "M200 82C254 82 290 166 290 220A90 90 0 0 1 110 220C110 166 146 82 200 82Z"
SHIZUKU = "M200 78Q286 182 286 226A86 86 0 0 1 114 226Q114 182 200 78Z"

# 冬の一覧だけで使う丸（f-onsen-*）
FUYU = {
    "atami": lambda: ume_(200, 200, 74),
    "awara": lambda: F("M84 204H316V300H84Z", KI) + R(98, 158, 204, 38, KOGE, 6) + S("M166 158V196M234 158V196", 8, W) + S("M250 142L304 84", 20, KI) + S("M112 252H288", 9, W),
    "gero": lambda: "".join(S("M200 126V82", 12, AKARI if i % 2 else KANI, f' transform="rotate({30*i} 200 178)"') for i in range(12)) + C(200, 178, 14, AKARI) + S("M84 306q29 -20 58 0t58 0t58 0t58 0", 14, AO),
    "jozankei": lambda: E_["aone"](),
    "kakeyu": lambda: R(150, 92, 100, 214, KOORI, 8) + R(76, 172, 62, 134, KOORI, 8) + R(262, 172, 62, 134, KOORI, 8) + F("M200 180Q240 226 226 252Q200 280 174 252Q160 226 200 180Z", AKARI) + F("M107 222Q128 248 120 264Q107 276 94 264Q86 248 107 222Z", AKARI) + F("M293 222Q314 248 306 264Q293 276 280 264Q272 248 293 222Z", AKARI),
    "kawayu": lambda: yuge((160, 200, 240), 74, 70) + E(200, 214, 122, 46, ISHI) + E(200, 212, 92, 28, USUI) + S("M84 288q29 -20 58 0t58 0t58 0t58 0", 15, AO),
    "kurokawa": lambda: S("M200 70V116", 9, SUMI) + C(200, 212, 98, AKARI) + S("M106 184Q200 256 294 184M106 240Q200 168 294 240M172 118Q244 212 172 306M228 118Q156 212 228 306", 9, W),
    "nozawa": lambda: G(-9, R(140, 74, 38, 246, KANI, 19), R(134, 186, 50, 34, SUMI, 6)) + G(9, R(222, 74, 38, 246, KANI, 19), R(216, 186, 50, 34, SUMI, 6)),
    "sakihana": lambda: oke("#6fa58d"),
    "takayu": lambda: oke(USUI),
    "sounkyo": lambda: kori(),
    "unzen": lambda: S("M200 314V196M200 262L142 204M200 236L262 176M142 204V158M142 204L104 192M262 176V126M262 176L302 168M200 196L184 128M200 196L222 138", 15, KOORI) + C(142, 146, 19, AKARI) + C(196, 108, 19, AKARI) + C(264, 114, 19, AKARI),
    "yugawara": lambda: S("M282 316Q250 230 158 190M226 224Q250 180 256 150", 13, KI) + ume_(134, 170, 40) + ume_(258, 122, 34),
}

# 読みものの丸（k-*）
KIJI = {
    "nyutozei-toha": lambda: yuge((160, 200, 240), 78, 64) + C(200, 236, 84, AKARI) + C(200, 236, 60, W) + C(200, 236, 46, AKARI),
    "bihada-no-yu": lambda: F(SHIZUKU, AO) + S("M146 232Q150 272 186 284", 12, W) + hoshi(286, 128, 40, AKARI) + hoshi(106, 142, 24, AKARI),
    "bihada-yama": lambda: F("M70 300L150 142L204 236L250 172L330 300Z", MIDORI) + yuge((206, 250), 74, 70),
    "bihada-shinkansen": lambda: F("M330 132V250H96Q70 250 78 228Q104 158 202 136Q214 132 232 132Z", KOORI) + F("M150 184Q176 162 212 156V184Z", SUMI) + R(236, 158, 34, 28, W, 6) + R(284, 158, 34, 28, W, 6) + S("M86 222H330", 12, AO, ' style="stroke-linecap:butt"') + S("M76 284H324", 13, SUMI),
    "bihada-yuhi": lambda: F("M108 212A92 92 0 0 1 292 212Z", YUHI) + S("M80 238H320", 15, AO) + S("M112 270H288", 15, AO) + S("M150 302H250", 15, AO),
    "bihada-1": lambda: C(166, 226, 78, KOORI) + C(262, 150, 48, KOORI) + C(270, 256, 28, KOORI) + S("M122 216Q128 182 158 174", 11, W) + S("M236 146Q240 128 256 124", 9, W),
    "bihada-2": lambda: S("M88 138q28 -26 56 0t56 0t56 0t56 0", 26, YUHI) + S("M88 200q28 -26 56 0t56 0t56 0t56 0", 26, "#e6b88f") + S("M88 262q28 -26 56 0t56 0t56 0t56 0", 26, "#efd3ba"),
    "bihada-3": lambda: R(92, 236, 216, 60, YUHI, 14) + S("M92 208H308", 16, KOORI) + yuge((146, 200, 254), 100, 74, KANI),
    "bihada-4": lambda: C(200, 200, 108, KOORI) + C(200, 200, 86, W) + F("M200 200V126A74 74 0 0 1 274 200Z", AO) + S("M200 200V136M200 200H252", 12, SUMI) + C(200, 200, 12, SUMI),
    "ashiyu-no-machi": lambda: F("M76 196H324V286Q324 306 304 306H96Q76 306 76 286Z", AO) + S("M166 80V252", 36, YUHI) + S("M234 80V252", 36, YUHI) + F("M148 236H184V282H116Q108 258 148 250Z", YUHI) + F("M216 236H252V250Q292 258 284 282H216Z", YUHI) + S("M92 220H128M272 220H308", 9, W),
    "kashikiri-onsen": lambda: S("M74 112H326", 15, KI) + F("M94 126H162V290H94Z", AO) + F("M168 126H232V290H168Z", AO) + F("M238 126H306V290H238Z", AO) + yuge((182, 200, 218), 168, 52, W, 8) + S("M160 220Q200 262 240 220", 9, W),
    "enkabutsu-sen": lambda: R(118, 78, 164, 42, KI, 10) + F("M128 128H272Q300 150 300 180V284Q300 308 276 308H124Q100 308 100 284V180Q100 150 128 128Z", KOORI) + F("M120 214Q160 192 200 212Q240 232 280 208V276Q280 288 268 288H132Q120 288 120 276Z", W),
    "gantetsu-sen": lambda: oke(KANI),
    "ganyouso-sen": lambda: S("M150 118Q200 76 246 112", 11, SUMI) + F("M262 128L220 124L250 94Z", SUMI) + E(128, 192, 60, 17, USUI) + F("M68 204Q128 230 188 204Q184 280 128 286Q72 280 68 204Z", AO) + E(272, 192, 60, 17, AKARI) + F("M212 204Q272 230 332 204Q328 280 272 286Q216 280 212 204Z", AO),
    "gensen-kakehagashi": lambda: G(14, R(62, 118, 138, 32, KI, 6)) + S("M212 156Q236 176 236 214", 24, AO) + E(200, 226, 112, 20, AO) + F("M88 240Q200 266 312 240L296 312H104Z", KI) + S("M100 226V282M300 226V262", 18, AO),
    "hitori-onsen": lambda: sai(E_["ryujin"](), 8, 82, .76) + R(236, 176, 82, 92, KANI, 12) + yuge((262, 292), 96, 62) + S("M80 316H320", 11, KI),
    "hiyu-toha": lambda: F("M72 304L158 122L214 232L256 164L328 304Z", MIDORI) + S("M160 304Q236 286 190 258Q136 232 162 196", 13, W) + yuge((258,), 76, 66),
    "hoshano-sen": lambda: yuge(y=74, h=70) + F("M78 304Q74 236 124 204Q180 160 246 184Q318 210 324 304Z", ISHI) + S("M140 254L166 228M196 276L232 262M236 222L268 240", 11, AKARI),
    "iou-sen": lambda: sai(F(TAMAGO, KOORI), 10, 74, .7) + sai(F(TAMAGO, W, ' stroke="#fff" stroke-width="30"') + F(TAMAGO, USUI) + C(200, 220, 48, AKARI), 108, 90, .7) + yuge((150, 190), 62, 56),
    "nisankatanso-sen": lambda: F("M106 90H294L272 312H128Z", USUI) + F("M112 146H288L272 312H128Z", AO) + C(166, 190, 12, W) + C(226, 176, 9, W) + C(204, 226, 14, W) + C(248, 236, 9, W) + C(168, 264, 10, W),
    "nyuyoku-manner": lambda: G(-30, S("M276 160H346", 20, KI), F("M150 116H276V214H150Z", KI), S("M168 150H258", 8, W), E(148, 165, 17, 49, USUI)) + S("M144 230Q120 252 116 290", 24, AO) + S("M80 306H190", 14, AO),
    "ryusanen-sen": lambda: kori(1),
    "sansei-sen": lambda: G(-12, F("M70 200Q88 178 104 166Q136 122 186 122Q240 122 264 166Q282 176 292 200Q282 224 264 234Q240 278 186 278Q136 278 104 234Q88 222 70 200Z", AKARI)) + C(262, 246, 64, W) + C(262, 246, 54, AKARI) + C(262, 246, 42, "#f3d99a") + S("M262 210V282M231 228L293 264M231 264L293 228", 7, W),
    "tanjun-onsen": lambda: oke(AO) + R(222, 196, 62, 74, W, 4) + R(230, 194, 46, 68, USUI, 4),
    "tansansuisoen-sen": lambda: S("M200 236V314", 30, KANI) + C(200, 158, 92, KANI) + C(200, 158, 68, USUI) + S("M166 158Q168 126 200 122", 11, W),
    "toji-toha": lambda: R(132, 96, 136, 46, USUI, 23) + R(84, 152, 232, 44, KANI, 18) + R(84, 204, 232, 44, KOORI, 18) + R(84, 256, 232, 44, MIDORI, 18),
    "yukata-kikata": lambda: S("M72 92H328", 11, KI) + F("M148 104H252L330 128L314 214L262 200V318H138V200L86 214L70 128Z", YOI) + F("M170 104H230L200 160Z", W) + S("M200 160L212 204", 9, W) + R(130, 204, 140, 38, KANI, 4),
}

# 読みものの丸のうち、img/maru/ に置くもの
MARU = {
    "fuyu-onsen": lambda: "".join(S("M200 200V84M200 128L172 100M200 128L228 100M200 164L180 146M200 164L220 146", 13, KOORI, f' transform="rotate({60*i} 200 200)"') for i in range(6)),
    "hakudaku-riyu": lambda: F(SHIZUKU, USUI) + F("M200 78V312A86 86 0 0 1 114 226Q114 182 200 78Z", AO) + S("M200 66V324", 10, W),
    "onsen-sento-chigai": lambda: R(262, 78, 36, 120, ISHI, 4) + F("M200 98L324 178H76Z", W, ' stroke="#fff" stroke-width="14"') + F("M200 98L324 178H76Z", SUMI) + F("M104 188H296V306H104Z", KI) + F("M134 188H266V252H134Z", AO) + S("M178 206V252M222 206V252", 8, W) + R(164, 262, 72, 44, W),
    "ph-toha": lambda: sai(F(SHIZUKU, AO) + S("M146 232Q150 272 186 284", 12, W), 24, -2, .88) + S("M84 306H316M84 292V320M200 292V320M316 292V320", 10, SUMI) + C(258, 306, 16, AKARI),
    "nigoriyu": lambda: R(90, 90, 104, 104, USUI, 10) + R(206, 90, 104, 104, KANI, 10) + R(90, 206, 104, 104, "#6fa58d", 10) + R(206, 206, 104, 104, ISHI, 10),
    "senshitsu-kankaku": lambda: C(150, 124, 40, KOORI) + C(236, 104, 24, KOORI) + C(222, 172, 17, KOORI) + "".join(S(f"M84 {y}q29 -20 58 0t58 0t58 0t58 0", 15, AO) for y in (228, 266, 304)),
    "tokyo-2jikan": lambda: F("M70 262Q84 214 150 178Q196 154 262 154H330V262Z", KOORI) + F("M150 196Q180 178 214 176V206H138Z", W) + R(234, 178, 34, 28, W, 6) + R(284, 178, 34, 28, W, 6) + S("M76 238H330", 11, AO) + S("M84 290H316", 13, SUMI),
    "toji-yuzuyu": lambda: C(200, 188, 88, AKARI) + F("M204 104Q222 62 280 70Q266 114 204 104Z", KUSA) + S("M142 180Q148 142 180 130", 11, W) + S("M70 262q32.5 -20 65 0t65 0t65 0t65 0", 32, W) + S("M84 270q29 -20 58 0t58 0t58 0t58 0", 16, AO) + S("M120 304H280", 13, AO),
}

# 大きさの直し（顔が正面を向く絵と、面の大きい絵は少し小さく、細い絵は少し大きく。並んだときの重さをそろえる）
OOKISA = {"noboribetsu": .84, "misasa": .84, "jozankei": .84, "okuhida": .88, "yudanaka": .9, "yuda": .88, "tsukioka": .86, "tokachidake": .86, "shuzenji": .88, "arima": .9,
          "awara": .9, "semi": 1.08, "ginzan": 1.12, "hinoemata": 1.06}


def svg(slug, moto=E_):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="24 24 352 352" width="400" height="400"><rect x="24" y="24" width="352" height="352" fill="#fff"/>'
            + (sai(moto[slug](), round(200 * (1 - z), 1), round(200 * (1 - z), 1), z) if moto is E_ and (z := OOKISA.get(slug)) else moto[slug]()) + "</svg>\n")


def shu(t):
    """町の丸い絵を、朱1色のはんこにする（img/kei/h-onsen-*.svg。湯めぐり帳と、温泉地ページのはんこ）。濃い所は朱のまま、明るい所はうすい朱、白は白"""
    import re

    def iro(m):
        h = m[0][1:]
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        l = sum(int(h[i:i + 2], 16) / 255 * k for i, k in ((0, .2126), (2, .7152), (4, .0722)))
        if l > .93:
            return "#fff"
        a = 1 if l < .45 else .72 if l < .62 else .5
        return "#%02x%02x%02x" % tuple(round(255 - (255 - x) * a) for x in (0x8a, 0x3a, 0x1a))
    return re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", iro, t)


def subete():
    """書き出す丸い絵の全部（置き場所 → 中身）。"""
    return {**{f"img/kei/s-onsen-{k}.svg": svg(k) for k in E_}, **{f"img/kei/h-onsen-{k}.svg": shu(svg(k)) for k in E_}, **{f"img/kei/f-onsen-{k}.svg": svg(k, FUYU) for k in FUYU},
            **{f"img/kei/k-{k}.svg": svg(k, KIJI) for k in KIJI}, **{f"img/maru/{k}.svg": svg(k, MARU) for k in MARU}}
