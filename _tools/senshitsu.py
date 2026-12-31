"""泉質の解説ページと、ページ間の差し込みを作る。yz.py の build から呼ばれる。

- articles/ の泉質の解説10本を _tools/senshitsu.json と _tools/senshitsu_template.html から作り直す
- 各温泉地ページに「泉質をくわしく」のリンクを差し込む（参考・出典の直前。くらべる記事へのリンクがあればその前）
- 各温泉地ページに訪問メモを差し込む（_tools/visits.json にあるページだけ。よくある質問の直前）
- 記事一覧（articles/index.html）に、泉質の解説と読みものの静的リンクを差し込む

差し込みは <!--yz:名前--> と <!--/yz:名前--> の間を毎回作り直す。手で書き換えない。
"""
import html
import json
import os
import re

import atsume

LINK = 'style="color:#1c1008;text-decoration:underline;"'


def e(t):
    return html.escape(t, quote=True)


def load(yz):
    return json.loads(yz.read("_tools/senshitsu.json"))


def onsen_cell(yz, url):
    m = re.search(r"<td>泉質</td>\s*<td>(.*?)</td>", yz.read(url), re.S)
    if not m:
        return ""
    v = re.sub(r'<span class="td-note">.*?</span>', "", m.group(1), flags=re.S)  # 値の下の注は、泉質の判定に使わない
    return re.sub(r"<[^>]+>", "", v)


def inject(s, tag, block, before):
    """<!--yz:tag--> の差し込みを作り直す。block が空なら取り除くだけ。"""
    s = re.sub(rf"[ \t]*<!--yz:{tag}-->.*?<!--/yz:{tag}-->\n?", "", s, flags=re.S)
    if not block:
        return s
    i = s.find(before)
    assert i >= 0, f"差し込み位置が見つからない: {before}"
    j = s.rfind("\n", 0, i) + 1
    return s[:j] + f"<!--yz:{tag}-->{block}<!--/yz:{tag}-->\n" + s[j:]


def put(yz, p, s):
    if not os.path.exists(os.path.join(yz.ROOT, p)) or yz.read(p) != s:
        yz.write(p, s)


def classify(yz, items):
    """温泉地ごとに、当てはまる泉質の解説を決める。一覧の泉質と、ページの表の泉質の両方を見る。"""
    by = {it["slug"]: [] for it in items}
    per_page = {}
    for en in yz.onsen_entries():
        text = en["type"] + " " + onsen_cell(yz, en["url"])
        ms = [it for it in items if any(k in text for k in it["keys"])]
        per_page[en["url"]] = ms
        for it in ms:
            by[it["slug"]].append(en)
    return by, per_page


