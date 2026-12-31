"""「この町の味」の丸い絵（img/kei/a-*.svg）。町の丸い絵（shirushi.py）と同じ描き方。形は1つ、輪かく線・地面・影は描かない（2026-12-31 本人「こーゆーのも！」）。
どの町にどの絵を使うかは aji.py の AJI。"""
from shirushi import (AKARI, AO, E_, ISHI, KANI, KI, KOGE, KOORI, KUSA, MIDORI, MOMO, SUMI, TAMAGO, USUI, W, YUHI, C, E, F, G, R, S, sai, wan, yuge)

CHA, KITSUNE, GOMA, AN = "#8a5a3c", "#b97f49", "#54423a", "#6b474f"
FUCHI = ' stroke="#fff" stroke-width="9"'


def dome(x, y, w, h, c, hi=1):
    """ふっくらした、まんじゅうの形。"""
    return (F(f"M{x-w} {y-20}Q{x-w} {y-h} {x} {y-h}Q{x+w} {y-h} {x+w} {y-20}Q{x+w} {y} {x+w-20} {y}H{x-w+20}Q{x-w} {y} {x-w} {y-20}Z", c, FUCHI)
            + (S(f"M{x-w*.52:.0f} {y-h*.62:.0f}Q{x-w*.36:.0f} {y-h*.8:.0f} {x-w*.02:.0f} {y-h*.82:.0f}", 8, W) if hi else ""))


sara = lambda y=304, c=AO: S(f"M88 {y}H312", 14, c)
mitsu = lambda c, hi=1: dome(200, 214, 60, 94, c, hi) + dome(136, 286, 64, 94, c, hi) + dome(264, 286, 64, 94, c, hi) + sara()
wari = lambda c, an: yuge((130, 170), 76, 56) + dome(150, 286, 74, 122, c) + dome(276, 286, 50, 106, c, 0) + F("M242 272Q242 200 276 200Q310 200 310 272Z", an) + sara()


def nabe(ue, c=SUMI):
    return yuge(y=72, h=52) + ue + R(78, 186, 244, 20, c, 10) + F("M96 212H304Q300 300 232 304H168Q100 300 96 212Z", c) + S("M136 238H264", 8, W)


def don(ue, c=AO):
    return ue + wan(c, 192) + S("M116 218H284", 8, W)


def sakana(c, kushi=0):
    return (S("M58 200H342", 10, KI) if kushi else "") + F("M270 200L324 144Q312 200 324 256Z", c) + F("M74 204Q140 122 220 146Q268 162 290 200Q268 240 220 256Q140 280 74 204Z", c) + C(124, 194, 8, W) + S("M158 160Q178 202 158 246", 9, W) + S("M196 200H252", 8, W)


def men(c):
    """ざるに盛った、そば。"""
    return F("M92 236Q96 136 200 130Q304 136 308 236Z", c) + S("M124 214Q132 172 176 164M160 222Q168 186 214 178Q256 180 272 214M202 222Q214 204 236 222M196 148Q246 150 266 172", 8, W) + R(72, 246, 256, 24, KI, 8) + S("M104 292H296", 14, KI)


def tama(c):
    return yuge(y=66, h=48) + "".join(sai(F(TAMAGO, c, ' stroke="#fff" stroke-width="16"'), x, 100, .5) for x in (32, 168, 100)) + F("M86 216H314L296 306H104Z", KI) + S("M108 246H292M116 276H284", 8, W)


corn = F("M144 190H256L200 322Z", YUHI) + S("M166 198L212 292M234 198L188 292", 7, W)
soft = corn + F("M130 188Q116 150 152 142Q142 112 176 104Q184 82 214 66Q206 92 226 104Q258 112 248 142Q284 150 270 188Z", USUI) + S("M158 146Q200 162 244 146M180 108Q202 118 222 108", 8, W)
ha = lambda c=KUSA: F("M62 214Q130 130 338 208Q230 292 62 214Z", c) + S("M96 214Q200 208 300 210", 7, W)
usagi = lambda c: E_["hanamaki"]().replace("#a7bcc5", c)

