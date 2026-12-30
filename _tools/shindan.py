"""泉質診断の9タイプを、1つのデータ（_tools/shindan.json）から作る。yz.py の build から呼ばれる。

- index.html の TYPES（/*yz:types*/ と /*/yz:types*/ の間）を作り直す
- shindan/キー.html（結果を共有するときの着地ページ。noindex）を作り直す
共有カードの画像（img/og/shindan-キー.png、1200x630）は _tools/shindan_card.html をブラウザで開いて撮る。
タイプ名や説明を変えたら、カードも撮り直す。
"""
import html
import json
import os
import re

import iki

import yomimono


def e(t):
    return html.escape(t, quote=True)


def load(yz):
    return json.loads(yz.read("_tools/shindan.json"))["types"]


def pages(yz):
    return [f"shindan/{t['key']}.html" for t in load(yz)]


def aji_tsuki(d, k):
    """食事になる名物が食べられる月。一年中なら 1、無い町は 0"""
    a, f = d["taberu"].get(k), d["fuyuaji"].get(k)
    if a is None and not f:
        return 0
    return 1 if a == [] else sorted(set((a or []) + (f[2] if f else [])))


def raku(yz, d, k, pref):
    """東京から着くまでの楽さ（小さいほど楽）。行き方の一言の分を足し、長いバス・乗りつぎ・本数の少なさは重く数える。東京からの時間が書いていない町は 0（あとに回す）"""
    t = d["iki"].get(k) or re.search(r'class="chika-j">(.*?)</span><a', yz.read(f"onsen-{k}.html"), re.S)[1]
    t = re.sub("<[^>]*>", "", re.sub("〜[^<]*?(?=<|$)", "", t) if "3時間〜" in t else t)
    if not re.match("東京|上野|新宿|浅草", t):
        return 0
    f = lambda x: sum(int(h or 0) * 60 + int(m or 0) for h, m in re.findall(r"(?:(\d+)時間)?(?:(\d+)分)?", x))
    bus = sum(f(x) for x in re.findall("バスで約[0-9時間分]+", t))
    return f(t) + max(0, bus - 30) + (120 if "乗りついで" in t else 0) + (40 if re.search("1日[1-4]本", t) else 0)


def yoru_e(k, v):
    """冬の夜の場面に付ける丸い絵（_tools/yoru.py）。場面のことばに合うもの。湯の話は、月の下の露天風呂"""
    t = "".join(v[0]) + v[1]
    for c, w in (("danro", "暖炉"), ("irori", "囲炉裏"), ("yama-hoshi", "星が満ちる|満天の星|雪と星|星をながめる|雪の降る音"), ("suna-akari", "砂浜が灯り"), ("akari", "灯りの|灯りがともる|夜の灯り|桜いろの灯り|湖の水の、"), ("umi-tsuki", "砂浜|砂むし"), ("yuya", "楓の湯|共同浴場|総湯|外湯|大湯|公衆浴場|駅のそばで、もう一湯"), ("machi-tsuki", "散歩|射的|光のトンネル|石段街|夢の中")):
        if re.search(w, t):
            return c
    return "yu-tsuki"


def fuyu_tsuki(d, k):
    """冬の夜の場面が出る月。期間の決まった催しは、その月だけ"""
    v = d["yofuyu"].get(k)
    if not v:
        return set()
    return {m for m in (12, 1, 2) if len(v) < 4 or any(v[3][0][:7] <= f"{y}-{m:02d}" <= v[3][1][:7] for y in range(int(v[3][0][:4]), int(v[3][1][:4]) + 1))}


def yoru_tsuki(d, t, k):
    """診断の1泊で、夜の場面が出る月。一年中なら [1]（冬の夜だけなら 12〜2月を足す）"""
    y = t[k].get("yoru")
    ari = bool(y) and (y.get("lab") or "日が暮れたら") in ("日が暮れたら", "湯上がりに")
    m = d["kisetsu"]["yoru"].get(k) if ari else []
    if ari and m is None:
        return [1]
    return sorted(set(m or []) | fuyu_tsuki(d, k)) or [0]


