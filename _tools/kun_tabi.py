"""「ゆずかんくんの旅」（tabi.html）の町の表を、温泉地一覧（onsen-list.html）から作る。手で書かない。

並びと地図の上の位置は _tools/michi.json（北から南への一本道）。地図は img/nihon.svg。町のひとことも一覧のもの。新しい事実をこのページだけに書かない。
記録（localStorage の yz_tabi）は番号でなく町の名前（slug）で残すので、町を足しても旅は続く。
"""
import json
import re

F = "tabi.html"


def machi(yz):
    s, out = yz.read("onsen-list.html"), []
    for m in re.finditer(r'<a class="list-row[^"]*" href="onsen-([a-z0-9-]+)\.html" data-r="([a-z]+)"[^>]*>(.*?)</a>', s):
        b = m.group(3)
        g = lambda c: re.search(rf'class="{c}">(.*?)</span>', b).group(1)
        t = [re.sub(r"<[^>]+>", "", x) for x in g("list-t").split("<br>")]
        out.append([m.group(1), m.group(2), re.sub(r"<[^>]+>", "", g("list-name")), re.sub(r"<[^>]+>", "", g("list-pref")), t])
    pos = {k: (x, y) for k, x, y, *_ in json.loads(yz.read("_tools/michi.json"))["R"]}
    jun = list(pos)
    # 位置の無い町は、旅の道に入れない（lint が知らせる）。m[5] m[6] 地図の上の位置、m[7] 地図に書く短い名前
    out = sorted((m for m in out if m[0] in pos), key=lambda m: jun.index(m[0]))
    # m[8] 名物の絵の名前（img/kei/a-〇.svg）、m[9] 名物の名前。旅の「おみやげ」に使う。元は aji.py と tabi.json（出典は町のページにある）
    import aji
    T = json.loads(yz.read("_tools/tabi.json"))
    YOMI = {"shikotsu": "チップという魚", "zao": "稲花餅（いがもち）"}   # 名前だけを出すので、読みにくいものに読みがなを付ける
    na = lambda k: YOMI.get(k) or re.sub(r"<[^>]+>", "", "".join((T.get(k, {}).get("aji") or {}).get("n", "")))
    return [m + [*pos[m[0]], re.sub("温泉郷|(?<!^)温泉$|鉱泉$", "", m[2]) or m[2], aji.AJI.get(m[0], "") and aji.AJI[m[0]] + ".svg" + aji.yose(aji.AJI[m[0]]), na(m[0]), re.split(r"(?<=。)", (T.get(m[0], {}).get("aji") or {}).get("b", ""))[0]] for m in out]


def build(yz):
    L, s = machi(yz), yz.read(F)
    n = re.sub(r"/\*yz:kuntabi\*/.*?/\*/yz:kuntabi\*/", lambda _: "/*yz:kuntabi*/" + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + "/*/yz:kuntabi*/", s, flags=re.S)
    if n != s:
        yz.write(F, n)
    # 湯めぐり帳の「旅のおみやげ」に使う表（町 → 名物の絵・名物の名前・町の名前）
    y = yz.read("yumeguri.html")
    n = re.sub(r"/\*yz:yumiya\*/.*?/\*/yz:yumiya\*/", lambda _: "/*yz:yumiya*/" + json.dumps({m[0]: [m[8], m[9], m[2]] for m in L if m[9]}, ensure_ascii=False, separators=(",", ":")) + "/*/yz:yumiya*/", y, flags=re.S)
    if n != y:
        yz.write("yumeguri.html", n)
    return len(L)


def lint(yz):
    n = len(yz.onsen_entries()) - len(machi(yz))
    if n:
        return [f"_tools/michi.json: 旅の道に入っていない温泉地が {n} か所ある（位置を足す）"]
    m = re.search(r"/\*yz:kuntabi\*/(.*?)/\*/yz:kuntabi\*/", yz.read(F), re.S)
    return [] if m and json.loads(m.group(1)) == machi(yz) else [f"{F}: 町の表が温泉地一覧とずれている（yz.py build を動かす）"]
