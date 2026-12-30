"""温泉地ページを「昼から夜へ歩く」旅の並びに組む（2026-12-27 本人の了承「最高にいいじゃん」「これで全ページいってよ」）。

- 短い文（縦書きの一言・気分の3行・見せ場・夜・行き方の図）は _tools/tabi.json。ページには手で書かない。根拠（konkyo）はページの文から写したもの。
- aji は、この町の味。n 品の名、b 食べたくなる1〜2文（45〜85字）、src・src_name 根拠の公式ページ（終わりの「参考・出典」に入る）、moto そのページから写した文。
- もとの部品は1字も変えずに、置く場所だけを変える。部品ごとに <!--tb:番号--> の印を付けてあり、hodoku() で元の並びに戻る。
- yz.py build は、初めに hodoku()（ほかの道具は元の並びで動く）、終わりに kumu() を呼ぶ。見た目は css/tabi.css。
- ページの文（部品の中身）を直すときは、ふつうにその文を直してよい。印と <!--yz:tabi--> の外枠は手で直さない。
"""
import html
import json
import os
import re
from html.parser import HTMLParser

import aji

e = html.escape
VOID = {"img", "br", "wbr", "link", "meta", "input", "hr", "source"}
OPEN_MAIN = '<main class="art-wrap">\n  <div class="art-main art-ue">\n    '
G1 = "\n  </div>\n\n  "
G2 = '\n\n  <div class="art-main">\n    '
G3 = "\n  </div>\n</main>"
SEP = "\n    "
CSS = '<!--yz:tabicss--><link rel="stylesheet" href="/css/tabi.css?v=31">\n'
KUMI = re.compile(r"<!--yz:tabi-->.*<!--/yz:tabi-->", re.S)
HIRAKU = ('<script>(function(){function f(){var h=location.hash.slice(1),t=h&&document.getElementById(h),d=t,n=0;if(!t)return;'
          'while(d=d.parentElement){if(d.tagName=="DETAILS"&&!d.open){d.open=true;n=1}}if(n)t.scrollIntoView()}'
          'addEventListener("hashchange",f);document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(\'a[href^="#"]\');'
          'if(a&&a.hash==location.hash)setTimeout(f,0)});f()})()</script>')


def _yuiro(v, issho=False):
    """扉の下にひろがる、その町の湯の色。色は、ページに根拠の文（konkyo の yuiro）がある町だけに付ける。"""
    y = v.get("yuiro")
    a, c = y["c"] if y else ("#f4f6f5", "#e9edeb")   # 色の根拠がまだ無い町は、色を付けず、同じ形の生成りの面だけ
    return (f'<svg class="tb-yuiro" viewBox="0 0 390 262" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="yuiro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{c}"/></linearGradient></defs>'
            '<path d="M0 22C60 14 110 14 170 21S300 29 390 18V262H0Z" fill="url(#yuiro)"/><g fill="none" stroke-linecap="round"><path d="M0 22C60 14 110 14 170 21S300 29 390 18" stroke="#1c1008" stroke-opacity=".45" vector-effect="non-scaling-stroke"/>'
            '<g stroke="#fffdf6" stroke-opacity=".8" stroke-width="1.3">' + "".join(f'<path d="{d}" vector-effect="non-scaling-stroke"/>' for d in ("M30 58q30-7 60 0t60 0", "M96 84q26-6 52 0t52 0", "M252 178q30-6 60 0t52 0")) + '</g></g></svg>'
            + (f'<p class="tb-iro{" hi" if issho else ""}">{html.escape(y["n"])}{"" if issho else "<small>色はイメージ</small>"}</p>' if y else ""))

MADO = False   # 大きい丸窓の絵（img/kei/onsen-*.svg）を町のページに出すか。2026-12-27 本人の了承で外した。True にして build すると64か所に戻る

def load(yz):
    return {k: v for k, v in json.loads(yz.read("_tools/tabi.json")).items() if not k.startswith("_")}


class _Ko(HTMLParser):
    """いちばん外側の部品の、始まりの位置を集める。"""

    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.fukasa, self.out, self.gyo = 0, [], [0]
        for x in src.split("\n"):
            self.gyo.append(self.gyo[-1] + len(x) + 1)
        self.feed(src)
        self.close()
        assert self.fukasa == 0, "タグの数が合わない"

    def _p(self):
        a, b = self.getpos()
        return self.gyo[a - 1] + b

    def handle_starttag(self, t, a):
        if self.fukasa == 0:
            self.out.append(self._p())
        if t not in VOID:
            self.fukasa += 1

    def handle_startendtag(self, t, a):
        if self.fukasa == 0:
            self.out.append(self._p())

    def handle_endtag(self, t):
        if t not in VOID:
            self.fukasa -= 1


def _buhin(src):
    """部品に分ける。すぐ前にある始まりの印（<!--yz:x-->）は、その部品に付ける。"""
    at = []
    for p in _Ko(src).out:
        m = re.search(r"(?:<!--(?!/)[^>]*-->\s*)+$", src[:p])
        at.append(m.start() if m else p)
    assert not at or not src[:at[0]].strip(), "部品の前に文字がある: " + src[:at[0]][:80]
    return [src[a:b].strip() for a, b in zip(at, at[1:] + [len(src)])]


def _hazusu(s):
    """並べるときに足した印を外す。"""
    s = re.sub(r'<span class="tb-r">(.*?)</span>', r"\1", s, flags=re.S)
    return s.replace('<i class="tb-ma"></i>', "")


def _modosu(s):
    m = KUMI.search(s)
    if not m:
        return s
    ko = {int(a): _hazusu(b) for a, b in re.findall(r"<!--tb:(\d+)-->(.*?)<!--/tb:\1-->", m[0], re.S)}
    n = [int(x) for x in re.search(r'data-tb="([\d,]+)"', m[0])[1].split(",")]   # 上の部品の数, 全部の数
    assert sorted(ko) == list(range(n[1])), f"部品の番号がそろわない（{len(ko)}/{n[1]}）"
    ue, naka = [ko[i] for i in range(1, 1 + n[0])], [ko[i] for i in range(2 + n[0], n[1])]
    t = ko[0] + "\n\n" + OPEN_MAIN + SEP.join(ue) + G1 + ko[1 + n[0]] + G2 + SEP.join(naka) + G3
    return s[:m.start()] + t + s[m.end():]


def _pi(n):
    """ふりがなと県名を縦に続けたとき、絵にかからないように、長い町だけ字の間をつめる。"""
    return "" if n <= 16 else ";--pi:16px" if n <= 18 else ";--pi:15px"


