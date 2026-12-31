"""温泉地を集める記事（articles/○○.html）を作る。yz.py の build から呼ばれる。2026-12-28

  python3 _tools/atsume.py            データの検査だけをする（ページは作らない）
  python3 _tools/atsume.py 下書き.json  下書き1本（items の中身1つ分）を検査する。くらべる記事（hikaku.json の形）の下書きも見られる

データは _tools/atsume.json の items。ひな形は _tools/atsume_template.html。
行（gyou）の t（見どころ）と i（いつ・どんな）の数字は、その温泉地のページの本文にあるものだけ。組み立てのときに照合する。
行き方は iki.json から写すので、書かない。
丸い絵は、その町の名物の絵になる。記事の話と合わないとき（花火の話に樽、など）は、行に e を足し、img/kei の y-○○ から選ぶ（y-hanabi 花火、y-ashiyu-umi 海辺の足湯、y-yuhi 夕日、y-akari 灯り など）。
すぐ古くなること（「2027年2月28日まで」「1月は4日が休み」など）は書かない。町のページにまかせ、「出かける前に公式の案内を見てください」とする。
町の一覧の前と後ろに、読む節を置ける（yomi。at は mae か ato、id、h、p は文の並び、li は [見出し, 文, 丸い絵の名前（無ければ省く）] の並び、p2 は並びのあとの文）。ここの数字は組み立てでは照合しないので、moto に「だれの、どの資料のどの文か」を必ず書く。
題名の数は「7か所」と書く（「7選」と書かない）。くらべる記事は「こういう日なら、こちら」と書き、どちらが上かは決めない。
"""
import html
import json
import os
import re
import sys

DOKO = "_tools/atsume.json"
HITSUYOU = ("slug", "key", "date", "name", "title", "desc", "eyebrow", "h1", "lead", "hero", "mayottara", "intro", "sections", "faq", "refs", "related", "card")


def e(t):
    return html.escape(t, quote=True)


def load(yz):
    p = os.path.join(yz.ROOT, DOKO)
    return json.loads(yz.read(DOKO))["items"] if os.path.exists(p) else []


def hon(yz, k):
    """その温泉地について、サイトに書いてある文を全部（ページの本文と、見どころ・行き方・貸切の欄の元データ）。"""
    d = [yz.read(f"onsen-{k}.html")] + [json.dumps(json.loads(yz.read(f"_tools/{f}.json")).get(k, ""), ensure_ascii=False) for f in ("tabi", "iki", "kashikiri")]
    return re.sub(r"<[^>]+>|\s", "", html.unescape(" ".join(d)))


