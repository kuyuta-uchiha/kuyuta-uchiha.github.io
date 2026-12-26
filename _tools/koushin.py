"""更新日。中身の文を直した日だけを、ページの dateModified と sitemap.xml の lastmod に出す（見た目だけの直しでは変えない）。
_tools/koushin.json に、ページごとの文の指紋（h）と日付（d）を残し、build のたびに比べる。"""
import datetime
import hashlib
import json
import os
import re


def shimon(s):
    s = re.sub(r"<(script|style|header|footer|nav)\b.*?</\1>", "", s, flags=re.S)
    s = re.sub(r'<(div|aside)[^>]*disclaimer-bar.*?</\1>', "", s, flags=re.S)
    s = re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", s[s.find("<body"):] if "<body" in s else s))
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def build(yz):
    path = os.path.join(yz.ROOT, "_tools/koushin.json")
    d = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    today, n = datetime.date.today().isoformat(), 0
    for p in yz.pages():
        s = yz.read(p)
        h = shimon(s)
        if d.get(p, {}).get("h") != h:
            d[p] = {**d.get(p, {}), "h": h, "d": today}
        d[p].setdefault("p", d[p]["d"])   # はじめて公開した日
        t = re.sub(r'("dateModified"\s*:\s*")[^"]*(")', lambda m: m[1] + d[p]["d"] + m[2], s)
        # ひな形から作り直す記事にも、公開した日を入れる
        if '"datePublished"' not in t:
            t = re.sub(r'("@type"\s*:\s*"Article".*?)("dateModified")', lambda m: f'{m[1]}"datePublished": "{d[p]["p"]}", {m[2]}', t, count=1, flags=re.S)
        if t != s:
            yz.write(p, t)
            n += 1
    for p in set(d) - set(yz.pages()):
        del d[p]
    out = json.dumps(dict(sorted(d.items())), ensure_ascii=False, indent=0) + "\n"
    open(path, "w", encoding="utf-8").write(out)
    return {p: v["d"] for p, v in d.items()}, n