def _yomi(yz, k):
    """題名の横のふりがな（_tools/yomi.json）。温泉地を足したら、ここにも要る。"""
    y = json.loads(yz.read("_tools/yomi.json"))["onsen"]
    assert k in y, f"yomi.json に {k} の読みが無い"
    return y[k]


# 絵の無い温泉地の夜。湯船に月が映る
TSUKI = '<div class="tb-tsuki" aria-hidden="true"></div>'


def _chui(x):
    """酸性泉と硫黄泉は、避けるとされる人への断りを、折りたたみの外にも出す（環境省の基準）。"""
    y = "と".join(n for n in ("酸性泉", "硫黄泉") if n in x["type"])
    # 泉質の一覧に「酸性泉」と書いていなくても、酸性の強い湯がある温泉地（根拠はその温泉地のページの表）
    y = {"onsen-naruko.html": "酸性泉と硫黄泉", "onsen-noboribetsu.html": "酸性泉と硫黄泉", "onsen-nyuto.html": "硫黄泉と、酸性の強い湯", "onsen-hakone.html": "硫黄泉と、酸性の強い湯",
         "onsen-dokusawa.html": "酸性の強い湯",
         "onsen-kurokawa.html": "硫黄をふくむ源泉もあります。硫黄泉", "onsen-shirahama.html": "硫黄をふくむ源泉もあります。硫黄泉"}.get(x.get("url"), y)
    return f'<p class="tb-kotowari">{y}は、肌や粘膜が敏感な人と、肌の乾燥が気になる高齢の人は、入浴を避けるとされています。気になる人は、先に医師へご相談を。</p>'.replace('敏感な人と、','敏感な人と、<wbr class="m">').replace('肌の乾燥が','肌の<wbr class="m">乾燥が<wbr class="m">').replace('気になる高齢の','気になる<wbr class="m">高齢の<wbr class="m">').replace('人は、入浴を','人は、<wbr class="m">入浴を<wbr class="m">').replace('避けると','避けると<wbr class="m">').replace('います。気に','います。<wbr class="m">気に').replace('先に医師へご相談を。','<wbr class="m"><span class="nwx">先に医師へ</span><span class="nwx">ご相談を。</span>') if y else ""


def _maru(yz, k, v, x):
    """絵の無い温泉地の、丸窓。湯船ごしの景色（kei.py が img/kei/ に描く）と、泉質の名前。"""
    import kei
    n = x["type"]
    return (f'<div class="tb-maru"><img src="{kei.rel(k)}" alt="" width="400" height="400" decoding="async"></div>'
            f'<p class="tb-maru-t"><b>{_ori(yz, e(v["kei"].get("h") or v["kei"]["t"]))}</b><small>{"宿の公式に、<wbr>泉質の記載なし" if "確認中" in n else e(n).replace("・", "・<wbr>")}<wbr>（絵はイメージ）</small></p>')


def hodoku(yz):
    for x in yz.onsen_entries():
        s = yz.read(x["url"])
        t = re.sub(r"<!--yz:tabicss-->[^\n]*\n", "", _modosu(s))
        if t != s:
            yz.write(x["url"], t)


def tokoro(loc):
    """最初の画面に出す所在地。県と市町村だけ（くわしい所在地は、下の表にある）。"""
    t = re.sub(r"（.*?）", "", loc).strip()
    t = re.sub(r"^(北海道|.{2,3}?[都府県])[^市町村]*?郡", r"\1", t)
    m = re.match(r"(?:北海道|.{2,3}?[都府県]) ?(?:四日市市|廿日市市|十日町市|.+?[市町村](?:・[^・]+?[市町村])*)", t)
    return (m[0] if m else t).replace(" ", "")


def _orif(xs):
    return "".join(f'<span class="tb-n">{e(x)}</span>' for x in xs)


def _na(n):
    """8字以上の名物の名前。「かりんと／うまんじゅう」と、ことばの途中で折らない"""
    m = re.fullmatch(r"(.{2,}?)(まんじゅう|お菓子|できたて豆腐|どら焼き|ほうとう|ステーキ丼)", n)
    return f'<span class="ow">{m[1]}</span><wbr class="m"><span class="ow">{m[2]}</span>' if m and len(n) > 7 else ""


def _ori(yz, h):
    """ことばの途中で折れないように、切れ目に印（<wbr class="m">）を入れる。印は build の初めに外れる（yz.build_midashi）。"""
    out = "".join(x if x.startswith("<") else yz._midashi_ori(x) for x in re.split(r"(<[^>]+>)", h) if x)
    # keep-all でも、とじかっこの後ろでは折れる。「が」「の」などが行の頭に落ちないように、かっこの前の字からひとまとまりにする
    # （長いかたまりは、小さい画面で「。」だけが落ちるので、かっこの後ろで折れるままにする）
    W = '<wbr class="m">'
    # 「泊まる日」「凍った日」のように、短い名詞にかかる言葉との間では切らない
    g = out.split(W)
    i = 0
    while i < len(g) - 1:
        if re.search(r"[るたいうくぐすつぬむぶんなの]$", g[i]) and re.match(r"(?:日|所|人|時|町|村|湯|道|店|宿|前|間|頃|山|川|色|話|名|水|石)(?:[ぁ-ん、。]|$)", g[i + 1]) and len(g[i] + g[i + 1]) <= 14:
            g[i:i + 2] = [g[i] + g[i + 1]]
        else:
            i += 1
    out = W.join(g)
    # 短いかぎかっこの中では切らない
    out = re.sub(r"[「『][^「『」』]{1,200}[」』]", lambda m: m[0].replace(W, "") if len(re.sub(r"<[^>]+>", "", m[0])) <= 13 else m[0], out)
    maru = lambda g: re.sub(r"[^<>「『（、。」』）]{1,2}[」』）]+[ぁ-ん]{1,2}(?![^<]*</span>)", r'<span class="ow">\g<0></span>', g)
    return W.join(g if len(re.sub(r"<[^>]+>", "", g)) > 15 else maru(g) for g in out.split(W))


def _dan(yz, t):
    return f"<p>{_ori(yz, e(t))}</p>"


def michi(v):
    """行き方の図（駅と乗り物）。iki.py が使う。"""
    out = ""
    for i, (a, b) in enumerate(v):
        owari = i == len(v) - 1
        c = ' class="tsuki"' if owari else ""
        out += f'<li{c}><b>{e(a)}</b>' + (f"<span>{e(b)}</span>" if b else "") + "</li>"
    return f'<ol class="tb-michi">{out}</ol>'