def article(yz, data, it, onsens, tpl):
    name = it["name"]
    P = lambda xs: "\n".join(f'    <p class="art-p">{e(x)}</p>' for x in xs)
    sec = lambda h, body: f'  <section class="art-section">\n    <h2 class="art-h2">{e(h)}</h2>\n{body}\n  </section>'
    rows = "\n".join(f"        <tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in it["rows"])
    table = ('    <table class="art-table">\n      <thead><tr><th>項目</th><th>基準</th></tr></thead>\n      <tbody>\n'
             + rows + "\n      </tbody>\n    </table>\n"
             '    <p class="art-small">出典: 環境省「鉱泉分析法指針（平成26年改訂）」「温泉の定義」</p>')
    care = list(it["care"])
    if not care:
        care.append("入浴後は、体についた温泉成分を洗い流さずに、タオルで水分を拭き取るのが基本とされています。"
                    "肌の弱い方や、塩素消毒が行われている浴槽では、温水で洗い流したほうがよい場合があります。")
    # 制度の説明は、開いて読む所へ（入る前に読む所には、体に関わることだけを置く）
    seido = (f"療養泉には、泉質を問わず共通する「一般的適応症」と、泉質ごとに定められた「泉質別適応症」があります。"
                f"{name}の泉質別適応症は、入浴先の掲示や、環境省の冊子で確かめられます。ゆずかんでは、病名を挙げた説明はしていません。")
    care.append("体調がすぐれないときや、持病のある方は、入浴の前に医師に相談してください。")
    if onsens:
        hito = json.loads(yz.read("_tools/shindan.json"))["chi"]
        import shindan
        kura = {"onsen-sento-chigai": "温泉と銭湯は、何が違う？", "nigoriyu": "にごり湯の温泉地を、湯の色で選ぶ", **{h["slug"]: f'{h["a"] if isinstance(h["a"], str) else h["a"]["name"]}と{h["b"] if isinstance(h["b"], str) else h["b"]["name"]}は、どう違う？' for h in json.loads(yz.read("_tools/hikaku.json"))["items"]}}
        ue = [o for o in onsens if o["url"][6:-5] in hito][:6]
        gyo = "".join(f'<li>{shindan.maru_e(yz, o["url"])}<a href="../{e(o["url"])}">{e(o["name"])}</a><small>{e(o["pref"])}</small><p>{yz.kire(hito[o["url"][6:-5]]["t"])}</p></li>' for o in ue)
        nokori = [o for o in onsens if o not in ue]
        chips = "".join(f'<a href="../{e(o["url"])}">{e(o["name"])}<small>{e(o["pref"])}</small></a>' for o in nokori)
        mine = (f'    <p class="art-p">ゆずかんに載せている温泉地のうち、泉質名に{e(name)}を含むのは{len(onsens)}か所です。</p>\n'
                f'    <ul class="nigori">{gyo}</ul>\n'
                + (f'    <details class="sen-hoka"><summary>ほかの{len(nokori)}か所の名前を見る</summary><div class="sen-list">{chips}</div></details>\n' if nokori else "")
                + "".join(f'    <a class="sen-michi" href="{q}.html">{e(kura[q])}</a>\n' for q in it.get("kuraberu", []))
                + f'    <a class="sen-michi" href="../onsen-list.html?type={e(name)}">{e(name)}の温泉地を、一覧から選ぶ</a>\n'
                '    <p class="art-small">同じ温泉地でも、源泉や施設によって泉質は異なります。くわしくは各ページと、入浴先の温泉分析書をご確認ください。</p>')
    else:
        mine = (f'    <p class="art-p">ゆずかんには、泉質名に{e(name)}を含む温泉地の掲載が、まだありません。</p>\n'
                '    <div class="sen-list"><a href="../onsen-list.html">温泉地一覧を見る</a></div>')
    others = "".join(f'<a href="{o["slug"]}.html">{e(o["name"])}</a>' for o in data["items"] if o["slug"] != it["slug"])
    faq = "\n".join(f'      <div class="faq-item">\n        <p class="faq-q">{e(q)}</p>\n        <p class="faq-a">{e(a)}</p>\n      </div>'
                    for q, a in it["faq"])
    # 要点の1行目は、入ったときの感じ（hajime）。会える温泉地の数は、下の「温泉地」の節に出る。
    # points の最後の「基準は〜」は、下の「基準」の節と表に同じ内容があるので、箱には出さない
    points = [it["hajime"]] + (it["points"][:-1] if onsens else list(it["points"]))
    # 「1mg/」と「kg」の間で行が変わらないように、単位までをひとかたまりにする
    tani = lambda t: re.sub(r"([\d,]+mg/kg)", r'<span class="tani">\1</span>', t)
    content = "\n\n".join([
        '  <ul class="art-points" aria-label="まとめ">\n' + "\n".join(f"    <li>{tani(e(x))}</li>" for x in points) + "\n  </ul>",
        sec("色・におい・肌ざわり", P(it["feel"]) + SHIKUMI_LINK.get(it["slug"], "")),
        sec(f"{name}の温泉地", P([it["examples"]]) + "\n" + mine),
        sec("入るときに知っておきたいこと", P(care)),
        # 数値の基準と、名前の読み方は、くわしく知りたい人だけが開けば読める形にする（見出しは残す）
        f'  <section class="art-section">\n    <details class="sen-hoka"><summary>{e(name)}の基準と、泉質名の読み方</summary>\n'
        f'    <h2 class="art-h2">{e(name)}の基準</h2>\n{P(it["def"])}\n{table}\n    <h2 class="art-h2">泉質名の読み方</h2>\n{P(it["names"])}\n    <h2 class="art-h2">適応症のこと</h2>\n{P([seido])}\n    </details>\n  </section>',
        sec("ほかの泉質", '    <p class="art-p">療養泉の泉質は、掲示用の名前で10種類に分けられます。</p>\n'
            f'    <div class="sen-list">{others}</div>\n'
            '    <p class="art-small"><a href="../index.html#shindan">温泉診断</a>では、5つの質問から自分に合う泉質のタイプを調べられます。</p>'),
        sec("よくある質問", '    <div class="faq-list">\n' + faq + "\n    </div>"),
    ])
    headline = it["title"]
    title = headline + " | ゆずかん"
    url = f"{yz.BASE_URL}articles/{it['slug']}.html"
    iso = "-".join(f"{int(x):02d}" for x in re.findall(r"\d+", data["checked"]))
    ld = lambda o: json.dumps(o, ensure_ascii=False, indent=2)
    rep = {
        "title": e(title), "desc": e(it["desc"]), "slug": it["slug"], "name": e(name), "catch": e(it["catch"]),
        "yomi": e(it["yomi"]), "lead": e(it["lead"]), "content": content, "checked": e(data["checked"]),
        "refs": "\n".join(f'      <li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in data["refs"] + it.get("refs", [])),
        "ld_article": ld({"@context": "https://schema.org", "@type": "Article", "headline": headline,
                          "description": it["desc"], "url": url, "mainEntityOfPage": url, "inLanguage": "ja",
                          "dateModified": iso, "image": yz.BASE_URL + "img/ogp.jpg",
                          "author": {"@type": "Organization", "name": "ゆずかん", "url": yz.BASE_URL},
                          "publisher": {"@type": "Organization", "name": "ゆずかん", "url": yz.BASE_URL}}),
        "ld_bread": ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "トップ", "item": yz.BASE_URL},
            {"@type": "ListItem", "position": 2, "name": "読みもの", "item": yz.BASE_URL + "articles/"},
            {"@type": "ListItem", "position": 3, "name": f"{name}とは", "item": url}]}),
        "ld_faq": ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in it["faq"]]}),
    }
    out = tpl
    for k, v in rep.items():
        out = out.replace("{{" + k + "}}", v)
    assert "{{" not in out, "テンプレートに埋め残しがある"
    return out


