"""湯めぐり帳（登録なしのスタンプ帳）。2026-12-31 に「行ってみたい湯」「くらべる」「泉質と地方で見る」を外した（本人「機能多過ぎ」）。はんこの記録は読者のブラウザの中（localStorage）だけに残す。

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
    p = q = yz.read("yumeguri.html")
    # まだはんこの無い人の帳面に、いまの季節の3か所のページを見せる（トップの「季節に行きたい温泉」と同じ町。動きは js/cho.js）
    haj = ""
    for k, body in re.findall(r'<div data-k="(\w+)"[^>]*>(.*?)</ul>(?:<p class="kisetsu-m">.*?</p>)?</div>', yz.read("index.html"), re.S):
        body = re.sub(r"<li[^>]* hidden>.*?</li>", "", body, flags=re.S)   # 冬は週替わり。はじめに見せる3か所だけを写す
        rows3 = re.findall(r'<a href="onsen-([\w-]+)\.html">', body)
        assert len(rows3) == 3, f"index.html の季節の行き先が3か所ない: {k}"
        haj += "".join(f'<i data-k="{k}" data-u="{u}"></i>' for u in rows3)
    q = re.sub(r"(<!--yz:hajime-->).*?(<!--/yz:hajime-->)", lambda m: m[1] + haj + m[2], q, flags=re.S)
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