def _bun(e, t):
    """文節の切れ目だけで折れるように <wbr> を入れる（css の word-break:keep-all と組で使う）"""
    import bunsetsu
    ks = [0] + [i for i in bunsetsu.wakeru(t) if t[i] not in "」』）。、・ー"] + [len(t)]
    return "<wbr>".join(e(t[a:b]) for a, b in zip(ks, ks[1:]))


def _kashi(yz, k):
    """日帰りで貸切にできるお湯（_tools/kashikiri.json にある町だけ）"""
    d = json.loads(yz.read("_tools/kashikiri.json")).get(k)
    if not d:
        return ""
    e = html.escape
    # かっこの中と、18字までの文を、ことばの途中で折らない
    ori = lambda t: _bun(e, t)
    ka = lambda t: "".join(f'<span class="tb-ka">{ori(b)}</span>' if len(b) <= 18 or b[0] == "（" else ori(b) for b in re.findall(r"（[^）]*）。?|[^。（]+。?", t))
    den = lambda y: f'<br><a href="tel:{y["tel"].replace("-", "")}">{y["tel"]}</a>' if y.get("tel") else ""
    sm = lambda y: f'<small>{e(y["b"])}</small>' if y["b"] else ""
    ban = {y["n"]: i for i, y in enumerate(d["yu"], 1)}
    haya = "".join(f'<li><a href="#kashi-{ban[n]}"><span>{e(t)}、</span><span>{e(n)}</span></a></li>' for t, n in d["haya"])
    li = "".join(f'<li id="kashi-{ban[y["n"]]}"><h3>{e(y["n"])}{sm(y)}</h3><p>{ori(y["t"])}</p><dl><dt>お湯</dt><dd>{ka(y["y"])}</dd><dt>料金</dt><dd>{ka(y["r"])}</dd><dt>予約</dt><dd>{ka(y["p"])}{den(y)}</dd></dl>'
                 f'<a href="{e(y["u"])}" target="_blank" rel="noopener">{e(y["n"] + "の公式の案内" if "l" not in y else y["l"])}</a></li>' for y in d["yu"])
    return ('<section class="tb-s tb-kashi" id="kashikiri"><p class="tb-l">日帰りで、貸切</p><h2>' + "<br>".join(f'<span class="tb-n">{e(c)}</span>' for c in d["midashi"])
            + '</h2>' + (f'<ul class="tb-haya">{haya}</ul>' if haya else "") + f'<ul class="tb-kashi-yu">{li}</ul><p class="tb-kotowari">料金と時間は、{e(d["hi"])}に{"施設や観光協会" if any("l" in y for y in d["yu"]) else "施設"}の公式の案内で確かめました。変わることがあるので、出かける前にもご確認ください。</p><p class="tb-hoka"><a href="articles/kashikiri-onsen.html">ほかの町の貸切も見る</a></p></section>')


def _tsugi(yz, d, xs):
    """ページの終わりの「つぎの一湯」。同じ泉質で、別の地方の温泉地を1つ。どのページからも1回ずつ選ばれるように、離して選ぶ。"""
    out, tsukatta = {}, {}
    kata = lambda x: set(x["type"].replace("（", "・").replace("）", "").split("・"))
    fuyu = {f"onsen-{k}.html" for k in json.loads(yz.read("_tools/shindan.json"))["fuyu"]}   # 冬に休む所・道が閉まる所は、すすめない
    for x in xs:
        kou = sorted((y for y in xs if y["url"] not in fuyu and y["url"] != x["url"] and y["region"] != x["region"] and kata(x) & kata(y)),
                     key=lambda y: (tsukatta.get(y["url"], 0), -len(kata(x) & kata(y)) / len(kata(x) | kata(y)), y["url"]))
        kou = kou or [y for y in xs if y["url"] != x["url"] and y["region"] != x["region"]]
        y = kou[0]
        tsukatta[y["url"]] = tsukatta.get(y["url"], 0) + 1
        out[x["url"]] = (y, bool(kata(x) & kata(y)))
    return out


# まるでちがう湯（2026-12-29。30案の17「次の一湯」）。その町の先頭の泉質 → すすめる泉質の順。[文に書く名前]
CHIGAU = {"酸性泉": ["塩化物泉", "単純温泉", "炭酸水素塩泉"], "硫黄泉": ["塩化物泉", "単純温泉", "炭酸水素塩泉"], "塩化物泉": ["硫黄泉", "酸性泉", "単純温泉"],
          "単純温泉": ["硫黄泉", "含鉄泉", "塩化物泉", "酸性泉"], "炭酸水素塩泉": ["硫黄泉", "酸性泉", "塩化物泉"], "硫酸塩泉": ["硫黄泉", "単純温泉", "酸性泉"],
          "含鉄泉": ["単純温泉", "塩化物泉", "硫黄泉"], "放射能泉": ["塩化物泉", "硫黄泉", "単純温泉"]}
YOBI = {"酸性泉": "酸性の湯", "硫黄泉": "硫黄の湯", "塩化物泉": "塩の湯", "含鉄泉": "鉄の湯", "放射能泉": "ラジウムの湯", "炭酸水素塩泉": "「美人の湯」と呼ばれる泉質"}
# 行き先の湯の、いいところ。どれも泉質の解説（_tools/senshitsu.json）で使っている言い方。効き目は言い切らない
YOSA = {"塩化物泉": ["ぬくもりが", "残りやすいといわれる、", "塩の湯へ"], "硫黄泉": ["卵のようなにおいで", "知られる、", "硫黄の湯へ"], "単純温泉": ["くせがなく、やわらかい、", "単純温泉へ"],
        "酸性泉": ["ヨーロッパでは", "めずらしい、", "酸性の湯へ"], "含鉄泉": ["空気にふれて", "色が変わる、", "鉄の湯へ"], "炭酸水素塩泉": ["俗に「美人の湯」と", "呼ばれる湯へ"]}


def _onaji(x, y):
    """「草津と同じ、酸性の湯」。2つの町に共通する泉質のうち、先に書いてあるもの"""
    f = lambda z: z["type"].replace("（", "・").replace("）", "").replace("他", "").split("・")
    k = next((t for t in f(x) if t in f(y)), None)
    na = re.sub("温泉郷|(?<!^)温泉$|鉱泉$", "", x["name"]) or x["name"]
    return [na + "と同じ、", YOBI.get(k, k)] if k else ["ちがう泉質も、", "のぞいてみる"]


