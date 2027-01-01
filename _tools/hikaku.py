"""温泉地をくらべる記事（articles/○○-chigai.html）を作る。yz.py の build から呼ばれる。

データは _tools/hikaku.json、ひな形は _tools/hikaku_template.html。外枠と幅は css/yomimono.css の決まりに従う。
書く前に、数字と固有名詞を出典で確かめる。確かめられない項目は表に入れず、本文で「公表なし」と書く。
本文の文字列は、[[表示名|リンク先]] の形でサイト内リンクを書ける（それ以外の記号はそのまま文字になる）。
"""
import html
import json
import re

JALAN = "https://px.a8.net/svt/ejp?a8mat=4BIWSA+CGWUWI+14CS+64JTE"
RAKUTEN = ("https://rpx.a8.net/svt/ejp?a8mat=4BIWSA+E8M8MQ+2HOM+6KESY&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
           "%2Fhgc%2F0eb4779e.5d30c5ba.0eb4779f.b871e4e3%2Fa26122205255_4BIWSA_E8M8MQ_2HOM_6KESY%3Fpc%3Dhttp%253A%252F%252F"
           "travel.rakuten.co.jp%252F%26m%3Dhttp%253A%252F%252Ftravel.rakuten.co.jp%252F")


def e(t):
    return html.escape(t, quote=True)


