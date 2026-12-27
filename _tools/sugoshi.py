"""温泉地ページの「着いてからの過ごし方」を _tools/sugoshi.json から作る。ページには手で書かない。
1か所 = midashi（見出し）・bun（2〜3文）・refs（公式の出典）・kotoba（出典にある元の文。公開の画面には出さない）。
目次は iki.py が本文の見出しから作る。
置く場所は、景色の節（id="s0"）があればそのすぐ後ろ、無ければ本文のいちばん前。"""
import html
import json
import re

BLOCK = re.compile(r"[ \t]*<!--yz:sugoshi-->.*?<!--/yz:sugoshi-->\n*", re.S)


def load(yz):
    return json.loads(yz.read("_tools/sugoshi.json"))


def build(yz):
    e, d, n = html.escape, load(yz), 0
    for k, v in d["tochi"].items():
        p = f"onsen-{k}.html"
        s0 = yz.read(p)
        s = BLOCK.sub("", s0)
        src = "<br>".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' for t, u in v["refs"])
        b = (f'    <!--yz:sugoshi--><h2 id="sugoshi">{e(v["midashi"])}</h2>\n    <p>{e(v["bun"])}</p>\n'
             f'    <p class="iki-src">{src}<br>この見どころを確かめた日は、{v.get("hi", d["hi"])}です</p><!--/yz:sugoshi-->\n\n')
        i = s.index('<div class="art-main">', s.index("</aside>"))
        h2 = [m.start() for m in re.finditer(r"[ \t]*<h2\b", s) if m.start() > i]
        keshiki = 'id="s0"' in s[h2[0]:h2[0] + 60]
        j = h2[1] if keshiki else h2[0]
        s = s[:j] + b + s[j:]
        if s != s0:
            yz.write(p, s)
            n += 1
    return n


def lint(yz):
    d, er = load(yz)["tochi"], []
    for x in yz.onsen_entries():
        k = x["url"][len("onsen-"):-len(".html")]
        v = d.get(k)
        if not v:
            er.append(f"{x['url']}: _tools/sugoshi.json に過ごし方が無い")
        elif not (v.get("refs") and v.get("kotoba")):
            er.append(f"{x['url']}: 過ごし方の出典か、元の文が無い")
    return er