def _chigau(yz, xs, tsugi):
    """同じ泉質を1つも持たない町を、なるべく同じ地方から1つ。くらべた泉質の名前も返す（泉質が分からない町は、無し）"""
    kata = lambda x: x["type"].replace("（", "・").replace("）", "").replace("他", "").split("・")
    fuyu = {f"onsen-{k}.html" for k in json.loads(yz.read("_tools/shindan.json"))["fuyu"]}
    out, tsukatta = {}, {}
    for x in xs:
        k = kata(x)
        kou = [y for y in xs if y["url"] not in fuyu and y["url"] not in (x["url"], tsugi[x["url"]][0]["url"]) and "他" not in y["type"] and not set(kata(y)) & set(k)
               and kata(y)[0] in CHIGAU.get(k[0], [])]
        if not kou:
            continue
        y = min(kou, key=lambda y: (tsukatta.get(y["url"], 0) > 2, y["region"] != x["region"], CHIGAU[k[0]].index(kata(y)[0]), tsukatta.get(y["url"], 0), y["url"]))
        tsukatta[y["url"]] = tsukatta.get(y["url"], 0) + 1
        out[x["url"]] = (y, ["つぎは、"] + YOSA[kata(y)[0]])
    return out


def _tsuki(y, k, v):
    """夜の絵が無い町の、丸い小さな絵。見出しのことばに合うものだけを出す（絵は _tools/yoru.py）。合うものが無ければ、湯に映る月"""
    t = "".join(y["midashi"])
    for c, w in (("hanabi", "花火"), ("hotaru", "ホタル|蛍"), ("yuhi", "夕日|日が沈む|あかね色"), ("hoshi", "星|夜空"), ("akari", "灯り|灯籠|灯篭|明かり|ともる|ランタン|提灯|あかり")):
        if re.search(w, t):
            if c != "hoshi":
                return TSUKI.replace("tb-tsuki", "tb-tsuki " + c)
            break
    else:
        c = "hoshi" if "星" in "".join(y["bun"]) else "tsuki"
    # 月か星の下の、宿の灯り。地形は丸窓と同じ（海・湖／町／ほかは山）
    chi = (v.get("kei") or {}).get("k", "")
    tokoro = "machi" if "machi" in chi.split()[:1] or k in ("nozawa",) else "umi" if re.match("umi|mizuumi", chi) else "yama"
    return TSUKI.replace("tb-tsuki", "tb-tsuki " + ("yama-hoshi" if c == "hoshi" else tokoro + "-tsuki"))


def _mon(yz):
    """その町の話のクイズを、ページの終わりに1問だけ。問題は quiz.html と同じもの（yz.build_quiz が先に js/kyou-quiz.json と quiz.html へ書く）。"""
    out = {}
    for m in re.finditer(r'^  \{q:(".*?"),c:(\[.*?\]),a:(\d+),ex:(".*?"),u:"(onsen-[^"]+)",l:', yz.read("quiz.html"), re.M):
        out.setdefault(m[5], [json.loads(m[1]), json.loads(m[2]), int(m[3]), json.loads(m[4])])
    # 同じ町に2問以上あるときは、ページの本文とくり返しにならない問題（quiz.json の machi）を出す
    for it in json.loads(yz.read("_tools/quiz.json"))["items"]:
        if it.get("machi"):
            m = re.search(r'^  \{q:' + re.escape(json.dumps(it["q"], ensure_ascii=False)) + r',c:(\[.*?\]),a:(\d+),', yz.read("quiz.html"), re.M)
            out[it["u"]] = [it["q"], json.loads(m[1]), int(m[2]), it["ex"]]
    return out


def _mon_html(yz, q):
    if not q:
        return ""
    t, c, a, ex = q
    return (f'<section class="tb-s tb-mon"><p class="tb-l">この町から、1問</p><h2>{_ori(yz, e(t))}</h2><p class="kq-oshi">1つ、えらんでください。</p><div class="kq-c">'
            + "".join(f'<button type="button"><span>{_ori(yz, e(x))}</span></button>' for x in c)
            + f'</div><p class="kq-ex" role="status" hidden><b></b>{_ori(yz, e(ex))}<br><a href="/quiz.html">温泉クイズを、もっと</a></p>'
            + f'<script type="application/json" class="tb-mon-q">{json.dumps([t, a], ensure_ascii=False)}</script></section>\n')


KOTAE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kotae.json"), encoding="utf-8"))


