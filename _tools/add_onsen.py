#!/usr/bin/env python3
"""温泉地ページを JSON から追加する。使い方: python3 _tools/add_onsen.py _tools/data/slug.json [...]

JSON の項目は _tools/data/ の既存ファイルを手本にする。本文の事実は refs に挙げた出典で
確かめられるものだけを書く。生成後に build と lint を自動で実行する。
"""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yz as ysite  # noqa: E402

JALAN = "https://px.a8.net/svt/ejp?a8mat=4BIWSA+CGWUWI+14CS+64JTE"
RAKUTEN = ("https://rpx.a8.net/svt/ejp?a8mat=4BIWSA+E8M8MQ+2HOM+6KESY&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp"
           "%2Fhgc%2F0eb4779e.5d30c5ba.0eb4779f.b871e4e3%2Fa26122205255_4BIWSA_E8M8MQ_2HOM_6KESY%3Fpc%3Dhttp%253A%252F%252F"
           "travel.rakuten.co.jp%252F%26m%3Dhttp%253A%252F%252Ftravel.rakuten.co.jp%252F")
IKYU = "https://px.a8.net/svt/ejp?a8mat=4BIWSA+DFFZZM+1OK+5YRHE"
GENERAL = "筋肉や関節の慢性的な痛み・こわばり、冷え性、疲労回復、健康増進など（療養泉の一般的適応症）"
REQUIRED = ["slug", "name", "addr", "pref", "region", "type", "type_list", "ph", "temp", "main_ion", "title_feat",
            "lead", "desc", "summary_points", "h2_1", "h3_1", "p1", "p2", "hint", "h3_2", "p3", "p_hist",
            "faqs", "refs", "related", "same_type", "copy"]
LI = ('        <li><a href="{u}" style="display:inline-block;padding:6px 14px;background:#f7f1e8;border:1px solid '
      'rgba(138,58,26,.25);border-radius:20px;text-decoration:none;color:#8a3a1a;font-size:15px;">{t}</a></li>\n')


def check(o):
    errs = [f"項目がない: {k}" for k in REQUIRED if k not in o]
    if errs:
        return errs
    if o["region"] not in ysite.REGION_LABEL:
        errs.append("region は hokkaido/tohoku/kanto/chubu/kansai/kyushu のどれか")
    if len(o["summary_points"]) != 3 or not all(p.endswith("だよ") for p in o["summary_points"]):
        errs.append("summary_points は3つ、語尾は「だよ」")
    if len(o["faqs"]) < 3:
        errs.append("faqs は3問以上")
    if len(o["refs"]) < 2 or not all(u.startswith("http") for _, u in o["refs"]):
        errs.append("refs は2件以上、URLつき")
    if not 60 <= len(o["desc"]) <= 120:
        errs.append(f"desc は60〜120字（今 {len(o['desc'])}字）")
    title = f'{o["name"]}の泉質と特徴——{o["title_feat"]} | ゆずかん'
    if len(title) > 60:
        errs.append(f"title が60字を超える（{len(title)}字）")
    for _, u, *_ in o["related"] + o["same_type"]:
        if not os.path.exists(os.path.join(ysite.ROOT, u)):
            errs.append(f"リンク先がない: {u}")
    blob = json.dumps(o, ensure_ascii=False)
    errs += [f"断定的な効能表現: {w}" for w in ysite.BANNED if w in blob]
    if ysite.EMOJI.search(blob):
        errs.append("絵文字がある")
    errs += [f"病名がある（適応症は定型文だけにする）: {w}" for w in ysite.DISEASE if w in blob]
    if "tekiou" in o:
        errs.append("tekiou は指定できない（適応症は定型文に固定）")
    if not o.get("allow_thin"):
        # 会議（2026-12-22）の決定: 数字の無いページ、歴史が1文のページは出さない
        if not (re.search(r"\d", o["ph"]) or re.search(r"\d", o["temp"])):
            errs.append("pH か泉温のどちらかは、出典で確かめた数値が要る（確かめられない温泉地は後回しにする）")
        if len(o["p_hist"]) < 60:
            errs.append(f"歴史が短い（{len(o['p_hist'])}字。出典で確かめられる範囲で60字以上）")
        if len(o["p1"]) + len(o["p2"]) < 160:
            errs.append(f"特徴の本文が短い（{len(o['p1']) + len(o['p2'])}字。その温泉地だけの事実を160字以上）")
    names = {e["name"]: e["url"] for e in ysite.onsen_entries()}
    if names.get(o["name"], f'onsen-{o["slug"]}.html') != f'onsen-{o["slug"]}.html':
        errs.append(f'同じ温泉地のページが既にある: {names[o["name"]]}')
    return errs


