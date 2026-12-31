"""自動で公開する係。GitHub Actions（.github/workflows/koukai.yml）から動く。2026-12-28

  python3 _tools/koukai.py uke 原稿.json   クラウドのAIが書いた原稿を受けとり、決まりに合うものだけをデータに入れる
  python3 _tools/koukai.py yotei            日にちの来た直し（_tools/yotei.json）を、ページと元データに入れる
  python3 _tools/koukai.py mita             予約してある直しが、今もページにある文を指しているかを見る

どちらも、1つでも決まりに合わなければ、何も変えずに終わる（終了の印 1）。直すものが無ければ、そのまま終わる。
原稿の形: {"kiji": {"kata": "atsume か kuraberu", "item": {…}, "news": "お知らせの1文", "top": "トップに出る題"},
           "naosu": [{"on": "YYYY-MM-DD", "files": [...], "old": "いまの文", "new": "直した文。空なら消す", "wake": "わけ"}],
           "yuriko": {"mita": true, "nokori": []}}
naosu の old は、タグを外した形で書く。dai を "title" か "desc" にすると、題名か説明文を new に替える（old は今のもの）。
"""
import datetime
import html
import json
import os
import re
import sys

YOTEI = "_tools/yotei.json"
MOTO = {f"_tools/{k}.json" for k in ("tabi", "iki", "sugoshi", "fuyu", "quiz", "atsume", "hikaku")}
TAG = re.compile(r"<[^>]+>")


class Dame(Exception):
    pass


def kyou():
    if os.environ.get("KOUKAI_KYOU"):  # 試すときだけ、日付を進める
        return os.environ["KOUKAI_KYOU"]
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()


def ok_file(yz, f):
    """直してよいファイル。トップ・紹介ページ・本人の言葉（visits.json）は、自動では直さない。"""
    if f in MOTO:
        return True
    return bool(re.fullmatch(r"(?:onsen-(?!list)|articles/(?!index))[a-z0-9-]+\.html", f)) and os.path.exists(os.path.join(yz.ROOT, f))


def chizu(raw):
    """タグと空白を外した文と、その1字ごとの元の場所。"""
    out, pos, i = [], [], 0
    while i < len(raw):
        if raw[i] == "<":
            m = TAG.match(raw, i)
            if m:
                i = m.end()
                continue
        if not raw[i].isspace():
            out.append(raw[i])
            pos.append(i)
        i += 1
    return "".join(out), pos


def kaeru(raw, old, new):
    """old（タグ抜き）を new に替える。何か所替えたかも返す。"""
    key = re.sub(r"\s", "", old)
    n = 0
    while True:
        t, pos = chizu(raw)
        i = t.find(key, 0 if key not in new else kaeru_tsugi(t, key, new, n))
        if i < 0:
            return raw, n
        a, b = pos[i], pos[i + len(key) - 1] + 1
        naka = raw[a:b]
        tags = [x for x in TAG.findall(naka) if not x.startswith("<wbr")]
        if new and any(not re.match(r"</?(?:span|b|em|strong)\b", x) for x in tags):
            raise Dame(f"文の中にリンクなどがあるので、自動では替えない → {old[:40]}")
        raw = raw[:a] + new + "".join(tags) + raw[b:]
        n += 1
        if n > 12:
            raise Dame(f"同じ文が多すぎる → {old[:40]}")


def kaeru_tsugi(t, key, new, n):
    """new の中に old がそのまま残るとき、替えた所を二度見ないように、次に探し始める場所を返す。"""
    k, i = re.sub(r"\s", "", new), 0
    for _ in range(n):
        i = t.find(k, i) + len(k)
    return i


def katazuke(raw):
    """文を消したあとに残る、中身の無い飾りを外す。"""
    for _ in range(4):
        raw = re.sub(r"<(span|b|em|strong)\b[^>]*>((?:<wbr[^>]*>)*)</\1>(?=[^<]*[ぁ-んァ-ヶ一-龠。、」）<])", lambda m: m[2] if re.search(r'class="(?:ow|owl|ph|km)"', m[0]) else m[0], raw)
    return raw


