"""文を文節に分ける。長いかたまりの中にも、折ってよい所を足すために使う（yz._midashi_ori）。
表 _tools/bunsetsu.json は BudouX 0.11.0（Copyright Google LLC、Apache License 2.0、https://github.com/google/budoux）の日本語の表をそのまま使っている。"""
import json
import re
import os

_M = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bunsetsu.json"), encoding="utf-8"))
_KIHON = -sum(sum(g.values()) for g in _M.values()) * .5


def _wakeru(t):
    """文節の始まる位置（0は入れない）を返す"""
    g = lambda k, x: _M.get(k, {}).get(x, 0)
    out = []
    for i in range(1, len(t)):
        s = _KIHON
        if i > 2:
            s += g("UW1", t[i - 3])
        if i > 1:
            s += g("UW2", t[i - 2])
        s += g("UW3", t[i - 1]) + g("UW4", t[i])
        if i + 1 < len(t):
            s += g("UW5", t[i + 1])
        if i + 2 < len(t):
            s += g("UW6", t[i + 2])
        if i > 1:
            s += g("BW1", t[i - 2:i])
        s += g("BW2", t[i - 1:i + 1])
        if i + 1 < len(t):
            s += g("BW3", t[i:i + 2])
        if i > 2:
            s += g("TW1", t[i - 3:i])
        if i > 1:
            s += g("TW2", t[i - 2:i + 1])
        if i + 1 < len(t):
            s += g("TW3", t[i - 1:i + 2])
        if i + 2 < len(t):
            s += g("TW4", t[i:i + 3])
        if s > 0:
            out.append(i)
    return out


def wakeru(t):
    """「なぜと／ろっと」を「なぜ／とろっと」に直す（「とろ」の前の「と」を、助詞と読みちがえるため）。"""
    ko = {i for w in ("かくし湯", "にごり湯") for m in re.finditer(w, t) for i in range(m.start() + 1, m.end())}   # 途中で折らないことば
    return sorted({i - 1 if i > 1 and t[i - 1] == "と" and t[i:i + 2] in ("ろっ", "ろみ", "ろり") else i for i in _wakeru(t)} - ko)