def check(yz, it):
    """だめな所を並べて返す。空なら合格。"""
    errs = [f"{k} が無い" for k in HITSUYOU if not it.get(k)]
    if errs:
        return errs
    bun = json.dumps({k: v for k, v in it.items() if k not in ("date", "checked", "refs", "sections")}, ensure_ascii=False) + "".join(x["h"] + x["p"] + "".join(v["i"] + v["t"] for v in x["gyou"].values()) for x in it["sections"])
    errs += [f"すぐ古くなる日にちがある: {x}" for x in re.findall(r"20\d\d年\d+月(?:\d+日)?", bun)]
    if "選" in it["title"][-2:]:
        errs.append("title の数は「○か所」と書く")
    names = {o["url"][6:-5]: o["name"] for o in yz.onsen_entries()}
    blob = json.dumps(it, ensure_ascii=False)
    errs += [f"効能を言い切る言葉がある: {w}" for w in yz.BANNED if w in blob] + [f"病名がある: {w}" for w in yz.DISEASE if w in blob]
    if yz.EMOJI.search(blob):
        errs.append("絵文字がある")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", it["slug"]) or not re.fullmatch(r"[a-z]+", it["key"]):
        errs.append("slug は英小文字と - 、key は英小文字だけ")
    if not 60 <= len(it["desc"]) <= 120:
        errs.append(f"desc は60〜120字（今 {len(it['desc'])}字）")
    if len(it["title"]) > 34:
        errs.append(f"title は34字まで（今 {len(it['title'])}字）")
    if len(it["h1"]) != 2 or len(it["mayottara"]) != 3 or not 2 <= len(it["sections"]) <= 5 or len(it["faq"]) < 3 or len(it["related"]) < 3:
        errs.append("h1 は2行、mayottara は3つ、sections は2〜5、faq と related は3つ以上")
    for y in it.get("yomi", []):
        if y.get("at") not in ("mae", "ato") or not all(y.get(k) for k in ("id", "h", "p", "moto")):
            errs.append(f"yomi の {y.get('h')}: at（mae か ato）・id・h・p・moto が要る")
        errs += [f"yomi の絵 {x[2]} が、img/kei に無い" for x in y.get("li", []) if len(x) > 2 and not os.path.exists(os.path.join(yz.ROOT, "img/kei", x[2] + ".svg"))]
    nora = [k for s in it["sections"] for k in s["gyou"]]
    if len(nora) != len(set(nora)):
        errs.append("同じ温泉地が2回出ている")
    if len(nora) < 6:
        errs.append(f"温泉地は6か所以上（今 {len(nora)}）")
    for k in [it["hero"]] + [k for _, k in it["mayottara"]]:
        if k not in nora:
            errs.append(f"{k} が、記事の行に無い")
    for u in it["related"]:
        if not os.path.exists(os.path.join(yz.ROOT, "articles", u[0])):
            errs.append(f"related の {u[0]} が無い")
    KAZU = r"\d[\d,.]*(?:時間|℃|度|月(?:\d+日)?|日|分|時半|時|個|本|円|か所|軒|m|メートル|年|段|つ)?"
    zenbu = ""
    for s in it["sections"]:
        for k, v in s["gyou"].items():
            if k not in names:
                errs.append(f"{k} という温泉地は、サイトに無い")
                continue
            h = hon(yz, k)
            zenbu += h
            if not v.get("moto") or re.sub(r"\s", "", v["moto"]) not in h:
                errs.append(f"{k}: moto（根拠の文）が、その温泉地のページに無い → {v.get('moto', '')[:50]}")
            errs += [f"{k}: 「{x}」が、その温泉地のページに無い" for x in re.findall(KAZU, v["i"] + v["t"] + v.get("y", "") + v.get("m", "")) if x not in h]
            if v.get("e") and not os.path.exists(os.path.join(yz.ROOT, "img/kei", v["e"] + ".svg")):
                errs.append(f"{k}: 丸い絵 {v['e']} が、img/kei に無い")
            if len(v["t"]) > 40 or max(len(v["i"]), len(v.get("y", "")), len(v.get("m", ""))) > 24:
                errs.append(f"{k}: t は40字まで、i は24字まで（今 {len(v['t'])}字と {len(v['i'])}字）")
    # よくある質問と本文の数字も、載せた温泉地のどれかのページにあること（件数の数字は除く）
    kazu = {str(len(nora)), *(str(len(s["gyou"])) for s in it["sections"])}
    for t in [it["intro"], *(s["p"] for s in it["sections"]), *(a for _, a in it["faq"])]:
        errs += [f"「{x}」が、載せた温泉地のページに無い → {t[:40]}" for x in re.findall(KAZU, t) if x not in zenbu and re.match(r"\d+", x)[0] not in kazu]
    return errs


def kuraberu(yz, it):
    """くらべる記事（hikaku.json の1つ分）の下書きの検査。数字が、2つの温泉地のページにあるかを見る。"""
    import hikaku
    need = ("slug", "a", "b", "title_feat", "catch", "desc", "lead", "checked", "points", "table", "table_note", "sections", "faq", "related", "refs")
    errs = [f"{k} が無い" for k in need if not it.get(k)]
    if errs:
        return errs
    errs = hikaku.check(yz, it)
    h = {}
    for s in "ab":
        k = it[s]["url"][6:-5]
        if not os.path.exists(os.path.join(yz.ROOT, it[s]["url"])):
            return errs + [f"{it[s]['url']} が無い"]
        h[s] = hon(yz, k)
    KAZU = r"\d[\d,.]*(?:時間|℃|度|月(?:\d+日)?|日|分|円|か所|軒|m|年|本)?"
    both = h["a"] + h["b"]
    for r in it["table"]:
        errs += [f"表の「{r[0]}」: 「{x}」が {it[s]['name']} のページに無い" for s, t in (("a", r[1]), ("b", r[2])) for x in re.findall(KAZU, t) if x not in h[s]]
    bun = [it["lead"], it["desc"], *it["points"], *(p for s in it["sections"] for p in s["p"]), *(a for _, a in it["faq"])]
    errs += [f"「{x}」が、どちらのページにも無い → {t[:40]}" for t in bun for x in re.findall(KAZU, t) if x not in both]
    moto = html.unescape(yz.read(it["a"]["url"]) + yz.read(it["b"]["url"]))
    errs += [f"出典が、どちらのページの出典にも無い: {u}" for _, u in it["refs"] if u not in moto]
    return errs


def oru(t):
    """「、」の後ろだけで折れるように、かたまりに分ける（ことばの途中で折らない）"""
    return "".join(f'<b class="ph">{e(x)}</b>' for x in re.findall(r"[^、]+、?", t))