def kara(raw):
    return len(re.findall(r'<(p|li|div class="faq-body"|dd|td)\b[^>]*>(?:\s|<wbr[^>]*>)*</(?:p|li|div|dd|td)>|"(?:text|bun|t|i|note|a)":\s*""', raw))


def naosu1(yz, x):
    """1件ぶんの直しを入れたあとの中身を {ファイル: 文} で返す。まだ書かない。"""
    old, new, out = x["old"].strip(), x.get("new", "").strip(), {}
    if len(old) < 8:
        raise Dame(f"いまの文が短すぎる → {old}")
    if re.search(r'[<>"\\{}]|https?:|www\.', new):
        raise Dame(f"直した文に、使えない字がある → {new[:40]}")
    dame = [w for w in [*yz.BANNED, *yz.DISEASE] if w in new]
    if dame or yz.EMOJI.search(new):
        raise Dame(f"使わない言葉か絵文字がある: {dame} → {new[:40]}")
    if yz.DEDOKORO.search(new):
        raise Dame(f"文中に出どころを書いている。事実をそのまま言うか「といわれます」にする → {new[:40]}")
    # 同じ文を使っている元データは、files に書いてなくても、いっしょに直す（片方だけ直すと、組み立てで元に戻るか、検査で止まる）
    key = re.sub(r"\s", "", old)
    files = list(dict.fromkeys(x["files"] + ([] if x.get("dai") else [m for m in sorted(MOTO) if key in re.sub(r"\s", "", TAG.sub("", yz.read(m)))])))
    for f in files:
        if not ok_file(yz, f):
            raise Dame(f"自動では直さないファイル: {f}")
        raw = yz.read(f)
        hon = re.sub(r"\s", "", TAG.sub("", raw))
        for k in re.findall(r"\d[\d,.]*", new):
            if k not in hon:
                raise Dame(f"「{k}」が {f} に無い（新しい数字は、自動では足さない） → {new[:40]}")
        if x.get("dai"):
            if not f.endswith(".html") or x["dai"] not in ("title", "desc") or raw.count(old) < 1:
                raise Dame(f"いまの題名・説明文が違う: {f}")
            if kyou() <= "2027-01-26":
                raise Dame("題名と説明文は、2027-01-26 まで動かさない")
            if x["dai"] == "desc" and not 60 <= len(new) <= 120 or x["dai"] == "title" and (len(new) > 60 or not new.endswith(" | ゆずかん")):
                raise Dame(f"題名・説明文の長さか形が違う → {new[:40]}")
            out[f] = raw.replace(old, new)
            continue
        vis = re.search(r"<!--yz:visit-->(.*?)<!--/yz:visit-->", raw, re.S)
        if vis and re.sub(r"\s", "", old) in chizu(vis[1])[0]:
            raise Dame(f"本人の言葉は直さない: {f}")
        t, n = kaeru(raw, old, new)
        if not n:
            raise Dame(f"{f} に、いまの文が無い → {old[:40]}")
        t = katazuke(t)
        if kara(t) > kara(raw) or f.endswith(".json") and t.count('""') > raw.count('""'):
            raise Dame(f"{f}: 消すと、空の段落ができる → {old[:40]}")
        out[f] = t
    if not out:
        raise Dame("files が無い")
    return out


def naosu(yz, l):
    for x in l:
        for f, t in naosu1(yz, x).items():
            if f.endswith(".json"):
                json.loads(t)
            yz.write(f, t)


def yotei(yz):
    p = os.path.join(yz.ROOT, YOTEI)
    return json.loads(yz.read(YOTEI))["items"] if os.path.exists(p) else []