def _kasanari(yz, s, slug=""):
    """クイズの解説から、すぐ下の話にも書いてある文を外す（同じ話を2回読ませない。2026-12-27）。quiz.html の解説はそのまま。"""
    m = re.search(r'(<section class="tb-s tb-mon">.*?<b></b>)(.*?)(<br><a href="/quiz.html">.*?</section>)', s, re.S)
    if not m:
        return s
    if KOTAE.get(slug):   # 問題を差しかえたのに、返す一言が前の問題のまま、を止める（2026-12-29 湯河原で起きた）
        toi = json.loads(re.search(r'class="tb-mon-q">(\[.*?\])</script>', m[0], re.S)[1])[0]
        assert toi == KOTAE["_toi"].get(slug), f"{slug}: 町の1問が替わった。_tools/kotae.json の一言を新しい問題に合わせて書き直し、_toi も「{toi}」にする"
    nz = lambda t: re.sub(r"[\s、。・「」『』（）()]", "", html.unescape(re.sub(r"(?s)<(script|style)\b.*?</\1>|<[^>]+>", "", t)))
    j = s.find('>旅のしたく', m.end())
    shita = nz(s[m.end():j])
    bun = [x for x in re.split(r"(?<=。)", re.sub(r"<[^>]+>", "", m[2])) if x.strip()]

    def onaji(x):
        x = nz(x)
        g = [x[i:i + 5] for i in range(len(x) - 4)]
        return any(x[i:i + 11] in shita for i in range(max(1, len(x) - 10))) or (g and sum(z in shita for z in g) / len(g) > .5)
    nokori = [x for x in bun if not onaji(x)]
    if nokori and KOTAE.get(slug):   # 返す一言を書いた町は、いつもそれを出す（2026-12-29）
        return s[:m.start()] + m[1] + _ori(yz, KOTAE[slug]) + m[3] + s[m.end():]
    if len(nokori) == len(bun):
        return s
    # 全部外れたら、どの話につづくかを、その節の名前で案内する
    if not nokori:
        x = nz("".join(bun))
        g = [x[i:i + 5] for i in range(len(x) - 4)]
        fushi = [(sum(z in nz(b) for z in g), re.sub(r"<[^>]+>", "", n).strip()) for n, b in re.findall(r'<p class="tb-l">(.*?)</p>(.*?)(?=<p class="tb-l">|$)', s[m.end():j], re.S)]
        na = max(fushi, key=lambda t: t[0])[1]
        # 正解の言葉が入った短い文があれば、先にそれで答える。無ければ、解説の最初の文を出す（その場で「へえ」が無いと、押したかいが無い。2026-12-27）
        ans = re.search(r'tb-mon-q">\[.*?, (\d+)\]</script>', m[0], re.S)
        erabu = [nz(x) for x in re.findall(r"<button[^>]*>(.*?)</button>", m[0], re.S)]
        seikai = erabu[int(ans[1])] if ans and int(ans[1]) < len(erabu) else ""
        ari = [z for z in (re.sub(r"\s+", "", x) for x in bun) if len(z) <= 44 and len(seikai) > 1 and seikai in nz(z)]
        import difflib
        saki = (ari[:1] or bun[:1])
        shita_b = [nz(x) for x in re.split(r"(?<=。)", re.sub(r"(?s)<(script|style)\b.*?</\1>|<[^>]+>", "", s[m.end():j])) if x.strip()]
        if any(sum(b.size for b in difflib.SequenceMatcher(None, nz(saki[0]), x, autojunk=False).get_matching_blocks() if b.size > 1) > .8 * len(nz(saki[0])) for x in shita_b):   # 同じ文を2回読ませない（2026-12-29）
            saki = []
        # その場で返す一言（_tools/kotae.json。ページの話から、丸写しでない1文を書く。2026-12-29）。つづきの話へは、押して行ける
        hito = KOTAE.get(slug)
        saki = [hito] if hito else saki
        ato = re.sub(r'<p class="tb-l">(?=' + re.escape(na) + ')', '<p class="tb-l" id="tsuzuki">', s[m.end():], count=1)
        if hito and slug in ("aone", "okudogo", "kinosaki"):   # 下の話に、答えより先の中身が無い町は、案内しない（2026-12-29）
            return s[:m.start()] + m[1] + _ori(yz, hito) + m[3] + s[m.end():]
        if hito and slug in ("tsukioka", "yamanaka"):   # 答えの話は「この町の味」にある
            na, ato = "この町の味", s[m.end():].replace('<div class="tb-aji', '<div id="tsuzuki" class="tb-aji', 1)
        return s[:m.start()] + m[1] + _ori(yz, "".join(saki)) + '<br><a class="tsuzuki" href="#tsuzuki">' + _ori(yz, f"下の「{na}」で、つづきを読む") + "</a>" + m[3] + ato
    return s[:m.start()] + m[1] + _ori(yz, "".join(nokori)) + m[3] + s[m.end():]


def _tsugi_html(yz, d, x, y, onaji, ch=None):
    a = _tsugi_a(yz, d, y, _onaji(x, y))
    if ch:
        a += _tsugi_a(yz, d, ch[0], ch[1])
    return f'<section class="tb-s tb-tsugi" id="tsugi"><p class="tb-l">つぎの一湯</p>{a}</section>'


def _tsugi_a(yz, d, y, small):
    k = y["url"][len("onsen-"):-len(".html")]
    p = f"img/kei/s-onsen-{k}.svg"
    h = (d[k].get("kei") or d[k].get("maru") or {}).get("h", "")   # 町のものの絵には、その絵の話を添える（扉の一言が絵と同じ話の所は、扉の一言）
    hito = _ori(yz, e(h)) if h else "".join(f"<span>{e(c)}</span>" for c in d[k]["kotoba"])
    return (f'<a href="{y["url"]}"><img src="{p}" alt="" width="132" height="132" loading="lazy" decoding="async">'
            f'<span><small>{"".join(f'<span class="owx">{e(c)}</span>' for c in small)}</small><b>{e(y["name"])}</b><em>{e(y["pref"])}</em><i{" class=h" if h else ""}>{hito}</i></span></a>')


def _mieru(yz, url, s):
    """「この町から、1問」の答えが、題名やクイズより上の文に出ていないかを見る（2026-12-27。9つの町で、先に答えが見えていた）"""
    m = re.search(r'<section class="tb-s tb-mon">(.*?)</section>', s, re.S)
    if not m:
        return
    nz = lambda t: re.sub(r"[\s、。・「」『』（）()]", "", html.unescape(re.sub(r"<[^>]+>", "", t)))
    a = json.loads(re.search(r'class="tb-mon-q">(.*?)</script>', m[1], re.S)[1])[1]
    kotae = nz(re.findall(r'<button type="button"><span>(.*?)</span></button>', m[1], re.S)[a])
    if re.fullmatch(r"[ぁ-ん]{1,3}", kotae):
        return
    ue = nz(re.search(r"<title>(.*?)</title>", s, re.S)[1] + re.sub(r"(?s)<(script|style)\b.*?</\1>", "", s[s.index('<div class="bread">'):m.start()]))
    assert kotae not in ue, f"{url}: クイズの答え「{kotae}」が、クイズより上に見えている（_tools/quiz.json で machi の問題を替える）"
    # 扉の一言と、問題のすぐ下の見出しに、答えの手がかり（問題文に無い4字以上の同じことば。漢数字と数字は同じとみなす）が無いか（2026-12-29。銀山・玉川・白骨・あわらで見えていた）
    suji = lambda t: t.translate(str.maketrans("一二三四五六七八九", "123456789")).replace("十", "10")
    toi = suji(nz(re.search(r"<h2>(.*?)</h2>", m[1], re.S)[1]))
    shita = re.search(r'<p class="tb-l">[^<]*</p>\s*<h2[^>]*>(.*?)</h2>', s[m.end():], re.S)
    midashi = suji("".join(nz(x) for x in re.findall(r'class="tb-kotoba"[^>]*>(.*?)</(?:p|div)>', s, re.S)) + "/" + (nz(shita[1]) if shita else ""))
    k2 = suji(kotae)
    te = [k2[a:a + 4] for a in range(len(k2) - 3) if k2[a:a + 4] in midashi and k2[a:a + 4] not in toi]
    te += [z for z in re.findall(r"\d+[^\d]", k2) if z in midashi and z not in toi]
    assert not te, f"{url}: クイズの答え「{kotae}」の手がかり「{te[0]}」が、扉の一言か、すぐ下の見出しに見えている"