# 湯のしくみ（色・pH など、泉質をまたぐ読みもの）。記事一覧では「泉質の解説」のすぐ下に並べる
SHIKUMI = {"onsen-sento-chigai.html", "senshitsu-kankaku.html", "hakudaku-riyu.html", "ph-toha.html", "gensen-kakehagashi.html"}


# 泉質の解説から「湯のしくみ」の読みものへつなぐ1行（関係のある泉質だけ）
SHIKUMI_LINK = {
    "iou-sen": '\n    <p class="art-p">白くにごるしくみは<a href="hakudaku-riyu.html">温泉が白くなる理由</a>に、酸性・アルカリ性の区分は<a href="ph-toha.html">温泉のpHの読み方</a>にまとめています。湯が白くなるようすは、<a href="yu-no-iro.html">湯の色あそび</a>で、画面の湯船でためせます。</p>',
    "sansei-sen": '\n    <p class="art-p">pHによる区分と、泉質名としての酸性泉のちがいは、<a href="ph-toha.html">温泉のpHの読み方</a>にまとめています。</p>',
    "tanjun-onsen": '\n    <p class="art-p">アルカリ性単純温泉の基準になるpHの区分は、<a href="ph-toha.html">温泉のpHの読み方</a>にまとめています。</p>',
    "gantetsu-sen": '\n    <p class="art-p">湯の色が変わるしくみは、<a href="hakudaku-riyu.html">温泉が白くなる理由</a>で、ほかの色とあわせて紹介しています。画面の湯船で色の変わり方を見る<a href="yu-no-iro.html">湯の色あそび</a>もあります。</p>',
    "ganyouso-sen": '\n    <p class="art-p">湯の色が変わるしくみは、<a href="hakudaku-riyu.html">温泉が白くなる理由</a>で、ほかの色とあわせて紹介しています。画面の湯船で色の変わり方を見る<a href="yu-no-iro.html">湯の色あそび</a>もあります。</p>',
}