def kaku_yotei(yz, l):
    d = {"note": "日にちが来たら自動で替える文。koukai.py が読む。手で足してもよい", "items": sorted(l, key=lambda x: x["on"])}
    yz.write(YOTEI, json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def kiji(yz, k):
    import atsume
    it, kata = k["item"], k["kata"]
    f = {"atsume": "_tools/atsume.json", "kuraberu": "_tools/hikaku.json"}[kata]
    d = json.loads(yz.read(f))
    if os.path.exists(os.path.join(yz.ROOT, "articles", str(it.get("slug")) + ".html")):
        raise Dame(f"同じ名前の記事がもうある: {it.get('slug')}")
    errs = (atsume.check if kata == "atsume" else atsume.kuraberu)(yz, it)
    for n, a, b in (("news", 15, 45), ("top", 10, 34)):
        t = k.get(n, "")
        if not a <= len(t) <= b or re.search(r"[<>\"&]|https?:", t) or yz.EMOJI.search(t) or any(w in t for w in [*yz.BANNED, *yz.DISEASE]):
            errs.append(f"{n} の長さか言葉が合わない（{a}〜{b}字） → {t}")
    moto = html.unescape("".join(yz.read(o["url"]) for o in yz.onsen_entries()))
    errs += [f"出典が、どの温泉地のページにも無い: {u}" for _, u in it.get("refs", []) if u not in moto]
    if errs:
        raise Dame(f"{it.get('slug')}: " + " / ".join(errs))
    d["items"].insert(0, it)
    yz.write(f, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    o = json.loads(yz.read("_tools/oshirase.json"))
    url = f"articles/{it['slug']}.html"
    o["news"].insert(0, {"date": kyou(), "title": k["news"], "url": url})
    o["articles"].insert(0, {"date": kyou(), "tag": "くらべる" if kata == "kuraberu" else "温泉地をえらぶ", "title": k["top"], "url": url})
    yz.write("_tools/oshirase.json", json.dumps(o, ensure_ascii=False, indent=1) + "\n")
    return it


def uke(yz, path):
    d = json.load(open(path, encoding="utf-8"))
    y = d.get("yuriko") or {}
    if y.get("mita") is not True or y.get("nokori"):
        raise Dame("ゆりこの確認が済んでいないか、直していない指摘が残っている")
    nao = d.get("naosu") or []
    if len(nao) > 60:
        raise Dame("一度に直す数が多すぎる")
    bun = []
    if d.get("kiji"):
        bun.append("読みもの「" + kiji(yz, d["kiji"])["title" if d["kiji"]["kata"] == "atsume" else "slug"] + "」を足す")
    ima, ato = [x for x in nao if x["on"] <= kyou()], [x for x in nao if x["on"] > kyou()]
    for x in ato:
        if not re.fullmatch(r"20\d\d-\d\d-\d\d", x["on"]):
            raise Dame(f"日にちの形が違う: {x['on']}")
        naosu1(yz, x)
    naosu(yz, ima)
    if ima:
        bun.append(f"文を{len(ima)}か所直す")
    if ato:
        aru = {(x["old"], tuple(x["files"])) for x in ato}
        kaku_yotei(yz, [x for x in yotei(yz) if (x["old"], tuple(x["files"])) not in aru] + ato)
        bun.append(f"日にちの決まった直しを{len(ato)}件予約する")
    return "、".join(bun)


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import yz
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if cmd == "uke":
            bun = uke(yz, sys.argv[2])
        elif cmd == "yotei":
            l = yotei(yz)
            ima = [x for x in l if x["on"] <= kyou()]
            naosu(yz, ima)
            if ima:
                kaku_yotei(yz, [x for x in l if x["on"] > kyou()])
            bun = f"日にちの過ぎた文を{len(ima)}か所直す" if ima else ""
        elif cmd == "mita":
            ng = 0
            for x in yotei(yz):
                try:
                    naosu1(yz, x)
                except Dame as e:
                    ng += 1
                    print(x["on"], e)
            print(f"予約 {len(yotei(yz))} 件 / 合わない {ng} 件")
            sys.exit(1 if ng else 0)
        else:
            raise SystemExit(__doc__)
    except Dame as e:
        print(f"公開しない: {e}")
        sys.exit(1)
    print(bun or "直すものは無い")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("bun=" + re.sub(r"[\r\n]", " ", bun) + "\n")


if __name__ == "__main__":
    main()
