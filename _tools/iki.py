"""温泉地ページの「行き方と宿」。_tools/iki.json（公式で確かめた行き方）から作り、よくある質問の前に置く。

- hoka_t＝hoka の見出し（無ければ「ほかの行き方」）
- hoka＝図（tabi.json の michi）に入らない行き方や、乗るときの決まり。densha には全部を書き、図と hoka の数字が densha と同じことを確かめる
- densha＝電車とバス、kuruma＝車、chui＝知らないと困ること、src＝確かめたページ、checked＝確かめた日
- toku＝大きな駅や空港からの時間（lab＝見出し、t＝文、src・name＝公式の出典。src2・name2 もあれば出す）。いちばん上に出す。自分で足し算をしない
- 宿のリンクは、そのページの横の欄（.booking-box）と同じものを使う。スマホでは横の欄を出さず、ここだけに出す（css/iro.css）
<!--yz:iki--> の間は手で直さない。
"""
import html
import json
import re

BLOCK = re.compile(r"[ \t]*<!--yz:iki-->.*?<!--/yz:iki-->\n?", re.S)
CHIKA = re.compile(r"[ \t]*<!--yz:chika-->.*?<!--/yz:chika-->\n?", re.S)   # 湯ふだの下の、行き方と宿への近道
MOKUJI = re.compile(r"\n?[ \t]*<!--yz:ikitoc-->.*?<!--/yz:ikitoc-->", re.S)
ANCHOR = '<div class="faq-section"'
e = html.escape


def michi_gyo(v):
    """東京などからの時間を1行で。(どこから, "◯◯駅まで、", "約1時間30分")。区間と時間が1つずつの、公式の案内の文があるときだけ"""
    lab = (v.get("toku") or {}).get("lab", "")
    w = (v.get("toku") or {}).get("t", "").split("。")[0]
    haba = re.search(r"^(?:[^、]*?から)?([^、から]+?)まで(?:は|、).*?(約\d+時間)から(\d+時間\d+分)です$", w)
    m = re.match(r"(?:[^、]*?から)?([^、から]+?)まで(?:は|、).*?((?:約|最速約|最速|最短約|最短)?(?:\d+時間)?(?:\d+分)?)です$", w) if len(re.findall(r"\d+(?:時間|分)(?:\d+分)?", w)) == 1 else None
    if haba:
        g = (lab, haba[1], haba[2] + "〜" + haba[3])
    elif m and m[2]:
        g = (lab, m[1], m[2])
    elif v.get("tokyo"):   # 駅までの時間（一覧の「東京から」と同じ数字）
        de, tsuki, ji = v["tokyo"]
        g = (de.removesuffix("駅") + "から", tsuki, ji)
    else:
        return None
    # 60分をこえる時間は「1時間15分」の形にそろえる
    ji = re.sub(r"(?<![時間\d])(\d{2,3})分", lambda m: m[0] if int(m[1]) < 60 else f"{int(m[1]) // 60}時間" + (f"{int(m[1]) % 60}分" if int(m[1]) % 60 else ""), g[2])
    return g[0], g[1] + "まで、", (_nori(v, g[2]) if g[1].endswith("駅") else "") + ji


def _nori(v, ji):
    """その時間を乗っていくもの（新幹線・特急）。乗りかえをふくむ時間には付けない（2026-12-29 ゆりこの指摘「何に乗るのかがない」）"""
    t = (v.get("toku") or {}).get("t", "") + "。" + v.get("densha", "")
    i = t.find(ji)
    bun = t[t.rfind("。", 0, i) + 1:i] if i >= 0 else ""
    if not bun or re.search(r"乗り(?:か|換)え|新幹線と|特急と|あわせて|バス", bun):
        return ""
    return "新幹線で" if "新幹線" in bun else "特急で" if "特急" in bun else ""