def kumu(yz):
    d, n = load(yz), 0
    tsugi, mon = _tsugi(yz, d, yz.onsen_entries()), _mon(yz)
    chi = _chigau(yz, yz.onsen_entries(), tsugi)
    # 湯めぐり帳の「つぎの一湯」に使う表（町 → [似た湯, そのわけ, ちがう湯, そのわけ]）
    sl = lambda y: y["url"][len("onsen-"):-len(".html")]
    moto = {x["url"]: x for x in yz.onsen_entries()}
    hyo = {sl({"url": u}): [sl(v[0]), _onaji(moto[u], v[0])] + ([sl(chi[u][0]), chi[u][1]] if u in chi else []) for u, v in tsugi.items()}
    # 丸い絵に合う一言（町のページの終わりと同じ文）
    hyo["_h"] = {k: _ori(yz, e((d[k].get("kei") or d[k].get("maru") or {}).get("h", ""))) or "".join(f"<span>{e(c)}</span>" for c in d[k]["kotoba"]) for k in hyo}
    ym = yz.read("yumeguri.html")
    ym2 = re.sub(r"/\*yz:yut\*/.*?/\*/yz:yut\*/", lambda _: "/*yz:yut*/" + json.dumps(hyo, ensure_ascii=False, separators=(",", ":")) + "/*/yz:yut*/", ym, flags=re.S)
    if ym2 != ym:
        yz.write("yumeguri.html", ym2)
    for x in yz.onsen_entries():
        url, k = x["url"], x["url"][len("onsen-"):-len(".html")]
        s = yz.read(url)
        v = d.get(k)
        if not v or "<!--yz:tabi-->" in s:
            continue
        a = s.index('<div class="bread">')
        z = s.index("</main>") + len("</main>")
        m = re.fullmatch(r'(<div class="bread">.*?</div>)\s*<main class="art-wrap">\s*<div class="art-main art-ue">(.*?)</div>\s*(<aside class="sidebar">.*?</aside>)'
                         r'\s*<div class="art-main">(.*)</div>\s*</main>', s[a:z], re.S)
        assert m, f"{url}: 部品の外枠が、いつもの形でない"
        ue, shita = _buhin(m[2]), _buhin(m[4])
        ko = [m[1]] + ue + [m[3]] + shita
        t = _narabe(yz, x, k, v, ko, len(ue)).replace("<!--mon-->", _mon_html(yz, mon.get(url)).replace("この町から、1問", "この宿から、1問" if url in ("onsen-yachi.html", "onsen-hoshi.html", "onsen-namerikawa.html", "onsen-natsuse.html", "onsen-nakabusa.html") else "この町から、1問"), 1).replace('<div class="tb-pan">', _tsugi_html(yz, d, x, *tsugi[url], chi.get(url)) + '\n<div class="tb-pan">', 1)
        used = sorted(int(i) for i in re.findall(r"<!--tb:(\d+)-->", t))
        assert used == list(range(len(ko))), f"{url}: 置いていない部品か、2回置いた部品がある {set(range(len(ko))) ^ set(used)}"
        s = s[:a] + t + s[z:]
        s = s.replace("</head>", CSS + "</head>", 1)
        _mieru(yz, url, s)
        s = _kasanari(yz, s, url[6:-5])
        yz.write(url, s)
        n += 1
    return n


