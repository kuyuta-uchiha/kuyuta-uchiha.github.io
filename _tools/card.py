"""湯ふだ（前の名前は泉質カード）: 温泉地ページの題名のすぐ下に、泉質・pH・泉温を1枚で見せる枠を入れる。

中身は _tools/cards.json（温泉地ごとに、出典で確かめてから足す）。見た目は css/card.css。
yz.py build から呼ぶ。<!--yz:card--> の間と <!--yz:cardcss--> の行は手で直さない。
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
# 液性の区分（環境省「鉱泉分析法指針（平成26年改訂）」。articles/ph-toha.html と同じ区切り）
ZONES = [(0, 3, "酸性"), (3, 6, "弱酸性"), (6, 7.5, "中性"), (7.5, 8.5, "弱アルカリ性"), (8.5, 14, "アルカリ性")]
HITO = re.compile(r"[ \t]*<!--yz:hito-->.*?<!--/yz:hito-->\n?", re.S)
LEAD = re.compile(r'<p class="art-lead">.*?</p>\n', re.S)   # 書き出し。湯ふだは、このすぐ下に置く（景色が先、数字はあと）
BLOCK = re.compile(r"\n?[ \t]*<!--yz:card-->.*?<!--/yz:card-->\n?", re.S)
CSS_LINE = '<!--yz:cardcss--><link rel="stylesheet" href="/css/card.css?v=7">\n'
CSS_RE = re.compile(r"<!--yz:cardcss-->[^\n]*\n")
KINKI = "https://www.env.go.jp/nature/onsen/pdf/2-5_p_11.pdf"
LOC = re.compile(r'<p class="art-loc">[^<]*</p>\n')
REQUIRED = ("formal", "ph", "ph_note", "temp", "temp_note", "checked")
SCOPE = re.compile(r"幅|平均|源泉|分析|測定|時点|宿|浴場|分類|案内|計画書|施設|調べ|の値|の湯|の泉温|混合泉|外湯|号井|数値なし|最高|記載なし")
# 数字が公表されていないとき、数字の代わりに書いてよい言葉（pH は液性の区分の名前も可）
NO_NUM = ("記載なし", "源泉による")
ZONE_NAMES = [z[2] for z in ZONES]


def load():
    d = json.load(open(os.path.join(HERE, "cards.json"), encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


def _nums(ph):
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", ph)]


def _zone(v):
    for i, (_, hi, _n) in enumerate(ZONES):
        if v < hi:
            return i
    return len(ZONES) - 1


def _span(ph):
    """pH の書き方から、帯で塗る区分の範囲（はじめ, おわり）を返す。分からなければ None。"""
    if ph in ZONE_NAMES:
        i = ZONE_NAMES.index(ph)
        return i, i
    n = _nums(ph)
    return (_zone(min(n)), _zone(max(n))) if n else None


def ph_label(ph):
    a, b = _span(ph)
    return ZONES[a][2] if a == b else f"{ZONES[a][2]}〜{ZONES[b][2]}"


def _scale(ph):
    if not _span(ph):
        return ""
    a, b = _span(ph)
    segs = "".join('<i%s style="flex:%s"></i>' % (' class="on"' if a <= i <= b else "", hi - lo)
                   for i, (lo, hi, _n) in enumerate(ZONES))
    return (f'<div class="sq-scale" role="img" aria-label="pHの区分は{ph_label(ph)}"><div class="seg">{segs}</div>'
            '<div class="lbs"><span class="lb" style="left:0">酸性</span>'
            '<span class="lb" style="left:48.2%;transform:translateX(-50%)">中性</span>'
            '<span class="lb" style="right:0">アルカリ性</span></div></div>')


def _ph_big(ph):
    if ph in NO_NUM:
        return f'<small>{ph}</small>'
    link = f' <a href="articles/ph-toha.html">{ph_label(ph)}</a>'
    return link.replace("<a ", '<a style="margin-left:0" ') if ph in ZONE_NAMES else _big(ph) + link


def _big(v):
    if v in NO_NUM:
        return f"<small>{v}</small>"
    m = re.match(r"^([0-9.,〜]+)(.*)$", v)
    if not m:
        return html.escape(v)
    return html.escape(m.group(1)) + (f"<small>{html.escape(m.group(2))}</small>" if m.group(2) else "")


def _date(d):
    y, m, dd = d.split("-")
    return f"{int(y)}年{int(m)}月{int(dd)}日"


def check(slug, c, types):
    """カードのデータの決まり。破っていたら理由のリストを返す。"""
    errs = []
    for k in REQUIRED:
        if not str(c.get(k, "")).strip():
            errs.append(f"cards.json {slug}: {k} が無い")
    if errs:
        return errs
    n = _nums(c["ph"])
    if c["ph"] not in NO_NUM and c["ph"] not in ZONE_NAMES and (not n or min(n) < 0 or max(n) > 14):
        errs.append(f"cards.json {slug}: pH は0〜14の数字で書く（{c['ph']}）")
    if c["temp"] not in NO_NUM and (not re.search(r"\d", c["temp"]) or not c["temp"].endswith("℃")):
        errs.append(f"cards.json {slug}: 泉温は数字と℃で書く（{c['temp']}）")
    for k in ("ph_note", "temp_note"):
        if not SCOPE.search(c[k]):
            errs.append(f"cards.json {slug}: {k} に、何の数字か（幅・平均・源泉名など）を書く")
        if not re.search(r"（.+）", c[k]):
            errs.append(f"cards.json {slug}: {k} に、出どころを（ ）で書く")
        if len(c[k]) > 32:
            errs.append(f"cards.json {slug}: {k} は32字まで（いま{len(c[k])}字）")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["checked"]):
        errs.append(f"cards.json {slug}: checked は YYYY-MM-DD")
    if not types:
        errs.append(f"cards.json {slug}: 温泉地一覧に泉質（type）が無い")
    return errs


# 湯めぐり帳のはんこを押す所。湯ふだの一番下に置く。湯ふだがまだ無い温泉地のページには、これだけを枠つきで入れる
BOX = '''      <div class="yu-osu%s" id="hanko" data-yu="%s" hidden>
        <p><b>この湯に入ったら</b><span role="status"></span></p>
        <button type="button" aria-label="はんこを押す"><i aria-hidden="true"></i><span>押す</span></button>
      </div>
      <p class="yu-iki" hidden><button type="button" aria-pressed="false">行ってみたい湯に残す</button><span role="status"></span></p>
'''
JS_LINE = '    <script src="js/yumeguri.js?v=40" defer></script>\n'


def _short(note):
    """湯ふだに出す補足。出どころの（ ）は外す（出どころは下の表と参考文献にある）。"""
    return re.sub(r"（[^（）]*）", "", note)


def _none(k):
    return f'      <p class="sq-none"><span>{k}</span>記載なし</p>\n'


def _rows(c):
    """pH と泉温の欄。「記載なし」は1行にたたみ、両方無ければ1つにまとめる。"""
    if c["ph"] == c["temp"] == "記載なし":
        return _none("pH・泉温")
    out = ""
    for k, v, note, big, scale in (("pH", c["ph"], c["ph_note"], _ph_big, _scale(c["ph"])),
                                   ("泉温", c["temp"], c["temp_note"], _big, "")):
        if v == "記載なし":
            out += _none(k)
            continue
        out += (f'      <div class="sq-row">\n        <span class="sq-k">{k}</span>\n        <span class="sq-v">{big(v)}</span>\n'
                f'        <span class="sq-n">{html.escape(_short(note))}</span>\n' + (f"        {scale}\n" if scale else "") + "      </div>\n")
    return out


def table_id(body):
    """泉質データの表がある見出しの id。古いページでは s1 でないことがある。"""
    for i, t in re.findall(r'<h2[^>]*id="(s\d+)"[^>]*>([^<]*)', body):
        if "データ" in t:
            return i
    return "s1"


def render(slug, name, types, c, sen_slug, tid="s1"):
    chips = ""
    for t in types:
        sl = sen_slug(t)
        chips += f'<li><a href="articles/{sl}.html">{html.escape(t)}</a></li>' if sl else f"<li><span>{html.escape(t)}</span></li>"
    return f'''    <!--yz:card-->
    <section class="sq-card" aria-label="{html.escape(name)}の湯ふだ">
      <p class="sq-label"><b>{html.escape(name)}</b><span>湯ふだ</span></p>
      <div class="sq-row">
        <span class="sq-k">泉質</span>
        <ul class="sq-chips">{chips}</ul>
      </div>
{_rows(c)}      <p class="sq-foot"><span><a href="#{tid}">くわしい表を見る</a></span></p>
{BOX % ("", slug)}    </section>
{JS_LINE}    <!--/yz:card-->
'''


def hitokoto(yz, slug):
    """絵の下の一言。診断と同じ文（_tools/shindan.json の chi）を使う"""
    import json
    d = json.loads(yz.read("_tools/shindan.json"))
    t = d["chi"].get(slug, {}).get("t") or d["hito"].get(slug)
    assert t, f"{slug}: _tools/shindan.json の chi か hito に、一言が無い"
    return f'    <!--yz:hito--><p class="onsen-hito">{yz.kire(t)}</p><!--/yz:hito-->\n'


def build(yz):
    """cards.json にある温泉地のページへカードを入れる。無い温泉地のページからは外す。入れた数を返す。"""
    cards = load()
    items = json.load(open(os.path.join(HERE, "senshitsu.json"), encoding="utf-8"))["items"]

    def sen_slug(t):
        for it in items:
            if any(k in t for k in it["keys"]):
                return it["slug"]
        return None

    n = 0
    for e in yz.onsen_entries():
        slug = e["url"][len("onsen-"):-len(".html")]
        s = yz.read(e["url"])
        body = CSS_RE.sub("", BLOCK.sub("\n", s) if "<!--yz:card-->" in s else s)
        body = HITO.sub("", body)
        body = re.sub(r"<!--yz:tashika-->.*?<!--/yz:tashika-->", "", body, flags=re.S)
        m = LOC.search(body)
        assert m and LEAD.search(body), f"{slug}: 所在地か書き出しの行が無い"
        body = body[:m.end()] + hitokoto(yz, slug) + body[m.end():].lstrip("\n")
        c = cards.get(slug)
        types = [t for t in re.sub(r"他$", "", e["type"]).split("・") if t]
        if c and not check(slug, c, types) and 'id="s1"' in body:
            m = LEAD.search(body)
            body = body[:m.end()] + render(slug, e["name"], types, c, sen_slug, table_id(body)) + body[m.end():].lstrip("\n")
            body = body.replace("</head>", CSS_LINE + "</head>", 1)
            n += 1
            # 注意書きと確かめた日は、泉質データの表のすぐ下に置く（湯ふだを短くする）
            i = body.index("</table>", body.index(f'id="{table_id(body)}"')) + len("</table>")
            # 硫黄泉・酸性泉は、環境省の基準で入浴を避ける場合が決まっている。本文に書いていないページには、ここで1文を足す
            kinki = [t for t in ("硫黄泉", "酸性泉") if t in types]
            kinki = "" if not kinki or "過敏" in body else (f'{"と".join(kinki)}は、肌や粘膜が敏感な人と、肌の乾燥が気になる高齢の人は、入浴を避ける泉質とされています（<a href="{KINKI}" target="_blank" rel="noopener">環境省の基準</a>）。')
            body = body[:i] + f'<!--yz:tashika--><p class="tashika">{html.escape(c.get("yu", "湯の成分は、源泉や浴場によって変わることがあります。"))}くわしくは、浴場の温泉分析書でお確かめください。{kinki}泉質の資料を確かめた日は、{_date(c["checked"])}です。</p><!--/yz:tashika-->' + body[i:]
        else:
            m = LEAD.search(body)
            body = body[:m.end()] + "    <!--yz:card-->\n" + BOX % (" hitori", slug) + JS_LINE + "    <!--/yz:card-->\n" + body[m.end():].lstrip("\n")
            body = body.replace("</head>", CSS_LINE + "</head>", 1)
        if body != s:
            yz.write(e["url"], body)
    return n


def lint(yz):
    errs = []
    cards = load()
    entries = {e["url"][len("onsen-"):-len(".html")]: e for e in yz.onsen_entries()}
    for slug, c in cards.items():
        if slug not in entries:
            errs.append(f"cards.json {slug}: 温泉地一覧に無い")
            continue
        e = entries[slug]
        types = [t for t in re.sub(r"他$", "", e["type"]).split("・") if t]
        errs += check(slug, c, types)
        s = yz.read(e["url"])
        if 'class="sq-card"' not in s:
            errs.append(f"{e['url']}: 湯ふだが入っていない（題名の下の所在地か、泉質データの表 id=\"s1\" が見つからない）")
    for e in entries.values():
        if 'class="yu-osu' not in yz.read(e["url"]):
            errs.append(f"{e['url']}: 湯めぐり帳のボタンが入っていない（題名の下の所在地が見つからない）")
    return errs
