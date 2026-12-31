#!/usr/bin/env python3
"""ゆずかんの保守ツール。使い方: python3 _tools/yz.py build | lint | all | stats | photo 元の画像 名前

build: 温泉地一覧の静的リンク・件数表記・sitemap.xml を ONSEN 配列と実ファイルから作り直す。
       泉質の解説（_tools/senshitsu.json）と訪問メモ（_tools/visits.json）もここで作り直す。
lint : 公開前の機械検査。エラーが1件でもあれば終了コード1。
"""
import datetime, glob, html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://yuzukan.net/"
REGION_ORDER = ["hokkaido", "tohoku", "kanto", "chubu", "kansai", "kyushu"]
REGION_LABEL = {"hokkaido": "北海道", "tohoku": "東北", "kanto": "関東", "chubu": "中部",
                "kansai": "近畿・四国・中国", "kyushu": "九州"}
NO_INDEX = {"404.html"}
BANNED = ["が治る", "を治す", "治ります", "に効く", "効きます", "効果があります", "効能があります",
          "必ず治", "完全に治る", "完全に治り", "万病"]
DISEASE = ["水虫", "婦人病", "動脈硬化", "皮膚病", "アトピー", "胃腸病", "消化器病", "痛風", "リウマチ"]
HEDGE = ["と言われ", "といわれ", "とされ", "と伝わ", "と伝え", "と記録", "という", "とも", "？", "ではなく", "ではありません", "」"]
OLD_COLORS = ["#3a7a68", "#5a9a88", "#7a9e95", "#edf4f1", "#0d1f17"]
# 出どころは文中に書かず、後半の「参考・出典」にまとめる（2026-12-31 本人「この言い方やめて。テンポ悪い」）。自分のページへの案内は、当てはまらない
DEDOKORO = re.compile(r"[^。\n]*(?:(?:環境省|指針|冊子|通知|計画書|解説文|協会|連盟|観光局|公社|案内|公式サイト|守る会)[^。\n]{0,12}によると、|環境省の(?:「鉱泉分析法指針」|基準|冊子|計画書)(?:では|は|で)、|と(?:説明|紹介|案内)(?:され)?ています(?!か)|(?:環境省|指針|冊子|計画書|協会|連盟|観光局|公社)は、?[^。\n]*(?:説明|紹介|案内|挙げ)[しでて]*います)[^。\n]*")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u26FF\u2705\u274C\u2728]")


def pages():
    os.chdir(ROOT)
    return sorted(glob.glob("*.html") + glob.glob("articles/*.html") + glob.glob("shindan/*.html"))


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        f.write(s)


# 一覧の、地方の中の並び順。都道府県を北から南へ（全国地方公共団体コードの順）。同じ県の中は五十音順。
# 2026-12-23 本人の指示と会議で決めた。画面側（onsen-list.html の LIST_ORDER）も、build がここから書き出す。
PREF_ORDER = ["北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県", "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県",
              "東京都", "神奈川県", "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県", "三重県",
              "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県", "徳島県",
              "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県"]


# 五十音順に並べるための読み（画面には出さない）。温泉地を足したら、ここに読みを足す。無いと build が注意を出す。
YOMI = {
    "kusatsu": "くさつ", "noboribetsu": "のぼりべつ", "yufuin": "ゆふいん", "hakone": "はこね", "arima": "ありま", "beppu": "べっぷ",
    "nyuto": "にゅうとう", "zao": "ざおう", "nagayu": "ながゆ", "ikaho": "いかほ", "atami": "あたみ", "gero": "げろ", "manza": "まんざ",
    "shirahone": "しらほね", "nozawa": "のざわ", "totsukawa": "とつかわ", "toyako": "とうやこ", "jozankei": "じょうざんけい",
    "sounkyo": "そううんきょう", "hanamaki": "はなまき", "iizaka": "いいざか", "nasu": "なす", "kinugawa": "きぬがわ",
    "yugawara": "ゆがわら", "shuzenji": "しゅぜんじ", "okuhida": "おくひだ", "matsunoyama": "まつのやま", "misasa": "みささ",
    "kinosaki": "きのさき", "shirahama": "しらはま", "dogo": "どうご", "kurokawa": "くろかわ", "ibusuki": "いぶすき",
    "kirishima": "きりしま", "ureshino": "うれしの", "unzen": "うんぜん", "jigoku": "じごく", "masutomi": "ますとみ",
    "asahidake": "あさひだけ", "tokachidake": "とかちだけ", "niseko": "にせこ", "shikotsu": "しこつこ", "sukayu": "すかゆ",
    "yachi": "やち", "furofushi": "ふろうふし", "sukawa": "すかわ", "amihara": "あみはり", "namari": "なまり", "natsuse": "なつせ",
    "tamagawa": "たまがわ", "hijiori": "ひじおり", "ginzan": "ぎんざん", "namerikawa": "なめがわ", "semi": "せみ", "naruko": "なるこ",
    "aone": "あおね", "nakanosawa": "なかのさわ", "hinoemata": "ひのえまた", "takayu": "たかゆ", "shima": "しま", "hoshi": "ほうし",
    "oigami": "おいがみ", "shiriaki": "しりやき", "okukinu": "おくきぬ", "nakabusa": "なかぶさ", "shibu": "しぶ", "bessho": "べっしょ",
    "seki": "せき", "sakihana": "さきはな", "yamashiro": "やましろ", "yamanaka": "やまなか", "wakura": "わくら", "unazuki": "うなづき",
    "awara": "あわら", "yunomi": "ゆのみね", "kawayu": "かわゆ", "ryujin": "りゅうじん", "yunotsu": "ゆのつ",
    "nagato-yumoto": "ながとゆもと", "yuda": "ゆだ", "iya": "いや", "okudogo": "おくどうご", "konpira": "こんぴら",
    "hirayama": "ひらやま", "yamaga": "やまが", "yuhira": "ゆのひら", "sujiyu": "すじゆ", "hitoyoshi": "ひとよし",
    "myoken": "みょうけん", "fukiage": "ふきあげ", "obama": "おばま", "takeo": "たけお", "akiu": "あきう", "asamushi": "あさむし",
    "kakeyu": "かけゆ", "sakunami": "さくなみ", "shimobe": "しもべ", "tsukioka": "つきおか", "yudanaka": "ゆだなか",
    "dokusawa": "どくさわ",
}


def list_key(e):
    """一覧の並びの鍵。都道府県の順 → 読みの五十音順（濁点・小さい字は、清音・大きい字と同じ位置に置く）。"""
    import unicodedata
    slug = e["url"][len("onsen-"):-len(".html")]
    y = YOMI.get(slug, e["name"])
    base = "".join(c for c in unicodedata.normalize("NFD", y) if unicodedata.category(c) != "Mn")
    base = base.translate(str.maketrans("ぁぃぅぇぉっゃゅょゎ", "あいうえおつやゆよわ"))
    return (PREF_ORDER.index(e["pref"]), base, y)


def onsen_entries():
    """onsen-list.html の ONSEN 配列を辞書のリストで返す。"""
    s = read("onsen-list.html")
    block = s[s.index("const ONSEN = ["):]
    block = block[:block.index("\n];")]
    out = []
    for line in block.splitlines():
        if "url:'" not in line:
            continue
        d = {k: (re.search(k + r":'((?:[^'\\]|\\.)*)'", line) or [None, ""])[1]
             for k in ("name", "pref", "type", "ph", "temp", "region", "url", "copy")}
        out.append(d)
    return out


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def kire(t):
    """短い文に、折ってよい所の印（<wbr>）を入れる。かなから漢字・カタカナ・数字に変わる所と、開きかっこの前。CSS の word-break:keep-all と組で使う"""
    t = re.sub(r"(?<=[ぁ-ん])(?<![おご])(?<!かくし(?=湯))(?<!にごり(?=湯))(?=[一-龥々ァ-ヴ0-9「])", "<wbr>", esc(t))
    t = re.sub(r"(?<=[一-龥々ァ-ヴー、。])(?=「)", "<wbr>", t)
    # 「氷の／鳥居が」のように、短い「〜の」のすぐ後ろでは折らない
    t = re.sub(r"(?:(?<=<wbr>)|(?<=[、。])|^)([^<、。]{1,3}の)<wbr>(?=[^<「]{1,5}(?:<wbr>|$))", r"\1", t)
    # 閉じかっこの次の「を」「は」などが、行の頭に落ちないようにする（Safari は keep-all でも、ここで折る）
    # 短い「…」は、かっこごと1つにまとめる（Safari は「 の直後でも折ることがある）
    def matome(m):
        t = m.group()
        if t.startswith("「") and len(t.replace("<wbr>", "")) > 14:   # 長い「…」は、初めの部分と終わりだけをまとめる
            hajime, _, ato = t.partition("<wbr>")
            return f'<span style="display:inline-block;white-space:nowrap">{hajime}</span><wbr>{ato}' if ato else t
        return f'<span style="display:inline-block;white-space:nowrap">{t.replace("<wbr>", "")}</span>'
    t = re.sub(r"「[^「」]+」[ぁ-ん]*[、。]?", matome, t)   # 「、」のあとでは折ってよい
    # 「約4,000本」のような数は、コンマの後ろで折らない
    t = re.sub(r"約?(?:<wbr>)?[0-9]{1,3},[0-9]{3}(?:万リットル|本|段|人|m|円|年|個|種)?[ぁ-ん]{0,2}[、。]?", lambda m: '<span style="display:inline-block;white-space:nowrap">' + m[0].replace("<wbr>", "") + "</span>", t)
    return re.sub(r"([、。](?:</span>)?)(?!</|<wbr>|$)", r"\1<wbr>", t).replace("のひとつと", "の<wbr>ひとつと")


def tokyo(slug, d):
    """東京からの時間（iki.json の tokyo=[乗る駅, おりる駅, 時間]）。一覧のしぼりこみに使う。時間は、行き方の文と同じことを確かめる"""
    q = d.get("tokyo")
    if not q:
        return ""
    t = d["densha"] + (d.get("toku") or {}).get("t", "")
    assert q[0] in t and q[2] in t, f"iki.json の {slug}: tokyo の駅か時間が、行き方の文とちがう"
    h, m = re.search(r"(\d+)時間", q[2]), re.search(r"(\d+)分", q[2])
    fun = (int(h[1]) * 60 if h else 0) + (int(m[1]) if m else 0)
    return f' data-m="{fun}" data-e="{esc(q[0].removesuffix("駅"))}から{esc(q[1])}まで、{esc(q[2])}"'


def sync_list_nums(s):
    """一覧の控えの pH と泉温を、湯ふだ（_tools/cards.json）の値にそろえる。手で二重に持つと、ずれるため。"""
    cards = json.loads(read("_tools/cards.json"))
    def line(m):
        t, c = m.group(0), cards.get(m.group(1), {})
        for k in ("ph", "temp"):
            v = c.get(k)
            if v and v != "記載なし":
                t = re.sub(rf"(?<=[,{{]){k}:'(?:[^'\\]|\\.)*'", lambda _: f"{k}:'{v}'", t, count=1)
        return t
    return re.sub(r"^.*url:'onsen-([a-z-]+)\.html'.*$", line, s, flags=re.M)


def build_static_list():
    s = read("onsen-list.html")
    if (t := sync_list_nums(s)) != s:
        write("onsen-list.html", t)
        s = t
    ents = onsen_entries()
    hito = json.loads(read("_tools/shindan.json"))
    unknown = sorted({e["pref"] for e in ents} - set(PREF_ORDER))
    assert not unknown, f"都道府県の名前が正しくない温泉地があります: {unknown}"
    for e in ents:
        if e["url"][len("onsen-"):-len(".html")] not in YOMI:
            print(f'注意  {e["url"]}: 読みが無い（_tools/yz.py の YOMI に足す。無いと一覧の五十音順がずれる）')
    js = "const LIST_ORDER=" + json.dumps([e["url"] for e in sorted(ents, key=list_key)], separators=(",", ":")) + ";\n"
    a, b = "/*yz:preforder*/\n", "/*/yz:preforder*/"
    assert a in s and b in s, "onsen-list.html に都道府県の順の置き場（yz:preforder）がありません"
    s = s[:s.index(a) + len(a)] + js + s[s.index(b):]
    import senshitsu
    ikikata = json.loads(read("_tools/iki.json"))
    keys = json.loads(read("_tools/senshitsu.json"))["items"]
    yomi = json.loads(read("_tools/yomi.json"))
    html, tobu = [], []

    def ken(items):   # 県が2つ以上ある地方は、どこも同じように県へ飛べるようにする（2026-12-30 本人の指摘。前は20か所をこえる地方だけだった）
        ps = list(dict.fromkeys(e["pref"] for e in items))
        return "" if len(ps) < 2 else '<p class="ken-tobu">' + "".join(f'<a href="#k-{PREF_ORDER.index(p)}">{esc(p[:-1])}</a>' for p in ps) + "</p>"
    mj = json.loads(read("_tools/list_mj.json"))   # 一覧だけの短い一言（スマホで2行に収める）
    for r in REGION_ORDER:
        items = sorted((e for e in ents if e["region"] == r), key=list_key)
        if not items:
            continue
        multi = len({e["pref"] for e in items}) > 1   # 県が1つだけの地方（北海道）には、県の見出しを入れない
        rows, last = "", None
        for e in items:
            if multi and e["pref"] != last:
                rows += f'<div class="pref-sub" id="k-{PREF_ORDER.index(e["pref"])}">{esc(e["pref"])}</div>'
            last = e["pref"]
            slug = e["url"][6:-5]
            t = hito["chi"].get(slug, {}).get("t") or hito["hito"][slug]   # 診断と同じ一言
            c = hito["chi"].get(slug, {})
            pic = f'<img class="list-e maru" src="img/kei/s-onsen-{slug}.svg" alt="" loading="lazy" width="76" height="76">'   # 町のもの1つを、どこも同じ描き方で（_tools/mono.py・mono2.py）
            oo = slug in LIST_OO   # 同じ形の行が長く続くので、ところどころ、扉の線画を大きく見せる
            if oo:
                pic = oo_e(slug)
            # 泉質でしぼるときは、解説ページと同じ数え方（表の泉質名に含むものも入れる）
            y = e["type"] + "".join("・" + k["name"] for k in keys if k["name"] not in e["type"] and any(x in senshitsu.onsen_cell(sys.modules[__name__], e["url"]) for x in k["keys"]))
            rows += (f'<a class="list-row ari{" oo" if oo else " e"}" href="{e["url"]}" data-r="{r}" data-y="{esc(y)}" data-k="{c.get("k", "")}" data-s="{yomi["onsen"][slug]} {yomi["ken"][e["pref"]]}"{tokyo(slug, ikikata.get(slug, {}))}>{pic}<span class="list-name">{esc(e["name"])}</span>{list_fuyu(slug, hito)}'
                     f'<span class="list-pref">{esc(e["pref"])}</span><span class="list-type">{esc(mijika(e["type"])).replace("泉質は確認中", "泉質の記載なし").replace("・", "・<wbr>")}</span>'
                     f'<span class="list-arrow">→</span><span class="list-t">{"<br>".join(esc(x) for x in mj[slug]) if slug in mj else kire(t).replace("。<wbr>", "。<br>")}</span></a>')
        tobu.append(f'<a href="#r-{r}">{"<wbr>".join(re.split("(?<=・)", REGION_LABEL[r]))}<small>{len(items)}</small></a>')
        html.append(f'<div class="region-block" id="r-{r}"><div class="region-hd"><img class="region-kun" src="img/gotochi/{r}.webp"'
                    f' alt="" width="72" height="72"><h2 class="region-name">{REGION_LABEL[r]}</h2>'
                    f'<span class="region-count">{len(items)}か所</span></div>{ken(items)}{rows}</div>')
    new = f'<div id="onsenList"><nav class="tobu" aria-label="地方へ飛ぶ">{"".join(tobu)}</nav>' + "".join(html) + "</div><!--/onsenList-->"
    s2, n = re.subn(r'<div id="onsenList">.*?</div><!--/onsenList-->|<div id="onsenList"></div>', lambda m: new, s, count=1, flags=re.S)
    assert n == 1, "onsenList の入れ物が見つかりません"
    # 検索エンジンに、載せている温泉地の並びを伝える
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "温泉地一覧", "numberOfItems": len(ents),
          "itemListElement": [{"@type": "ListItem", "position": i, "name": e["name"], "url": BASE_URL + e["url"]}
                              for i, e in enumerate(sorted(ents, key=list_key), 1)]}
    tag = '<!--yz:itemlist--><script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script><!--/yz:itemlist-->\n"
    s2 = re.sub(r"<!--yz:itemlist-->.*?<!--/yz:itemlist-->\n", "", s2, flags=re.S)
    s2 = s2.replace("</body>", tag + "</body>", 1)
    write("onsen-list.html", s2)
    return len(ents)