def rich(t):
    """[[表示名|リンク先]] だけをリンクにする。リンク先は articles/ から見た相対パス。"""
    return re.sub(r"\[\[(.+?)\|(.+?)\]\]", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', e(t))


def plain(t):
    return re.sub(r"\[\[(.+?)\|(.+?)\]\]", r"\1", t)


def load(yz):
    return json.loads(yz.read("_tools/hikaku.json"))["items"]


def pages(yz):
    return [f"articles/{it['slug']}.html" for it in load(yz)]


def check(yz, it):
    errs = []
    blob = json.dumps(it, ensure_ascii=False)
    errs += [f"断定的な効能表現: {w}" for w in yz.BANNED if w in blob]
    errs += [f"病名がある: {w}" for w in yz.DISEASE if w in blob]
    if yz.EMOJI.search(blob):
        errs.append("絵文字がある")
    if not 60 <= len(it["desc"]) <= 120:
        errs.append(f"desc は60〜120字（今 {len(it['desc'])}字）")
    if len(it["faq"]) < 3:
        errs.append("faq は3問以上")
    if len(it["refs"]) < 4 or not all(u.startswith("http") for _, u in it["refs"]):
        errs.append("refs は4件以上、URLつき")
    if any(len(r) != 3 for r in it["table"]) or any(len(r) not in (2, 3) for s in it["sections"] for r in s.get("hyou", [])[1:]):
        errs.append("table は [項目, A, B] の3列")
    return errs


def article(yz, it, tpl):
    a, b = it["a"]["name"], it["b"]["name"]
    P = lambda xs: "\n".join(f'    <p class="art-p">{rich(x)}</p>' for x in xs)
    # 表のます目: ことばの切れ目で折る。「32,300」「94.5℃」の途中と、始めのかっこの後ろでは折らない
    hanasanai = lambda t: re.sub(r"＋バス[0-9〜]+分|（黄金の湯）|（?[0-9][0-9,.〜]*[0-9](?:℃|m|万?リットル|分|時間)?|（[^0-9<]|[^（）<>]）。", lambda m: ("<wbr>" if m[0][0] in "（＋" else "") + f'<span class="tani">{m[0]}</span>', t)
    masu = lambda t: "".join(x if x.startswith("<") else hanasanai(x) for x in re.split(r"(<[^>]+>)", re.sub(r"（黄金の(?:<wbr[^>]*>)*湯）", "（黄金の湯）", yz.kire(t))))
    gyou = lambda t3: "\n".join(f'        <tr role="row"><td role="rowheader">{e(k)}</td><td role="cell">{masu(x)}</td><td role="cell">{masu(y)}</td></tr>' for k, x, y in t3)
    # 場所から下（標高・泉温・源泉など）は、押すと開く。旅の気分で見くらべる行だけを、はじめに見せる
    kiri = next((i for i, r in enumerate(it["table"]) if r[0] == "場所"), len(it["table"]))
    hyou = lambda t3: (f'    <table class="art-table art-table-3" role="table">\n      <thead role="rowgroup"><tr role="row"><th role="columnheader">項目</th><th role="columnheader">{e(a)}</th><th role="columnheader">{e(b)}</th></tr></thead>\n'
             f"      <tbody role=\"rowgroup\">\n{gyou(t3)}\n      </tbody>\n    </table>\n")
    iku = "".join(f'      <a class="art-related-link" href="../{e(x["url"])}"><span>{e(x["name"])}へ行くなら</span><span class="art-related-link-arrow">→</span></a>\n' for x in (it["a"], it["b"]) if x.get("url"))
    iku = f'    <div class="hikaku-iku">\n{iku}    </div>\n' if iku else ""
    table = ('  <section class="art-section">\n    <h2 class="art-h2">早見表</h2>\n' + hyou(it["table"][:kiri])
             + (f'    <details class="sen-hoka hyou-ato"><summary>場所とお湯のことも、くらべる</summary>\n{hyou(it["table"][kiri:])}    </details>\n' if it["table"][kiri:] else "") +
             (f'    <p class="art-small">{rich(it["table_note"])}</p>\n' if it["table_note"] else "") + iku + "  </section>")
    secs, motto = [], []
    for s in it.get("mae", []) + it["sections"]:
        body = P(s["p"])
        if s.get("hyou"):   # 節の中の小さな表（町ごとの金額など）。1行めが見出し。2列か3列
            hd, *rows = s["hyou"]
            body += ('\n    <table class="art-table art-table-3" role="table">\n' + ('      <thead role="rowgroup"><tr role="row">' + "".join(f'<th role="columnheader">{e(x)}</th>' for x in hd) + "</tr></thead>\n" if hd else "")   # 見出しの行が空なら、見出しなし
                     + '      <tbody role="rowgroup">\n' + "\n".join(f'        <tr role="row"><td role="rowheader">{rich(r[0])}</td>' + "".join(f'<td role="cell">{masu(x)}</td>' for x in r[1:]) + "</tr>" for r in rows)
                     + "\n      </tbody>\n    </table>")
            if s.get("hyou_note"):
                body += f'\n    <p class="art-small">{rich(s["hyou_note"])}</p>'
        if s.get("note"):
            body += f'\n    <div class="art-note">{rich(s["note"])}</div>'
        if s.get("after"):
            body += "\n" + P(s["after"])
        if s.get("kuwashi"):   # 数字と出典の細かい話は、開くと読める形にする
            body += f'\n    <details class="sen-hoka"><summary>{e(s["kuwashi"][0])}</summary>\n{P(s["kuwashi"][1:])}\n    </details>'
        if s.get("yuku"):   # 行き先。中身（丸い絵と一言）は shindan.py の nigori が先に入れるので、いまのページから写す
            m = re.search(rf'<!--yz:yuku {s["yuku"]}-->.*?<!--/yz:yuku-->', yz.read(f"articles/{it['slug']}.html"), re.S)
            body += "\n    " + (m[0] if m else f'<!--yz:yuku {s["yuku"]}--><!--/yz:yuku-->')
        if s.get("motto"):   # 法律や分類の話は、ページの下の「もっと知りたい人へ」に畳む
            motto.append(f'    <details class="sen-hoka"><summary>{e(s["h"])}</summary>\n{body}\n    </details>')
            continue
        # 2つの温泉地をくらべる記事は、早見表と目安だけを開いておき、あとは見出しを押すと開く（寝る前に、文が長くて重くならないように）
        if it["a"].get("url") and s["h"] != "選ぶときの目安":
            ichi = s.get("hito") or re.split(r"(?<=。)", plain(s["p"][0]))[0]   # はじめの文が長い所は、短い一言（hito）を出す
            secs.append(f'  <details class="hk-d"><summary><span><b>{e(s["h"])}</b><small>{e(ichi)}</small></span></summary><h2 class="yomi">{e(s["h"])}</h2>\n{body}\n  </details>')
        else:
            secs.append(f'  <section class="art-section">\n    <h2 class="art-h2">{e(s["h"])}</h2>\n{body}\n  </section>')
    hiraku = [x for x in secs if x.startswith("  <details")]
    hk = [x for x in secs if x not in hiraku] + (['  <section class="art-section hk">\n    <p class="hk-l">もっとくわしく、くらべる</p>\n' + "\n".join(hiraku) + "\n  </section>"] if hiraku else [])
    hk += ['  <section class="art-section">\n    <h2 class="art-h2">もっと知りたい人へ</h2>\n' + "\n".join(motto) + "\n  </section>"] if motto else []
    faq = "\n".join(f'      <div class="faq-item">\n        <p class="faq-q">{e(q)}</p>\n        <p class="faq-a">{e(ans)}</p>\n      </div>'
                    for q, ans in it["faq"])
    content = "\n\n".join(
        ['  <ul class="art-points" aria-label="まとめ">\n' + "\n".join(f"    <li>{e(x)}</li>" for x in it["points"]) + "\n  </ul>"]
        + [table] + hk + ['  <section class="art-section">\n    <h2 class="art-h2">よくある質問</h2>\n    <div class="faq-list">\n' + faq
                  + "\n    </div>\n  </section>"])
    # 言葉どうしの記事（温泉と銭湯など）は、a・b に url を書かない。温泉地ページへのリンクは作らない
    rel = [tuple(x) for x in it["related"]]   # 2つの温泉地へは、早見表のすぐ下から行ける
    related = "\n".join(f'      <a class="art-related-link" href="{e(u)}"><span>{e(t)}</span><span class="art-related-link-arrow">→</span></a>'
                        for t, u in rel)
    sp = 'rel="sponsored nofollow noopener" target="_blank"'
    booking = f'<a href="{e(JALAN)}" {sp}>じゃらん</a><a href="{e(RAKUTEN)}" {sp}>楽天トラベル</a>'
    if it["a"].get("url"):   # 温泉地をくらべる記事は、それぞれの町の宿の欄へ送る（予約サイト3つと、公式の宿の案内がある）
        booking = "".join(f'<a href="../{e(x["url"])}#yado">{e(x["name"])}の宿をさがす</a>' for x in (it["a"], it["b"]))
    name = it.get("name", f"{a}と{b}の違い")   # パンくずと大きな見出し。「〜とは」の記事は name と title を書く
    head = it.get("title") or f"{a}と{b}の違い——{it['title_feat']}"
    url = f"{yz.BASE_URL}articles/{it['slug']}.html"
    iso = "-".join(f"{int(x):02d}" for x in re.findall(r"\d+", it["checked"]))
    ld = lambda o: json.dumps(o, ensure_ascii=False, indent=2)
    rep = {
        "title": e(head + " | ゆずかん"), "desc": e(it["desc"]), "slug": it["slug"], "name": e(name), "catch": e(it["catch"]),
        "lead": e(it["lead"]), "content": content, "related": related, "booking": booking,
        # 町の決まっていない記事では、予約サイトのトップで迷わないよう、さがし方と、町を決める道を添える
        "cta_sub": "" if it["a"].get("url") else ('    <p class="art-cta-mada"><span class="nwx">町が決まっていないなら</span><a href="../index.html#shindan">5つの質問でさがす</a></p>\n'
                                                  '    <p class="art-cta-sub"><span class="nwx">サイトが開いたら、</span><span class="nwx">行きたい町の名前で</span><span class="nwx">さがしてください。</span></p>\n'),
        "cta_mada": "",
        "tag": e(it.get("tag", "温泉地をくらべる")), "cta": e(it.get("cta", f"{a}・{b}の宿をさがす")) + ("" if it["a"].get("url") else '<span class="pr-tag" title="広告">PR</span>'), "caveat": e(it.get("caveat", "道路とバスの情報は変わるため、出かける前に各出典でご確認ください。")), "checked": e(it["checked"]),
        "refs": "\n".join(f'      <li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in it["refs"]),
        "ld_article": ld({"@context": "https://schema.org", "@type": "Article", "headline": head, "description": it["desc"],
                          "url": url, "mainEntityOfPage": url, "inLanguage": "ja", "dateModified": iso,
                          "image": yz.BASE_URL + "img/ogp.jpg",
                          "author": {"@type": "Organization", "name": "ゆずかん", "url": yz.BASE_URL},
                          "publisher": {"@type": "Organization", "name": "ゆずかん", "url": yz.BASE_URL}}),
        "ld_bread": ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "トップ", "item": yz.BASE_URL},
            {"@type": "ListItem", "position": 2, "name": "読みもの", "item": yz.BASE_URL + "articles/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]}),
        "ld_faq": ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in it["faq"]]}),
    }
    out = tpl
    for k, v in rep.items():
        out = out.replace("{{" + k + "}}", v)
    assert "{{" not in out, "テンプレートに埋め残しがある"
    return out