def article(yz, it, tpl):
    names = {o["url"][6:-5]: o["name"] for o in yz.onsen_entries()}
    url = f"{yz.BASE_URL}articles/{it['slug']}.html"
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": it["title"], "description": it["desc"], "url": url, "image": f"{yz.BASE_URL}img/og/kiji-{it['slug']}.jpg",
           "datePublished": it["date"], "publisher": {"@type": "Organization", "name": "ゆずかん"}, "author": {"@type": "Organization", "name": "ゆずかん", "url": f"{yz.BASE_URL}about.html"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in it["faq"]]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in
                                                                                        enumerate((("トップ", yz.BASE_URL), ("読みもの", yz.BASE_URL + "articles/"), (it["name"], url)), 1)]}]
    P = lambda t: f'  <p class="art-p">{e(t)}</p>\n'
    body = ('<div class="art-points">\n  <p class="art-points-label">迷ったら</p>\n  <ul style="list-style:none;">\n'
            + "".join(f'    <li>{oru(t)}<br><a href="../onsen-{k}.html">{e(names[k])}</a></li>\n' for t, k in it["mayottara"]) + "  </ul>\n</div>\n" + P(it["intro"]).strip() + "\n")

    def kana(s):   # {嬉野|うれしの} を、ふりがなにする
        return re.sub(r"\{([^|{}]+)\|([^|{}]+)\}", r"<ruby>\1<rt>\2</rt></ruby>", s)

    def yomi(at):
        return "".join(f'<section class="art-section" id="{y["id"]}">\n  <h2 class="art-h2">{e(y["h"])}</h2>\n' + "".join(map(P, y["p"]))
                       + ('<ul class="yomi">' + "".join("<li>" + (f'<img src="../img/kei/{x[2]}.svg" alt="" width="84" height="84" loading="lazy" decoding="async">' if len(x) > 2 else "")
                                                               + f'<h3>{e(x[0])}</h3><p class="art-p">{kana(e(x[1]))}</p></li>' for x in y["li"]) + "</ul>\n" if y.get("li") else "")
                       + "".join(map(P, y.get("p2", []))) + "</section>\n" for y in it.get("yomi", []) if y["at"] == at)

    body += yomi("mae")
    for i, s in enumerate(it["sections"], 1):
        body += (f'<section class="art-section" id="s{i}">\n  <h2 class="art-h2">{e(s["h"])}</h2>\n{P(s["p"])}'
                 f'<!--yz:{it["key"]} {" ".join(s["gyou"])}--><!--/yz:{it["key"]}-->\n</section>\n')
    body += yomi("ato")
    body += ('<section class="art-section" id="yu">\n  <h2 class="art-h2">気分から、湯を選ぶ</h2>\n  <p class="art-p">行き先がまだ決まらない日は、いまの気分から選べます。</p>\n'
             '  <p style="margin-top:20px;"><a class="art-btn" href="../index.html#shindan">5つの質問で診断する</a></p>\n</section>\n'
             '<section class="art-section">\n  <h2 class="art-h2">よくある質問</h2>\n  <div class="faq-list">\n'
             + "".join(f'<div class="faq-item"><p class="faq-q">{e(q)}</p><p class="faq-a">{e(a)}</p></div>\n' for q, a in it["faq"]) + "  </div>\n</section>")
    hero = (f'    <p class="art-hero-eyebrow">{e(it["eyebrow"])}</p>\n    <h1 class="art-hero-title"><b class="ph">{e(it["h1"][0])}</b><wbr><em><b class="ph">{e(it["h1"][1])}</b></em></h1>\n'
            f'    <p class="art-hero-lead">{e(it["lead"])}</p>')
    refs = [f'      <li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in it["refs"]] + ["      <li>それぞれの温泉地のページに、確かめた日と、くわしい行き方を載せています</li>"]
    out = tpl
    for k, v in (("TITLE", e(it["title"])), ("DESC", e(it["desc"])), ("SLUG", it["slug"]), ("NAME", e(it["name"])), ("HERO", hero), ("NREF", str(len(refs))), ("REFS", "\n".join(refs)),
                 ("REL", "\n".join(f'      <a class="art-related-link" href="{e(u)}">{e(t)}<span class="art-related-link-arrow">→</span></a>' for u, t in it["related"])),
                 ("LD", "\n".join('<script type="application/ld+json">\n' + json.dumps(x, ensure_ascii=False) + "\n</script>" for x in ld)), ("BODY", body)):
        out = out.replace("{" + k + "}", v)
    return out


def build(yz):
    its = load(yz)
    if its:
        tpl = yz.read("_tools/atsume_template.html")
        for it in its:
            errs = check(yz, it)
            if errs:
                raise SystemExit(f"atsume.json の {it.get('slug')}: " + " / ".join(errs))
            yz.write(f"articles/{it['slug']}.html", article(yz, it, tpl))
    return len(its)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import yz
    d = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else {"items": load(yz)}
    ng = 0
    for it in d["items"] if "items" in d else [d]:
        errs = (kuraberu if "a" in it else check)(yz, it)
        ng += len(errs)
        print(f"{it.get('slug')}: " + ("合格" if not errs else f"{len(errs)}件\n" + "\n".join("  - " + x for x in errs)))
    sys.exit(1 if ng else 0)