def visit_block(v):
    img = ""
    if v.get("photo"):
        img = (f'<img src="{e(v["photo"])}" alt="{e(v.get("alt") or "")}" loading="lazy" '
               'style="display:block;width:100%;height:auto;border-radius:8px;margin:8px 0 14px;">')
    fs = v.get("photos") or []   # 1枚めは感想の上に大きく、2枚めからは感想の下に2枚ずつ並べる
    fig = lambda f, st="": (f'<figure style="margin:0;{st}"><img src="{e(f["src"])}" alt="{e(f["alt"])}" width="1200" height="800" loading="lazy" '
                            'style="display:block;width:100%;height:auto;border-radius:2px;">'
                            f'<figcaption style="font-size:15px;line-height:1.7;color:#403d3a;margin:8px 0 0;">{e(f["cap"])}</figcaption></figure>')
    if fs:
        img = fig(fs[0], "margin:18px 0 24px;")
    shita = ('<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:26px 0 0;">' + "".join(map(fig, fs[1:])) + "</div>") if fs[1:] else ""
    ps = "".join(f'<p style="font-size:17px;line-height:2;color:#1c1008;margin:0 0 10px;">{e(t)}</p>' for t in v["note"])
    sub = f'<p style="font-size:15px;line-height:1.8;color:#403d3a;margin:6px 0 0;">{e(v["sub"])}</p>' if v.get("sub") else ""
    return ('<div class="yz-visit" style="text-wrap:balance;margin:64px 0 0;padding:24px 26px;background:#f4f6f5;border-radius:12px;">'
            '<p style="font-size:18px;font-weight:700;line-height:1.6;color:#1c1008;margin:0 0 4px;">作った人が、行ってきたよ</p>'
            f'<p style="font-size:15px;line-height:1.8;color:#403d3a;margin:0 0 12px;">{e(v["place"])}{"（" + e(v["when"]) + "）" if v.get("when") else ""}</p>'
            f'{img}{ps}{sub}{shita}</div>')


MIJIKA = {   # 一覧の説明が2行に収まらない所は、短い一言を決めておく（くわしくは記事にある）
    "雪に灯りが映る町": "雪に灯りが映る町、大きな川のお風呂、かにの宿。", "白くにごる湯が": "白、赤茶色、緑、灰色。湯の色で選ぶ22か所。",
    "近所の銭湯が": "近所の銭湯が、実は温泉ということもあります。", "温泉の成分表に": "温泉の成分表に書いてある「pH」って、何の数字？",
    "宿の案内でよく": "宿の案内でよく見る「源泉掛け流し」って何？", "いつか行ってみたい": "いつか行ってみたい、山の奥の秘湯。",
    "観光はお休み": "観光はお休みして、温泉に入って、休んで、また入る。", "冬至の日に": "江戸時代の本にも「柚湯」の名が残る、昔からの習わしです。",
    "旅館で浴衣を": "旅館で浴衣を広げて、あれ、どっちが上だっけ。", "旅館の案内で": "旅館の案内で見かける「美人の湯」という言葉。",
    "画面を閉じて": "画面を閉じて、波の音を聞きたい日に。"}


def mijikaku(t, n=50):
    """一覧の説明は、説明文のはじめの1〜2文だけ（50字まで）。全部のせると、一覧が長くて選べない"""
    for a, b in MIJIKA.items():
        if t.startswith(a):
            return b
    bun = re.findall(r"[^。？]+[。？]\s*", t) or [t]
    out = bun[0]
    for b in bun[1:]:
        if len((out + b).strip()) > n:
            break
        out += b
    return out.strip()


