"""泉質診断の9タイプを、1つのデータ（_tools/shindan.json）から作る。yz.py の build から呼ばれる。

- index.html の TYPES（/*yz:types*/ と /*/yz:types*/ の間）を作り直す
- shindan/キー.html（結果を共有するときの着地ページ。noindex）を作り直す
共有カードの画像（img/og/shindan-キー.png、1200x630）は _tools/shindan_card.html をブラウザで開いて撮る。
タイプ名や説明を変えたら、カードも撮り直す。
"""
import html
import json
import os
import re

import yomimono


# あるあるは人柄の遊び。からだの変化に読める言葉は入れない
ARU_NG = ["効", "治", "温ま", "あたたま", "すべすべ", "つるつる", "美肌", "疲れ", "冷え", "痛", "眠", "体質", "血"]


def e(t):
    return html.escape(t, quote=True)


def load(yz):
    return json.loads(yz.read("_tools/shindan.json"))["types"]


def pages(yz):
    return [f"shindan/{t['key']}.html" for t in load(yz)]


def js(types):
    q = lambda s: "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"
    rows = []
    for t in types:
        places = ",".join("{n:%s,u:%s}" % (q(p["n"]), q(p["u"])) for p in t["places"])
        rows.append(f"  {t['key']}:{{name:{q(t['name'])},sense:{q(t['sense'])},copy:{q(t['copy'])},aru:[{','.join(q(a) for a in t['aru'])}],why:{q(t['why'])},"
                    f"places:[{places}],img:{q(t['img'])}}},")
    return "const TYPES={\n" + "\n".join(rows) + "\n};\n"


def page(yz, t, types, tpl, refs, sen_names):
    rep = {
        "title": e(f"{t['name']}（{t['sense']}タイプ）｜温泉泉質診断 | ゆずかん"),
        "og_title": e(f"温泉泉質診断の結果は「{t['name']}」（{t['sense']}タイプ）でした"),
        "desc": e(f"{t['copy']} 5つの質問でわかる、ゆずかんの温泉泉質診断。あなたはどのタイプ？"),
        "key": t["key"], "name": e(t["name"]), "sense": e(t["sense"]), "copy": e(t["copy"]), "why": e(t["why"]),
        "aru": "".join("<li>" + "".join(f"<span>{e(x)}</span>" for x in re.findall("[^、]+、?", a)) + "</li>" for a in t["aru"]),
        "sen": t["sen"], "sen_name": e(sen_names[t["sen"]]),
        "places": "".join(f'<a href="../{e(p["u"])}">{e(p["n"])}</a>' for p in t["places"]),
        "others": "".join(f'<a href="{o["key"]}.html">{e(o["name"])}<small>{e(o["sense"])}</small></a>' for o in types if o["key"] != t["key"]),
        "refs": "\n".join(f'      <li><a href="{e(u)}" target="_blank" rel="noopener">{e(x)}</a></li>' for x, u in refs),
        "header": yomimono.header("../", "../articles/"), "footer": yomimono.footer("../", "../articles/"),
    }
    out = tpl
    for k, v in rep.items():
        out = out.replace("{{" + k + "}}", v)
    assert "{{" not in out, "テンプレートに埋め残しがある"
    return out


def check(yz, types):
    errs = []
    blob = json.dumps(types, ensure_ascii=False)
    errs += [f"断定的な効能表現: {w}" for w in yz.BANNED if w in blob]
    errs += [f"病名がある: {w}" for w in yz.DISEASE if w in blob]
    if yz.EMOJI.search(blob):
        errs.append("絵文字がある")
    for t in types:
        if len(t["aru"]) != 3 or any(len(a) > 19 for a in t["aru"]):
            errs.append(f"{t['key']}: あるあるは3つ、1つ19字以内")
        errs += [f"{t['key']}: あるあるに効能や体質の話: {w}" for w in ARU_NG for a in t["aru"] if w in a]
    import senshitsu
    items = json.loads(yz.read("_tools/senshitsu.json"))["items"]
    _, per_page = senshitsu.classify(yz, items)
    ents = {en["url"]: en for en in yz.onsen_entries()}
    for t in types:
        for p in t["places"]:
            if not os.path.exists(os.path.join(yz.ROOT, p["u"])):
                errs.append(f"{t['key']}: リンク先がない {p['u']}")
                continue
            # おすすめは、ページの泉質の記載で裏づけられる温泉地だけにする
            if not any(it["slug"] == t["sen"] for it in per_page.get(p["u"], [])):
                errs.append(f"{t['key']}: {p['n']} は {t['sen']} に分類されていない（ページの泉質の記載と合わない）")
            if t["sense"].startswith("アルカリ性"):
                text = ents[p["u"]]["type"] + " " + senshitsu.onsen_cell(yz, p["u"])
                if "アルカリ性" not in text:
                    errs.append(f"{t['key']}: {p['n']} のページに「アルカリ性」の記載がない")
        if not os.path.exists(os.path.join(yz.ROOT, "articles", t["sen"] + ".html")):
            errs.append(f"{t['key']}: 泉質の解説がない {t['sen']}")
    return errs


def build(yz):
    import senshitsu
    types = load(yz)
    errs = check(yz, types)
    assert not errs, errs
    s = yz.read("index.html")
    a, b = "/*yz:types*/\n", "/*/yz:types*/"
    i, j = s.index(a) + len(a), s.index(b)
    senshitsu.put(yz, "index.html", s[:i] + js(types) + s[j:])
    sen = json.loads(yz.read("_tools/senshitsu.json"))
    sen_names = {it["slug"]: it["name"] for it in sen["items"]}
    tpl = yz.read("_tools/shindan_template.html")
    os.makedirs(os.path.join(yz.ROOT, "shindan"), exist_ok=True)
    for t in types:
        senshitsu.put(yz, f"shindan/{t['key']}.html", page(yz, t, types, tpl, sen["refs"], sen_names))
    return len(types)