def render(o):
    t = ysite.read("_tools/onsen_template.html")
    v = dict(o)
    v["title"] = f'{o["name"]}の泉質と特徴——{o["title_feat"]} | ゆずかん'
    v["headline"] = f'{o["name"]}の泉質と特徴——{o["title_feat"]}'
    v["date"] = o.get("date") or datetime.date.today().isoformat()
    v["region_label"] = ysite.REGION_LABEL[o["region"]]
    v["tekiou"] = o.get("tekiou") or GENERAL
    v["jalan"], v["rakuten"], v["ikyu"] = JALAN, RAKUTEN, IKYU
    v["summary_items"] = "".join(f"          <li>{p}</li>\n" for p in o["summary_points"])
    v["faq_items"] = "".join(f'      <details><summary>{q}</summary><div class="faq-body">{a}</div></details>\n' for q, a in o["faqs"])
    v["ref_items"] = "".join(f'        <li><a href="{u}" target="_blank" rel="noopener">{l}</a></li>\n' for l, u in o["refs"])
    v["related_items"] = "".join(LI.format(u=u, t=n) for n, u in o["related"])
    tag = '<span style="font-size:15px;background:rgba(138,58,26,.1);padding:2px 6px;border-radius:3px;margin-left:6px;">{}</span>'
    v["same_type_items"] = "".join(LI.format(u=u, t=n + tag.format(k)) for n, u, k in o["same_type"])
    v["faq_ld"] = ",".join(json.dumps({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}},
                                      ensure_ascii=False) for q, a in o["faqs"])
    html = re.sub(r"\{\{([a-z_0-9]+)\}\}", lambda m: str(v[m.group(1)]), t)
    for q in ("headline", "desc"):
        assert '"' not in v[q], f"{q} に二重引用符を入れない"
    return html


def add_to_list(o):
    s = ysite.read("onsen-list.html")
    url = f'onsen-{o["slug"]}.html'
    q = lambda x: x.replace("\\", "\\\\").replace("'", "\\'")
    line = ("  {{name:'{}',pref:'{}',type:'{}',ph:'{}',temp:'{}',tags:[],region:'{}',url:'{}',live:true,copy:'{}'}},\n").format(
        q(o["name"]), q(o["pref"]), q(o["type_list"]), q(o.get("list_ph", o["ph"])), q(o.get("list_temp", o["temp"])),
        o["region"], url, q(o["copy"]))
    if f"url:'{url}'" in s:
        s = re.sub(r"  \{name:'[^\n]*url:'" + re.escape(url) + r"'[^\n]*\n", lambda m: line, s)
    else:
        i = s.index("const ONSEN = [")
        j = s.index("\n];", i) + 1
        s = s[:j] + line + s[j:]
    ysite.write("onsen-list.html", s)


def main(paths):
    data = [json.load(open(p, encoding="utf-8")) for p in paths]
    bad = False
    for p, o in zip(paths, data):
        for e in check(o):
            bad = True
            print(f"エラー {p}: {e}")
    if bad:
        sys.exit(1)
    for o in data:
        ysite.write(f'onsen-{o["slug"]}.html', render(o))
        add_to_list(o)
        print(f'生成: onsen-{o["slug"]}.html（{o["name"]}）')
    ysite.build()
    sys.exit(ysite.lint())


if __name__ == "__main__":
    main(sys.argv[1:])