def build_counts():
    """温泉地一覧の上に出す掲載数。一覧のデータから数え直す。数が変わったときだけ日付を今日にする。"""
    import datetime
    s = read("onsen-list.html")
    ents = onsen_entries()
    total, prefs = len(ents), len({e["pref"] for e in ents})
    assert sum(1 for e in ents if e["region"] in REGION_ORDER) == total, "地方の分からない温泉地があります"
    m = re.search(r"<!-- yz:counts -->(.*?)<!-- /yz:counts -->", s, re.S)
    assert m, "onsen-list.html に掲載数の置き場（yz:counts）がありません"
    hi = re.search(r"<!-- yz:counts-hi -->(.*?)<!-- /yz:counts-hi -->", s, re.S)   # 数えた日は、一覧の終わりに置く
    old = re.search(r"<b>(\d+)</b>.*?<b>(\d+)</b>.*?(\d+年\d+月\d+日)", m.group(1) + re.sub("<[^>]+>", "", hi.group(1)), re.S)
    if old and (int(old.group(1)), int(old.group(2))) == (total, prefs):
        day = old.group(3)
    else:
        d = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
        day = f"{d.year}年{d.month}月{d.day}日"
    block = (f'<ul class="list-counts"><li><b>{total}</b><span>温泉地</span></li>'
             f'<li><b>{prefs}</b><span>都道府県</span></li></ul>')
    s = s[:hi.start(1)] + f"数は、{day}の時点です。" + s[hi.end(1):]
    write("onsen-list.html", s[:m.start(1)] + block + s[m.end(1):])
    return total, prefs


def sync_counts(total):
    pats = [(r"全国\d+(の?温泉地)", rf"全国{total}\1"), (r"全国\d+(ヶ所|か所|件)", rf"全国{total}\1"),
            (r"\d+(か所の温泉地)", rf"{total}\1"), (r"（\d+か所）", f"（{total}か所）")]
    for p in ("index.html", "onsen-list.html"):
        s = read(p)
        t = s
        head_end = t.index("</head>") if p == "index.html" else len(t)
        for a, b in pats:
            t = re.sub(a, b, t[:head_end]) + t[head_end:] if p == "index.html" else re.sub(a, b, t)
        if p == "index.html":
            t = re.sub(r"（\d+か所）", f"（{total}か所）", t)
        if t != s:
            write(p, t)


def build_top_links():
    """トップの地図に出す地方ごとの掲載数と、泉質の解説への入口を作る。数と名前を手で書かないため。"""
    s = read("index.html")
    lab = dict(re.findall(r"(\w+):'([^']+)'", re.search(r"const REGION_LABEL=\{(.*?)\}", read("onsen-list.html")).group(1)))
    order = re.findall(r"'(\w+)'", re.search(r"const REGION_ORDER=\[(.*?)\]", read("onsen-list.html")).group(1))
    cnt = {}
    for e in onsen_entries():
        cnt[e["region"]] = cnt.get(e["region"], 0) + 1
    js = "const JREG={" + ",".join("%s:{n:%s,c:%d}" % (k, json.dumps(lab[k], ensure_ascii=False), cnt.get(k, 0)) for k in order) + "};\n"
    a, b = "/*yz:regions*/\n", "/*/yz:regions*/"
    i, j = s.index(a) + len(a), s.index(b)
    s = s[:i] + js + s[j:]
    items = json.loads(read("_tools/senshitsu.json"))["items"]
    html = '<div class="types-nav">' + "".join(f'<a href="articles/{it["slug"]}.html">{esc(it["name"])}</a>' for it in items) + "</div>"
    a, b = "<!--yz:senlinks-->", "<!--/yz:senlinks-->"
    if a in s:   # トップの「10の泉質の解説」は 2026-12-27 に外した（「泉質一覧」から行ける）
        i, j = s.index(a) + len(a), s.index(b); s = s[:i] + html + s[j:]
    write("index.html", s)
    return len(order), len(items)


QUIZ_PAGE = "quiz.html"   # クイズの置き場所（2026-12-23 にトップから移した。トップには今日の1問の入口だけ）


def build_trivia():
    """トップの「今日の温泉豆知識」を _tools/mame.json から作る。どれも、リンク先のページに出典つきで書いてあることだけ。
    kakunin の文がページに無ければ止める（ページを直したときに、古い話が残らないように）。"""
    uniq = []
    for it in json.loads(read("_tools/mame.json"))["items"]:
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", read(it["u"]), flags=re.S)
        assert re.sub(r"\s+", "", it["kakunin"]) in re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", t)), f"mame.json: {it['u']} に、確かめの文が無い → {it['kakunin']}"
        uniq.append((it["t"], it["u"], it["l"]))
    J = lambda v: json.dumps(v, ensure_ascii=False)
    js = "const TRIVIA=[\n" + "".join("  {t:%s,u:%s,l:%s},\n" % (J(t), J(u), J(l)) for t, u, l in uniq) + "];\n"
    s = read("index.html")
    a, b = "/*yz:trivia*/\n", "/*/yz:trivia*/"
    i, j = s.index(a) + len(a), s.index(b)
    write("index.html", s[:i] + js + s[j:])
    return len(uniq)


def ittou_order(items):
    """同じ地方が続かないように並べる。残りの多い地方から順に取り、直前と同じ地方は避ける。"""
    left, out = list(items), []
    while left:
        cnt = {}
        for e in left:
            cnt[e["region"]] = cnt.get(e["region"], 0) + 1
        prev = out[-1]["region"] if out else None
        cand = [r for r in cnt if r != prev] or list(cnt)
        r = max(cand, key=lambda x: cnt[x])
        e = next(x for x in left if x["region"] == r)
        left.remove(e)
        out.append(e)
    return out


def build_ittou():
    """トップの「今日の一湯」を _tools/ittou.json（公式ページで確かめた一言）から作る。日付から決まる。"""
    ents = {e["url"]: e for e in onsen_entries()}
    rows = []
    for it in json.loads(read("_tools/ittou.json"))["items"]:
        assert it["url"] in ents, f"ittou.json に、一覧に無いページがある: {it['url']}"
        assert it["src_url"].startswith("https://"), f"ittou.json に出典が無い: {it['url']}"
        bad = [w for w in DISEASE + SCRIPT_WATCH + ["美肌", "効く", "効能"] if w in it["line"]]
        assert not bad and len(it["line"]) <= 34, f"ittou.json の一言を直す: {it['line']} {bad}"
        e = ents[it["url"]]
        rows.append({"n": e["name"], "p": e["pref"], "l": it["line"], "s": it["src"], "u": it["url"], "region": e["region"]})
        if os.path.exists(os.path.join(ROOT, "img", "hero-sp", it["url"][:-5] + ".webp")) and it["url"][6:-5] not in E_NASHI:
            rows[-1]["e"] = 1   # その土地の絵がある日は、札の上に出す
    rows = ittou_order(rows)
    js = "const ITTOU=[\n" + "".join("  " + json.dumps({k: v for k, v in r.items() if k != "region"}, ensure_ascii=False) + ",\n" for r in rows) + "];\n"
    s = read("index.html")
    a, b = "/*yz:ittou*/\n", "/*/yz:ittou*/"
    i, j = s.index(a) + len(a), s.index(b)
    write("index.html", s[:i] + js + s[j:])
    return len(rows)


def build_quiz():
    """クイズのページ（quiz.html）の問題を、元データ（_tools/quiz.json）から作る。
    地理（どの都道府県か）の問題は作らない（2026-12-25 本人指示）。
    問題は、サイトのページに出典つきで書いてある内容だけ。kakunin の文が、そのページに実際にあるかを照合する。
    答えのあとに、そのページへ1本つなぐ。
    トップには、今日の1問を入れる。その場で答えられて、続きはクイズのページ（#tsuzuki で2問目から）。"""
    items = json.loads(read("_tools/quiz.json"))["items"]
    honbun = {}
    tabi = json.loads(read("_tools/tabi.json"))
    def moji(u):
        if u not in honbun:
            t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", read(u), flags=re.S)
            honbun[u] = re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", t))
            v = tabi.get(u[6:-5]) if u.startswith("onsen-") else None   # 「着いたら」などの文は、このあとの組み立てで入る
            if v:
                fu = lambda x: x if isinstance(x, str) else "".join(map(fu, x)) if isinstance(x, list) else "".join(fu(y) for z, y in x.items() if z not in ("konkyo", "moto", "h_moto", "mono_moto", "mae")) if isinstance(x, dict) else ""
                honbun[u] += re.sub(r"\s+", "", fu(v))
        return honbun[u]
    groups = {}
    for n, it in enumerate(items):
        where = f"quiz.json の {n + 1}問目「{it['q']}」"
        assert os.path.exists(os.path.join(ROOT, it["u"])), f"{where}: ページが無い {it['u']}"
        assert 2 <= len(it["ng"]) <= 3 and it["ok"] not in it["ng"] and len(set(it["ng"])) == len(it["ng"]), f"{where}: 選択肢を見直す"
        assert it["kakunin"], f"{where}: kakunin が空"
        for k in it["kakunin"]:
            assert re.sub(r"\s+", "", k) in moji(it["u"]), f"{where}: ページ {it['u']} に、確かめの文が無い → {k}"
        assert "都道府県" not in it["q"], f"{where}: 地理の問題は作らない"
        groups.setdefault(it["g"], []).append(it)
    # 種類ごとの問題を、全体に同じ間隔で散らす（同じ種類が続かず、旅の話が2〜3問に1度は出る）。同じ間隔なら温泉地の話を先に
    narabi = sorted(((i + .5) / len(g), k != "温泉地", k, i) for k, g in groups.items() for i in range(len(g)))
    out = []
    for n, (_, _, k, i) in enumerate(narabi):
        it = groups[k][i]
        c = list(it["ng"])
        a = n % (len(c) + 1)
        c.insert(a, it["ok"])
        out.append({"q": it["q"], "c": c, "a": a, "ex": it["ex"], "u": it["u"], "l": it["l"], "kyou": bool(it.get("kyou"))})
    # 今日の1問（トップの入口と、クイズのページの1問目）は、旅の話と意外な答えの問題からだけ選ぶ。作法や決まりの確かめは「つづけて、もう1問」で出る
    kyou = [i for i, q in enumerate(out) if q["kyou"]]
    J = lambda v: json.dumps(v, ensure_ascii=False)
    js = "const QUIZ_KYOU=" + J(kyou) + ";\nconst QUIZ=[\n" + "".join(
        "  {q:%s,c:%s,a:%d,ex:%s,u:%s,l:%s},\n" % (J(q["q"]), J(q["c"]), q["a"], J(q["ex"]), J(q["u"]), J(q["l"])) for q in out) + "];\n"
    s = read(QUIZ_PAGE)
    a, b = "/*yz:quiz*/\n", "/*/yz:quiz*/"
    i, j = s.index(a) + len(a), s.index(b)
    write(QUIZ_PAGE, s[:i] + js + s[j:])
    # トップには問題文だけを書いておき、選ぶ言葉と答えは js/kyou-quiz.json から読む（その場で答えられる）。並びはクイズのページと同じにする
    kj = J([{k: out[i][k] for k in ("q", "c", "a", "ex", "u", "l")} for i in kyou]) + "\n"
    if not os.path.exists(os.path.join(ROOT, "js/kyou-quiz.json")) or read("js/kyou-quiz.json") != kj:
        write("js/kyou-quiz.json", kj)
    s = read("index.html")
    a, b = "/*yz:quizq*/\n", "/*/yz:quizq*/"
    i, j = s.index(a) + len(a), s.index(b)
    write("index.html", s[:i] + "const QUIZ_Q=" + J([out[i]["q"] for i in kyou]) + ";\n" + s[j:])
    return len(out)