def chi(yz, d):
    """診断の結果に出す温泉地。当てはまるタイプは、一覧の泉質欄とページの泉質の記載の両方で決める"""
    import senshitsu
    items = json.loads(yz.read("_tools/senshitsu.json"))["items"]
    _, per_page = senshitsu.classify(yz, items)
    cards = json.loads(yz.read("_tools/cards.json"))
    tabi_ = json.loads(yz.read("_tools/tabi.json"))
    out, errs = [], []
    for en in yz.onsen_entries():
        slug = en["url"][6:-5]
        if slug in d["chi_nashi"]:
            continue
        c = d["chi"].get(slug)
        if not c:
            errs.append(f"{en['url']}: _tools/shindan.json の chi に、過ごし方（k）と一言（t）を足す")
            continue
        sen = {it["slug"] for it in per_page.get(en["url"], [])}
        alk = re.search("アルカリ性単純(高?温泉|泉)|アルカリ性・低張性", senshitsu.onsen_cell(yz, en["url"]))
        hit = [t for t in d["types"] if t["sen"] in sen and (t["key"] != "alkali" or alk)]
        # 泉質欄に名前がある泉質を優先する。1つも無いときだけ、ページの記載で決める
        main = [t["key"] for t in hit if t["sense"].replace("アルカリ性", "") in en["type"] or t["key"] in c.get("mo", [])]
        s = main or [t["key"] for t in hit]
        if not s:
            errs.append(f"{en['url']}: 当てはまる泉質タイプがない")
        # h: その温泉地で主な泉質。診断は、答えに合う泉質が主な所を先に出す（少しある所は、合う主な所が無いときだけ）
        na = {t["key"]: t["sense"].replace("アルカリ性", "") for t in d["types"]}
        f = cards.get(slug, {}).get("formal", "")
        ichi = next((x for x in en["type"].split("・") if any(x.startswith(na[k]) for k in s)), "")
        h = [k for k in s if (f.startswith("アルカリ性") if k == "alkali" else (ichi and ichi.startswith(na[k])) or f.startswith("含" + na[k][:4]) or (k == "iron" and f.startswith("含鉄")))] or s
        out.append({"h": h if h != s else [], "n": en["name"], "u": en["url"], "p": en["pref"], "k": c["k"], "c": c.get("c", ""), "s": s, "t": c["t"], "m": len(en["type"].split("・")) > 2 or "他" in en["type"], "y": d["fuyu"].get(slug, []), "z": 1 if slug in d["nuru"] else 0, "e": aji_tsuki(d, slug), "yo": yoru_tsuki(d, tabi_, slug), "j": raku(yz, d, slug, en["pref"])})
    for t in d["types"]:
        if {x["k"] for x in out if t["key"] in x["s"]} != {"a", "b"}:
            errs.append(f"{t['key']}: 観光も楽しむ所（a）と静かに過ごす所（b）が両方そろっていない")
        errs += [f"{t['key']}: 代表の {p['n']} が chi で当てはまらない" for p in t["places"] if not any(x["u"] == p["u"] and t["key"] in x["s"] for x in out)]
    assert not errs, errs
    return out