def _narabe(yz, x, k, v, ko, nue):
    name = x["name"]
    mei = re.sub(r"温泉郷?$", "", name)
    kono = name if "湯" in mei or mei == name or k == "masutomi" else mei + "の湯"   # 増富の湯は、休業中の日帰り施設の名前
    P = lambda i, t=None: f"<!--tb:{i}-->{ko[i] if t is None else t}<!--/tb:{i}-->"
    cls = lambda i, c: re.match(r"(?:<!--[^>]*-->\s*)*<\w+[^>]*\b" + c, ko[i])
    ue = list(range(1, 1 + nue))
    pick = lambda c: [i for i in ue if cls(i, c)]
    h1 = [i for i in ue if re.match(r"<h1", ko[i])]
    loc, fig, hito, lead, chika, matome = (pick(c) for c in ("art-loc", "onsen-fig", "onsen-hito", "art-lead", "chikamichi", "yuzukan-summary"))
    fuda = [i for i in ue if i not in h1 + loc + fig + hito + lead + chika + matome]
    # 本文を、見出しごとのまとまりに分ける
    gun, ato, ima = [], {"visit": [], "iki": [], "faq": [], "nite": [], "ref": []}, None
    for i in range(2 + nue, len(ko)):
        b = ko[i]
        w = ("visit" if cls(i, "yz-visit") else "iki" if cls(i, "yz-iki") else "faq" if cls(i, "faq-section") else "ref" if cls(i, "ref-section")
             else "nite" if cls(i, "yz-sen") or cls(i, "yz-hikaku") or re.match(r"<div style=", b) else None)
        if w:
            ato[w].append(i)
            continue
        h = re.match(r'(?:<!--[^>]*-->\s*)*<h2(?: id="([^"]+)")?', b)
        if h:
            ima = [h[1] or "", []]
            gun.append(ima)
        assert ima, f"{k}: 見出しの前に部品がある"
        ima[1].append(i)
    aruku = [g for g in gun if g[0] == "sugoshi"]
    reki = [g for g in gun if g[0] in v["rekishi"]]
    yu = [g for g in gun if g not in aruku and g not in reki]
    assert len(aruku) == 1 and len(aruku[0][1]) == 3, f"{k}: 過ごし方の形がちがう"
    a_h, a_p, a_src = aruku[0][1]

    # 短い文（行き方、訪問メモ）も、ことばの途中で折れないようにする
    naoshi = lambda h, g: re.sub(rf"(<{g}>)([^<]+)(</{g.split()[0]}>)", lambda m: m[1] + _ori(yz, m[2].replace('<wbr class="m">', "")) + m[3], h)
    kun = yz.gotochi_tag(x["region"])
    o = [f'<!--yz:tabi--><main class="tabi" data-tb="{nue},{len(ko)}">']
    # 扉
    chi = tokoro(re.sub("<[^>]+>", "", ko[loc[0]])).replace("・蘭越町", "ほか")   # 町が2つだと、縦に長くて絵にかかる
    o.append(f'<div class="tb-tobira{" e" if fig else ""}{" yu" if fig else " yu nashi" if k in yz.E_NASHI else ""}{" iro" if v.get("yuiro") else ""}" style="--ji:{len(name)};--yo:{len(_yomi(yz, k))}{_pi(len(_yomi(yz, k)) + len(chi))}">{_yuiro(v, "絵と色はイメージ" in "".join(ko[i] for i in fig)) if fig or k in yz.E_NASHI else ""}<div class="tb-in">{P(h1[0])}<p class="tb-yomi">{e(_yomi(yz, k))}</p><p class="tb-kotoba">'
             + "<br>".join(e(c) for c in v["kotoba"]) + f'</p><p class="tb-chi">{e(chi)}</p>'
             + ("".join(P(i) for i in fig) or ("" if k in yz.E_NASHI else _maru(yz, k, v, x))) + "</div></div>")
    # 気分
    o.append(f'<section class="tb-s tb-kibun"><p class="tb-l">この湯が合うのは</p><h2><span class="tb-n">こんな気分の日に、</span><br><span class="tb-n">{e(kono + ("へ" if kono == name else ""))}。</span></h2>'
             f'<p class="tb-yu"{f""" data-k="{e(v["yu_k"])}" """.rstrip() if v.get("yu_k") else ""}>{_ori(yz, e(v["yu"]))}</p><ul>' + "".join(f"<li>{_orif(r)}</li>" for r in v["kibun"]) + "</ul>"
             f'<div class="tb-kun">{kun}<p>{_orif(v["kun"])}</p></div>' + "".join(P(i) for i in chika)
             + '<p class="yu-iki tb-hayaku" hidden><button type="button" aria-pressed="false">行ってみたい湯に残す</button><span role="status"></span></p></section><!--mon-->')   # この場所に「この町から、1問」が入る（答えは、このあとの文で分かる）
    # 着いたら
    t = v["tsuku"]
    kazu = "".join(f'<div><b>{e(z["n"])}<small>{e(z["t"])}</small></b><span>{_ori(yz, e(z["s"]))}</span></div>' for z in t["kazu"])
    naga = " naga" if any(len(z["n"] + z["t"]) > 4 for z in t["kazu"]) else ""
    # 名前の由来や昔の人の話の町（lab が「昔の話」）は、「歩いたら」を先に、話をあとに置く（どの町も同じ順にならないように。2026-12-29）
    ato_ni = t["lab"] == "昔の話"
    hanashi = (f'<section class="tb-s"><p class="tb-l">{e(t["lab"])}</p><h2>' + "<br>".join(f'<span class="tb-n">{e(c)}</span>' for c in t["midashi"]) + "</h2>"
             + "".join(_dan(yz, b).replace("<p", "<p data-k", 1) if i and i == t.get("k") else _dan(yz, b) for i, b in enumerate(t["bun"]))
             + ((_dan(yz, t["kazu_mae"]) if t.get("kazu_mae") else "") + f'<div class="tb-kazu{naga}">{kazu}</div>' + (f'<p class="tb-kotowari">{e(t["kazu_chu"])}</p>' if t["kazu_chu"] else "") if kazu else "") + "</section>")
    # 歩いたら（過ごし方。文はもとのまま、縦書きの列と、段落の間だけを足す）
    midashi = re.sub(r'(<h2[^>]*>)(.*?)(</h2>)', lambda m: m[1] + "".join(f'<span class="tb-r">{e(c)}</span>' for c in v["aruku"]) + m[3], ko[a_h].replace('<wbr class="m">', ""), flags=re.S)
    assert _hazusu(midashi) == ko[a_h].replace('<wbr class="m">', ""), f"{k}: aruku が過ごし方の見出しとちがう（tabi.json を直す）"
    aru = (f'<section class="tb-s tb-aruku"><p class="tb-l">歩いたら</p>{P(a_h, midashi)}{P(a_p, _ori(yz, _chu(ko[a_p])))}'
             + (f'<div class="tb-mado">{re.sub(r"<small>.*?</small>", "<small>絵はイメージ</small>", _maru(yz, k, v, x))}</div>' if MADO and k in yz.ONSEN_E_IMG else "")   # 線画を先頭に置いた町の、丸窓の絵と一言
             + (f'<div class="tb-aji{" ari" if aji.img(k) else ""}"><p>この町の味</p>{aji.img(k)}<b>{_na(e(v["aji"]["n"])) or _ori(yz, e(v["aji"]["n"]))}</b><p class="tb-ajib">{_ori(yz, _ma(e(v["aji"]["b"])))}</p>{f"""<p class="tb-ajik">{_ori(yz, _ma(e(v["aji"]["k"])))}</p>""" if v["aji"].get("k") else ""}</div>' if v.get("aji", {}).get("b") else "") + "</section>")
    o.append('<div class="tb-hi">' + (aru + hanashi if ato_ni else hanashi + aru) + "</div>")
    # 日が暮れたら
    if v["yoru"]:
        y = v["yoru"]
        pic = ""
        if y["e"] and fig:
            src = re.search(r'<img src="([^"]+)"', ko[fig[0]])[1].replace("img/hero/", "img/hero-sp/")
            cap = re.search(r"<figcaption>(.*?)</figcaption>", ko[fig[0]])[1]
            wh = re.search(r'width="\d+" height="\d+"', ko[fig[0]])[0]
            import akari
            pic = f'<div class="tb-yoru-e"><i class="tb-yoru-g"><img src="{src}" alt="" {wh} loading="lazy" decoding="async">{akari.svg(k)}</i><span>{cap}</span></div>'
        o.append(f'<section class="tb-yoru{" e" if pic else ""}{" asa" if y.get("lab") else ""}"><div class="tb-s"><p class="tb-l">{e(y.get("lab") or "日が暮れたら")}</p><h2>' + "<br>".join(f'<span class="tb-n">{e(c)}</span>' for c in y["midashi"])
                 + f"</h2>{_dan(yz, y['bun'])}</div>{pic or ('' if y.get('lab') else _tsuki(y, k, v))}</section>")
    if _kashi(yz, k):
        o.append(_kashi(yz, k))
    if ato["visit"]:
        o.append('<div class="tb-s tb-visit">' + "".join(P(i, naoshi(ko[i], "p")) for i in ato["visit"]) + "</div>")
    o.append(f'<section class="tb-s tb-fuda"><p class="tb-l">{e(kono)}を、数字で見ると</p>' + "".join(P(i) for i in fuda) + _chui(x) + "</section>")
    o.append('<div class="tb-s tb-shitaku art-main"><p class="tb-l">旅のしたく</p>' + "".join(P(i, naoshi(naoshi(ko[i], "dd"), 'span class="iki-b"')) for i in ato["iki"]) + "</div>")
    # 行き方と宿を見たあとに、残す所（はんこの下にも同じボタンがある。動きは js/yumeguri.js）
    o.append('<div class="tb-s tb-nokosu"><p class="yu-iki" hidden><button type="button" aria-pressed="false">行ってみたい湯に残す</button><span role="status"></span></p></div>')
    # もっと知りたい人へ
    def hiraku(t, sub, naka):
        return (f'<details class="tb-d"><summary><span>{e(t)}' + (f"<small>{e(sub)}</small>" if sub else "") + f'</span></summary><div class="art-main">{naka}</div></details>') if naka else ""
    moji = lambda i: html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h2[^>]*>(.*?)</h2>", ko[i], re.S)[1])).strip()
    def fukudai(g):
        xs = [moji(b[1][0]) for b in g]
        xs = [re.sub("^" + re.escape(name) + "の", "", q) for q in xs]
        xs = [re.sub(r"——.*$", "", q) for q in xs]
        return [q for q in xs if q not in ("泉質データ", "歴史", mei + "の歴史", name + "の歴史")]
    # 「泉質と成分」の下に出す言葉は、湯の話の見出しだけから選ぶ
    yudai = lambda g: next((q for q in fukudai(g) if re.search(r"湯(?!田|平|河|布|の峰)|泉質|硫黄|塩化|金泉|とろり|つるつる|お風呂|共同浴場|pH", q)), "")
    mina = lambda g: "".join(P(i) for b in g for i in b[1])
    q = len(re.findall(r"<summary>", ko[ato["faq"][0]]))
    nite = {}
    for u, t in re.findall(r'href="(onsen-[a-z0-9-]+\.html)"[^>]*>([^<]+)', "".join(ko[i] for i in ato["nite"] if ko[i].startswith("<div style"))):
        nite.setdefault(u, t)
    nite = list(nite.values())
    o.append('<section class="tb-s tb-motto"><p class="tb-l">もっと知りたい人へ</p>'
             + hiraku("短いまとめ", "場所と、お湯のこと", "".join(P(i) for i in loc + hito + lead + matome))
             + hiraku("泉質と成分", yudai(yu) or "表と数字", mina(yu))
             + hiraku(mei + "の歴史" if mei != name else "歴史", next(iter(fukudai(reki)), ""), mina(reki))
             + hiraku("よくある質問", f"{q}つの答え", "".join(P(i, re.sub(r"(<summary>)([^<]{12,})(</summary>)", lambda m: m[1] + yz._midashi_ori(m[2]) + m[3], ko[i])) for i in ato["faq"]))
             + hiraku("似ている湯、近くの湯", "、".join(re.sub("温泉郷?$", "", w) or w for w in nite[:4]), "".join(P(i) for i in ato["nite"]))
             + hiraku("参考・出典", f"{len(re.findall('<a ', ''.join(ko[i] for i in ato['ref'])))}件", "".join(P(i) for i in ato["ref"]) + P(a_src, re.sub(r"<a [^>]*>.*?</a>(?:<br>)?", "", ko[a_src]))) + "</section>")   # 見どころの出典は、上の並びに入っているので日付だけ残す
    o.append(f'<div class="tb-pan">{P(0)}</div><template class="tb-shimau">{P(1 + nue)}</template>{HIRAKU}</main><!--/yz:tabi-->')
    return "\n".join(o)