def build(yz):
    """記事を作り直し、くらべた2つの温泉地ページに記事へのリンクを差し込む。"""
    import senshitsu
    tpl = yz.read("_tools/hikaku_template.html")
    items = load(yz)
    links = {}
    for it in items:
        errs = check(yz, it)
        assert not errs, f"{it['slug']}: {errs}"
        senshitsu.put(yz, f"articles/{it['slug']}.html", article(yz, it, tpl))
        for side, other in ((it["a"], it["b"]), (it["b"], it["a"])):
            if side.get("url"):
                links.setdefault(side["url"], []).append((f'{it["a"]["name"]}と{it["b"]["name"]}の違い', f'articles/{it["slug"]}.html'))
    for en in yz.onsen_entries():
        s = yz.read(en["url"])
        ls = links.get(en["url"], [])
        block = ""
        if ls:
            block = ('<div class="yz-hikaku" style="margin-top:16px;padding:18px 22px;background:#f4f6f5;border-radius:2px;'
                     'font-size:16px;line-height:2;color:#1c1008;">くらべて読む: '
                     + " ／ ".join(f'<a href="{e(u)}" {senshitsu.LINK}>{e(t)}</a>' for t, u in ls) + "</div>")
        senshitsu.put(yz, en["url"], senshitsu.inject(s, "hikaku", block, '<div class="ref-section"'))
    return len(items)