def ichinichi(yz, d):
    """結果のカードに出す、その温泉地の一日。文は tabi.json の見出しのまま。時期が決まっている行には月を付ける"""
    t = json.loads(yz.read("_tools/tabi.json"))
    ki, out, errs = d["kisetsu"], {}, []
    for q in ("tsuku", "aruku", "yoru"):
        errs += [f"shindan.json の kisetsu.{q} に、知らない温泉地 {k}" for k in ki[q] if k not in t]
    errs += [f"shindan.json の fuyu に、知らない温泉地 {k}" for k in d["fuyu"] if k not in t and k != "_note"]
    if errs:
        raise SystemExit("\n".join(errs))
    toku = json.loads(yz.read("_tools/iki.json"))
    for k, v in t.items():
        if k == "_note":
            continue
        gyou = [("tsuku", v["tsuku"]["lab"], v["tsuku"]["midashi"]), ("aruku", "歩いたら", v["aruku"])]
        h = (v.get("kei") or {}).get("h")
        if h:   # 丸窓の下の一言は、それだけで意味の分かる文。見出しだけの行のかわりに出す
            KANA = r"かっぱ|うさぎ|こけし|はさみ|りんご|せんべい|ほうとう|おしどり|まんじゅう|お団子|にごり|にごる|かくし湯|湯の沼|川がそのまま|フライパン|樽|猿|狐|鶴|鹿|露天風呂|桜|星|こたつ|大きな滝|大滝|豚さがり|力餅|もち|餅|温泉卵|弁当|駅弁|花火|窯|滝"
            go = lambda t: (set(re.findall(r"[一-龠々]{2,}|[ァ-ヶー]{2,}", t)) | set(re.findall(KANA, t))) - {"温泉", "名物"}
            onaji = lambda a, b: any(w in b for w in go(a)) or any(w in a for w in go(b))   # 同じ話か
            aji, ichigen, aruku, yoru = v.get("aji") or {}, d["chi"].get(k, {}).get("t", ""), "".join(v["aruku"]), "".join((v.get("yoru") or {}).get("midashi") or [])
            if not onaji(h, ichigen):
                gyou[0] = ("hanashi", "この町の話", [c for c in re.findall(r"[^、。]+[、。]?", h)])
            elif aji and k not in ("myoken", "awara") and not onaji(aji["n"], ichigen + yoru):   # 上の一言と同じ話はくり返さず、この町の味を出す
                gyou[0] = ("hanashi", "この町の味", [aji["n"]])
            if onaji("".join(gyou[0][2]), aruku) or onaji(ichigen, aruku):   # 同じ話なら、くり返さない
                gyou.pop(1)
        if v.get("yoru"):
            gyou.append(("yoru", v["yoru"].get("lab") or "日が暮れたら", v["yoru"]["midashi"]))
        mg = iki.michi_gyo(toku.get(k, {}))
        if mg:
            gyou.append(("michi", mg[0], [mg[1], mg[2]]))
        if v.get("mae"):   # 知らずに行くと困ること（混浴など）。月に関わらず出す
            gyou.append(("mae", "行く前に", v["mae"]))
        out[k] = [[lab, m] + ([ki[q][k]] if k in ki.get(q, {}) else []) for q, lab, m in gyou if ki.get(q, {}).get(k) != []]
    for k in list(d["taberu"]) + list(d["fuyuaji"]) + list(d["iki"]):
        assert k in t, f"shindan.json の taberu・fuyuaji・iki に、知らない温泉地 {k}"
        if k in d["fuyuaji"]:
            assert d["fuyuaji"][k][0] in re.sub("<[^>]*>", "", yz.read(f"onsen-{k}.html")), f"{k}: ページに「{d['fuyuaji'][k][0]}」が無い"
        elif k in d["taberu"]:
            assert t[k].get("aji"), f"{k}: tabi.json に aji が無い"
    # 冬の夜の場面。根拠の文がページに無ければ止まる（URL のときは、出典欄に同じURLがあること）
    import html as _h
    yf = {k: v for k, v in d["yofuyu"].items() if k != "_note"}
    for k, (mi, bun, moto, *itsu) in yf.items():
        s = yz.read(f"onsen-{k}.html")
        nz = lambda x: re.sub(r"\s", "", _h.unescape(re.sub("<[^>]*>", "", x)))
        assert (moto in s) if moto.startswith("http") else (nz(moto) in nz(s)), f"shindan.json の yofuyu.{k}: 根拠「{moto}」がページに無い"
        assert 1 < len(mi) < 4 and len("".join(mi)) <= 18 and len(bun) <= 90, f"yofuyu.{k}: 長すぎる"
    import aji
    # 扉の一言と同じ話でも、診断の結果には「歩いたら」を出す町（扉で気になったものに、どこで会えるかを言うため。2026-12-29）
    out["_aruku"] = {k: v for k, v in d["aruku_dasu"].items() if k != "_note"}
    out["_ajitsuki"] = {k: v for k, v in d["ajitsuki"].items() if k != "_note"}
    out["_kotoba"] = {k: v[:2] for k, v in d["kotoba_kisetsu"].items() if k != "_note"}
    assert all(k in t for q in ("_aruku", "_ajitsuki", "_kotoba") for k in out[q])
    moto = "".join(yz.read(f"_tools/{q}.json") for q in ("tabi", "sugoshi", "quiz"))
    for k, v in d["kotoba_kisetsu"].items():
        assert k == "_note" or v[2] in moto, f"shindan.json の kotoba_kisetsu {k}: 根拠の文が、元のデータに無い"
    out["_f"] = [x[8:-4] for x in sorted(os.listdir(os.path.join(yz.ROOT, "img/kei"))) if x.startswith("f-onsen-")]   # 冬の丸い絵がある町
    out["_aji"] = {k: v for k, v in aji.AJI.items() if v}   # 2回目のトップで、町の味の話には、その食べものの絵を出す
    out["_yofuyu"] = {k: [v[0], re.sub(r"(夜の)<wbr[^>]*>(\d+時)|(?<!>)(夜の\d+時)", lambda m: f'<span class="nwx">{m[1] or ""}{m[2] or m[3]}</span>', yz.kire(v[1])), yoru_e(k, v)] + v[3:] for k, v in yf.items()}
    ma = {k: v for k, v in d["matsu"].items() if k != "_note"}
    for k, (a, b, na, moto) in ma.items():
        s = re.sub(r"\s", "", _h.unescape(re.sub("<[^>]*>", "", yz.read(f"onsen-{k}.html") + json.dumps(t[k], ensure_ascii=False))))   # 見どころの文は組み立ての途中では外れているので、元の tabi.json も見る
        g = lambda x: "{}月{}日".format(*map(int, x.split("-")[1:]))
        assert moto in s and moto == f"{g(a)}から{g(b)}まで" and na.strip("「」") in s, f"shindan.json の matsu.{k}: ページと合わない"
    out["_matsu"] = {k: v[:3] for k, v in ma.items()}
    out["_fuyuaji"], out["_iki"] = d["fuyuaji"], d["iki"]   # js/ippaku.js が読む
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"