def build(yz):
    data = load(yz)
    items = data["items"]
    by, per_page = classify(yz, items)
    tpl = yz.read("_tools/senshitsu_template.html")
    for it in items:
        put(yz, f"articles/{it['slug']}.html", article(yz, data, it, by[it["slug"]], tpl))

    # 温泉地ページから読みものへ1本。そのページの本文に出てくる言葉で選ぶ
    YOMU = [(r"掛け流し|かけ流し", "../gensen-kakehagashi", "源泉掛け流しとは"), (r"乳白色|白濁|白くにご|白く濁|赤褐色|赤茶色|茶褐色|エメラルド", "nigoriyu", "にごり湯の温泉地"),
            (r"浴衣", "yukata-kikata", "浴衣の着方と帯の結び方"), (r"秘湯(?!を守る)", "hiyu-toha", "秘湯とは"), (r"湯治", "toji-toha", "湯治とは"),
            (r"外湯", "nyuyoku-manner", "温泉のマナー"), (r"共同浴場|公衆浴場", "onsen-sento-chigai", "温泉と銭湯の違い"), (r"", "senshitsu-kankaku", "6つの泉質を感触でくらべる")]

    pref = {o["url"]: o["pref"] for o in yz.onsen_entries()}
    DEN = json.loads(yz.read("_tools/densha.json"))
    FUYU = json.loads(yz.read("_tools/fuyu.json"))

    SHIRO = set(re.findall(r"onsen-[a-z-]+\.html", yz.read("articles/hakudaku-riyu.html"))) - {"onsen-list.html"}

    ERABU = [("articles/tokyo-2jikan", "東京から2時間の温泉"), ("articles/nigoriyu", "にごり湯の温泉地"), ("articles/fuyu-onsen", "冬に行きたい温泉"), ("articles/hitori-onsen", "ひとりで行きたい温泉")] + [(f"articles/{it['slug']}", it["name"]) for it in atsume.load(yz)]
    ERA = {u: set(re.findall(r'"url":\s*"https://yuzukan\.net/(onsen-[a-z-]+\.html)"', yz.read(u + ".html"))) for u, _ in ERABU}

    def yomu(s, url):
        b = re.sub(r"<[^>]+>", "", re.sub(r"(?s)<(script|style|header|footer|aside)\b.*?</\1>|<!--yz:sen-->.*?<!--/yz:sen-->|<!--yz:gotochi-->.*?<!--/yz:gotochi-->", "", s))
        hit = [(os.path.normpath("articles/" + u), n) for p, u, n in YOMU if re.search(p, b)][:2]
        # 近くの温泉地には、くらべる記事への道も1つ足す（2つで迷う人のため）
        kurabe = {"群馬県": ("articles/kusatsu-ikaho-chigai", "草津と伊香保の違い"), "大分県": ("articles/beppu-yufuin-chigai", "別府と由布院の違い")}.get(pref.get(url))
        if kurabe and "<!--yz:hikaku-->" not in s:
            hit = hit[:1] + [kurabe]
        elif url[6:-5] in DEN:
            hit = hit[:1] + [("articles/tokyo-2jikan", "東京から2時間の温泉")]
        # くらべる記事を足した町でも、東京から2時間の記事に載せているなら、その道を残す
        if kurabe and url[6:-5] in DEN and "articles/tokyo-2jikan" not in [u for u, _ in hit]:
            hit = hit + [("articles/tokyo-2jikan", "東京から2時間の温泉")]
        if url[6:-5] in FUYU:
            hit = hit[:2] + [("articles/fuyu-onsen", "冬に行きたい温泉")]
        # 「白い温泉は、なぜ白い？」で紹介している町からは、その記事へ戻れるようにする
        if url in SHIRO:
            hit = hit[:2] + [("articles/hakudaku-riyu", "温泉が白くなる理由")]
        # えらぶ記事に載せている町からは、必ずその記事へ戻れるようにする（載せている町は、記事の ItemList で見る）
        for u, n in ERABU:
            if url in ERA[u] and u not in [x for x, _ in hit]:
                hit = [x for x in hit if x[0] != "articles/senshitsu-kankaku"] + [(u, n)]
        return "<br>あわせて読む: " + " ／ ".join(f'<a href="{u}.html" {LINK}>{n}</a>' for u, n in hit)

    visits = {v["page"]: v for v in json.loads(yz.read("_tools/visits.json"))["visits"]}
    for url, ms in per_page.items():
        s = yz.read(url)
        links = " ／ ".join(f'<a href="articles/{it["slug"]}.html" {LINK}>{e(it["name"])}とは</a>' for it in ms) \
            or f'<a href="articles/#senshitsu" {LINK}>泉質の解説を読む</a>'
        t = inject(s, "sen", '<div class="yz-sen" style="margin-top:56px;padding:18px 22px;background:#f4f6f5;border-radius:2px;'
                   f'font-size:16px;line-height:2;color:#1c1008;">泉質をくわしく: {links}{yomu(s, url)}</div>',
                   "<!--yz:hikaku-->" if "<!--yz:hikaku-->" in s else '<div class="ref-section"')
        t = inject(t, "visit", visit_block(visits[url]) if url in visits else "", '<div class="faq-section"')
        put(yz, url, t)
    unknown = set(visits) - set(per_page)
    assert not unknown, f"visits.json に、一覧に無いページがある: {unknown}"

    # 記事一覧
    idx = yz.read("articles/index.html")
    idx = re.sub(r"[ \t]*\{[^\n]*tanjun-onsen\.html'\},?\n", "", idx)
    # 一覧の題名も、題名の帯と同じく、言葉のまとまりの間で折る（「行／く前の準備」のように折れないように）
    # 「箱根温泉 — 一言」は、温泉地の名前を1行目に小さく置き、一言を2行目から
    mato = lambda t: ('<small class="na">' + e(t.split(" — ")[0]) + "</small>" + mato(t.split(" — ")[1])) if t.count(" — ") == 1 and t.split(" — ")[0].endswith(("温泉", "温泉郷")) \
        else yz.phrase_title(e(t).replace("——", "——<wbr>").replace("— ", "—\u00a0<wbr>"))
    # 題名の絵の丸い切り抜き（img/maru/。_tools/maru.py が作る。絵の無い記事は手で描いた svg）を小さく添える。題名の長い記事は、題名を狭めないよう、説明文の横に置く（class="art-item s"）
    KARI = {**{h["slug"]: h["a"]["url"][:-5] for h in json.loads(yz.read("_tools/hikaku.json"))["items"] if isinstance(h["a"], dict) and h["a"].get("url")}, "beppu-yufuin-chigai": "onsen-beppu", "kusatsu-ikaho-chigai": "onsen-ikaho", "kusatsu-manza-chigai": "onsen-manza", **{it["slug"]: "onsen-" + it["hero"] for it in atsume.load(yz)}}   # くらべる記事と集める記事は、その温泉地の絵を使う
    def e_no(href):
        moto = os.path.basename(href)[:-5]
        na = KARI.get(moto, moto)
        for f in (f"img/kei/k-{moto}.svg", f"img/kei/k-{na}.svg", f"img/kei/s-{na}.svg"):   # 温泉地の小さな丸と同じ描き方の絵
            if os.path.exists(os.path.join(yz.ROOT, f)):
                return f'<img class="list-e maru" src="../{f}" alt="" width="84" height="84" loading="lazy" decoding="async">'
        for x in ("webp", "svg"):
            if os.path.exists(os.path.join(yz.ROOT, f"img/maru/{na}.{x}")):
                return f'<img class="list-e maru" src="../img/maru/{na}.{x}" alt="" width="84" height="84" loading="lazy" decoding="async">'
        assert not os.path.exists(os.path.join(yz.ROOT, f"img/hero/{na}.webp")), f"img/maru/{na}.webp が無い。python3 _tools/maru.py を動かす"
        return ""
    # 絵の横のせまい幅でも、最後の1〜2文字だけ次の行に落ちないように、切ってよい所を決めておく
    oru = lambda t: re.sub(r"(温泉と|って|ちがいを|のは、|ときは)(?=[^<]{3})", r"\1<wbr>", t)
    def item(href, tag, title, desc, ga=False):
        title = title.split("——")[0]   # 一覧では短い題だけ。「——」の後ろは記事の題名にある
        g = e_no(href)
        d = f'<p class="art-item-desc">{e(mijikaku(desc))}</p>' if desc else ""
        if g and not ga:
            return f'<a class="art-item s" href="{href}"><p class="art-item-title">{oru(mato(title))}</p><div class="yoko">{d}{g}</div></a>'
        return f'<a class="art-item{" e" if g else ""}" href="{href}"><p class="art-item-title">{oru(mato(title))}</p>{d}{g}</a>'
    h2 = lambda t: f'<h2 style="font-size:24px;font-weight:500;letter-spacing:2px;margin-bottom:4px;">{t}</h2>'
    sens = "".join(item(f"{it['slug']}.html", "泉質を知る", f"{it['name']}とは", it["desc"], True) for it in items)
    slugs = {it["slug"] + ".html" for it in items} | {"index.html", "yu-no-iro.html"}   # 湯の色あそびは、いちばん上に大きな入口がある
    rest = kurabe = shikumi = erabu = ""
    for p in ["gensen-kakehagashi.html"] + sorted(x for x in yz.pages() if x.startswith("articles/") and os.path.basename(x) not in slugs):
        s = yz.read(p)
        title = re.search(r"<title>(.*?)</title>", s, re.S).group(1).split("|")[0].strip()
        desc = re.search(r'<meta name="description" content="(.*?)"', s, re.S).group(1)
        href = os.path.basename(p) if p.startswith("articles/") else "../" + p
        if os.path.basename(p) in SHIKUMI:
            shikumi += item(href, "湯のしくみ", html.unescape(title), html.unescape(desc))
        elif os.path.basename(p) in ("fuyu-onsen.html", "hitori-onsen.html", "nigoriyu.html", "tokyo-2jikan.html", *(it["slug"] + ".html" for it in atsume.load(yz))):
            erabu += item(href, "温泉地をえらぶ", html.unescape(title), html.unescape(desc))
        elif p.endswith("-chigai.html"):
            kurabe += item(href, "温泉地をくらべる", html.unescape(title), html.unescape(desc))
        else:
            rest += item(href, "温泉の作法と文化", html.unescape(title), html.unescape(desc))
    # 行き先をさがす人のために、「温泉地をえらぶ」をいちばん上に置く
    # 一覧が長いので、はじめに行きたい所へ飛べる目次を置く（2026-12-29）
    mok = [("erabu", "温泉地をえらぶ")] + ([("shikumi", "湯のしくみ")] if shikumi else []) + ([("kuraberu", "温泉地をくらべる")] if kurabe else []) + [("bunka", "温泉の作法と文化"), ("senshitsu", "泉質の解説")]
    mokuji = ('<nav class="mokuji art-body" aria-label="このページの目次">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in mok) + "</nav>")
    block = (f'<section class="art-body" id="erabu" style="padding-bottom:0;">{h2("温泉地をえらぶ")}{erabu}</section>' + (f'<section class="art-body" id="shikumi" style="padding-bottom:0;">{h2("湯のしくみ")}{shikumi}</section>' if shikumi else "")
             + (f'<section class="art-body" id="kuraberu" style="padding-bottom:0;">{h2("温泉地をくらべる")}{kurabe}</section>' if kurabe else "")
             + f'<section class="art-body" id="bunka" style="padding-bottom:0;">{h2("温泉の作法と文化")}{rest}</section>'
             + f'<section class="art-body" id="senshitsu" style="padding-bottom:0;">{h2("泉質の解説")}{sens}</section>'
             f'<section class="art-body" style="padding-bottom:0;">{h2("温泉地の読みもの")}</section>')
    # 「温泉地の読みもの」は、各ページの題名と説明文から作る。手で書くと、ページを直したときに古い数字が残る
    chi = ""
    for slug in ["hakone", "arima", "beppu", "nyuto", "zao", "kusatsu", "noboribetsu", "yufuin"]:
        s = yz.read(f"onsen-{slug}.html")
        name, feat = html.unescape(re.search(r"<title>(.*?) \| ゆずかん</title>", s).group(1)).removesuffix("｜泉質と特徴").split("——", 1)
        chi += item(f"../onsen-{slug}.html", name, f"{name} — {feat}", "", True)
    idx = re.sub(r'(<main class="art-body" id="articleList">).*?(</main>)', lambda m: m.group(1) + chi + m.group(2), idx, flags=re.S)
    idx = inject(idx, "mokuji", mokuji, "<!--tameshi-->")
    idx = inject(idx, "senlist", block, '<main class="art-body" id="articleList">')
    # 読みものの並びを、検索エンジンにも伝える（ページに出ている順）
    us = [u for u in dict.fromkeys(re.findall(r'<a [^>]*href="([a-z0-9-]+\.html)"', idx[idx.index("<h1"):])) if os.path.exists(os.path.join(yz.ROOT, "articles", u))]
    na = lambda u: html.unescape(re.sub(r"\s*[|｜]\s*ゆずかん.*", "", re.search(r"<title>(.*?)</title>", yz.read("articles/" + u), re.S)[1]))
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "読みもの", "numberOfItems": len(us),
          "itemListElement": [{"@type": "ListItem", "position": i, "name": na(u), "url": yz.BASE_URL + "articles/" + u} for i, u in enumerate(us, 1)]}
    idx = re.sub(r"<!--yz:itemlist-->.*?<!--/yz:itemlist-->\n", "", idx, flags=re.S)
    idx = idx.replace("</body>", '<!--yz:itemlist--><script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script><!--/yz:itemlist-->\n</body>", 1)
    put(yz, "articles/index.html", idx)
    return len(items), len(visits)