A = {
    "agemanju": lambda: mitsu(YUHI), "chamanju": lambda: mitsu(CHA), "manju_yu": lambda: mitsu(KITSUNE), "mankoban": lambda: mitsu(KOGE), "manju_kuro": lambda: mitsu(GOMA), "shiromanju": lambda: mitsu(USUI),
    "kibimochi": lambda: mitsu("#dcb273"), "tochimochi": lambda: mitsu("#9a7b5e"), "daifuku": lambda: mitsu(USUI),
    "kurumimochi": lambda: mitsu("#cdb38c", 0) + S("M184 150H196M212 172H222M112 226H124M144 246H156M240 226H252M272 250H284", 9, CHA),
    "manju_wari": lambda: wari(KITSUNE, AN), "manju_wari2": lambda: wari(CHA, AN),
    "manju_kami": lambda: yuge((170, 200, 230), 62, 48) + dome(200, 250, 88, 122, KITSUNE) + F("M92 208L146 240L172 212L200 240L228 212L254 240L308 208L282 310H118Z", USUI, FUCHI),
    "ohagi": lambda: E(134, 240, 66, 48, AN, -10) + F("M200 270Q178 190 252 184Q330 186 322 248Q310 292 252 290Q214 290 200 270Z", W, FUCHI) + E(262, 238, 62, 48, AN, 10) + S("M104 226Q118 210 142 210M234 224Q250 208 274 212", 8, W) + sara(),
    "shiratama": lambda: C(148, 156, 38, USUI) + C(252, 156, 38, USUI) + C(200, 136, 42, W) + C(200, 136, 38, USUI) + wan(AO, 192) + S("M116 218H284", 8, W),
    "kuridango": lambda: C(136, 158, 36, USUI) + C(264, 158, 36, USUI) + F("M200 84Q252 118 248 162Q242 192 200 192Q158 192 152 162Q148 118 200 84Z", AKARI, FUCHI) + wan(KI, 194) + S("M116 220H284", 8, W),
    "yakko": lambda: F("M96 172L146 134H316L272 172Z", KOORI) + R(96, 178, 176, 102, USUI, 4) + F("M278 176L318 142V244L278 280Z", KOORI) + F("M152 150Q160 112 204 110Q250 112 258 150Q206 164 152 150Z", KUSA, FUCHI) + S("M184 132H190M212 126H218M228 142H234", 8, W) + sara(306),
    "yokan": lambda: "".join(R(x, 148, w, 124, AN, 6) + S(f"M{x+15} 166H{x+w-15}", 8, W) for x, w in ((78, 128), (216, 48), (274, 48))) + sara(296, KI),
    "dango": lambda: G(38, S("M200 66V336", 9, KI), C(200, 112, 37, CHA), C(200, 188, 37, AKARI), C(200, 264, 37, KUSA)),
    "dengaku": lambda: E_["iya"](), "yakimanju": lambda: E_["shima"](),
    "dorayaki": lambda: F("M82 178Q92 104 200 104Q308 104 318 178Z", KITSUNE) + R(74, 186, 252, 24, AN, 12) + F("M82 218H318Q308 288 200 288Q92 288 82 218Z", KITSUNE) + S("M124 154Q148 126 194 124", 9, W),
    "burger": lambda: F("M82 176Q88 92 200 92Q312 92 318 176Z", YUHI) + S("M132 146Q148 122 180 116", 9, W) + S("M88 198q18 20 37 0t37 0t37 0t37 0t37 0t37 0", 17, KUSA) + R(80, 220, 240, 32, KOGE, 16) + F("M86 260H314V276Q314 304 284 304H116Q86 304 86 276Z", YUHI),
    "choux": lambda: F("M92 178Q74 124 128 118Q144 82 192 94Q240 72 266 112Q326 116 308 178Z", YUHI) + S("M140 142Q160 128 180 140M214 128Q234 116 250 130", 8, W) + F("M84 186H316Q328 222 296 226Q272 240 250 226Q226 242 200 226Q174 242 150 226Q128 240 104 226Q72 222 84 186Z", USUI) + F("M100 236Q200 252 300 236Q296 304 240 304H160Q104 304 100 236Z", YUHI),
    "korokke": lambda: yuge(y=72, h=52) + E(146, 218, 78, 52, YUHI, -14) + E(256, 238, 84, 58, W, 10) + E(256, 238, 76, 50, YUHI, 10) + S("M110 214L122 204M142 236H156M150 196L162 202M228 226L240 218M262 254H276M272 218L284 224", 8, W) + sara(),
    "imo": lambda: E(178, 154, 96, 44, KITSUNE, -14) + E(222, 240, 104, 54, W, -10) + E(222, 240, 96, 46, KITSUNE, -10) + S("M116 160Q138 138 172 134M160 250Q182 226 218 220", 9, W) + sara(),
    "hobapan": lambda: F("M58 214Q104 104 228 106Q316 122 342 214Q300 300 188 304Q92 290 58 214Z", YUHI) + S("M96 214H306M156 214L130 166M156 214L130 262M206 214L184 146M206 214L184 282M254 214L238 152M254 214L238 274", 9, W) + C(168, 188, 9, KUSA) + C(222, 240, 9, KUSA) + C(270, 186, 9, KUSA),
    "uzumaki": lambda: C(200, 200, 114, YUHI) + S("M200 200a14 14 0 0 1 28 0a30 30 0 0 1 -60 0a46 46 0 0 1 92 0a62 62 0 0 1 -124 0a78 78 0 0 1 78 -78", 11, W),
    "senbei": lambda: sai(E_["arima"](), 0, 0, 1), "gyoza": lambda: E_["iizaka"](), "bento": lambda: E_["myoken"](), "medama": lambda: E_["nakabusa"](), "monaka": lambda: E_["yamaga"](),
    "usagimanju": lambda: usagi("#a7bcc5"), "usagiyaki": lambda: usagi(YUHI),
    "kinoko": lambda: F("M112 204H172V268Q172 296 142 296Q112 296 112 268Z", USUI) + F("M58 206Q64 104 142 104Q220 104 226 206Z", "#d1a574", FUCHI) + F("M232 244H276V280Q276 304 254 304Q232 304 232 280Z", USUI) + F("M190 246Q194 166 254 166Q314 166 318 246Z", "#d1a574", FUCHI) + S("M96 164Q108 140 132 134M224 218Q230 200 246 196", 8, W),
    "kuri": lambda: F("M200 74Q222 102 262 118Q320 150 312 224Q306 254 200 260Q94 254 88 224Q80 150 138 118Q178 102 200 74Z", CHA) + S("M126 190Q136 156 168 142", 10, W) + F("M95 250Q200 284 305 250Q292 310 200 314Q108 310 95 250Z", "#d1a574", FUCHI),
    "yubeshi": lambda: F("M70 236Q66 142 152 134Q238 142 234 236Q222 296 152 298Q82 296 70 236Z", CHA) + F("M152 132Q126 84 178 86Q184 122 152 132Z", KUSA) + S("M96 206Q102 176 126 164", 9, W) + C(262, 244, 66, W) + C(262, 244, 57, CHA) + C(262, 244, 36, "#d1a574"),
    "amazake": lambda: yuge(y=68, h=60) + E(200, 172, 88, 24, KI) + E(200, 170, 70, 14, USUI) + F("M112 186Q200 216 288 186L276 282Q270 312 236 312H164Q130 312 124 282Z", KI) + S("M142 252H258", 9, W),
    "ringojiru": lambda: S("M228 126L252 62H284", 10, KANI) + F("M116 108H284L264 312H136Z", USUI) + F("M121 156H279L264 312H136Z", AKARI) + S("M150 184L158 280", 9, W),
    "ice": lambda: S("M250 132L294 68", 13, KI) + F("M116 176Q112 90 200 88Q288 90 284 176Z", MOMO) + S("M148 144Q154 118 182 112", 9, W) + R(100, 184, 200, 24, KOORI, 8) + F("M116 214H284L262 310H138Z", KOORI),
    "pafe": lambda: C(226, 76, 15, KANI) + F("M142 134Q140 88 200 86Q260 88 258 134Z", USUI) + F("M122 142H278L272 170H128Z", MOMO) + F("M130 178H270L264 206H136Z", KUSA) + F("M138 214H262Q254 262 212 268V292H248Q256 292 256 312H144Q144 292 152 292H188V268Q146 262 138 214Z", KOORI),
    "soft": lambda: soft, "softtama": lambda: soft + C(204, 158, 31, W) + C(204, 158, 23, AKARI),
    "ageoroshi": lambda: S("M116 112L306 82M120 134L306 108", 9, KI) + F("M112 186Q104 146 150 142Q196 146 200 186Z", "#5e5377") + F("M190 186Q196 134 240 136Q286 142 288 186Z", USUI, FUCHI) + wan(SUMI, 194) + S("M116 220H284", 8, W),
    "soba": lambda: S("M176 112V194M200 108V194M224 104V194", 11, "#9a7b5e") + S("M120 120L306 88M124 142L306 112", 9, KI) + wan(SUMI, 194) + S("M116 220H284", 8, W),
    "ramen": lambda: yuge((120, 154), 78, 62) + R(236, 104, 56, 84, SUMI, 4) + F("M112 186Q124 154 168 158Q206 158 214 186Z", AKARI) + C(212, 164, 30, W) + C(212, 164, 23, MOMO) + wan(KANI, 194) + S("M116 220H284", 8, W),
    "zaru": lambda: men("#9a7b5e"), "midorisoba": lambda: men(KUSA),
    "kawara": lambda: yuge(y=66, h=54) + F("M106 232Q116 142 200 138Q284 142 294 232Z", KUSA) + S("M134 208Q146 172 184 166M178 212Q196 184 232 182Q252 188 262 208", 8, W) + C(208, 142, 27, W) + C(208, 142, 20, AKARI) + S("M72 264Q136 230 200 264T328 264", 30, SUMI),
    "yakisoba": lambda: yuge(y=66, h=54) + F("M84 278Q92 150 200 146Q308 150 316 278Z", KITSUNE) + S("M116 252Q126 204 172 194M156 262Q170 214 218 208Q262 214 280 252M206 264Q222 238 246 262", 9, W) + C(146, 224, 18, W) + C(146, 224, 13, KANI) + C(256, 192, 18, W) + C(256, 192, 13, KUSA) + sara(300),
    "hoto": lambda: E_["shimobe"](), "yudofu": lambda: E_["ureshino"](), "kayu": lambda: E_["shirahone"](),
    "imonabe": lambda: nabe(C(148, 164, 28, USUI) + C(204, 158, 34, W) + C(204, 158, 28, USUI) + F("M234 184Q240 142 278 150Q290 164 284 184Z", KUSA)),
    "kiritanpo": lambda: nabe(S("M150 184L160 150M194 184L204 150", 28, "#d1a574") + F("M230 184Q236 140 278 148Q292 164 286 184Z", KUSA)),
    "nikunabe": lambda: nabe(F("M118 184Q122 140 160 148Q194 138 202 184Z", MOMO) + F("M206 184Q212 138 248 146Q280 148 284 184Z", KUSA)),
    "sakananabe": lambda: nabe(F("M120 184Q132 138 176 146Q210 150 214 184Z", USUI) + F("M222 184V142Q222 134 232 134H242Q252 134 252 142V184Z", KUSA) + F("M258 184V156Q258 148 268 148H274Q284 148 284 156V184Z", KUSA)),
    "taimeshi": lambda: yuge(y=58, h=44) + sai(sakana(KANI), 68, 42, .66) + R(78, 188, 244, 20, SUMI, 10) + F("M96 214H304Q300 300 232 304H168Q100 300 96 214Z", SUMI) + S("M136 240H264", 8, W),
    "iwanazake": lambda: yuge(y=58, h=46) + S("M66 176H334", 9, KI) + sai(sakana(ISHI), 74, 50, .64) + F("M72 204Q72 194 82 194H318Q328 194 328 204Q318 304 236 308H164Q82 304 72 204Z", KI) + S("M108 224H292", 9, W),
    "kurimeshi": lambda: don(F("M104 186Q116 120 200 116Q284 120 296 186Z", USUI) + "".join(F(f"M{x} {y-26}Q{x+27} {y-8} {x+24} {y+12}Q{x} {y+24} {x-24} {y+12}Q{x-27} {y-8} {x} {y-26}Z", AKARI, FUCHI) for x, y in ((150, 158), (250, 158), (200, 134)))),
    "magurodon": lambda: don(F("M100 186Q110 146 150 136H250Q290 146 300 186Z", USUI) + "".join(F(f"M{x} 188L{x+16} 120H{x+58}L{x+42} 188Z", KANI, FUCHI) for x in (114, 166, 218))),
    "tamagodon": lambda: don(F("M104 186Q116 128 200 124Q284 128 296 186Z", USUI) + F("M116 186Q118 138 160 138Q194 144 194 186Z", KANI, FUCHI) + F("M190 186Q186 126 236 122Q286 128 282 186Z", W) + F("M198 186Q194 134 236 130Q278 134 274 186Z", USUI) + C(236, 160, 21, AKARI)),
    "mehari": lambda: F("M70 276Q62 160 134 150Q206 160 200 276Q134 300 70 276Z", MIDORI) + F("M192 276Q186 160 262 150Q336 160 330 276Q262 300 192 276Z", MIDORI, FUCHI) + S("M134 172V266M134 214L104 192M134 214L164 192M262 172V266M262 214L230 192M262 214L294 192", 8, W) + sara(310),
    "mushi": lambda: yuge(y=62, h=48) + sai(F(TAMAGO, USUI), 64, 88, .4) + C(206, 162, 34, YUHI) + F("M240 196Q238 142 274 134Q310 142 308 196Z", KUSA) + R(74, 200, 252, 50, KI, 8) + R(74, 258, 252, 50, KI, 8) + S("M98 225H302M98 283H302", 9, W),
    "niku": lambda: yuge(y=66, h=54) + F("M84 220Q78 152 150 146Q232 132 262 176Q276 220 236 236H108Q88 236 84 220Z", KANI) + S("M126 214L154 168M170 214L198 164M212 214L234 178", 9, W) + C(292, 208, 28, KUSA) + F("M66 246H334L310 290H90Z", SUMI),
    "nodoguro": lambda: sakana(KANI), "yakizakana": lambda: sakana(AO), "sakana": lambda: G(-14, sakana(ISHI, 1)),
    "onigiri": lambda: F("M200 82Q222 82 238 108L316 246Q332 290 288 296H112Q68 290 84 246L162 108Q178 82 200 82Z", USUI) + R(146, 206, 108, 90, W, 6) + R(154, 214, 92, 82, SUMI, 4),
    "sasamaki": lambda: F("M200 74Q212 74 220 88L320 270Q328 296 300 300H100Q72 296 80 270L180 88Q188 74 200 74Z", KUSA) + S("M200 100L150 286M200 100L250 286", 7, W) + S("M118 222H282", 14, AKARI) + S("M200 222L172 254M200 222L228 254", 10, AKARI),
    "sasazushi": lambda: ha() + F("M116 206Q118 144 200 140Q282 144 284 206Q200 232 116 206Z", USUI, FUCHI) + R(148, 156, 30, 26, AKARI, 6) + R(188, 148, 30, 26, KANI, 6) + R(228, 158, 30, 26, KI, 6),
    "touka": lambda: ha() + "".join(dome(x, 222, 44, 80, USUI, 0) + C(x - 11, 166, 7, AKARI) + C(x + 9, 162, 7, AKARI) for x in (120, 200, 280)),
    "tsukemono": lambda: "".join(F("M200 196Q160 150 184 84Q200 66 216 84Q240 150 200 196Z", KUSA, FUCHI + f' transform="rotate({k} 200 206)"') + S("M200 190V108", 7, W, f' transform="rotate({k} 200 206)"') for k in (-48, 48, 0)) + wan(KI, 196) + S("M116 222H284", 8, W),
    "tamago": lambda: tama(USUI), "tamago_cha": lambda: tama("#a8744d"),
    "tempura": lambda: yuge(y=62, h=50) + F("M74 238L112 196L200 214L288 196L326 238L286 304H114Z", USUI) + F("M96 226Q84 186 122 180Q136 150 172 162Q206 158 206 194Q212 226 180 236Q130 250 96 226Z", AKARI) + F("M194 234Q186 192 222 186Q240 156 272 170Q306 172 306 208Q306 240 268 248Q218 256 194 234Z", AKARI, FUCHI) + S("M126 204Q140 188 160 188M228 214Q242 198 264 198", 8, W),
}


def svg(k):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="24 24 352 352" width="400" height="400"><rect x="24" y="24" width="352" height="352" fill="#fff"/>'
            + A[k]() + "</svg>\n")
