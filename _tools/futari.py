"""「ふたりの診断」（futari.html）の元データを、トップの診断（index.html）から写す。手で書かない。

質問・点のつけ方・町の表はトップの診断と同じもの。トップを直したら、yz.py build でこちらも直る。
"""
import re

F = "futari.html"
KEYS = ("PT", "SAID", "DOKO")


def data(yz):
    s = yz.read("index.html")
    q = []
    for m in re.finditer(r'<div class="qstep[^"]*" id="q(\d)">(.*?)(?=<div class="qstep|<div class="res)', s, re.S):
        i, b = m.group(1), m.group(2)
        t = re.sub(r"<[^>]+>", "", re.search(r'<div class="qt">(.*?)</div>', b, re.S).group(1)).strip()
        o = [[v, re.sub(r"<(?!br|wbr)[^>]+>", "", x)] for v, x in re.findall(r"onclick=\"ans\(\d,'([^']*)',this\)\">(.*?)</button>", b, re.S)]
        q.append([t, o])
    chi = re.search(r"^const CHI=(\[.*?^\]);", s, re.S | re.M).group(1)
    out = "const Q=" + yz.json.dumps(q, ensure_ascii=False, separators=(",", ":")) + ";\nconst CHI=" + chi + ";\n"
    for k in KEYS:
        out += re.search(rf"^const {k}=.*?;$", s, re.S | re.M).group(0) + "\n"
    out += "const SENSE=" + yz.json.dumps(dict(re.findall(r"^  (\w+):\{name:'[^']*'.*?sense:'([^']*)'", s, re.M)), ensure_ascii=False, separators=(",", ":")) + ";\n"
    # 行き方（温泉地のページと同じ元。_tools/iki.json）。[最寄りの駅から先, [東京などからの時間]]
    import iki
    ik = yz.json.loads(yz.read("_tools/iki.json"))
    urls = re.findall(r'"u": ?"onsen-([\w-]+)\.html"', chi)
    out += "const IKI=" + yz.json.dumps({f"onsen-{u}.html": [yz.kire(ik[u]["saki"])] + ([list(iki.michi_gyo(ik[u]))] if iki.michi_gyo(ik[u]) else []) for u in urls if ik.get(u, {}).get("saki")}, ensure_ascii=False, separators=(",", ":")) + ";\n"
    return out


def build(yz):
    s, d = yz.read(F), data(yz)
    n = re.sub(r"/\*yz:futari\*/.*?/\*/yz:futari\*/", lambda _: "/*yz:futari*/\n" + d + "/*/yz:futari*/", s, flags=re.S)
    if n != s:
        yz.write(F, n)
    return len(re.findall(r'"n":', d))


def lint(yz):
    m = re.search(r"/\*yz:futari\*/\n(.*?)/\*/yz:futari\*/", yz.read(F), re.S)
    return [] if m and m.group(1) == data(yz) else [f"{F}: 質問か町の表が、トップの診断とずれている（yz.py build を動かす）"]