def maru_e(yz, u):
    """温泉地の丸い絵。町のもの1つを、どの温泉地も同じ描き方で（_tools/mono.py・mono2.py）"""
    f = f"img/kei/s-{u[:-5]}.svg"
    return f'<img src="../{f}" alt="" width="84" height="84" loading="lazy" decoding="async">'


def yu_e(yz, u, iro):
    """湯の色で選ぶ記事の丸い絵。町のものの下のほうに、その色の湯を張る（絵は少し上へずらす。css の .yu-e img）"""
    f = f"img/kei/s-{u[:-5]}.svg"
    return f'<span class="yu-e {iro}"><img src="../{f}" alt="" width="96" height="96" loading="lazy" decoding="async"></span>'


def js_chi(rows):
    return "// 診断の結果に出す温泉地。n 名前 u ページ p 都道府県 k 過ごし方 c 湯の色 s 当てはまる泉質 t 一言 m 泉質が3つ以上 y 冬に行きにくい月 z ぬるい湯が中心（12〜2月は先頭に出さない） e 食事になる名物が食べられる月（1 は一年中） yo 夜の場面が出る月（1 だけは一年中、0 は無し） j 東京から着くまでの楽さ（小さいほど楽） h 主な泉質（書いていなければ s と同じ）\nconst CHI=[\n" + "\n".join(
        "  " + json.dumps({k: v for k, v in r.items() if v}, ensure_ascii=False, separators=(",", ":")) + "," for r in rows) + "\n];\n"


def ichiran(yz, rows):
    """温泉地一覧の紹介文（copy）を、shindan.json の文にそろえる。片方だけ古い文が残らないように"""
    f = "onsen-list.html"
    s = s0 = yz.read(f)
    for r in rows:
        assert "'" not in r["t"], r["u"]
        s = re.sub(rf"(url:'{re.escape(r['u'])}'[^}}]*?copy:')[^']*(')", lambda m: m[1] + r["t"] + m[2], s, count=1)
    if s != s0:
        yz.write(f, s)


def gyo(yz, t):
    """一言が2文なら、文ごとに行を分ける"""
    return "<br>".join(yz.kire(x + "。") for x in t.split("。") if x)