def webp_info(path):
    """WebP の (幅, 高さ, 透明を持つか) を返す。読めなければ None。"""
    b = open(path, "rb").read(64)
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        return None
    k = b[12:16]
    if k == b"VP8X":
        return (1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little"), bool(b[20] & 0x10))
    if k == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        return (1 + (n & 0x3FFF), 1 + ((n >> 14) & 0x3FFF), bool((n >> 28) & 1))
    if k == b"VP8 ":
        return (int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF, False)
    return None


def hero_name(page):
    """題名の絵のファイル名（拡張子なし）。診断のタイプ別ページは shindan-キー。"""
    base = os.path.basename(page)[:-5]
    return "shindan-" + base if page.startswith("shindan/") else base


# 診断のタイプ別ページは、専用の絵（img/hero/shindan-キー.webp）が無ければ、対応する泉質の絵を使う。
SHINDAN_HERO = {
    "sulfur": "iou-sen", "alkali": "tanjun-onsen", "simple": "tanjun-onsen", "bicarb": "tansansuisoen-sen",
    "chloride": "enkabutsu-sen", "acid": "sansei-sen", "iron": "gantetsu-sen", "co2": "nisankatanso-sen",
    "sulfate": "ryusanen-sen",
}


# 選ぶ記事の題名の下に置く、町の絵（絵のファイル, 添える名前）。その記事に載せている町だけ
KIJI_E = {"articles/fuyu-onsen.html": ("onsen-ginzan", "銀山温泉"), "articles/nigoriyu.html": ("onsen-shirahone", "白骨温泉"),
          "articles/tokyo-2jikan.html": ("onsen-iizaka", "飯坂温泉"), "articles/hitori-onsen.html": ("onsen-shima", "四万温泉")}


def kiji_e(page):
    """選ぶ記事の題名の下に置く絵。_tools/atsume.json の記事は、hero に書いた町"""
    import atsume
    a = {f"articles/{it['slug']}.html": (f"onsen-{it['hero']}", next(o["name"] for o in onsen_entries() if o["url"] == f"onsen-{it['hero']}.html")) for it in atsume.load(sys.modules[__name__])}
    return {**KIJI_E, **a}.get(page)


def hero_file(page):
    """そのページの題名に入れる絵（ROOT からの相対パス）。無ければ None。"""
    names = [hero_name(page)]
    if kiji_e(page):
        names.append(kiji_e(page)[0])
    if page.startswith("shindan/"):
        names.append(SHINDAN_HERO.get(os.path.basename(page)[:-5], ""))
    for nm in names:
        if nm and os.path.exists(os.path.join(ROOT, "img", "hero", nm + ".webp")):
            return f"img/hero/{nm}.webp"
    return None


def sp_srcset(pre, rel):
    """スマホ用の小さい絵（img/hero-sp/ 幅780）があれば、スマホではそちらを使う。sizes の260pxは、3倍の画面で幅780になる数"""
    sp = rel.replace("img/hero/", "img/hero-sp/")
    info = webp_info(os.path.join(ROOT, rel))
    if not info or not os.path.exists(os.path.join(ROOT, sp)):
        return ""
    return f' srcset="{pre}{sp} 780w, {pre}{rel} {info[0]}w" sizes="(max-width:600px) 260px, 700px"'


def build_hero_figs():
    """題名の帯（art-hero）のあるページに、img/hero/名前.webp があれば題名の下へ入れる。無ければ外す。
    診断のタイプ別ページは、専用の絵が無ければ対応する泉質の絵（SHINDAN_HERO）。"""
    n = 0
    for p in pages():
        s = read(p)
        if '<section class="art-hero">' not in s:
            continue
        s2 = re.sub(r"\n  <!--yz:herofig-->.*?<!--/yz:herofig-->", "", s, flags=re.S)
        rel = hero_file(p)
        if rel:
            info = webp_info(os.path.join(ROOT, rel))
            wh = f' width="{info[0]}" height="{info[1]}"' if info else ""
            pre = "../" * p.count("/")
            cap = (kiji_e(p) or ("", ""))[1] or ("左が草津、右が万座" if "kusatsu-manza" in p else "")
            mc = next((o["url"] for o in onsen_entries() if o["name"] == cap), "")   # 絵の町のページへ行けるように
            cap = f'<a href="{pre}{mc}">{cap}</a>' if mc else cap
            fig = (f'\n  <!--yz:herofig--><figure class="art-hero-fig"><img src="{pre}{rel}"{sp_srcset(pre, rel)} fetchpriority="high" alt=""{wh}'
                   f' decoding="async" style="max-width:100%;height:auto">{f"<figcaption>{cap}<br>絵はイメージ</figcaption>" if cap else ""}</figure><!--/yz:herofig-->')
            i = s2.index('<section class="art-hero">')
            j = s2.index("</section>", i)
            s2 = s2[:j].rstrip("\n") + fig + "\n" + s2[j:]
            n += 1
        if s2 != s:
            write(p, s2)
    return n


# 温泉地ページの絵（img/hero/onsen-名前.webp）。何を描いた絵かを書く。絵の下に小さく出る
# 扉に絵を出さない町（2026-12-27。道具で描いた線画のうち、何の絵か伝わりにくいもの）。絵は img/hero/ に残してある。ここから名前を外して build すれば戻る
E_NASHI = set()
# 100か所とも、実景の写しではない絵。絵の下に必ず「絵はイメージ」と出す（2026-12-29 に全部そろえた）
# 温泉地一覧の「いまは冬休み」の印（2027-01-01。本人「印」）。その月だけ、画面の側で出す。月は shindan.json の fuyu（無い町は、ここに書いた月）。言葉の根拠は、その町のページ
LIST_FUYU = {"sukawa": ("いまは冬休み", "休業", None), "namerikawa": ("いまは冬休み", "休業", None), "nakabusa": ("いまは道が閉鎖中", "閉鎖", None),
             "tamagawa": ("いまは一部が冬休み", "新玉川温泉は冬も営業", [12, 1, 2, 3, 4])}


def list_fuyu(slug, hito):
    if slug not in LIST_FUYU:
        return ""
    t, konkyo, tsuki = LIST_FUYU[slug]
    tsuki = tsuki or hito["fuyu"][slug]
    assert konkyo in re.sub(r"<[^>]+>", "", read(f"onsen-{slug}.html")), f"{slug}: 冬の印の根拠「{konkyo}」がページに無い"
    return f'<span class="list-fuyu" data-m="{",".join(map(str, tsuki))}" hidden><span>{t}</span></span>'


LIST_OO = {"jozankei", "toyako", "hanamaki", "ginzan", "iizaka", "kinugawa", "kusatsu", "hakone", "wakura", "kakeyu", "yudanaka", "atami", "kinosaki", "nagato-yumoto", "kurokawa", "hitoyoshi", "ibusuki"}   # 一覧で、丸い絵のかわりに扉の線画を大きく見せる町（2026-12-28）


def oo_e(slug, ne=""):
    w, h = webp_info(os.path.join(ROOT, f"img/hero-sp/onsen-{slug}.webp"))[:2]
    return f'<span class="oo-e"><img src="{ne}img/hero-sp/onsen-{slug}.webp" alt="" width="{w}" height="{h}" loading="lazy" decoding="async"><small>絵はイメージ</small></span>'


ONSEN_E = {
    "kusatsu": "湯畑",
    "beppu": "湯けむり",
    "hakone": "大涌谷",
    "ginzan": "川ぞいの宿",
    "dogo": "道後温泉本館",
    "kinosaki": "川と柳",
    "yufuin": "金鱗湖",
    "arima": "天神泉源",
    "ikaho": "石段",
    "noboribetsu": "地獄谷",
    "gero": "噴泉池",
    "kurokawa": "湯あかり",
    "zao": "樹氷",
    "nyuto": "茅ぶきの宿",
    "furofushi": "海辺の露天風呂",
    "unazuki": "トロッコの橋",
    "yunomi": "つぼ湯",
    "yamanaka": "こおろぎ橋",
    "nozawa": "大湯",
    "shima": "橋と古い宿",
    "shirahama": "崎の湯",
    "kawayu": "仙人風呂",
    "shuzenji": "竹林の小径",
    "misasa": "河原風呂と三朝橋",
    "unzen": "雲仙地獄",
    "bessho": "安楽寺の八角三重塔",
    "tamagawa": "大噴",
    "sukayu": "ヒバ千人風呂",
    "nasu": "鹿の湯",
    "obama": "海辺の足湯",
    "ibusuki": "砂むし",
    "takeo": "楼門",
    "iya": "かずら橋",
    "yuhira": "石畳の坂",
    "hoshi": "雪の日の宿",
    "naruko": "こけし",
} | (ONSEN_E_IMG := {   # 線画の道具で描いた、イメージの絵（実景の写しではない）。絵の下に「絵はイメージ」と出す
    "wakura": "シラサギの言い伝え",
    "nagayu": "川べりの湯と、飲む湯",
    "atami": "お城へ運ぶ湯の樽",
    "manza": "山の上の白い湯",
    "shirahone": "白船の言い伝え",
    "totsukawa": "湖のおしどり",
    "toyako": "湖と、島と、花火",
    "jozankei": "湯を出すかっぱ",
    "sounkyo": "河原の氷の鳥居",
    "hanamaki": "雪の夜のランタン",
    "iizaka": "電車と共同浴場の町",
    "kinugawa": "渓谷を下る舟",
    "yugawara": "湯河原梅林",
    "okuhida": "囲炉裏の火",
    "matsunoyama": "雪の里の、海の湯",
    "kirishima": "蒸したての卵と、とうもろこし",
    "ureshino": "とろける温泉湯どうふ",
    "jigoku": "一心行の大桜",
    "masutomi": "本谷川の渓谷",
    "asahidake": "山をのぞむ、秋の湯",
    "tokachidake": "山をながめる露天",
    "niseko": "森を映す沼",
    "shikotsu": "湖のそばの鉄の橋",
    "yachi": "足もとから湧く湯",
    "sukawa": "雲海と、原の花",
    "amihara": "山の露天風呂",
    "namari": "深い岩の湯",
    "natsuse": "渓谷のつり橋",
    "hijiori": "軒先にならぶ朝市",
    "namerikawa": "山奥の一軒宿",
    "semi": "岩かげの湯けむり",
    "aone": "雪の灯ろう",
    "nakanosawa": "窓辺のこけし",
    "hinoemata": "村の歌舞伎の舞台",
    "takayu": "石段の上の薬師堂",
    "oigami": "吹割の滝",
    "shiriaki": "川の湯",
    "okukinu": "雪の森と、山の宿",
    "nakabusa": "地面の熱で蒸す",
    "shibu": "湯の鍵と石畳の道",
    "seki": "不動滝",
    "sakihana": "川の上の床",
    "yamashiro": "あいうえおの石段",
    
    "awara": "色ガラスの足湯",
    "ryujin": "丸木の吊り橋",
    "yunotsu": "湯けむりの古い港",
    "nagato-yumoto": "蛍を待つ川べり",
    "yuda": "足をひたす白い狐",
    "okudogo": "川沿いの広い露天",
    "konpira": "参道の長い石段",
    "hirayama": "鳥の声がする朝の窓",
    "yamaga": "灯籠と芝居小屋の町",
    "sujiyu": "落ちてくる打たせ湯",
    "hitoyoshi": "冬の川のこたつ舟",
    "myoken": "明治の木の駅",
    "fukiage": "浜に上がるウミガメ",
    "akiu": "秋保大滝",
    "asamushi": "足湯と、夕日の島",
    "kakeyu": "湯を教える鹿",
    "sakunami": "階段の先の岩風呂",
    "shimobe": "川をながめるほうとう",
    "tsukioka": "和傘のあかりと足湯",
    "yudanaka": "湯に入るサル",
    "dokusawa": "万治の石仏",
})


# 季節の景色を扉にした町は、いつ見られるかを絵の下に添える（ページに出典つきで時期が書いてあるものだけ。2026-12-29）。絵の説明のかわりに出す（足すと3行になり、診断の結果で絵にかかる）
E_TOKI = {"yugawara": "湯河原梅林の梅まつりは、2月から3月。", "toyako": "湖の花火は、4月末から10月末。", "kurokawa": "湯あかりがともるのは、冬です。",
          "nagato-yumoto": "川べりにホタルが舞うのは、初夏。", "sounkyo": "氷瀑まつりは、1月下旬から。", "yamaga": "灯籠まつりは、8月。",
          "niseko": "この沼へ行けるのは、春から秋。", "sakihana": "川の上の床は、4月から10月。", "asahidake": "紅葉は、9月中旬から。",
          "hijiori": "軒先の朝市は、4月から11月。"}


def build_onsen_figs():
    """温泉地ページに img/hero/onsen-名前.webp があれば、題名と所在地のすぐ下へ入れる。無ければ外す。湯ふだを組んだあとに動かす。"""
    n = 0
    iro_ari = {k for k, v in json.loads(read("_tools/tabi.json")).items() if isinstance(v, dict) and v.get("yuiro")}   # 湯の色が出る町（「絵はイメージ」と「色はイメージ」を1つにまとめる）
    for p in pages():
        if not re.fullmatch(r"onsen-(?!list)[a-z0-9-]+\.html", p):
            continue
        s = read(p)
        s2 = re.sub(r"    <!--yz:onsenfig-->.*?<!--/yz:onsenfig-->\n", "", s, flags=re.S)
        key = p[6:-5]
        rel = f"img/hero/onsen-{key}.webp"
        if os.path.exists(os.path.join(ROOT, rel)) and key not in E_NASHI:
            what = ONSEN_E[key]
            w, h = webp_info(os.path.join(ROOT, rel))[:2]
            fig = (f'    <!--yz:onsenfig--><figure class="onsen-fig"><img src="{rel}"{sp_srcset("", rel)} alt="{what}の絵" width="{w}" height="{h}" decoding="async">'
                   f'<figcaption>{E_TOKI.get(key, what)}{"<small>絵と色はイメージ</small>" if key in iro_ari else "<small>絵はイメージ</small>"}</figcaption></figure><!--/yz:onsenfig-->\n')
            m = re.search(r'    <p class="art-loc">.*?</p>\n', s2)
            s2 = s2[:m.end()] + fig + s2[m.end():]
            n += 1
        if s2 != s:
            write(p, s2)
    return n


# 題名の中で、折り返してよい位置（<wbr>）。読点やかっこの無い長い言葉だけ、ここに足す。
# 左が元の文字、右が <wbr> を入れた形。この位置と、読点・句点の後ろ、開きかっこの前が、まとまりの区切りになる（phrase_title）。
TITLE_BREAKS = [
    ("着崩れない浴衣の着方、", "着崩れない<wbr>浴衣の着方、"),
    ("薄いという意味ではありません。", "薄いという<wbr>意味ではありません。"),
    ("とろける系センシティブ派", "とろける系<wbr>センシティブ派"),
    ("アルカリ性単純温泉タイプ", "アルカリ性<wbr>単純温泉タイプ"),
    ("ラドンの量で決まります。", "ラドンの量で<wbr>決まります。"),
    ("あのにおいの正体は、", "あのにおいの<wbr>正体は、"),
    ("三つの旧名を持つ湯。", "三つの旧名を<wbr>持つ湯。"),
    ("意味ではありません。", "意味では<wbr>ありません。"),
    ("小さな泡がつく湯。", "小さな泡が<wbr>つく湯。"),
    ("湯の良さがわかる、", "湯の良さが<wbr>わかる、"),
    ("刺激が好きなツウ派", "刺激が好きな<wbr>ツウ派"),
    ("泉タイプ", "泉<wbr>タイプ"),
    ("」って、", "」<wbr>って、"),
]
PH_OPEN, PH_CLOSE = '<b class="ph">', "</b>"
TITLE_H1 = re.compile(r'(<h1 class="art-hero-title">)(.*?)(</h1>)', re.S)


def _is_sep(tag):
    return tag.startswith("<br") or tag.startswith("<wbr")


def phrase_title(h):
    """題名を、言葉のまとまり（<b class="ph">）に分ける。折り返すのは、まとまりの間だけ。
    Safari は word-break:keep-all でも、開きかっこの直後や句点の直前で折ることがある。
    ブラウザの禁則に任せず、まとまりを inline-block にして、どのブラウザでも同じ位置で折れるようにする。
    区切り: <br>・<wbr>、読点と句点（、。？！）の後ろ、開きかっこ（「）の前。"""
    items = []
    for t in re.split(r"(<[^>]+>)", h):
        if not t:
            continue
        if t.startswith("<"):
            items.append(("t", t))
        else:
            items.extend(("c", ch) for ch in t)
    text = [i for i, (k, _) in enumerate(items) if k == "c"]
    cuts = set()
    for n, i in enumerate(text):
        ch = items[i][1]
        nxt = items[text[n + 1]][1] if n + 1 < len(text) else None
        prv = items[text[n - 1]][1] if n else None
        if ch in "、。？！" and nxt and nxt not in "、。」）？！":
            j = i + 1
            while j < len(items) and items[j][0] == "t" and items[j][1].startswith("</"):
                j += 1
            cuts.add(j)
        if ch == "「" and prv and prv not in "「（":
            j = i
            while j > 0 and items[j - 1][0] == "t" and not items[j - 1][1].startswith("</") and not _is_sep(items[j - 1][1]):
                j -= 1
            cuts.add(j)
    segs, cur = [], []
    for i, it in enumerate(items):
        if i in cuts and cur:
            segs.append(cur)
            cur = []
        if it[0] == "t" and _is_sep(it[1]):
            if cur:
                segs.append(cur)
                cur = []
            segs.append([it])
        else:
            cur.append(it)
    if cur:
        segs.append(cur)
    out, prev_phrase = [], False
    for seg in segs:
        if len(seg) == 1 and seg[0][0] == "t" and _is_sep(seg[0][1]):
            out.append(seg[0][1])
            prev_phrase = False
            continue
        a = 0
        while a < len(seg) and seg[a][0] == "t":
            a += 1
        b = len(seg)
        while b > a and seg[b - 1][0] == "t":
            b -= 1
        lead, core, trail = seg[:a], seg[a:b], seg[b:]
        if not core:
            out.extend(v for _, v in seg)
            continue
        if prev_phrase:
            out.append("<wbr>")
        out.extend(v for _, v in lead)
        depth, balanced = 0, True
        for k, v in core:
            if k == "t":
                depth += -1 if v.startswith("</") else 1
                if depth < 0:
                    balanced = False
        if balanced and depth == 0:
            out.append(PH_OPEN + "".join(v for _, v in core) + PH_CLOSE)
        else:  # まとまりが要素をまたぐとき。文字の連なりごとに包む
            run = ""
            for k, v in core:
                if k == "c":
                    run += v
                else:
                    if run:
                        out.append(PH_OPEN + run + PH_CLOSE)
                        run = ""
                    out.append(v)
            if run:
                out.append(PH_OPEN + run + PH_CLOSE)
        out.extend(v for _, v in trail)
        prev_phrase = True
    return "".join(out)


def build_title_breaks():
    """題名の帯の h1 を、言葉のまとまりに分ける。毎回、まとまりの印と <wbr> を外してから作り直す。
    くらべる記事は「AとBの違い」の「と」の後ろにも区切りを入れる。"""
    n = 0
    for p in pages():
        s = read(p)
        m = TITLE_H1.search(s)
        if not m:
            continue
        h = m.group(2).replace(PH_OPEN, "").replace(PH_CLOSE, "").replace("<wbr>", "")
        for a, b in TITLE_BREAKS:
            if a != b and a in h:
                h = h.replace(a, b)
        if p.endswith("-chigai.html"):
            h = re.sub(r"^([^<]+?温泉)と(?!<wbr>)", r"\1と<wbr>", h)
        h = phrase_title(h)
        if h != m.group(2):
            write(p, s[:m.start(2)] + h + s[m.end(2):])
            n += 1
    return n


GOTOCHI_IMG = re.compile(r'(<div class="yuzukan-char">\s*)<img[^>]*>')


def gotochi_tag(region):
    """温泉地ページの要約の箱に置く、地方ごとのゆずかんくん。"""
    return (f'<img loading="lazy" src="img/gotochi/{region}.webp" alt="{REGION_LABEL[region]}のゆずかんくん"'
            f' width="88" height="88" style="mix-blend-mode:multiply;">')


def build_gotochi():
    """温泉地ページの「ここだけ読んでもわかるよ！」の絵を、その地方のゆずかんくんにする。"""
    n = 0
    for e in onsen_entries():
        s = read(e["url"])
        s2, k = GOTOCHI_IMG.subn(lambda m: m.group(1) + gotochi_tag(e["region"]), s, count=1)
        if k:
            n += 1
            if s2 != s:
                write(e["url"], s2)
    return n


YOYAKU_JS = ('<!--yz:yoyaku--><script>(function(){'
             'var P=location.pathname,mita={},ma=function(){var m=P.match(/^\\/onsen-([a-z-]+)\\.html$/)||(/^\\/(index\\.html)?$/.test(P)&&location.search.match(/[?&]machi=([a-z-]+)/));return m?m[1]:"";},'
             'ok=function(n,o){if(!window.gtag)return;o.machi=ma();o.page_path=P;gtag("event",n,o);};'
             'document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(\'a[href*="a8.net"]\');if(a)ok("yoyaku_click",{site:(a.textContent||"").trim().slice(0,20)});});'
             'if(!window.IntersectionObserver)return;var t,O=new IntersectionObserver(function(l){l.forEach(function(x){clearTimeout(t);if(x.isIntersecting)t=setTimeout(function(){var m=ma();if(!mita["_"+m]){mita["_"+m]=1;ok("yado_mieta",{});}},1000);});},{threshold:.5});'
             'document.querySelectorAll(".iki-yado-l,.rbook-row,.art-cta-btns").forEach(function(x){if(x.querySelector(\'a[href*="a8.net"]\'))O.observe(x);});'
             '})();</script><!--/yz:yoyaku-->')
YOYAKU_RE = re.compile(r"<!--yz:yoyaku-->.*?<!--/yz:yoyaku-->\n?", re.S)


def build_yoyaku():
    """予約リンク（A8）のあるページに、クリックを GA4 のイベント yoyaku_click で数える短いスクリプトを入れる。
    宿の欄が1秒以上画面に入ったら yado_mieta も送る（同じ町は、1回開くごとに1度だけ）。押した率＝yoyaku_click ÷ yado_mieta。
    見た目は変えない。送るのは、押した予約サイトの名前、町（machi。トップは診断で出た町）、ページの場所だけ。変えたら privacy.html も合わせる。"""
    n = 0
    for p in pages():
        s = read(p)
        body = YOYAKU_RE.sub("", s)
        # 宿の欄の言葉は、ひらがなの「さがす」にそろえる（2026-12-30。「探す」と混ざっていた）
        body = body.replace('の宿を探す<span class="pr-tag"', 'の宿をさがす<span class="pr-tag"').replace('class="booking-hoka">ほかの探し方', 'class="booking-hoka">ほかのさがし方')
        if "a8.net" in body and "</body>" in body:
            i = body.rindex("</body>")
            body = body[:i] + YOYAKU_JS + "\n" + body[i:]
            n += 1
        if body != s:
            write(p, body)
    return n


IRO_LINE = '<!--yz:iro--><link rel="stylesheet" href="/css/iro.css">\n'
IRO_RE = re.compile(r"<!--yz:iro-->[^\n]*\n")


def build_iro():
    """全ページの </head> の直前に、色の決まり（css/iro.css）を読みこむ行を入れる。いちばん後に読ませる。"""
    n = 0
    for p in pages():
        s = read(p)
        body = IRO_RE.sub("", s)
        if "</head>" in body:
            body = body.replace("</head>", IRO_LINE + "</head>", 1)
            n += 1
        if body != s:
            write(p, body)
    return n


KANREN = re.compile(r'(<h3[^>]*>)([^<]*の温泉地)(</h3>\s*<ul[^>]*>)(.*?)(\n\s*</ul>)', re.S)


KANREN_LI = ('\n        <li><a href="%s" style="display:inline-block;padding:6px 14px;background:#f4f6f5;border:1px solid rgba(28,16,8,.25);border-radius:20px;'
             'text-decoration:none;color:#1c1008;font-size:15px;">%s<span style="font-size:15px;background:rgba(28,16,8,.1);color:#1c1008;padding:2px 6px;'
             'border-radius:3px;margin-left:6px;">%s</span></a></li>')


def build_kanren():
    """「同じ泉質の温泉地」を、一覧の泉質から作り直す。泉質が合わない行き先は外し、3つに足りなければ近い地方から足す。"""
    ents = {e["url"]: e for e in onsen_entries()}
    kata = lambda u: [t for t in re.sub("他$", "", ents[u]["type"]).split("・") if t.endswith("泉") or t == "単純温泉"]
    n = 0
    for p in ents:
        s = o = read(p)
        i = s.index('<div class="ref-section')
        ms = list(KANREN.finditer(s, i))
        if not ms:
            continue
        aru = set(re.findall(r'href="(onsen-[a-z-]+\.html)"', s[i:ms[-1].end()])) | {p}
        for m in reversed(ms):
            urls = re.findall(r'href="(onsen-[a-z-]+\.html)"', m[4])
            mine = kata(p)
            onaji = m[2] != "ほかの温泉地" and mine
            if onaji:
                urls = [u for u in urls if set(kata(u)) & set(mine)]
                r = REGION_ORDER.index(ents[p]["region"])
                more = sorted((u for u in ents if u not in aru and set(kata(u)) & set(mine)),
                              key=lambda u: (mine[0] not in kata(u), abs(REGION_ORDER.index(ents[u]["region"]) - r), list_key(ents[u])))
                urls = (urls + [u for u in more if u not in urls])[:max(3, len(urls))]
            rows = ""
            for u in urls:
                t = ([x for x in mine if x in kata(u)] if onaji else kata(u))[:2] or ["泉質の記載なし"]
                rows += KANREN_LI % (u, esc(ents[u]["name"]), "・".join(t))
            s = s[:m.start()] + m[1] + ("同じ泉質の温泉地" if onaji else m[2]) + m[3] + rows + m[5] + s[m.end():]
        if s != o:
            write(p, s)
            n += 1
    return n


def build_oshirase():
    """お知らせ一覧と、トップの記事・お知らせを、_tools/oshirase.json からHTMLに書く（検索から読めるように）。"""
    d = json.loads(read("_tools/oshirase.json"))
    ire = lambda s, k, h: re.sub(f"(<!--yz:{k}-->).*?(<!--/yz:{k}-->)", lambda m: m[1] + h + m[2], s, count=1, flags=re.S)
    gyo = lambda c, dc, tc, l: "".join(f'<a class="{c}" href="{x["url"]}"><span class="{dc}">{x["date"].replace("-", ".")}</span><span class="{tc}">{esc(x["title"])}</span></a>' for x in l)
    for p, l in (("news.html", d["news"]), ("index.html", d["news"][:1])):
        s = read(p)
        t = ire(s, "oshirase", gyo("news-item", "news-item-date", "news-item-title", l) if p == "news.html" else gyo("news-row", "news-date", "news-title", l))
        if p == "index.html":
            def maru(u):   # 読みもの一覧と同じ、丸い絵
                moto = na = os.path.basename(u)[:-5]
                na = {**{h["slug"]: h["a"]["url"][:-5] for h in json.loads(read("_tools/hikaku.json"))["items"] if isinstance(h["a"], dict) and h["a"].get("url")}, "beppu-yufuin-chigai": "onsen-beppu", "kusatsu-ikaho-chigai": "onsen-ikaho", "kusatsu-manza-chigai": "onsen-manza", **{it["slug"]: "onsen-" + it["hero"] for it in __import__("atsume").load(sys.modules[__name__])}}.get(na, na)
                f = next((z for z in (f"img/kei/k-{moto}.svg", f"img/kei/k-{na}.svg", f"img/kei/s-{na}.svg", f"img/maru/{na}.webp", f"img/maru/{na}.svg") if os.path.exists(os.path.join(ROOT, z))), "")
                return f'<img src="{f}" alt="" width="76" height="76" loading="lazy" decoding="async">' if f else ""
            t = ire(t, "kiji", "".join(f'<a class="art-row" href="{x["url"]}">{maru(x["url"])}<span class="art-row-m"><span class="art-row-date">{x["date"].replace("-", ".")}</span><span class="art-row-title">{esc(x["title"])}</span></span></a>' for x in d["articles"][:3]))
        if t != s:
            write(p, t)


NAV_JS = ("<!--yz:nav--><script>(function(){var t=document.getElementById('navToggle'),n=document.getElementById('hdrNav');"
          "if(t&&n)t.addEventListener('click',function(){t.classList.toggle('open');n.classList.toggle('open');});})();</script><!--/yz:nav-->")


def build_header():
    """上の帯とメニューを、全ページ同じにする（トップは帯の動きがあるので、メニューの中身だけ）。"""
    import yomimono
    for p in pages():
        s = o = read(p)
        r = "../" if "/" in p else ""
        a = "" if p.startswith("articles/") else r + "articles/"
        if p == "index.html":
            s = re.sub(r'(<nav id="hdrNav">).*?(</nav>)', lambda m: m[1] + yomimono.menu("", a).replace("index.html#", "#") + m[2], s, count=1, flags=re.S)
        else:
            s = re.sub(r"<!--yz:nav-->.*?<!--/yz:nav-->", "", s, flags=re.S)
            s = re.sub(r"<header\b.*?</header>", lambda m: yomimono.header(r, a), s, count=1, flags=re.S)
            if "getElementById('navToggle')" not in s:
                s = s.replace("</header>", "</header>" + NAV_JS, 1)
        if s != o:
            write(p, s)


MOJI = "https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap"
MOJI_LINK = (f'<link rel="stylesheet" href="{MOJI}" media="print" onload="this.media=\'all\'">'
             f'<noscript><link rel="stylesheet" href="{MOJI}"></noscript>')


def build_moji():
    """文字の形（Google Fonts）を待たずに画面を出す。届くまでは、端末にある丸い字でつなぐ。"""
    for p in pages():
        s = o = read(p)
        s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?family=Zen\+Maru[^>]*>', lambda m: MOJI_LINK, s)
        s = s.replace("'Zen Maru Gothic',sans-serif", "'Zen Maru Gothic','Hiragino Maru Gothic ProN',sans-serif")
        if s != o:
            write(p, s)


def build_sitemap(hi):
    rows = []
    for p in pages():
        if p in NO_INDEX or 'name="robots" content="noindex' in read(p):
            continue
        if p == "index.html":
            loc, pr, cf = "", "1.0", "weekly"
        elif p == "articles/index.html":
            loc, pr, cf = "articles/", "0.6", "weekly"
        elif p == "onsen-list.html":
            loc, pr, cf = p, "0.9", "weekly"
        elif p.startswith("onsen-"):
            loc, pr, cf = p, "0.7", "monthly"
        elif p.startswith("articles/") or p in ("gensen-kakehagashi.html", "faq.html", "about.html", "quiz.html", "yumeguri.html", "tabi.html", "futari.html", "kamera.html"):
            loc, pr, cf = p, "0.8", "monthly"
        else:
            loc, pr, cf = p, "0.3", "yearly"
        rows.append(f"  <url><loc>{BASE_URL}{loc}</loc><lastmod>{hi[p]}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "\n".join(rows) + "\n</urlset>\n")
    return len(rows)


# 見出しの中で、切ってはいけない言葉（ひらがなのあとに漢字が来ても、1つの言葉）
MIDASHI_TOJI = re.compile(r"ろ(?=過)|[ぁ-ん](?:方(?!角|向|針|言)|(?<=食べ)歩き|流し|流す|出る|出す|出し|出て|立ち|立つ|(?<=埋め)立て|合わせ|伝え|上が|下が|込|切|始|続け|直|返し|替|花(?=と|が|の|」|を|$)|目)")


# 文節分けが、ことばの途中で切りやすい、ひらがなのことば
HIRA = re.compile(r"におい|にご[らりるっ]|にぎわ|にぎや|にがい|にが[みり]|かたまり|さがし|さがす|のび[てるま]|のんび|のせ|のぼ|とろっ|とろり|とろみ|さかのぼ|うつる|はがれ|がけ|なめらか|もとも|もともと|やわらか|あたた|さっぱり|しっとり|ひとつ|ふたつ|それぞれ|いちばん|まんなか|からくり|かならず|はじめ|ゆっくり|ゆずかん|ところ|おいし|おだや|おすすめ|にも|とも|では|には|ても|のに|でも|とは|のは|のが|のを|のも|なら|かわい|かわり|まわり|まち[づの]|みなさ|こちら|どちら|ふもと|ふくずみ|かくす|かずら|いわれ|といわ|とどま|とどこお|もどし|もどり|もみじ|よみがえ|またたき|ふくらはぎ|どおり|おものぬし|やりなお|はくたか|みじょうざん|においも|やせ|ひばり|かずかず|しにくい|りにくい|しやす|りやす")


def _komakaku(g):
    """9文字より長いかたまりを、文節の切れ目（_tools/bunsetsu.py）でも折れるようにする。どちらの側も3文字以上のこす。
    「ている」「ことも」「なります」の前など、前のことばにつく所や、カタカナ・漢字・数字の途中では切らない。"""
    if len(g) < 9 or re.search(r"[&<>]", g):
        return g
    import bunsetsu
    toji = {m.start() + 1 for m in MIDASHI_TOJI.finditer(g)}
    for k in range(len(g)):   # 重なりもひろう
        m = HIRA.match(g, k)
        if m:
            toji.update(range(k + 1, m.end()))
    out, mae = "", 0
    for i in bunsetsu.wakeru(g):
        a, b = g[i - 1], g[i:]
        if i - mae < 3 or len(g) - i < 3 or i in toji or g[:i].count("「") != g[:i].count("」") or g[:i].count("（") != g[:i].count("）") \
                or not re.match(r"[ぁ-ん]", a) or re.match(r"[\s、。」）｜|ーっゃゅょん]|(?:いる|いま|ある|あり|こと|もの|とき|ため|よう|ところ|ほど|くだ|しま|なる|なり|なっ|おり|ごろ|まし|ませ|です|みる|くる|きま|しれ|ごる)", b) or a in "おごっ":
            continue
        out, mae = out + g[mae:i] + '<wbr class="m">', i
    # まだ9文字より長いかたまりは、「果樹園で」「硫黄が」のような、名詞と助詞のあとで折れるようにする
    kire = lambda x: re.sub(r"(?<=[一-龥ァ-ヴ][でにをがはへもや])(?=[ぁ-ん一-龥ァ-ヴ][^、。]{2})(?!いる|ある|する|なる|して|した|しい|よる|よっ|とも)", '<wbr class="m">', re.sub(r"(?<=[^で][にをがは])(?=(?:なる|なり|なっ|ある|あり)[ぁ-ん])", '<wbr class="m">', x)) if len(x) > 9 and not re.search("[「『（<&]", x) else x
    return '<wbr class="m">'.join(kire(x) for x in (out + g[mae:]).split('<wbr class="m">'))


def _midashi_ori(t, komaka=True):
    """見出しの文に、折ってよい所（<wbr class="m">）を入れる。読点・句点・ダッシュの後ろ、かぎかっこの前、ひらがなから漢字・カタカナ・数字に変わる所。"""
    toji = {m.start() for m in MIDASHI_TOJI.finditer(t)}
    out = ""
    for i, ch in enumerate(t):
        out += ch
        n = t[i + 1:i + 2]
        if not n or n in "、。？！」』）—―":
            continue
        if ch in "、。？！—" or n in "「『（" or (ch in "」』）" and False) \
                or (re.match(r"[ぁ-ん]", ch) and re.match(r"[一-龥々ァ-ヴ0-9A-Za-z]", n) and i not in toji and ch not in "おごっ" and not (n == "湯" and out.endswith(("かくし", "にごり")))):
            out += '<wbr class="m">'
    # 14文字より長いかたまりは、「を」「ほうが」などの後ろでも折れるようにする
    out = '<wbr class="m">'.join(re.sub(r"(ほうが|を|には|では|とは|なら)(?=[ぁ-ん]{3})", r'\1<wbr class="m">', g) if len(g) > 9 else g for g in out.split('<wbr class="m">'))
    # まだ長いかたまりは、助詞のあとの「されています」「いわれます」「ご確認ください」などの前でも折れるようにする（前の行が半分で終わらないように）
    out = '<wbr class="m">'.join(re.sub(r"(?<=[^<>]{3})([をにはがもでとて])(?=[^<>]{4})", lambda q: q[0] + '<wbr class="m">' if OWARI_KOTOBA.match(g, q.end()) else q[0], g) if len(g) > 8 else g for g in out.split('<wbr class="m">'))
    if komaka:
        out = '<wbr class="m">'.join(_komakaku(g) for g in out.split('<wbr class="m">'))
    out = out.replace('か<wbr class="m">所', "か所")
    out = re.sub(r'(もう)<wbr class="m">(一[度湯])|(洗い)<wbr class="m">(流)|(拭き)<wbr class="m">(取)|(行き)<wbr class="m">(来)|([0-9])<wbr class="m">([万億])', lambda m: "".join(x for x in m.groups() if x), out)   # 1つのことばは切らない
    out = re.sub(r'(?<=[ぁ-ん]に)(?=もう一[度回])', '<wbr class="m">', out)   # 「湯上がりに／もう一度」。前の「泊まって、」だけが1行に残らないように
    out = re.sub(r"<wbr class=\"m\">(?=（[ぁ-ん]{2,6}）)", "", out)   # 「湯治／（とうじ）は」のように、読みがなの前では切らない
    # 1〜2文字だけのかたまりを作らない
    segs = out.split('<wbr class="m">')
    keep = [segs[0]]
    for g in segs[1:]:
        # 「考え／出された」「歩きたく／なる」「とろっと／している」のように、ひと続きの動きのことばは切らない
        tsuzuki = (re.search(r"[いきしちみりえけせてねめれ]$", keep[-1]) and re.match(r"(?:出[さしすせてた]|出され|続[けくい]|始[めま]|込[むみんめ]|直[しすさ]|終[えわ]|合[っうわい]|上[がげ]|回[っるれ])", g)) or (keep[-1].endswith("たく") and g.startswith("な")) or (re.search(r"っと$", keep[-1]) and g.startswith("し"))
        # 「この／温泉」「出かける／前に」「浴衣を／着た」のように、次のことばとくっついて読むところも切らない
        tsuzuki = tsuzuki or re.search(r"(?:この|その|あの|どの)$", keep[-1]) or (re.search(r"[るたいうくぐすつぬむぶな]$", keep[-1]) and re.match(r"(?:日|所|人|時|前|後|間|頃|方|町|村|湯|道|宿)(?:[ぁ-ん、。]|$)", g)) or re.match(r"[^、。]{1,3}[をに]$", keep[-1]) and len(keep[-1] + g) <= 8
        # 「呼び／名は」「高さ／22メートル」「約4,600／万リットル」も、ひと続きで読む
        tsuzuki = tsuzuki or (keep[-1].endswith("呼び") and g.startswith("名")) or (re.search(r"(?:高さ|深さ|長さ|広さ|落差|標高)$", keep[-1]) and re.match(r"約?[0-9]", g)) or (re.search(r"[0-9]$", keep[-1]) and re.match(r"[万億]?(?:リットル|メートル|キロ|人|年|本)", g))
        if tsuzuki and len(keep[-1] + g) > 13:   # くっつけると長すぎるときは、切れ目を1つ前の「が」「を」などの後ろへ動かす
            mae = re.search(r"(?<=[がをにはもでと、])((?:高さ|深さ|長さ|広さ|落差|標高|約?[0-9,]+|[一-龠々]{1,2}[ぁ-ん]{0,2}))$", keep[-1])
            if mae and mae.start() >= 3 and "<" not in keep[-1]:
                keep[-1], g = keep[-1][:mae.start()], mae[0] + g; keep.append(g); continue
        if len(g) < 3 or len(keep[-1]) < 3 or (tsuzuki and len(keep[-1] + g) <= 13):
            keep[-1] += g
        else:
            keep.append(g)
    # Safari は keep-all でも、「1,200m」のコンマの後ろや、始めのかっこの後ろ、閉じかっこの前で折ることがある
    # （句点・読点の前で折れるのは、css/iro.css の hanging-punctuation で防ぐ）
    return '<wbr class="m">'.join(re.sub(r"[「『（]?(?:pH)?[0-9]+(?:[.,][0-9]+)+(?:〜[0-9]+(?:[.,][0-9]+)*)?[^、。「」（）0-9&<]{0,2}|[数何]?[0-9十百]+か所|[「『（](?:[0-9]+|[^&<「」『』（）])(?![）」』])|[^<>&、。「」『』（）]{1,2}[）…]+[」』]|(?:計画書|センター|の解説)[」）]", r'<span class="ow">\g<0></span>', g) for g in keep)


def _hyo_ori(t):
    """表の中の文。本文と同じ切れ目に、「・」「－」の後ろと、かっこの後ろを足す。"""
    return re.sub(r"(?<=[^<>]{3}[・－-])(?=[^<>0-9]{3})|(?<=[^<>]{3}）)(?=[^<>、。）」]{3})|(?<=[^<>]{3})(?=（)", '<wbr class="m">', _midashi_ori(t))


# 段落の終わりで、前から離してよい所の後ろに来ることば（ひらがなで始まるもの）
OWARI_KOTOBA = re.compile(r"(?:と(?:さ|い|伝|呼|よば|し|の|も)|まと|いわ|よば|され|でき|あり|なり|なっ|くだ|くわ|ござ|ご[一-龥]|お[一-龥]|うれ|めず|おすす|たの|つか|つな|あた|わか|みら|ひと|さが|すご|ゆっ|ちょ|のん)")


def _owari(m):
    """段落の終わりの、最後のことばを離さない（「した。」「確認ください。」だけが、ことばの途中から次の行に落ちるのを防ぐ）。
    切るのは、ことばの切れ目だけ。5〜9文字で、いちばん後ろの切れ目から包む。長いと、前の行の終わりに大きな穴があく。"""
    q = re.search(r"[^<>&\s]*$", m[1])[0]
    toji = {x.start() for x in MIDASHI_TOJI.finditer(q)}
    for i in range(len(q) - 5, max(len(q) - 10, 0), -1):
        a, b = q[i - 1], q[i]
        if q[max(i - 3, 0):i + 1] in ("かくし湯", "にごり湯"):
            continue
        if a in "、。」）" and b not in "、。」）" and not re.match(r"[ぁ-ん]", b) \
                or re.match(r"[ぁ-ん]", a) and a not in "おごっ" and re.match(r"[一-龥々ァ-ヴ0-9「]", b) and (i - 1 not in toji or a in "をがは") \
                or re.match(r"[をにはがもでとのつくりてういる]", a) and OWARI_KOTOBA.match(q, i) and not q[:i].endswith("たく"):
            return f'{m[1][:len(m[1]) - len(q) + i]}<span class="ow">{q[i:]}</span></p>'
    k = re.search(r"(?:(?<=と)伝え[ぁ-ん]{2,7}|[一-龥々ァ-ヴーA-Za-z0-9０-９,.・]{1,9}[ぁ-ん]{0,8})[。、）」]{0,3}$", q)
    if not k:
        return m[0]
    w = k[0]
    if len(w) > 9:   # 長いことばは「伝えられて｜います。」のように、自然な切れ目で分ける
        t = re.search(r"(?<=て)(?:いま|くだ|きま)[ぁ-ん]+。$|(?:です|ます|でした|ました)。$", w)
        if not t:
            return m[0]
        w = t[0]
    if re.search("(?:かくし|にごり)$", q[:len(q) - len(w)]) and w[0] == "湯":   # 「かくし／湯」と割らない
        w = q[len(q) - len(w) - 3:]
    while len(q) > len(w) and q[len(q) - len(w) - 1] in "（「『(":   # 始めのかっこだけを、前の行に残さない
        w = q[len(q) - len(w) - 1] + w
    return f'{m[1][:len(m[1]) - len(w)]}<span class="ow">{w}</span></p>' if 3 <= len(w) <= 10 and len(q) > len(w) else m[0]


# 出典・注意書き・はんこの説明・フッターなど、上の決まりに入らない箱（2026-12-27。「ペー／ジ」「注／意」のように、ことばの途中で折れていた）
HAKO = re.compile(r'<(ul|div|p|aside|span|summary|footer|small|a|section|ol|dl|figcaption|h1)\b[^>]*class="(?:[^"]* )?(?:ref-section|art-refs|art-refs-list|art-notice|note-box|art-loc|tb-kotowari|iki-src|info-box|warn-box|tj-steps|tj-quote|art-small|art-note|art-related-link|faq-sub|kj-fuda-t|td-note|point-list|checklist|yz-footer|ph-ex|kotae)[" ][^>]*>|<footer\b[^>]*>|<summary\b[^>]*>')
KARA = {"br", "img", "wbr", "input", "hr", "meta", "link", "path", "circle", "rect", "line", "source"}


def _hako_ori(h):
    """HAKO に当たる箱の中の文に、折ってよい所を入れる。もう印のある文には足さない。"""
    out, fukasa, tag = [], 0, ""
    parts = re.split(r"(<[^>]+>)", h)
    for k, x in enumerate(parts):
        if x.startswith("<"):
            nm = re.match(r"</?([a-zA-Z0-9]+)", x)
            nm = nm[1].lower() if nm else ""
            if fukasa:
                if nm == tag and not x.endswith("/>"):
                    fukasa += -1 if x.startswith("</") else 1
            elif HAKO.match(x):
                fukasa, tag = 1, nm
        elif fukasa and len(x.strip()) >= 7 and re.search(r"[ぁ-んァ-ヴ一-龥]", x) \
                and 'class="m"' not in "".join(parts[max(0, k - 1):k + 2]) and 'class="ow"' not in "".join(parts[max(0, k - 1):k + 2]):
            x = _midashi_ori(x)
        out.append(x)
    return "".join(out)


def build_midashi(add):
    """見出し（h2・h3）と目次を、ことばの途中で折らない（css/iro.css の「見出しの折り返し」と組）。
    ほかの道具は見出しの文をそのまま探すので、組み立ての初めに外し、終わりに入れる。"""
    n = 0
    for p in pages():
        s = read(p)
        t = s.replace('<wbr class="m">', "")
        if not add:
            while re.search(r'<span class="ow">[^<]*</span>', t):   # 重なって入っていることがあるので、無くなるまで外す
                t = re.sub(r'<span class="ow">([^<]*)</span>', r"\1", t)
        if add:
            body = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", t, flags=re.S)
            for i in range(0, len(body), 2):
                body[i] = re.sub(r"(<h[23][^>]*>)([^<>]{9,})(</h[23]>)", lambda m: m[1] + _midashi_ori(m[2], False) + m[3], body[i])
                # 短い文（ゆずかんくんの要点・まとめ・読みものの説明・お知らせ）も、ことばの切れ目で折る
                body[i] = re.sub(r'(<ul(?: class="art-points"[^>]*)?>)((?:\s*<li>[^<>]*</li>)+)(\s*</ul>)',
                                 lambda m: m[1] + re.sub(r"(<li>)([^<>]{12,})(</li>)", lambda q: q[1] + _midashi_ori(q[2]) + q[3], m[2]) + m[3], body[i])
                body[i] = re.sub(r"(<li>)((?:<b>[^<>]*</b>|[^<>])*</b>(?:<b>[^<>]*</b>|[^<>])*|[^<>]{12,})(</li>)",
                                 lambda m: m[1] + re.sub(r"(^|>)([^<>]{7,})", lambda q: q[1] + _midashi_ori(q[2]), m[2]) + m[3], body[i])
                body[i] = re.sub(r'(<(?:p|span|div) class="(?:page-hero-lead|art-item-desc|art-row-title|news-title|news-item-title)">)([^<>]{9,})(</(?:p|span|div)>)',
                                 lambda m: m[1] + _midashi_ori(m[2]) + m[3], body[i])
                # 本文の段落・質問の答え・注意書き。中にリンクなどがあれば、タグの間の文ごとに入れる
                if p.startswith(("articles/", "onsen-", "shindan/")) or p in ("about.html", "faq.html", "gensen-kakehagashi.html", "yuzukan-kun.html", "yumeguri.html", "privacy.html", "terms.html", "contact.html"):
                    body[i] = re.sub(r'(<(p|div)(?: class="(?:art-[a-z-]*(?:p|lead|small|note)|faq-a|faq-q|faq-body|hint-box|tashika|kun-[a-z-]+|shindan-cta-sub|[a-z-]+-(?:text|desc|body|note|lead))")?>)((?:(?!</?(?:p|div|li|table)\b)[\s\S])+?)(</\2>)',
                                     lambda m: m[0] if m[1] == "<div>" and "rule-label" not in m[3] else m[1] + re.sub(r"(^|>)([^<>]{7,})", lambda q: q[1] + _midashi_ori(q[2]), m[3]) + m[4], body[i])
                # 規約とプライバシーポリシーの、太字やリンクの入った項目
                if p in ("privacy.html", "terms.html"):
                    body[i] = re.sub(r"(<li>)((?:(?!</?li>|<ul)[\s\S])+?)(</li>)",
                                     lambda m: m[1] + re.sub(r"(^|>)([^<>]{7,})", lambda q: q[1] + _midashi_ori(q[2]), m[2]) + m[3] if "<strong" in m[2] else m[0], body[i])
                # 表の中（泉質名・場所・適応症など）。長い泉質名は「・」や「－」の後ろでも折る
                if p.startswith(("articles/", "onsen-")) and p != "onsen-list.html" or p in ("faq.html", "gensen-kakehagashi.html", "yuzukan-kun.html"):
                    body[i] = re.sub(r"(<t[dh][^>]*>)((?:(?!</?t[dh]|<t[rd]|<table|<ul|<p\b|<div)[\s\S])+?)(</t[dh]>)",
                                     lambda m: m[1] + re.sub(r"(^|>)([^<>]{7,})", lambda q: q[1] + _hyo_ori(q[2]), m[2]) + m[3], body[i])
                # 全ページの下の注意書き
                body[i] = re.sub(r'(<(aside|div) class="disclaimer-bar"[^>]*>)([\s\S]+?)(</\2>)',
                                 lambda m: m[1] + re.sub(r"(^|>)([^<>]{7,})", lambda q: q[1] + _midashi_ori(q[2]), m[3]) + m[4], body[i])
                # トップの「〇に行きたい温泉」の一言
                body[i] = re.sub(r'(</(?:b|a)><span>)([^<>]{9,})(</span>(?:</a></li>|<button))', lambda m: m[1] + _midashi_ori(m[2]) + m[3], body[i])
                body[i] = re.sub(r'(<a href="#[a-z0-9]+"[^>]*>)([^<>]{12,})(</a>)', lambda m: m[1] + _midashi_ori(m[2]) + m[3], body[i])
                body[i] = _hako_ori(body[i])
                body[i] = re.sub(r'(?<=[ぁ-ん、。」）])(?<![おご])<span class="ow">(?=[^<「『（]{3,10}</span></(?:p|div|li|dd|span)>)', '<wbr class="m"><span class="ow">', body[i])
            t = "".join(body)
        if t != s:
            write(p, t)
            n += 1
    return n


def build_kokoku():
    """フッターの広告の一文を、全ページで同じ文・同じ場所にする"""
    bun, n = "<p>本サイトはアフィリエイト広告を利用しています。</p>", 0
    for p in pages():
        s = read(p)
        i = s.rfind("<footer")
        j = s.find("</footer>", i)
        if i < 0 or j < 0:
            continue
        b = re.sub(r"\s*<p(?: [^>]*)?>(?:(?!</p>)[\s\S])*?本サイト(?:(?!</p>)[\s\S])*?</p>", "", s[i:j])
        b = b.replace("<p>© 2026", bun + ("" if "ft-chu" in b else "\n  ") + "<p>© 2026")
        if "news.html" not in b:   # 「お知らせ」は、どのページのフッターにも
            b = re.sub(r'(<a href="([^"]*)faq\.html"[^>]*>よくある質問</a>)', r'\1<a href="\2news.html">お知らせ</a>', b)
        t = s[:i] + b + s[j:]
        if t != s:
            write(p, t)
            n += 1
    return n


def tatamu(t, add):
    """記事の出典が10件以上のときは、押すと開く形にする（温泉地のページと同じ）。組み立ての最後に畳み、最初に戻す"""
    t = re.sub(r'<details class="sen-hoka refs-t"><summary>.*?</summary>(.*?)</details><!--/refs-t-->', r"\1", t, flags=re.S)
    if not add:
        return t
    def f(m):
        n = m[1].count("<li")
        return m[0] if n < 10 else f'<details class="sen-hoka refs-t"><summary>{n}件を見る</summary>{m[1]}</details><!--/refs-t-->'
    return re.sub(r'(<ul class="art-refs-list">.*?</ul>)', f, t, flags=re.S)


def matome_ow(add):
    """Safari は、折らない囲み（.ow）の後ろに文が続いていて行に入りきらないとき、前のことばを2回描くことがある（2026-12-27 見つけた。全ページで27か所）。
    囲みを、前後の折り目まで広げて1つの箱にすると起きない。15〜26文字は owl（箱にするが、狭い画面では中で折ってよい）。それより長い所は owx（折らないだけ）。組み立ての最後に広げ、最初に戻す。"""
    n = 0
    for p in pages():
        s = read(p)
        if not add:
            t = tatamu(s, False).replace('<span class="owl">', '<span class="ow">').replace('<span class="owx">', '<span class="ow">')
        else:
            t, mae = s, None
            while t != mae:
                mae = t
                t = re.sub(r'(<span class="ow">[^<]*)<span class="ow">([^<]*)</span>', r"\1\2", t)
                t = re.sub(r'(<span class="ow">[^<]*)<wbr(?: class="m")?>', r"\1", t)

            def f(m):
                if 'class="ow"' not in m[2]:
                    return m[0]
                x = re.sub(r"<[^>]+>", "", m[2])
                q = html.unescape(x).strip()
                if len(q) > 14 and "&" not in x:   # 長いものは、文節ごとの箱に分ける（1つの箱だと、狭い所で「 だけが行に残ることがある）
                    import bunsetsu
                    ks = [0] + [i for i in bunsetsu.wakeru(q) if 3 <= i <= len(q) - 3 and q[i] not in "」』）。、・ー"] + [len(q)]
                    ko = []
                    for i, j in zip(ks, ks[1:]):
                        if ko and (len(ko[-1]) < 3 or len(ko[-1]) + j - i <= 7):
                            ko[-1] += q[i:j]
                        else:
                            ko.append(q[i:j])
                    if max(map(len, ko)) <= 14:
                        l, r_ = x[:len(x) - len(x.lstrip())], x[len(x.rstrip()):]
                        return m[1] + l + '<wbr class="m">'.join(f'<span class="ow">{k}</span>' for k in ko) + r_
                if len(q) > 26 or q[-1:] in "「『（" or re.match(r"</(?:a|b|strong|em|span|small)>", m[1]) and re.match(r"[ぁ-ん、。」』）]", q):
                    return m[1] + m[2].replace('<span class="ow">', '<span class="owx">')
                a, b = x[:len(x) - len(x.lstrip())], x[len(x.rstrip()):]
                return m[1] + a + ('<span class="ow">' if len(q) <= 14 else '<span class="owl">') + x.strip() + "</span>" + b
            t = re.sub(r'(<[^<>]*>)((?:[^<]|<span class="ow">[^<]*</span>)+)', f, t)
        if add:
            t = "".join(x if k % 2 else nagai(x) for k, x in enumerate(re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", t, flags=re.S)))
            t = tatamu(t, True)
        if s != t:
            write(p, t)
            n += 1
    return n


def nagai(t):
    """60字より長い段落は、ことばの途中でも折ってよい（2026-12-27 本人が了承）。折り目の印と囲みを外し、行をいっぱいまで使う（css/iro.css の「長い本文」）。見出し・短い文・行き方は、いままでどおり折らない"""
    def f(m):
        if "lead" in m[1] or "desc" in m[1] or 'class="m"' not in m[2] and 'class="ow' not in m[2] or len(html.unescape(re.sub(r"<[^>]+>", "", m[2])).strip()) <= 40:
            return m[0]
        x, mae = m[2].replace('<wbr class="m">', ""), None
        while x != mae:
            mae, x = x, re.sub(r'<span class="ow[lx]?">([^<]*)</span>', r"\1", x)
        x = re.sub(r"(<a [^>]*>)([^<>]{2,10})(</a>)", r'\1<span class="owx">\2</span>\3', x)   # 短いリンクは、途中で折らない
        return m[1] + x + m[3]
    t = re.sub(r"(<p(?: [^>]*)?>)((?:(?!</?p\b)[\s\S])*?)(</p>)", f, t)
    import bunsetsu
    N = "\u2063"   # 40字より長い段落の終わりの、かりの印（終わりに外す）
    t = re.sub(r"<p( [^>]*)?>((?:(?!</?p\b)[\s\S])*?)</p>", lambda m: m[0] if re.search("lead|desc", m[1] or "") or len(html.unescape(re.sub(r"<[^>]+>", "", m[2])).strip()) <= 40 else m[0][:-4].replace('<i class="tb-ma">', N + '<i class="tb-ma">').replace('<span class="tb-chu">', N + '<span class="tb-chu">') + N + "</p>", t)   # 段落の途中の一息（tb-ma）の手前も、終わりと同じ

    def owari(m):   # 折り目の印の無い文は、最後のひとまとまりを折らない（最後の1〜2文字だけが次の行に落ちないように）
        x = m[1]
        if "&" in x or len(x) < 4:
            return m[0]
        if len(x) < 8:   # リンクやかっこの後ろの短い終わり（「にありま／す。」。2026-12-29）
            k = len(x) - len(x.lstrip("をにはがでとの、"))
            return x[:k] + f'<span class="owx">{x[k:]}</span>' + m[2] if len(x) - k > 2 else m[0]
        if re.search(r"[）」][。]?$", x) and N in m[2]:   # かっこで終わる文は、かっこの中の最後のことばごと残す（「（宿の公式サ／イト）。」）
            q = re.search(r"(?<![ァ-ヴー])[ァ-ヴー]{2,6}[）」][。]?$|(?<![一-龥々])[一-龥々]{1,6}(?:[ぁ-ん][一-龥々]{1,3})?[）」][。]?$", x)
            q = [q.start()] if q and q.start() else [i for i in bunsetsu.wakeru(x) if 5 <= len(x) - i <= 10] or ([len(x) - 6] if len(x) > 16 else [])
            if q and len(x) - q[-1] > 3:
                return x[:q[-1]] + f'<span class="owx">{x[q[-1]:]}</span>' + m[2]
        z = re.search(r"(?:ありません|ください|ましょう|あります|なります|できます|います|ました|ません|ですか|でした|です|ます)[。？]$", x) if N in m[2] else None   # 終わりのひとまとまりは短く（2026-12-28。長いと、最後の行だけ早く折れる）
        if z:
            k = z.start() if len(z[0]) > 3 else z.start() - 1
            nd = re.search(r"(?:もの|こと|わけ|ところ)ではありません。$", x)   # 「するも／のではありません」と切らない            # ことばの頭まで戻す（「催／しです」「書／きます」「行わ／れます」と、ことばの途中で切らない。2026-12-28）
            g = re.search(r"(?:(?<![一-龥々])[一-龥々]{1,6}[ぁ-ん]{0,4}|[一-龥々]{1,2}[ぁ-ん]{1,4}|(?<=[をにはがもで、])[ぁ-ん]{2,5}|(?<![ァ-ヴー])[ァ-ヴー]{2,6})$", x[:z.start()])
            fuku = re.search(r"[一-龥々][いきぎしちびみりえけげせてねべめれ]$", x[:g.start()]) if g and re.match("[一-龥々]", g[0]) else None   # 「考え／出されました」「埋め／立てられました」と、組になった動詞の途中で切らない
            while fuku and (m2 := re.search(r"[一-龥々][いきぎしちびみりえけげせてねべめれ]$", x[:fuku.start()])):   # 「引き／寄せ続けています」
                fuku = m2
            hojo = re.search(r"(?<=[てで])(?:おき|おい|い|み|しまい)$", x[:z.start()])   # 「決めて／おきましょう」
            if nd:
                k = nd.start()
            elif hojo and g and len(x) - g.start() > 9:
                k = hojo.start()
            elif fuku and len(x) - fuku.start() <= 11:
                k = fuku.start()
            elif g and not re.search(r"[てで、。]$", g[0]) and len(x) - g.start() <= 9 and not z[0].startswith("ください"):
                k = g.start()
                if k and x[k-1] in "おご":
                    k -= 1
            elif k < z.start() and re.search(r"[てで、。]$", x[:z.start()]):
                k = z.start()
            if 0 < k < z.start() and re.match(r"[ァ-ヴー]{2}", x[k-1:k+1]):   # カタカナのことばの途中では切らない（長いことばは、その後ろで切る）
                k = z.start()
            if k > 2 and z[0].startswith("ます") and k == z.start() and re.match(r"[一-龥々][えけげせてねべめれ]", x[k-2:k]):   # 「待て／ます」
                k -= 2
            if len(x) - k > 6 and not nd:   # 終わりは3〜6字。助詞や「て」のあとなら、ことばの切れ目なので、そこまで短くする（「場合が／あります」「守って／きました」。2026-12-29）
                u = re.search(r"(?:(?<=[がもをにはて])|(?<=で)(?!きま|きて))(?:あり|なり|でき|いま|いき|きま|きて|つき|あた|くだ|ござ)[^ぁ-ん]*[ぁ-ん]{1,4}[。？]$", x[k+1:])
                if u:
                    k += 1 + u.start()
            if k and x[k-1] in "0123456789" and not x[k].isdigit():   # 数と単位を分けない（「徒歩1分です」）
                k -= 1
        else:
            n, w = (3, 6) if N in m[2] else (4, 10)   # 短い文は、ことばの途中で折らない
            k = [i for i in bunsetsu.wakeru(x) if n <= len(x) - i <= w and x[i] not in "のをにはがでとへもや"]
            k = k[-1] if k else x.rfind("、") + 1 if 3 <= len(x) - x.rfind("、") - 1 <= w else len(x) - (4 if N in m[2] else 6)
        q = re.match(r"[ァ-ヴー]+", x[k:]) if k and re.match(r"[ァ-ヴー]", x[k-1]) else None   # カタカナのことばの途中（「ライトアッ／プされます」）は、その後ろで切る
        if q and len(x) - k - q.end() >= 3:
            k += q.end()
        if k > 3 and x[k-3:k+1] in ("かくし湯", "にごり湯"):   # ことばの途中で分けない
            k -= 3
        while k > 0 and x[k] in "0123456789,.〜" and x[k-1] in "0123456789,.〜":   # 数の途中で分けない（「5,500円」）
            k -= 1
        return x[:k] + f'<span class="owx">{x[k:]}</span>' + m[2]
    t = re.sub(r'(<wbr class="m">)([^<>]{3,10}、)<wbr class="m">([^<>]{1,4}。)(</li>)', r'\1<span class="owx">\2\3</span>\4', t)
    t = re.sub(r"(?<=>)([^<>\n]+[。？])((?:</span>|<span></span>)*\s*\u2063?(?:</(?:p|li)>|<i class=\"tb-ma\">|<span class=\"tb-chu\">))", owari, t).replace(N, "")
    t = re.sub(r"(?<=[^<>]{12})(ください|(?:[一-龥][ぁ-ん]?|し)ます|(?<!日)です)(</li>)", r'<span class="owx">\1</span>\2', t)

    def kakko(m):   # Safari は、折り目の印の無い文で、開きかっこのすぐ後ろを折ることがある（2026-12-27 全ページで48か所）
        if 'class="m"' in m[2] or 'class="ow"' in m[2] or len(re.sub(r"<[^>]+>", "", m[2])) <= 30:
            return m[0]
        return m[1] + re.sub(r"(^|>)([^<>]+)", lambda q: q[1] + re.sub(r"[^「」『』（）、。&][、。](?=[「『（])|[「『（]+(?:[^「」『』（）、。&]{1,8}[」』）]+[、。]?|[^「」『』（）、。&]{1,2})|(?:[0-9][0-9,.〜]*[^「」『』（）、。&0-9]?|[^「」『』（）、。&]{2})[」』）]+[、。]?", lambda r: f'<span class="owx">{r[0]}</span>', q[2]), m[2]) + m[3]
    t = re.sub(r"(<(p)(?: [^>]*)?>)((?:(?!</?(?:p|li|ul|div)\b)[\s\S])*?)(</\2>)", lambda m: kakko([m[0], m[1], m[3], m[4]]), t)

    def wara(m):   # 長い段落の「4代将軍」「11世紀」「江戸」は、途中で折らない（2026-12-29）
        if 'class="m"' in m[2] or len(re.sub(r"<[^>]+>", "", m[2])) <= 40:
            return m[0]
        d, o = 0, ""
        for x in re.split(r"(<[^>]+>)", m[2]):
            if x.startswith("<"):
                d += (x.startswith("<span") or x.startswith("<a ")) - (x in ("</span>", "</a>"))
            elif not d:
                x = re.sub(r"約?[0-9][0-9,.]*(?:cm|km|kg|メートル|キロ|グラム|センチ|ミリ|種類|か所|時間|時(?:[0-9]+分|半)?|分|度|段|軒|人|円|年|月(?:[0-9]+日)?|日)|[0-9]+代(?:将軍|目|藩主)|[0-9]+世紀|江戸(?:時代|のお城|城)?|年末年始|毎週[月火水木金土日]曜|花火|龍游", lambda r: f'<span class="owx">{r[0]}</span>', x)
            o += x
        return m[1] + o + m[3]
    t = re.sub(r"(<p(?: [^>]*)?>)((?:(?!</?p\b)[\s\S])*?)(</p>)", wara, t)

    def sukima(m):   # 横に並べる箱（質問の見出し・関連リンク）の中に囲みがあると、ことばの間があく。囲みだけ外す（折り目の印は残す）
        x, mae = m[0], None
        while x != mae:
            mae, x = x, re.sub(r'<span class="ow[lx]?">([^<]*)</span>', r"\1", x)
        return x
    return re.sub(r'<summary\b[\s\S]*?</summary>|<a class="art-related-link"[\s\S]*?</a>|<div class="checklist-item"[\s\S]*?</div>', sukima, t)


def mijika(t):
    """一覧の泉質名。4つ以上は、先の2つと数だけにする（全部は町のページの表にある。しぼりこみは data-y で全部を見る）"""
    y = t.split("・")
    return t if len(y) < 4 else "・".join(y[:2]) + ("など" if t.endswith("他") else f"など{len(y)}種類")


def build():
    import tabi
    matome_ow(False)
    tabi.hodoku(sys.modules[__name__])   # 温泉地ページを、もとの並びに戻してから始める（ほかの道具は、もとの並びで動く）
    build_midashi(False)
    import kei
    import aji
    aji.kaku(sys.modules[__name__])   # 町の味の絵（img/kei/a-）
    print(f"build: 丸窓の景色 {kei.build(sys.modules[__name__])} か所（_tools/tabi.json の kei から img/kei/ へ）")
    import senshitsu
    total = build_static_list()
    sync_counts(total)
    import hikaku
    import shindan
    import atsume
    print(f"build: 集める記事 {atsume.build(sys.modules[__name__])} 本（_tools/atsume.json から）")
    shindan.build(sys.modules[__name__])
    print(f"build: 今日の一湯 {build_ittou()} か所（_tools/ittou.json から）")
    print(f"build: 豆知識 {build_trivia()} 件 / クイズ {build_quiz()} 問（確認済みのデータから。豆知識はトップ、クイズは {QUIZ_PAGE}。トップには今日の1問の入口）")
    print("build: トップの入口 地方 %d・泉質 %d" % build_top_links())
    hik = hikaku.build(sys.modules[__name__])
    sen, vis = senshitsu.build(sys.modules[__name__])
    import iki
    import sugoshi
    print(f"build: 過ごし方 {sugoshi.build(sys.modules[__name__])} ページ（_tools/sugoshi.json から）")
    print(f"build: 行き方 {iki.build(sys.modules[__name__])} ページ（_tools/iki.json から）")
    print(f"build: 題名の絵 {build_hero_figs()} ページ（img/hero/ から）")
    print(f"build: ご当地のゆずかんくん {build_gotochi()} ページ（img/gotochi/ から）")
    build_title_breaks()
    print(f"build: 予約リンクのクリック計測 {build_yoyaku()} ページ")
    import cam
    print(f"build: いまの温泉街 {cam.build(sys.modules[__name__])} か所（kamera.html）")
    import futari
    print(f"build: ふたりの診断 {futari.build(sys.modules[__name__])} 温泉地（futari.html）")
    import kun_tabi
    print(f"build: ゆずかん旅 {kun_tabi.build(sys.modules[__name__])} 温泉地（tabi.html）")
    import yumeguri
    print(f"build: 湯めぐり帳 {yumeguri.build(sys.modules[__name__])} 温泉地")
    import card
    print(f"build: 湯ふだ {card.build(sys.modules[__name__])} ページ（_tools/cards.json から）")
    print(f"build: 温泉地の絵 {build_onsen_figs()} ページ（img/hero/onsen-*.webp から）")
    import chuui
    print(f"build: 混浴と冬の休みを書き足した記事 {chuui.build(sys.modules[__name__])} 本")
    print(f"build: 色の決まり {build_iro()} ページ（css/iro.css）")
    print("build: 一覧の掲載数 温泉地 %d・都道府県 %d" % build_counts())
    import og
    print(f"build: 共有カード {og.build(sys.modules[__name__])} ページ（img/og/ から。撮るのは _tools/og.py）")
    # 本文の段落の最後の3文字は、離さない（最後の1〜2文字だけが次の行に落ちるのを防ぐ。css/iro.css の .ow と組）
    on = 0
    for p in pages():
        s = read(p)
        t = re.sub(r'<span class="ow">([^<]*)</span>', r"\1", s)
        if p.startswith("articles/") or p.startswith("onsen-") or p == "about.html":
            t = re.sub(r'(<p(?: class="(?:art-p|art-lead|art-small)")?>(?:(?!</p>).)*?[^<>&\s]*)</p>', _owari, t, flags=re.S)
        if s != t:
            write(p, t)
            on += 1
    print(f"build: 段落の終わりをまとめたページ {on}")
    print(f"build: 同じ泉質の温泉地を直したページ {build_kanren()}")
    build_oshirase()
    build_header()
    build_moji()
    print(f"build: フッターの広告の一文 {build_kokoku()} ページ")
    print(f"build: 見出しの折り返し {build_midashi(True)} ページ")
    print(f"build: 旅の並び {tabi.kumu(sys.modules[__name__])} ページ（_tools/tabi.json から）")
    for p in pages():   # 読点の後ろのリンクと、リンクの後ろの「から」にも、折ってよい印（無いと、短い行が残る）
        s = read(p)
        t = re.sub(r'(?<=[、。])(<a class="nw"[^<]*</a>[、。]?)', r'<wbr class="m"><span class="nwx">\1</span>', re.sub(r'<span class="nwx">(.*?</a>[、。]?)</span>', r"\1", s))
        t = re.sub(r"(問い合わせ</a>から)(?=お知らせ)", r'\1<wbr class="m">', t)
        if s != t:
            write(p, t)
    print(f"build: 折らない囲みを、折り目まで広げたページ {matome_ow(True)}")
    # 検索で大きな画像を出してよい合図と、作り手の説明への道
    for p in pages():
        s0 = s = read(p)
        if "noindex" not in s:
            s = re.sub(r'<meta name="robots" content="index,follow">\n?', "", s)
            if "max-image-preview" not in s:
                s = re.sub(r'(<meta name="description")', r'<meta name="robots" content="max-image-preview:large">\n\1', s, count=1)
        s = re.sub(r'("author"\s*:\s*\{[^}]*"url"\s*:\s*")https://yuzukan\.net/?(")', r"\1https://yuzukan.net/about.html\2", s)
        if s != s0:
            write(p, s)
    import koushin
    hi, kn = koushin.build(sys.modules[__name__])
    print(f"build: 更新日を直したページ {kn}（中身の文を直した日。_tools/koushin.json）")
    n = build_sitemap(hi)
    print(f"build: 温泉地 {total} 件 / 泉質の解説 {sen} 本 / くらべる記事 {hik} 本 / 訪問メモ {vis} 件 / sitemap {n} URL")


def photo(src, name):
    """訪問メモ用の写真を img/visit/名前.webp に変換する（横1600pxまで、位置情報などは消す）。"""
    assert re.fullmatch(r"[a-z0-9-]+", name), "名前は半角の英小文字・数字・ハイフンだけ"
    out = os.path.join(ROOT, "img", "visit", name + ".webp")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp.jpg"
    # sips は HEIC も読め、向きを直して JPEG にできる（macOS）。無ければ元のファイルをそのまま cwebp に渡す
    r = subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "1600", src, "--out", tmp], capture_output=True, text=True)
    use = tmp if r.returncode == 0 and os.path.exists(tmp) else src
    subprocess.run(["cwebp", "-quiet", "-q", "80", "-metadata", "none", "-resize", "1600", "0", use, "-o", out] if use == src
                   else ["cwebp", "-quiet", "-q", "80", "-metadata", "none", use, "-o", out], check=True)
    if os.path.exists(tmp):
        os.remove(tmp)
    print(f"photo: img/visit/{name}.webp（{os.path.getsize(out)//1000}KB）。visits.json の photo にこのパスを書く")


def stats():
    """週次レビュー用の数字。"""
    ents = onsen_entries()
    sen = json.loads(read("_tools/senshitsu.json"))["items"]
    vis = json.loads(read("_tools/visits.json"))["visits"]
    thin = [f for f in glob.glob(os.path.join(ROOT, "_tools", "data", "*.json")) if '"allow_thin"' in open(f, encoding="utf-8").read()]
    log = os.path.join(ROOT, "_tools", "factcheck_log.md")
    checked = len(set(re.findall(r"onsen-[a-z0-9-]+\.html", open(log, encoding="utf-8").read()))) if os.path.exists(log) else 0
    hik = json.loads(read("_tools/hikaku.json"))["items"]
    print(f"温泉地 {len(ents)} / 泉質の解説 {len(sen)} / くらべる記事 {len(hik)} / 訪問メモ {len(vis)} / 加筆待ち {len(thin)} / 事実点検済み {checked} / 全ページ {len(pages())}")


def visible_text(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.S)
    return re.sub(r"<[^>]+>", "", s)


# スクリプトの中に書いた文（豆知識・クイズ・診断の文など）も画面に出る。本文と同じ決まりで見る
SCRIPT_WATCH = ["殺菌", "血管", "血流", "血行", "免疫", "代謝", "適応症", "治癒", "治療", "難病", "疾患", "神経痛", "関節痛",
                "ホルミシス", "経皮吸収", "デトックス", "疲労回復", "美肌効果", "効果が期待", "日本一", "世界一", "世界最", "日本最", "唯一"]


def script_text(s):
    out = []
    for m in re.finditer(r'<script(?![^>]*ld\+json)(?![^>]*\bsrc=)[^>]*>(.*?)</script>', s, re.S):
        for q in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`", m.group(1)):
            t = q.group(1) or q.group(2) or q.group(3) or ""
            if len(t) >= 10 and re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", t):
                out.append(t)
    return out


def lint_js(ps):
    """ページの中のプログラムと js/ の書き間違い（同じ名前を2回使うなど）を node で見る。1つでもあると、診断などが動かなくなる"""
    import shutil
    if not shutil.which("node"):
        return []
    seen = {}
    for p in ps:
        for m in re.finditer(r'<script(?![^>]*(?:ld\+json|\bsrc=|type="module"))[^>]*>(.*?)</script>', read(p), re.S):
            seen.setdefault(m[1], p)
    for f in glob.glob(os.path.join(ROOT, "js", "*.js")):
        seen.setdefault(open(f, encoding="utf-8").read(), "js/" + os.path.basename(f))
    code = ("const vm=require('vm');const a=JSON.parse(require('fs').readFileSync(0,'utf8'));"
            "for(const [s,p] of a){try{new vm.Script(s)}catch(e){console.log(p+': プログラムの書き間違い '+e.message)}}")
    r = subprocess.run(["node", "-e", code], input=json.dumps(list(seen.items())), capture_output=True, text=True)
    out = [x for x in r.stdout.splitlines() if x]
    # コピーは「コピー」と書いたボタンを押したときだけ（トップの共有と、湯めぐり帳の写し）。ほかのボタンで、人のクリップボードを書きかえない
    yoi = {"index.html": 1, "js/yumeguri.js": 1}
    kazu = {}
    for code, p in seen.items():
        kazu[p] = kazu.get(p, 0) + len(re.findall(r"clipboard\.write", code))
    # (?<=…) は、iOS 16.3 までの iPhone で読めず、そのプログラムが丸ごと動かなくなる
    out += [f"{p}: 古い iPhone で動かなくなる書き方（正規表現の後読み）" for code, p in seen.items() if re.search(r"\(\?<[=!]", code)]
    out += [f"{p}: 頼まれていないコピーがある（clipboard.write が {n} か所）" for p, n in kazu.items() if n > yoi.get(p, 0)]
    return out


def kurikaeshi(t):
    """温泉地ページの書き出しが、すぐ下の本文とほぼ同じ文になっていないかを見る（11文字以上の同じ並びが20か所以上）。"""
    t = re.sub(r'<wbr[^>]*>|<details class="sen-hoka.*?</details>', "", t, flags=re.S)
    a = re.search(r'<p class="art-lead">(.*?)</p>', t, re.S)
    if not a:
        return ""
    x = re.sub(r"<[^>]+>", "", a[1]).strip()
    g = {x[i:i + 11] for i in range(len(x) - 10)}
    for y in re.findall(r"<p>(.*?)</p>", t[a.end():].split("よくある質問</h2>")[0], re.S):
        y = re.sub(r"<[^>]+>", "", y)
        if sum(y[i:i + 11] in g for i in range(len(y) - 10)) >= 20:
            return y[:30]
    return ""


def sugita(t):
    """「〇年〇月〇日まで休業」「〇月〇日に再開」のような、先の予定として書いた日付が過ぎていないかを見る。確かめた日や歴史の年は対象外。"""
    import datetime
    kyou = datetime.date.today()
    t = re.sub(r"<!--.*?-->|<script.*?</script>|<[^>]+>", "", t, flags=re.S)
    # 「2027年1月12日から2月末ごろまで」は、終わりの日で見る
    t = re.sub(r"(20\d\d)年\d{1,2}月\d{1,2}日から(\d{1,2}月(?:\d{1,2}日|上旬|中旬|下旬|末)?(?:ごろ|頃)?まで)", r"\1年\2", t)
    out = []
    for m in re.finditer(r"(20\d\d)年(\d{1,2})月(?:(\d{1,2})日|(上旬|中旬|下旬|末))?(?:ごろ|頃)?(まで|から|に(?:再開|リニューアル|予定)|の予定)", t):
        y, mo = int(m[1]), int(m[2])
        d = int(m[3]) if m[3] else {"上旬": 10, "中旬": 20}.get(m[4], 28)
        if m[5] == "から" and not re.match(r"[^。]{0,8}予定|始まる予定", t[m.end():]):
            continue
        ato = t[m.end():m.end() + 30]
        if re.search(r"でした|だった|いました|ました|しています。定休", ato):
            continue
        if datetime.date(y, mo, min(d, 28) if mo == 2 else d) < kyou:
            out.append(t[max(0, m.start() - 12):m.end() + 14].replace("\n", " ").strip())
    return out


def lint():
    errs, warns = [], []
    ps = pages()
    import card
    errs += card.lint(sys.modules[__name__])
    import cam
    errs += cam.lint(sys.modules[__name__])
    import futari
    errs += futari.lint(sys.modules[__name__])
    import kun_tabi
    errs += kun_tabi.lint(sys.modules[__name__])
    import yumeguri
    errs += yumeguri.lint(sys.modules[__name__])
    import sugoshi
    errs += sugoshi.lint(sys.modules[__name__])
    import tabi
    errs += tabi.lint(sys.modules[__name__])
    import og
    e, w = og.lint(sys.modules[__name__])
    errs += e
    warns += w
    errs += lint_js(ps)
    # 開く見出しの「＋」は css が付ける。文にも書くと2つ並ぶ（2026-12-29）
    errs += [f"{p}: 開く見出しの文に「＋」が書いてある（印は css が付ける）" for p in ps if re.search(r"<summary[^>]*>(?:(?!</summary>).)*[＋+](?:(?!</summary>).)*</summary>", read(p), re.S)]
    for p in ps:
        if "参考・出典" in (src := re.sub(r"<script.*?</script>|<style.*?</style>", "", read(p), flags=re.S)):   # 本文で名前を挙げた公の資料は、出典欄かリンクに置く（2026-12-29）
            i_ = src.rindex("参考・出典")
            txt = html.unescape(re.sub(r"<[^>]+>", "", src[:i_])).replace("が挙げているのは、日本温泉協会による", "").replace("が根拠に挙げているのは、日本温泉協会による", "")   # 又聞きだと分かる書き方は、よい
            for na, saki in (("日本温泉協会", "spa.or.jp"), ("気象庁", "jma.go.jp"), ("観光庁", "mlit.go.jp"), ("環境省", "env.go.jp")):
                if na in txt and na not in re.sub(r"<[^>]+>", "", src[i_:]) and saki not in src:
                    errs.append(f"{p}: 本文に「{na}」とあるのに、出典欄に無い")
        for m_ in DEDOKORO.finditer(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</(?:p|li|h\d|td|dd|summary|div)>", "\n", re.sub(r"<(script|style|svg)\b.*?</\1>", "", read(p), flags=re.S))))):
            errs.append(f"{p}: 文中に出どころを書いている「{m_[0].strip()[:50]}」。事実をそのまま言うか「といわれます」にする")
        if "<!--yz:iro-->" not in read(p):
            errs.append(f"{p}: 色の決まり（css/iro.css）を読みこんでいない。yz.py build を実行する")
    sm = read("sitemap.xml")
    titles, descs = {}, {}
    ents = onsen_entries()
    listed = {e["url"] for e in ents}
    # 題名の絵（img/hero/）: 名前がページと合っているか、重すぎないか
    heroes = {hero_name(p) for p in ps if '<section class="art-hero">' in read(p)}
    heroes |= {"onsen-" + k for k in ONSEN_E if f"onsen-{k}.html" in ps}  # 温泉地の絵（build_onsen_figs）
    for f in sorted(glob.glob(os.path.join(ROOT, "img", "hero", "*"))):
        b = os.path.basename(f)
        if not b.endswith(".webp"):
            errs.append(f"img/hero/{b}: WebP ではない（_tools/hero_img.py で置く）")
        elif b[:-5] not in heroes:
            errs.append(f"img/hero/{b}: 対応するページがない（名前はページのファイル名から .html を取ったもの）")
        elif os.path.getsize(f) > 250 * 1024:
            warns.append(f"img/hero/{b}: 重い（{os.path.getsize(f) // 1024}KB）。_tools/hero_img.py で置き直す")
    for r in REGION_ORDER:
        if not os.path.exists(os.path.join(ROOT, "img", "gotochi", r + ".webp")):
            errs.append(f"img/gotochi/{r}.webp がない（地方ごとのゆずかんくん）")
    for e in ents:
        if os.path.exists(os.path.join(ROOT, e["url"])) and gotochi_tag(e["region"]) not in read(e["url"]):
            errs.append(f'{e["url"]}: 要約の箱の絵が、その地方（{REGION_LABEL[e["region"]]}）のゆずかんくんになっていない（yz.py build で直る）')
    for p in ps:
        s = read(p)
        # 開いて確かめられない「題名だけの出典」を混ぜない（古典・法律・国の公表資料など、実在がはっきりしているものだけ別）
        if p.startswith("onsen-") and p != "onsen-list.html" and "参考・出典" in s:
            _r = s[s.rindex("参考・出典"):]
            for _l in re.findall(r"<li[^>]*>.*?</li>", _r[:_r.find("</ul>")], re.S):
                if 'href="http' not in _l and not re.search("小倉百人一首|万葉集|志賀直哉|日本書紀|ユネスコ世界遺産|文化庁「|気象庁", re.sub("<[^>]+>", "", _l)):
                    errs.append(f"{p}: リンクの無い出典「{re.sub('<[^>]+>', '', _l).strip()[:40]}」")
        E = lambda m: errs.append(f"{p}: {m}")
        W = lambda m: warns.append(f"{p}: {m}")
        if p.startswith("onsen-") and p != "onsen-list.html" and kurikaeshi(s):
            W(f"書き出しが本文と同じ文「{kurikaeshi(s)}」。書き出しは、どんな所かだけを短く書く")
        for m in sugita(read(p)):
            W(f"日付が過ぎた文「{m}」。いまの案内を公式で確かめて直す")
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        d = re.search(r'<meta name="description" content="(.*?)"', s, re.S)
        c = re.search(r'<link rel="canonical" href="(.*?)"', s)
        if not t:
            E("title がない")
        else:
            tt = t.group(1).strip()
            titles.setdefault(tt, []).append(p)
            if len(tt) > 60:
                W(f"title が長い（{len(tt)}字）")
            if re.search(r"mg|ベクレル|溶存物質|イオン|リットル|pH ?\d", tt) and p != "articles/ph-toha.html":
                W("title に単位や成分の数字がある（検索する人が知りたいことを先に書く）")
            if "温泉のトリセツ" in tt:
                E("title に旧サイト名")
        if p not in NO_INDEX and 'name="robots" content="noindex' not in s:
            if not d:
                E("description がない")
            else:
                descs.setdefault(d.group(1), []).append(p)
                if not 50 <= len(d.group(1)) <= 130:
                    W(f"description の長さ（{len(d.group(1))}字）")
            want = BASE_URL + ("" if p == "index.html" else "articles/" if p == "articles/index.html" else p)
            if not c or c.group(1) != want:
                E(f"canonical が違う（{c.group(1) if c else 'なし'}）")
            loc = "" if p == "index.html" else "articles/" if p == "articles/index.html" else p
            if f"<loc>{BASE_URL}{loc}</loc>" not in sm:
                E("sitemap に未掲載")
            if "G-RBK9D4LMJ1" not in s:
                E("GA4 タグがない")
            elif "ga-disable-G-RBK9D4LMJ1" not in s:
                E("手元での確認がアクセス数に入る（GA4 の設定の前に ga-disable の1文を入れる）")
        if len(re.findall(r"<h1[\s>]", s)) != 1:
            E("h1 が1つでない")
        if 'name="viewport"' not in s:
            E("viewport がない")
        for b in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S):
            try:
                json.loads(b)
            except Exception as ex:
                E(f"JSON-LD が壊れている（{ex}）")
        base = os.path.dirname(p)
        for h in set(re.findall(r'(?:href|src|poster)="([^"#?]+)(?:[#?][^"]*)?"', s)):
            if re.match(r"(https?:|mailto:|tel:|data:|//|javascript:)", h) or "${" in h:
                continue
            if not os.path.exists(os.path.normpath(os.path.join(ROOT, h.lstrip("/")) if h.startswith("/") else os.path.join(ROOT, base, h))):
                E(f"リンク切れ {h}")
        for m in re.finditer(r'<img[^>]*src="([^"]+\.(?:png|jpe?g))"', s):
            f = os.path.normpath(os.path.join(ROOT, base, m.group(1)))
            if os.path.exists(f) and os.path.getsize(f) > 400_000:
                E(f"重い画像 {m.group(1)}（{os.path.getsize(f)//1000}KB）")
        vt = visible_text(s)
        if re.search(r"\{\{|\}\}", vt):
            E("雛形の印（{{ }}）が文字のまま出ている。_tools/ の雛形を直して build する")
        # 直すときの覚え書きが、文のまま公開されていないか（2026-12-27 万座の「（上野駅からの一文は、そのまま残す）」）
        for m in re.finditer(r"（[^（）]{0,40}(?:そのまま残す|一文は|変えない|差しかえる|要確認|未確認|TODO|メモ：|ここに)[^（）]{0,20}）", re.sub(r"<[^>]+>", "", s)):
            E(f"作業用の覚え書きに見える文「{m[0]}」")
        # 酸性泉・硫黄泉は、肌の弱い人が「避ける場合」に当たる（環境省の基準）。試すようにすすめない（2026-12-27）
        if "酸性泉" in vt or "硫黄泉" in vt:
            for m in re.finditer(r"(?:肌[のが]|皮膚[のが]|敏感)[^。]{0,8}(?:弱い|敏感|肌)[^。]{0,40}(?:ためし|試し|短めに|短時間|少しずつ|ひかえ|控え|気をつけてね|注意が必要)[^。]{0,20}", vt):
                E(f"酸性泉・硫黄泉のページで、肌の弱い人に試すようすすめている「{m[0][:50]}」（医師に相談、にする）")
        if p != "404.html" and "<footer" not in s:
            E("フッターがない")
        for t in script_text(s):
            for w in BANNED:
                if w in t:
                    tail = t[t.index(w) + len(w):][:14]
                    (W if any(h in tail for h in HEDGE) else E)(f"スクリプトの中の文に効能の言い切り「{w}」: {t[:40]}")
            for w in DISEASE + SCRIPT_WATCH:
                if w in t:
                    W(f"スクリプトの中の文に「{w}」（出典と言い切りを確かめる）: {t[:40]}")
        # 予約リンクのかたまりごとに、見出しの横の「PR」の札が要る（フッターの一文だけでは足りない）
        if "a8.net" in s and 'class="pr-tag"' not in s:
            E("予約リンクがあるのに「PR」の札（pr-tag）がない")
        if re.search(r'<a\b(?![^>]*sponsored)[^>]*a8\.net[^>]*>', s):
            E('予約リンクに rel="sponsored nofollow noopener" がない')
        if "効果が期待できる症状" in vt:
            E("適応症の見出しが古い形（「適応症」だけにする）")
        # 押しボタンの説明（title）と検索結果に出る説明（description）も読まれる文なので、同じ決まりで見る
        vt = vt + " " + " ".join(re.findall(r'\btitle="([^"]*)"', s)) + " " + " ".join(re.findall(r'<meta name="description" content="([^"]*)"', s))
        for w in DISEASE:
            if w in vt:
                W(f"病名「{w}」がある（効くと読めないか確かめる）")
        for w in BANNED:
            for m in re.finditer(re.escape(w), vt):
                tail = vt[m.end():m.end() + 24]
                (W if any(h in tail for h in HEDGE) else E)(f"効能の言い切り「{vt[max(0, m.start() - 12):m.end() + 8].strip()}」")
        if EMOJI.search(vt):
            E("絵文字がある")
        if re.search(r"\\[\dntr]|\bundefined\b|\bNaN\b", re.sub(r"<[^>]*>", "", re.sub(r"<(script|style)\b.*?</\1>", "", s, flags=re.S))):
            E("本文に、壊れた文字（\\1・undefined など）がある")
        for col in OLD_COLORS:
            if col in s:
                E(f"旧配色 {col}")
        for m in re.finditer(r"font-size:\s*(\d+(?:\.\d+)?)px", s):
            if float(m.group(1)) < 15:
                W(f"15px 未満の文字（{m.group(1)}px）")
                break
        if "kuyuta-uchiha.github.io" in s:
            E("旧URLが残っている")
        if p.startswith("onsen-") and p != "onsen-list.html":
            if p not in listed:
                E("温泉地一覧（ONSEN配列）に未掲載")
            for need, label in (("FAQPage", "FAQの構造化データ"), ("BreadcrumbList", "パンくずの構造化データ"),
                                ("ref-section", "参考・出典"), ("disclaimer-bar", "免責バー"), ("a8.net", "予約リンク"),
                                ("yz-footer", "フッター")):
                if need not in s:
                    E(f"{label}がない")
    for it in json.loads(read("_tools/senshitsu.json"))["items"]:
        p = f"articles/{it['slug']}.html"
        s = read(p) if os.path.exists(os.path.join(ROOT, p)) else ""
        for need, label in (("FAQPage", "FAQの構造化データ"), ("BreadcrumbList", "パンくずの構造化データ"),
                            ("参考・出典", "参考・出典"), ("disclaimer-bar", "免責バー"), ("env.go.jp", "環境省の出典")):
            if need not in s:
                errs.append(f"{p}: {label}がない")
    # 読みもの（記事・泉質の解説・掛け流し）は、外枠と幅を css/yomimono.css の決まりにそろえる
    import yomimono
    import hikaku
    yomi = (list(yomimono.PAGES) + [f"articles/{it['slug']}.html" for it in json.loads(read("_tools/senshitsu.json"))["items"]]
            + hikaku.pages(sys.modules[__name__]))
    for p in hikaku.pages(sys.modules[__name__]):
        s = read(p) if os.path.exists(os.path.join(ROOT, p)) else ""
        for need, label in (("FAQPage", "FAQの構造化データ"), ("BreadcrumbList", "パンくずの構造化データ"),
                            ('rel="sponsored nofollow noopener"', "予約リンクの rel"), ('class="pr-tag"', "PR の札")):
            if need not in s and not (s.count("#yado") > 1 and need in ('rel="sponsored nofollow noopener"', 'class="pr-tag"')):
                errs.append(f"{p}: {label}がない")
    for p in yomi:
        s = read(p) if os.path.exists(os.path.join(ROOT, p)) else ""
        for need, label in (("/css/yomimono.css", "共通スタイル（css/yomimono.css）"), ('class="art-hdr"', "共通のヘッダー"),
                            ("disclaimer-bar", "免責バー"), ('class="art-bread"', "パンくず"), ('class="art-hero"', "題名の帯"),
                            ('class="art-body"', "本文の枠"), ('class="art-notice"', "誤りの連絡先"), ('class="art-footer"', "共通のフッター")):
            if need not in s:
                errs.append(f"{p}: {label}がない（python3 _tools/yomimono.py でそろえる）")
        n_refs = s.count('class="art-refs"')
        if n_refs != 1:
            errs.append(f"{p}: 参考・出典が1つでない（{n_refs}個）")
        if s.find("/css/yomimono.css") < s.rfind("</style>"):
            errs.append(f"{p}: 共通スタイルは、ページ内の <style> より後に読み込む")
    # 診断のタイプ別ページ（共有の着地ページ）。検索には出さず、共有カードの画像が要る
    import shindan
    for p in shindan.pages(sys.modules[__name__]):
        s = read(p) if os.path.exists(os.path.join(ROOT, p)) else ""
        key = os.path.basename(p)[:-5]
        card = os.path.join(ROOT, "img", "og", f"shindan-{key}.png")
        if 'name="robots" content="noindex' not in s:
            errs.append(f"{p}: noindex がない（build を実行する）")
        if not os.path.exists(card):
            errs.append(f"{p}: 共有カードの画像がない（img/og/shindan-{key}.png。_tools/shindan_card.html を1200x630で撮る）")
        elif os.path.getsize(card) > 400_000:
            errs.append(f"{p}: 共有カードの画像が重い（{os.path.getsize(card)//1000}KB）")
    for e in ents:
        s = read(e["url"]) if os.path.exists(os.path.join(ROOT, e["url"])) else ""
        if s and "<!--yz:sen-->" not in s:
            errs.append(f"{e['url']}: 泉質の解説へのリンクがない（build を実行する）")
    for e in ents:
        if not os.path.exists(os.path.join(ROOT, e["url"])):
            errs.append(f"onsen-list.html: 一覧にあるがファイルがない {e['url']}")
    names = {}
    for e in ents:
        names.setdefault(e["name"], []).append(e["url"])
    for k, v in names.items():
        if len(v) > 1:
            errs.append(f"onsen-list.html: 同じ温泉地が重複 {k} {v}")
    for k, v in titles.items():
        if len(v) > 1:
            errs.append(f"title が重複: {v}")
    for k, v in descs.items():
        if len(v) > 1:
            errs.append(f"description が重複: {v}")
    for w in warns:
        print("注意 ", w)
    for e in errs:
        print("エラー", e)
    print(f"lint: {len(ps)} ページ / エラー {len(errs)} / 注意 {len(warns)}")
    return 1 if errs else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if cmd == "photo":
        photo(sys.argv[2], sys.argv[3])
        sys.exit(0)
    if cmd == "stats":
        stats()
        sys.exit(0)
    if cmd in ("build", "all"):
        build()
    if cmd in ("lint", "all"):
        sys.exit(lint())
