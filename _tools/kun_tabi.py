"""「ゆずかんくんの旅」（tabi.html）の町の表を、温泉地一覧（onsen-list.html）から作る。手で書かない。

並びは一覧と同じ（北から南）。町のひとことも一覧のもの。新しい事実をこのページだけに書かない。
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
    return out


def build(yz):
    L, s = machi(yz), yz.read(F)
    n = re.sub(r"/\*yz:kuntabi\*/.*?/\*/yz:kuntabi\*/", lambda _: "/*yz:kuntabi*/" + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + "/*/yz:kuntabi*/", s, flags=re.S)
    if n != s:
        yz.write(F, n)
    return len(L)


def lint(yz):
    m = re.search(r"/\*yz:kuntabi\*/(.*?)/\*/yz:kuntabi\*/", yz.read(F), re.S)
    return [] if m and json.loads(m.group(1)) == machi(yz) else [f"{F}: 町の表が温泉地一覧とずれている（yz.py build を動かす）"]