def _bun(t):
    """2つ以上の文が続くときは、1文ずつ間をあける（寝る前に、目で拾えるように。1文めだけ少し太い＝css/iro.css）。かっこや「」の中の「。」では切らない。"""
    f, k, x = [], 0, ""
    for c in t:
        x += c
        k += (c in "（「") - (c in "）」")
        if c == "。" and k == 0:
            f.append(x)
            x = ""
    f += [x] if x else []
    return e(t) if len(f) < 2 else "".join(f'<span class="iki-b">{e(q)}</span>' for q in f)


def _date(d):
    y, m, dd = d.split("-")
    return f"{y}年{int(m)}月{int(dd)}日"


KOKO = '        <p class="iki-koko"><b class="ph">ここからは、</b><b class="ph">広告ではない案内です。</b></p>\n'


def build(yz):
    data = json.loads(yz.read("_tools/iki.json"))
    import tabi, cam
    zu = tabi.load(yz)
    n = 0
    for ent in yz.onsen_entries():
        url, name = ent["url"], ent["name"]
        slug = url[len("onsen-"):-len(".html")]
        s0 = yz.read(url)
        s = re.sub(r"<!--yz:ikiref-->.*?<!--/yz:ikiref-->", "", CHIKA.sub("", MOKUJI.sub("", BLOCK.sub("", s0))), flags=re.S)
        d = data.get(slug, {})
        # 電車とバスは、駅と乗り物の図にできる所は図で出す（_tools/tabi.json の michi。数字が元の文と同じことを確かめる）
        m = zu.get(slug, {}).get("michi")
        kazu = lambda t: sorted(set(re.findall(r"\d+", t)))
        assert not m or kazu("".join(a + b for a, b in m) + d.get("hoka", "")) == kazu(d.get("densha", "")), f"{slug}: michi の数字が、行き方の文とちがう"
        # 「出かける前に」が長い町は、【見出し】で分けて書く。車の人、バスの人、施設ごとに、要る所だけ読める（2026-12-27）
        wake = lambda t, x: [(a, b) for a, b in re.findall(r"【(.+?)】([^【]+)", x)] or [(t, x)]
        gyo_ = lambda a, b: f'<dt class="ik-ako"></dt><dd class="ik-ako"><details><summary>{a[1:]}</summary>{_bun(b)}</details></dd>' if a[0] == "＋" else f"<dt>{a}</dt><dd>{_bun(b)}</dd>"
        rows = "".join("".join(gyo_(a, b) for a, b in wake(t, d[k])) for k, t in (("densha", "電車とバス"), ("hoka", d.get("hoka_t", "ほかの行き方")), ("kuruma", "車"), ("chui", "出かける前に")) if d.get(k) and k != ("densha" if m else "hoka"))
        q = d.get("toku")
        toku = f'<dt>{e(q["lab"])}</dt><dd>{_bun(q["t"])}</dd>' if q else ""
        if toku and not m:   # 図が無い所は、下の表の1行目に入れる（線が二重にならない）
            rows, toku = toku + rows, ""
        toku = toku and f"<dl>{toku}</dl>"
        yado = re.search(r'<div class="booking-box">(.*?)</div>\s*(?:<p class="booking-hoka">.*?</p>|</aside>)', s, re.S)
        assert yado and s.count(ANCHOR) == 1, f"{url}: 宿の欄か、よくある質問の置き場が無い"
        links = "".join(re.findall(r'<a class="booking-link".*?</a>', yado[1], re.S))
        hoka = re.search(r'<p class="booking-hoka">.*?</p>', s, re.S)
        src = "<br>".join(f'<a href="{e(d[u])}" target="_blank" rel="noopener">{e(d[u + "_name"])}</a>' for u in ("src", "src2") if d.get(u))
        if q:
            src += "".join(f'<br><a href="{e(q[u])}" target="_blank" rel="noopener">{e(q[t])}</a>' for u, t in (("src", "name"), ("src2", "name2")) if q.get(u) and q[u] not in (d.get("src"), d.get("src2")))
        # ゆこゆこネットも予約サイトなので「PR」の側に置く。「広告ではない案内です」の下は、町と宿の公式だけ
        hk = re.sub(r"^<p[^>]*>|</p>$", "", hoka[0]) if hoka else ""
        hk = [x for x in hk.split("<br>") if x]
        yuko = "".join(f'        <p class="booking-hoka">{x}</p>\n' for x in hk if "yukoyuko" in x)
        hito = "<br>".join(x for x in hk if "yukoyuko" not in x)
        hito = hito and f'<p class="booking-hoka">{hito}</p>'
        rows_m = rows or m
        # 予約サイトのほかに、町の公式の「宿の一覧」か、宿の公式サイト（広告ではない）
        y = d.get("yado")
        koushiki = (f'        <p class="iki-yado-k"><b class="ph">この町の宿だけを</b><b class="ph">見くらべるなら、</b><a href="{e(y[0])}" target="_blank" rel="noopener"><span>{e(y[1])}の<wbr><b class="ph">「宿の案内」</b></span></a></p>\n' if y and y[2] == "i"
                    else f'        <p class="iki-yado-k"><a href="{e(y[0])}" target="_blank" rel="noopener">宿の公式サイトを見る</a></p>\n' if y else "")
        # 予約がいる時期のある町は、行き方の表のすぐ下に、公式の予約の案内への入り口を置く（広告ではない）
        yo = d.get("yoyaku")
        yoyaku = f'      <p class="iki-yoyaku"><a href="{e(yo["u"])}" target="_blank" rel="noopener">{e(yo["t"])}</a><small>{e(yo["s"])}</small></p>\n' if yo else ""
        midashi = f"{name}への行き方" if rows_m else f"{name}の宿"
        block = (f'    <!--yz:iki--><section class="yz-iki" id="iki">\n      <h2>{e(midashi)}</h2>\n'
                 + ((f"      {toku}\n" if toku else "") + (f"      {tabi.michi(m)}\n" if m else "") + (f"      <dl>{rows}</dl>\n" if rows else "") + yoyaku + f"      <p class=\"iki-src\">行き方を確かめた日は、{_date(d['checked'])}です。<span class=\"nwx\">時刻や運休は、</span><span class=\"nwx\">出かける前にも</span><span class=\"nwx\">ご確認を。</span></p>\n      <details class=\"iki-d\"><summary>行き方の出典</summary><p class=\"iki-src\">{src}</p></details>\n" if rows_m else "")
                 + f'      <div class="iki-yado" id="yado">\n        <p class="iki-yado-t">{e(name)}の宿をさがす<span class="pr-tag" title="広告">PR</span></p>\n'
                 f'        <p class="iki-yado-s"><b class="ph">サイトが開いたら、</b><b class="ph">「{e(name)}」で</b><b class="ph">さがしてください。</b></p>\n        <div class="iki-yado-l">{links}</div>\n{yuko}{koushiki and KOKO + koushiki}      </div>\n'
                 + ((KOKO if not koushiki else "") + f"      {hito}\n" if hito else "") + cam.botan(yz, slug) + "    </section><!--/yz:iki-->\n")
        i = s.index(ANCHOR)
        i = s.rfind("\n", 0, i) + 1
        s = s[:i] + block + s[i:]
        k = s.index('<div class="booking-box">')   # 目次は、宿の欄のすぐ上にある
        j = s.rfind("</a>", 0, k)
        assert s.rfind('<div class="toc">', 0, j) > 0, f"{url}: 目次が無い"
        s = s[:j + 4] + f'\n<!--yz:ikitoc-->      <a href="#iki">{e(midashi)}</a>' + (f'\n      <a href="#yado">{e(name)}の宿をさがす</a>' if rows_m else "") + "<!--/yz:ikitoc-->" + s[j + 4:]
        # 目次の中身は、本文の見出し（id のある h2）から毎回作る。手で直さない
        h2 = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', s[s.index('<div class="art-main">'):s.index("<!--yz:iki-->")], re.S)
        assert len(h2) > 1 and len({i for i, _ in h2}) == len(h2), f"{url}: 見出しの id が足りないか、重なっている"
        t = s.index('<div class="toc-title">')
        t = s.index("</div>", t) + 6
        s = s[:t] + "".join(f'\n      <a href="#{i}">{re.sub("<[^>]+>", "", x).strip()}</a>' for i, x in h2) + "\n" + s[s.index("<!--yz:ikitoc-->"):]
        # 構造化データの Article に、何の土地の話か（about）を添える
        ab = json.dumps({"@type": "TouristDestination", "name": name, "address": {"@type": "PostalAddress", "addressRegion": ent["pref"], "addressCountry": "JP"}}, ensure_ascii=False, separators=(",", ":"))
        s, n_ab = re.subn(r'("@type": ?"Article", ?)(?:"about":\{"@type":"TouristDestination".*?\}\}, ?)?', lambda m: m[1] + '"about":' + ab + ",", s, count=1)
        assert n_ab == 1, f"{url}: 構造化データの Article が無い"
        k = "<!--/yz:card-->\n"
        assert s.count(k) == 1, f"{url}: 湯ふだが無い"
        mg = michi_gyo(d)
        saki = d.get("saki", "")   # 駅から先（駅までの時間が無い所は、近くの駅からの行き方）。数字は行き方の文にあるものだけ
        assert saki and set(kazu(saki)) <= set(kazu(" ".join([d.get("densha", ""), d.get("kuruma", ""), d.get("chui", ""), (q or {}).get("t", "")]))), f"{slug}: iki.json の saki が無いか、数字が行き方の文に無い"
        mj = f'<span class="chika-j">{mg[0] + "<wbr><i class='jk'>" + mg[1] + "</i><wbr><i class='jk'>" + mg[2] + "</i><br>" if mg else ""}{re.sub(r"(<wbr>)?([0-9]+〜[0-9]+(?:分|時間)|[^<>、。]{0,3}[0-9]+〜[0-9]+(?:分|時間))", lambda m: (m[1] or "") + "<i class='jk'>" + m[2] + "</i>", yz.kire(saki))}</span>'
        s = s.replace(k, k + f'    <!--yz:chika--><p class="chikamichi">{mj}{"<a href=%s>行き方を見る</a>" % chr(34).join(("", "#iki", "")) if rows_m else ""}<a href="#yado">宿をさがす</a></p><!--/yz:chika-->\n')
        # 見どころ・行き方で使った出典も、終わりの「参考・出典」にまとめる（もう載っているものは足さない）
        i = s.rindex("参考・出典</h")
        j = s.index("</ul>", i)
        a = zu.get(slug, {}).get("aji", {}) if zu.get(slug, {}).get("aji", {}).get("src") else None   # この町の味の出典（tabi.json）
        aji = f'<a href="{e(a["src"])}">{e(a["src_name"])}</a>' if a else ""
        tasu, mita = "", set(re.findall(r'href="([^"]+)"', s[i:j]))
        for u, t in re.findall(r'<a href="(http[^"]+)"[^>]*>(.*?)</a>', "".join(re.findall(r'<p class="iki-src">.*?</p>', s, re.S)) + aji):
            kagi = lambda x: re.sub(r"^https?://(www\.)?", "", x).rstrip("/")   # http と https、www の有り無しは同じページとして数える
            if kagi(u) not in {kagi(x) for x in mita}:
                mita.add(u)
                tasu += f'<li><a href="{u}" target="_blank" rel="noopener">{t}</a></li>'
        if tasu:
            s = s[:j] + f"<!--yz:ikiref-->{tasu}<!--/yz:ikiref-->" + s[j:]
        if s != s0:
            yz.write(url, s)
        n += bool(rows_m)
    return n
