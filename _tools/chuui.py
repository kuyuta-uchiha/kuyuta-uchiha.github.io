"""町を並べた記事に「混浴の湯がある所」「冬のあいだ休む所」を1行ずつ出す。yz.py の build から呼ばれる。

2026-12-29、町だけを並べて混浴や冬の休みに触れていない記事が11本あった。手で書くと漏れるので、
混浴は温泉地ページの本文に「混浴」とあるかどうかで決める。記事の中でもう町の名前を挙げて書いてあれば、その町は出さない。
"""
import html
import re

# 宿そのものが、冬のあいだ休む所（それぞれの温泉地ページに、時期と出典がある）
FUYU = ("tamagawa", "sukawa", "namerikawa", "nakabusa")
ICHIBU = {"amihara"}   # 冬に休むのは、一部の湯だけ
TOKI = {"kusatsu"}   # 混浴は、週に1度の決まった時間だけ（西の河原露天風呂の金曜の夜）。町のページの質問に書いてあるので、記事の一言には出さない
A, B = "<!--yz:chuui-->", "<!--/yz:chuui-->"


def moji(s):
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(script|style)\b.*?</\1>", "", s, flags=re.S))))


def build(yz):
    na, konyoku = {}, set()
    for en in yz.onsen_entries():
        k, t = en["url"][6:-5], moji(yz.read(en["url"]))
        na[k] = en["name"]
        if "混浴" in t and k not in TOKI:
            konyoku.add(k)
        assert k in FUYU or k in ICHIBU or not re.search(r"冬は(?:お休み|休業|宿がお休み|休みです)", t), f"{k}: 冬に休むとあるのに、chuui.py の FUYU に無い"
    assert all(re.search("休業|休み|閉ま", moji(yz.read(f"onsen-{k}.html"))) for k in FUYU)
    n = 0
    for p in yz.pages():
        if not p.startswith("articles/") or p == "articles/index.html":
            continue
        s0 = yz.read(p)
        s = re.sub(re.escape(A) + ".*?" + re.escape(B) + r"\n?", "", s0, flags=re.S)
        a, z = s.find("<main"), s.find("</main>")
        naka = s[a:z] if a >= 0 else ""
        if naka and "冬は、お休みの湯" not in moji(naka):   # 冬の記事は、休む所の節を手で書いてある
            # 町の1行（li）か、1つの段落の中に、町の名前と「混浴」がそろっていれば、もう書いてある
            hen = [moji(x) for x in re.findall(r"<li\b.*?</li>|<p\b.*?</p>", naka, re.S) + re.findall(r"<p\b.*?</p>", naka, re.S)]
            mijika = lambda k: re.sub(r"温泉郷?$", "", na[k])
            nai = lambda k, w: not any(mijika(k) in x and re.search(w, x) for x in hen)
            link = lambda L: "、".join(f'<a href="../onsen-{k}.html">{na[k]}</a>' for k in L)
            mita, ireru = set(), []
            for m in re.finditer(r"<section\b.*?</section>", naka, re.S):   # 町が並んでいる節の終わりに、その節の町のぶんを出す
                ks = [k for k in dict.fromkeys(re.findall(r'href="\.\./onsen-([a-z0-9]+)\.html', m[0])) if k in na and k not in mita]
                if len(ks) < 2:
                    continue
                mita |= set(ks)
                ko = [k for k in ks if k in konyoku and nai(k, "混浴")]
                fu = [k for k in ks if k in FUYU and nai(k, "冬[^。]*(?:休|閉)")]
                h = (f'<p class="art-small">{link(ko)}には、{"貸切とは別に、" if "kashikiri" in p else ""}混浴の湯{"も" if "kashikiri" in p else "が"}あります。時間や着るものの決まりは、{"それぞれ" if len(ko) > 1 else "町"}のページで確かめられます。</p>' if ko else "") + (
                    f'<p class="art-small">{link(fu)}は、冬のあいだ休みます。</p>' if fu else "")
                if h:
                    ireru.append((a + m.end() - len("</section>"), h))
            for j, h in reversed(ireru):
                s = s[:j] + A + h + B + "\n" + s[j:]
            n += bool(ireru)
        if s != s0:
            yz.write(p, s)
    return n
