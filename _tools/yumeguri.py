"""湯めぐり帳（登録なしのスタンプ帳）。はんこの記録は読者のブラウザの中（localStorage）だけに残す。

- _tools/yumeguri_order.json … 温泉地の番号。写しのリンクはこの番号で記録を表すので、並べ替え・削除をしない（最後に足すだけ。足すのは build）
- js/yumeguri.js … 温泉地ページのボタンと、湯めぐり帳（yumeguri.html）の動き。データの行は build が書く
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = os.path.join(HERE, "yumeguri_order.json")
DATA_RE = re.compile(r"/\*yz:yu\*/.*?/\*/yz:yu\*/", re.S)


def build(yz):
    ents = {e["url"][len("onsen-"):-len(".html")]: e for e in yz.onsen_entries()}
    order = json.load(open(ORDER, encoding="utf-8")) if os.path.exists(ORDER) else []
    new = [s for s in ents if s not in order]
    if new:
        order += new
        open(ORDER, "w", encoding="utf-8").write(json.dumps(order, ensure_ascii=False, indent=0) + "\n")
    # 一覧から外れた温泉地は、番号だけ残して名前を空にする（番号をずらさない）
    rows = [[s, ents[s]["name"], ents[s]["pref"]] if s in ents else [s, "", ""] for s in order]
    js = yz.read("js/yumeguri.js")
    out = DATA_RE.sub(lambda m: "/*yz:yu*/" + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + "/*/yz:yu*/", js)
    if out != js:
        yz.write("js/yumeguri.js", out)
    chi = json.load(open(os.path.join(os.path.dirname(__file__), "shindan.json"), encoding="utf-8"))["chi"]
    tabi = json.loads(yz.read("_tools/tabi.json"))   # 扉の一言（2つに分けた形のまま。その間で折れる）
    hitokoto = json.dumps({s: tabi[s]["kotoba"] for s in ents if s in tabi}, ensure_ascii=False, separators=(",", ":"))
    # 湯めぐり帳の「地方ごとの数」
    src = yz.read("onsen-list.html")
    lab = dict(re.findall(r"(\w+):'([^']+)'", re.search(r"const REGION_LABEL=\{(.*?)\}", src).group(1)))
    li = ""
    for r in re.findall(r"'(\w+)'", re.search(r"const REGION_ORDER=\[(.*?)\]", src).group(1)):
        es = [e for e in ents.values() if e["region"] == r]
        if es:
            li += f'<li data-p="{" ".join(sorted({e["pref"] for e in es}))}" class="a"><a href="onsen-list.html?region={r}"><span>{lab[r]}</span><span><s hidden><b>0</b>／</s>全{len(es)}<small>か所</small><i aria-hidden="true">→</i></span></a></li>'
    p = yz.read("yumeguri.html")
    q = re.sub(r"(<!--yz:yuchiho-->).*?(<!--/yz:yuchiho-->)", lambda m: m[1] + li + m[2], p, flags=re.S)
    q = re.sub(r"(/\*yz:hitokoto\*/).*?(/\*/yz:hitokoto\*/)", lambda m: m[1] + hitokoto + m[2], q, flags=re.S)
    import iki   # 「東京から◯◯駅まで、約…」。行き方の欄と同じ数字
    ik = json.loads(yz.read("_tools/iki.json"))
    michi = {u: ["".join(g[:2]), g[2]] for u, v in json.loads(yz.read("_tools/iki.json")).items() if u in ents and (g := iki.michi_gyo(v))}
    # 「どっちにする？」に並べる、湯の種類と、夜の見出し（一覧と、温泉地のページの「日が暮れたら」と同じ文）
    # 冬に、春や夏の夜の話しか無い町は、冬の夜の話を並べる（診断と同じ。_tools/shindan.json の yofuyu。期間の決まった催しは出さない）
    yofu = {u: v[0] for u, v in json.loads(yz.read("_tools/shindan.json"))["yofuyu"].items() if u != "_note" and len(v) == 3}
    kuraberu = {u: [v["type"].split("・"), tabi[u]["yoru"]["midashi"], yz.kire(ik[u]["saki"]), tabi[u]["yoru"].get("lab", ""), v["pref"], yofu.get(u, [])] for u, v in ents.items() if tabi.get(u, {}).get("yoru")}
    q = re.sub(r"(/\*yz:yuk\*/).*?(/\*/yz:yuk\*/)", lambda m: m[1] + json.dumps(kuraberu, ensure_ascii=False, separators=(",", ":")) + m[2], q, flags=re.S)
    q = re.sub(r"(/\*yz:yuj\*/).*?(/\*/yz:yuj\*/)", lambda m: m[1] + json.dumps(michi, ensure_ascii=False, separators=(",", ":")) + m[2], q, flags=re.S)
    # まだ何も残していない人に、いまの季節の3か所をすすめる（トップの「季節に行きたい温泉」と同じ）
    haj = ""
    for k, body in re.findall(r'<div data-k="(\w+)"[^>]*>(.*?)</ul>(?:<p class="kisetsu-m">.*?</p>)?</div>', yz.read("index.html"), re.S):
        ki = {"winter": "冬に行きたい温泉"}.get(k) or re.search(r"<h3>(.*?)</h3>", body)[1]
        body = re.sub(r"<li[^>]* hidden>.*?</li>", "", body, flags=re.S)   # 冬は週替わり。はじめに見せる3か所だけを写す
        rows3 = re.findall(r'<a href="onsen-([\w-]+)\.html">.*?<b>([^<]*).*?</b><span>(.*?)</span>', body, re.S)
        assert len(rows3) == 3, f"index.html の季節の行き先が3か所ない: {k}"
        haj += f'<ul class="yu-hajime" data-k="{k}" aria-label="{ki}" hidden>' + "".join(
            f'<li><a href="onsen-{u}.html">{n}</a><span>{t}</span><button type="button" data-u="{u}" aria-label="{n}を行ってみたい湯に残す">残す</button></li>' for u, n, t in rows3) + "</ul>"
    q = re.sub(r"(<!--yz:hajime-->).*?(<!--/yz:hajime-->)", lambda m: m[1] + haj + m[2], q, flags=re.S)
    # 泉質めぐり。その温泉地にある泉質（一覧の type から）。丸は9つで、入った湯・行ってみたい湯の分だけ湯が満ちる（動きは js/yumeguri.js）
    sen = [["単純温泉", "tanjun-onsen"], ["塩化物泉", "enkabutsu-sen"], ["炭酸水素塩泉", "tansansuisoen-sen"], ["硫酸塩泉", "ryusanen-sen"], ["二酸化炭素泉", "nisankatanso-sen"],
           ["含鉄泉", "gantetsu-sen"], ["酸性泉", "sansei-sen"], ["硫黄泉", "iou-sen"], ["放射能泉", "hoshano-sen"]]
    import senshitsu
    per = senshitsu.classify(yz, json.loads(yz.read("_tools/senshitsu.json"))["items"])[1]   # 数え方は、泉質の解説と同じにする
    mochi = {u: "".join(str(i) for i, (_, a) in enumerate(sen) if any(it["slug"] == a for it in per[e["url"]])) for u, e in ents.items()}
    assert all(any(str(i) in m for m in mochi.values()) for i in range(len(sen))), "泉質めぐり: どの温泉地にも無い泉質がある"
    q = re.sub(r"(<!--yz:yusen-->).*?(<!--/yz:yusen-->)", lambda m: m[1] + "".join(
        f'<li><a href="articles/{a}.html"><i aria-hidden="true"></i>{n.replace("素塩泉", "素<wbr>塩泉").replace("化炭素泉", "化<wbr>炭素泉")}<small>全{sum(str(i) in m for m in mochi.values())}か所</small></a></li>' for i, (n, a) in enumerate(sen)) + m[2], q, flags=re.S)
    q = re.sub(r"(/\*yz:yusend\*/).*?(/\*/yz:yusend\*/)", lambda m: m[1] + json.dumps(mochi, separators=(",", ":")) + m[2], q, flags=re.S)
    if p != q:
        yz.write("yumeguri.html", q)
    return len(order)


def lint(yz):
    order = json.load(open(ORDER, encoding="utf-8"))
    errs = []
    moji = set(open(os.path.join(HERE, "chomen_moji.txt"), encoding="utf-8").read().strip())
    tari = set("".join(e["name"] for e in yz.onsen_entries())) - moji
    if tari:
        errs.append(f"fonts/yuji-syuku-chomen.woff2 に無い字: {''.join(sorted(tari))}（_tools/chomen_moji.txt に足して、Google Fonts の Yuji Syuku を text= 付きで取り直す）")
    if len(set(order)) != len(order):
        errs.append("yumeguri_order.json: 同じ温泉地が2回ある")
    # 公開した日の100件の並びの見張り。変わると、配った写しのリンクが別の温泉地を指す
    if hashlib.sha256("\n".join(order[:100]).encode()).hexdigest()[:16] != "978dfb3caadefc47":
        errs.append("yumeguri_order.json: 公開済みの並びが変わっている。元に戻す（新しい温泉地は最後に足す）")
    return errs
