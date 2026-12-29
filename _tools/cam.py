"""「いまの温泉街」（kamera.html）の一覧を、_tools/cam.json から作る。町のページのボタンは iki.py がここの botan を呼ぶ。

カメラの映像や写真は、うちのページに写さない・埋めこまない。公式のページへのリンクだけにする。
"""
import json, re
from html import escape as e

F = "kamera.html"


def load(yz):
    d = json.loads(yz.read("_tools/cam.json"))
    na = {x["url"][6:-5]: (x["name"], x["pref"]) for x in yz.onsen_entries()}
    for c in d["list"]:
        c["n"], c["p"] = na[c["slug"]]
    return d


def _ku(t, k):
    return "".join(f'<span class="{k}">{e(x)}</span>' for x in re.findall(r"[^、。]+[、。]?", t))


def botan(yz, slug):
    for c in load(yz)["list"]:
        if c["slug"] == slug:
            return (f'      <p class="iki-cam iki-cam-ato"><a href="{e(c["u"])}" target="_blank" rel="noopener"><span><span class="nwx">公式カメラで、</span><span class="nwx">いまの様子を見る</span></span></a>'
                    f'<small><span class="nwx">見えるのは、</span>{_ku(c["m"], "nwx")}<span class="nwx">です。</span><br><span class="nwx">{e(c["by"])}の</span><span class="nwx">ページが開きます。</span></small></p>\n      <p class="cam-hoka"><a href="kamera.html">ほかの町のカメラも見る</a></p>\n')
    return ""


def _li(c):
    ku = _ku(c["m"], "km-ku")
    h = f'<span class="km-ku">（{re.sub("(「[^」]*」)$", r"<wbr>\1", e(c["h"])) if not e(c["h"]).endswith("」") else re.sub("(「[^」]*」)$", r'<wbr><span class="owx">\1）</span>', e(c["h"]))}{"" if c["h"].endswith("」") else "）"}</span>' if c["h"] else ""
    # 町の名前は温泉地のページへ、「カメラを見る」は公式のカメラへ
    return (f'      <li{" data-e" if c.get("e") else ""}><div class="km-r"><div class="km-t"><b><a class="km-n" href="onsen-{c["slug"]}.html">{e(c["n"])}</a><small>{e(c["p"])}</small></b><span class="km-m">{ku}</span>'
            f'<small class="km-by"><span class="km-ku" data-by="{e(c["by"])}">{e(c["by"])}<wbr>のカメラ</span>{h}</small><a class="km-a" href="{e(c["u"])}" target="_blank" rel="noopener" data-h="{e(c["h"])}" aria-label="{e(c["n"])}のカメラを見る"><span class="km-go">カメラを見る</span></a></div>'
            '</div></li>\n')   # 一覧には丸い絵を置かない（町の絵なので、カメラに映るものと合わない。2026-12-29 ゆりこの指摘）


def data(yz):
    d = load(yz)
    y, m, a = map(int, d["checked"].split("-"))
    out = "\n"
    for i, t, k in (("kmYoru", ("夜も、", "明かりが見える町"), 1), ("kmHiru", ("昼に見たい、", "山と海と橋"), 0)):
        L = [c for c in d["list"] if c["yoru"] == k]
        out += f'    <section class="km-g" id="{i}">\n      <h2><span class="km-ku">{t[0]}</span><span class="km-ku">{t[1]}</span></h2>\n'
        for g, h in ((None, ""),) if k else (("山", "山をながめる"), ("海", "海と湖をながめる"), ("森", "橋と森、サルに会う")):   # 昼は、見たいものから選べるように分ける（2026-12-29）
            M = sorted((c for c in L if c.get("g") == g), key=lambda c: c["slug"] != "iya")
            out += (f'      <h3>{h}</h3>\n' if h else "") + '      <ul class="km-l">\n' + "".join((f'      <li class="km-e">{yz.oo_e(c["slug"])}</li>\n' if c["slug"] in ("kusatsu", "iya") else "") + _li(c) for c in M) + "      </ul>\n"
        out += "    </section>\n"
    return out + f'    <p class="km-hi">映っていることを確かめた日：{y}年{m}月{a}日</p>\n    '


def build(yz):
    s, d = yz.read(F), data(yz)
    n = re.sub(r"<!--yz:cam-->.*?<!--/yz:cam-->", lambda _: "<!--yz:cam-->" + d + "<!--/yz:cam-->", s, flags=re.S)
    L = {"@context": "https://schema.org", "@type": "ItemList", "name": "いまの温泉街を見られる公式カメラ", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": c["n"], "url": f"https://yuzukan.net/onsen-{c['slug']}.html"} for i, c in enumerate(load(yz)["list"], 1)]}
    n = re.sub(r"<!--yz:camld-->.*?<!--/yz:camld-->", lambda _: '<!--yz:camld--><script type="application/ld+json">' + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + "</script><!--/yz:camld-->", n, flags=re.S)
    if n != s:
        yz.write(F, n)
    return len(load(yz)["list"])


def lint(yz):
    er, L = [], load(yz)["list"]
    s = yz.read(F)
    er += [f"{F}: {c['n']} のカメラが一覧に無い（yz.py build を動かす）" for c in L if f'href="{e(c["u"])}"' not in s]
    er += [f"{F}: {c['n']} のリンクが https でない" for c in L if not c["u"].startswith("https://")]
    if len({c["slug"] for c in L}) != len(L):
        er.append("_tools/cam.json: 同じ町が2回ある")
    return er