# 同じ形の行が続く記事で、ところどころ扉の線画を大きく見せる町（2026-12-29。長い一覧の息つぎ）
OOKII, OO_L = ("sukayu", "takayu", "shirahama", "kakeyu"), ' class="oo"'


def nigori(yz, rows):
    """「温泉が白くなる理由」に、診断で「白くにごっている」に当たる温泉地を並べる"""
    f, a, b = "articles/hakudaku-riyu.html", "<!--yz:nigori-->", "<!--/yz:nigori-->"
    s = yz.read(f)
    li = "".join(f'<li>{maru_e(yz, r["u"])}<a href="../{e(r["u"])}">{e(r["n"])}</a><small>{e(r["p"])}</small><p>{gyo(yz, r["t"])}</p></li>' for r in rows if r["c"] == "milky")
    yz.write(f, s[:s.index(a) + len(a)] + f'<ul class="nigori">{li}</ul>' + s[s.index(b):])
    # 読みものの中の <!--yz:yuku キー キー-->…<!--/yz:yuku--> に、その温泉地の丸い絵と一言を並べる
    by, z = {r["u"][6:-5]: r for r in rows}, 0
    for f in sorted(os.listdir(os.path.join(yz.ROOT, "articles"))):
        s = yz.read("articles/" + f) if f.endswith(".html") else ""
        # /shiro・/tetsu などが付いた組は、丸い絵にその色の湯を張る
        t = re.sub(r"(<!--yz:yuku ([a-z0-9 -]+?)(?: /([a-z]+))?-->).*?(<!--/yz:yuku-->)", lambda m: m[1] + f'<ul class="nigori{" yu" if m[3] else ""}">' + "".join(
            f'<li{OO_L if m[3] and k in OOKII else ""}>{yz.oo_e(k, "../") if m[3] and k in OOKII else yu_e(yz, by[k]["u"], m[3]) if m[3] else maru_e(yz, by[k]["u"])}<a href="../{e(by[k]["u"])}">{e(by[k]["n"])}</a><small>{e(by[k]["p"])}</small><p>{gyo(yz, by[k]["t"])}</p></li>' for k in m[2].split()) + "</ul>" + m[4], s, flags=re.S)
        if "<!--yz:densha " in t:   # 「東京から2時間」の記事。乗る駅・おりる駅・時間は iki.json から写す
            iki, saki = json.loads(yz.read("_tools/iki.json")), json.loads(yz.read("_tools/densha.json"))

            def gyou(k):
                a, b, m = iki[k]["tokyo"]
                for x in re.findall(r"\d+(?:時間(?:\d+分)?|分|本)", saki[k]):
                    assert x in iki[k]["densha"], f"densha.json の {k}: 「{x}」が iki.json の行き方に無い"
                # 60分をこえる時間は、書き方をそろえる（75分 → 1時間15分）
                m = re.sub(r"(?<![時間\d])(\d{2,3})分", lambda q: q[0] if int(q[1]) < 60 else f"{int(q[1]) // 60}時間" + (f"{int(q[1]) % 60}分" if int(q[1]) % 60 else ""), m)
                OO, oo = ' class="oo"', k in ("hakone", "ikaho", "nozawa", "okukinu")   # 同じ形の行が続くので、ところどころ、扉の線画を大きく見せる
                return (f'<li{OO if oo else ""}>{yz.oo_e(k, "../") if oo else maru_e(yz, by[k]["u"])}<a href="../{e(by[k]["u"])}">{e(by[k]["n"])}</a><small>{e(by[k]["p"])}</small>'
                        f'<p class="dn-t"><small class="dn-eki">{e(a.removesuffix("駅"))}から{e(b)}まで</small><b>{e(m)}</b></p><p>{gyo(yz, saki["_hito"].get(k) or [x for x in by[k]["t"].split("。") if x][-1])}</p><p class="dn-t dn-h">{yz.kire(saki[k])}</p></li>')
            t = re.sub(r"(<!--yz:densha ([a-z -]+)-->).*?(<!--/yz:densha-->)", lambda m: m[1] + '<ul class="nigori dn">' + "".join(map(gyou, m[2].split())) + "</ul>" + m[3], t, flags=re.S)
        import atsume
        atsu = {it["key"]: it for it in atsume.load(yz)}
        for K in [x for x in ("fuyu", "hitori", *atsu) if f"<!--yz:{x} " in t]:   # 「冬に行きたい温泉」「ひとりで行きたい温泉」の記事。行の中身は fuyu.json・hitori.json、行き方は iki.json から写す
            import iki as ikikata
            tabi, sugo = json.loads(yz.read("_tools/tabi.json")), json.loads(yz.read("_tools/sugoshi.json"))["tochi"]
            fu, ik = {k: v for s_ in atsu[K]["sections"] for k, v in s_["gyou"].items()} if K in atsu else json.loads(yz.read(f"_tools/{K}.json")), json.loads(yz.read("_tools/iki.json"))
            types = {o["url"][6:-5]: o["type"] for o in yz.onsen_entries()}

            def fuyu(k):
                v, hon = fu[k], re.sub(r"<[^>]+>", "", yz.read(f"onsen-{k}.html")) + json.dumps([tabi.get(k), sugo.get(k)], ensure_ascii=False)
                for x in [] if K != "fuyu" else re.findall(r"\d[\d,]*(?:月(?:\d+日)?|日|分|時半|個|本)?", v["i"] + v["t"]):
                    assert x in hon, f"fuyu.json の {k}: 「{x}」がページに無い"
                g = ikikata.michi_gyo(ik[k])
                g = [] if g and "県まで" in "".join(g) else g   # 「山口県まで」では着く所がわからないので、駅からの1行にする
                to = "#" + atsu[K]["to"] if atsu.get(K, {}).get("to") else ""   # 町のページの、その話の欄へ飛ばす
                e_ = maru_e(yz, by[k]["u"])
                if v.get("e"):   # 町の名物の絵が、記事の話と合わないとき（花火の話に、樽の絵など）
                    e_ = e_.replace(f"/s-onsen-{k}.svg", f"/{v['e']}.svg")
                if K == "fuyu" and os.path.exists(os.path.join(yz.ROOT, f"img/kei/f-onsen-{k}.svg")):   # 冬の景色のものを描いた丸
                    e_ = e_.replace("/s-onsen-", "/f-onsen-")
                if K == "fuyu" and k in ("sounkyo", "zao"):
                    e_ = yz.oo_e(k, "../")
                return (f'<li{OO_L if K == "fuyu" and k in ("sounkyo", "zao") else ""}>{e_}<a href="../{e(by[k]["u"])}{to}">{e(by[k]["n"])}</a><small>{e(by[k]["p"])}</small>'
                        f'<p class="dn-t"><span>{yz.kire(v["t"].rstrip("。") + "。")}</span></p><p class="{"fu-hi" if K == "fuyu" else "fu-iki"}">{yz.kire(v["i"])}</p>'
                        + (f'<p class="fu-iki">{yz.kire(v["y"])}</p>' if v.get("y") else "") +
                        f'<p class="fu-iki">{yz.kire("".join(g)) if g else yz.kire(ik[k]["saki"])}</p>'
                        + (f'<p class="fu-iki">{yz.kire(ik[k]["saki"])}</p>' if g and re.search("(?:駅|空港)まで、$", g[1]) and re.match(r"[^、]{0,8}(?:駅前?|空港)から", ik[k]["saki"]) else "")
                        + (f'<p class="fu-iki">{yz.kire(v["m"])}</p>' if v.get("m") else "") + "</li>").replace(yz.kire("長崎駅から諫早駅まで約30分、駅からバス約80分"), yz.kire("長崎駅から諫早駅まで、約30分") + '</p><p class="fu-iki">' + yz.kire("諫早駅から、バスで約80分"))
            t = re.sub(rf"(<!--yz:{K} ([a-z -]+)-->).*?(<!--/yz:{K}-->)", lambda m: m[1] + '<ul class="nigori dn">' + "".join(map(fuyu, m[2].split())) + "</ul>" + m[3], t, flags=re.S)
        # 温泉地を並べて選ぶ記事には、並びを機械にも伝える（ItemList）
        kagi = "|".join(["densha", "fuyu", "hitori", *atsu])
        if re.search(rf"<!--yz:(?:{kagi}) |<!--yz:yuku [a-z0-9 -]+ /", t):
            ks = [k for m in re.finditer(rf"<!--yz:(?:{kagi}|yuku) ([a-z0-9 -]+?)(?: /[a-z]+)?-->", t) for k in m[1].split()]
            ld = {"@context": "https://schema.org", "@type": "ItemList", "numberOfItems": len(ks), "itemListElement": [
                {"@type": "ListItem", "position": i, "name": by[k]["n"], "url": yz.BASE_URL + by[k]["u"]} for i, k in enumerate(ks, 1)]}
            t = re.sub(r"<!--yz:narabi-->.*?<!--/yz:narabi-->\n", "", t, flags=re.S)
            t = t.replace("</head>", '<!--yz:narabi--><script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script><!--/yz:narabi-->\n</head>", 1)
        if t != s:
            yz.write("articles/" + f, t)


def js(types):
    q = lambda s: "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"
    rows = []
    for t in types:
        places = ",".join("{n:%s,u:%s}" % (q(p["n"]), q(p["u"])) for p in t["places"])
        rows.append(f"  {t['key']}:{{name:{q(t['name'])},ore:{q(t.get('card_name', t['name']))},sense:{q(t['sense'])},copy:{q(t['copy'])},why:{q(t['why'])},"
                    f"places:[{places}],sen:{q(t['sen'])},img:{q(t['img'])}}},")
    return "const TYPES={\n" + "\n".join(rows) + "\n};\n"


def page(yz, t, types, tpl, refs, sen_names):
    hito = json.loads(yz.read("_tools/shindan.json"))["chi"]
    prefs = {o["url"]: o["pref"] for o in yz.onsen_entries()}
    rep = {
        "title": e(f"「{t['name']}」に合う温泉は？ {t['sense']}タイプ｜温泉泉質診断 | ゆずかん"),
        "og_title": e(f"温泉泉質診断の結果は「{t['name']}」（{t['sense']}タイプ）でした"),
        "desc": e(f"{t['copy']} そんなあなたに合いそうなのは、{'、'.join(p['n'] for p in t['places'])}。5つの質問に答えるだけの温泉泉質診断です。友だちや家族は、どのタイプでしょう。"),
        "key": t["key"], "name": e(t["name"]), "name_ori": e(t["name"]).replace("系", "系<wbr>").replace("好きな", "好きな<wbr>").replace("わかる、", "わかる、<wbr>"), "sense": e(t["sense"]), "copy": "".join(f"<span>{e(x)}</span>" for x in re.findall("[^、。]+[、。]?", t["copy"])), "why": e(t["why"]),
        "sen": t["sen"], "sen_name": e(sen_names[t["sen"]]),
        "places": "".join(f'<li>{maru_e(yz, p["u"])}<a href="../{e(p["u"])}">{e(p["n"])}</a><small>{e(prefs[p["u"]])}</small><p>{yz.kire(hito[p["u"][6:-5]]["t"])}</p></li>' for p in t["places"]),
        "others": "".join(f'<a href="{o["key"]}.html">{e(o["name"])}<small>{e(o["sense"])}</small></a>' for o in types if o["key"] != t["key"]),
        "refs": "\n".join(f'      <li><a href="{e(u)}" target="_blank" rel="noopener">{e(x)}</a></li>' for x, u in refs),
        "header": yomimono.header("../", "../articles/"), "footer": yomimono.footer("../", "../articles/"),
    }
    out = tpl
    for k, v in rep.items():
        out = out.replace("{{" + k + "}}", v)
    assert "{{" not in out, "テンプレートに埋め残しがある"
    return out


def check(yz, types):
    errs = []
    blob = json.dumps([types, json.loads(yz.read("_tools/shindan.json"))["chi"]], ensure_ascii=False)
    errs += [f"断定的な効能表現: {w}" for w in yz.BANNED if w in blob]
    errs += [f"病名がある: {w}" for w in yz.DISEASE if w in blob]
    if yz.EMOJI.search(blob):
        errs.append("絵文字がある")
    import senshitsu
    items = json.loads(yz.read("_tools/senshitsu.json"))["items"]
    _, per_page = senshitsu.classify(yz, items)
    ents = {en["url"]: en for en in yz.onsen_entries()}
    for t in types:
        for p in t["places"]:
            if not os.path.exists(os.path.join(yz.ROOT, p["u"])):
                errs.append(f"{t['key']}: リンク先がない {p['u']}")
                continue
            # おすすめは、ページの泉質の記載で裏づけられる温泉地だけにする
            if not any(it["slug"] == t["sen"] for it in per_page.get(p["u"], [])):
                errs.append(f"{t['key']}: {p['n']} は {t['sen']} に分類されていない（ページの泉質の記載と合わない）")
            if t["sense"].startswith("アルカリ性"):
                text = ents[p["u"]]["type"] + " " + senshitsu.onsen_cell(yz, p["u"])
                if "アルカリ性" not in text:
                    errs.append(f"{t['key']}: {p['n']} のページに「アルカリ性」の記載がない")
        if not os.path.exists(os.path.join(yz.ROOT, "articles", t["sen"] + ".html")):
            errs.append(f"{t['key']}: 泉質の解説がない {t['sen']}")
    return errs


def build(yz):
    import senshitsu
    types = load(yz)
    errs = check(yz, types)
    assert not errs, errs
    s = yz.read("index.html")
    a, b = "/*yz:types*/\n", "/*/yz:types*/"
    i, j = s.index(a) + len(a), s.index(b)
    senshitsu.put(yz, "index.html", s[:i] + js(types) + js_chi(chi(yz, json.loads(yz.read("_tools/shindan.json")))) + s[j:])
    # トップの「今週末、行くなら」に、東京などからの時間を添える（行き方のデータと同じ数字）
    ik = json.loads(yz.read("_tools/iki.json"))
    top = re.sub(r'<small class="kj">.*?</small>', "", yz.read("index.html"))
    ken = {en["url"]: en["pref"] for en in yz.onsen_entries()}
    def jikan(m):
        g = iki.michi_gyo(ik.get(m[1], {}))
        sk = ik.get(m[1], {}).get("saki", "")   # 駅から先。上の行の駅から続く時だけ。上の行が無い町は、これだけを出す
        eki = re.sub(r"<[^>]+>", "", "".join(g)) if g else ""
        sk = sk if not g or sk.startswith("駅から") or (re.match(r"[^、]*?駅", sk) and re.match(r"[^、]*?駅", sk)[0] in eki) else ""
        nw = "<wbr>".join(f'<span class="nw">{x}</span>' for x in re.findall(r"[^、]+、?", sk))
        m = [re.sub(r"(?:<small class=\"kp\">[^<]*</small>)?</b>(?:<small class=\"kp\">[^<]*</small>)?", f'<small class="kp">{ken["onsen-" + m[1] + ".html"]}</small></b>', m[0], count=1)]
        return m[0][:-len("</a></li>")] + (f'<small class="kj"><span class="nw">{g[0]}{g[1]}</span><wbr><span class="nw">{g[2]}</span></small>' if g else "") + (f'<small class="kj">{nw}</small>' if nw else "") + "</a></li>"
    i, j = top.index('<div class="kisetsu"'), top.index("</div>\n  </div>", top.index('<div class="kisetsu"'))
    top = top[:i] + re.sub(r'<a href="onsen-([a-z-]+)\.html">(?:(?!</a>).)*</a></li>', jikan, top[i:j], flags=re.S) + top[j:]
    yz.write("index.html", top)
    senshitsu.put(yz, "js/ichinichi.json", ichinichi(yz, json.loads(yz.read("_tools/shindan.json"))))
    rows = chi(yz, json.loads(yz.read("_tools/shindan.json")))
    ichiran(yz, rows)
    nigori(yz, rows)
    sen = json.loads(yz.read("_tools/senshitsu.json"))
    sen_names = {it["slug"]: it["name"] for it in sen["items"]}
    tpl = yz.read("_tools/shindan_template.html")
    os.makedirs(os.path.join(yz.ROOT, "shindan"), exist_ok=True)
    for t in types:
        senshitsu.put(yz, f"shindan/{t['key']}.html", page(yz, t, types, tpl, sen["refs"], sen_names))
    return len(types)