CHU = re.compile(r"足元に気をつけて|閉まります|入れません|通れません|休みです")


def _chu(p):
    """段落の終わりに続く、休みや通行止めの文を、小さい字の1段にする。"""
    q = re.sub(r'<wbr class="m">|<i class="tb-ma"></i>|</?span[^>]*>', "", p)
    m = re.match(r"\s*<p>([^<]*)</p>\s*$", q)
    if not m:   # リンクなどが入っている段落は、そのまま
        return _ma(p)
    bun = re.findall(r"(?:（[^）]*）|「[^」]*」|[^。（「])+。?", m[1])
    n = len(bun)
    while n > 1 and CHU.search(bun[n - 1]):
        n -= 1
    mae, chu = "".join(bun[:n]), "".join(bun[n:])
    assert mae + chu == m[1], "_chu: 文が変わった"
    return _ma(f"<p>{mae}</p>") if not chu or len(mae) < 30 else _ma(f"<p>{mae}</p>")[:-4] + f'<span class="tb-chu">{chu}</span></p>'


def _ma(p):
    """長い段落のまんなか近くの「。」の後ろに、一息の間を入れる。"""
    t = re.sub(r"<[^>]+>", "", p)
    if len(t) < 90:
        return p
    at = [m.end() for m in re.finditer(r"。(?![」）<])", p)]
    at = [i for i in at if 30 < len(re.sub(r"<[^>]+>", "", p[:i])) < len(t) - 25 and p.count("<span", 0, i) == p.count("</span", 0, i)]
    if not at:
        return p
    i = min(at, key=lambda i: abs(i - len(p) / 2))
    return p[:i] + '<i class="tb-ma"></i>' + p[i:]


def lint(yz):
    d, er = load(yz), []
    for x in yz.onsen_entries():
        k = x["url"][len("onsen-"):-len(".html")]
        v, s = d.get(k), yz.read(x["url"])
        if not v:
            er.append(f"{x['url']}: _tools/tabi.json に短い文が無い")
            continue
        if "<!--yz:tabi-->" not in s:
            er.append(f"{x['url']}: 旅の並びに組まれていない（yz.py build を実行する）")
            continue
        # 根拠にした文が、いまもページにあるか（ページの文を直したら、短い文も見直す）
        t = html.unescape(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", re.sub(r"<(script|style)\b.*?</\1>", "", s[s.index("<title>"):], flags=re.S))))
        moto = json.dumps(json.loads(yz.read("_tools/sugoshi.json"))["tochi"][k], ensure_ascii=False)
        moto = re.sub(r"\s+", "", t + moto + json.dumps(json.loads(yz.read("_tools/iki.json")).get(k, {}), ensure_ascii=False))
        c = v["konkyo"]
        for q in [c["kotoba"], c["yu"], *c["kibun"], *c["tsuku"]] + ([c["yoru"]] if v["yoru"] else []) + ([v["iro"]["moto"]] if v.get("iro") else []) + ([c["yuiro"]] if v.get("yuiro") else []) + ([v["kei"]["moto"]] + ([v["kei"][q] for q in ("mono_moto", "h_moto") if v["kei"].get(q)]) if v.get("kei") else []) + ([v["maru"]["h_moto"]] if v.get("maru") else []):
            if re.sub(r"\s+", "", q) not in moto:
                er.append(f"{x['url']}: tabi.json の根拠の文が、ページに無い「{q[:40]}」。ページを直したなら、短い文も見直す")
    return er
