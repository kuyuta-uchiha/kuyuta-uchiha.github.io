#!/usr/bin/env python3
"""ゆずかんの点検（表現と事実を1本で、毎回全ページ）。2026-12-26

  python3 _tools/tenken.py 置き場所            毎回全ページを見る。出典は、前に開いてから7日たっていれば全部開く
  python3 _tools/tenken.py 置き場所 --net      出典も必ず開く
  python3 _tools/tenken.py 置き場所 --no-net   出典は開かない

置き場所に kekka.md（読む用）と joutai.json（次に見くらべる用）を書く。毎日0時すぎに .github/workflows/tenken.yml が動かし、
結果を枝 tenken に置く。それを Claude の定期実行「ゆずかんの点検」が読んで、LINE で知らせる。

機械で分かることだけをここで調べる（AI は使わない）。人か AI は kekka.md だけを読めばよい。
前回の joutai.json が置き場所にあれば、前回から変わった文と、出典から消えた数字だけを出す。ページは書きかえない。
"""
import concurrent.futures as cf
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yz  # noqa: E402

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
# 言いすぎかもしれない言葉。引っかかった文は「だめ」ではなく「読んで決める」文
IISUGI = re.compile(r"治[るすりっ]|完治|効[くきい]|効果|効能|改善|予防|解消|殺菌|血行|血流|代謝|免疫|美肌|美白|若返|デトックス|"
                    r"絶対|完全に|必ず|誰でも|安全です|日本一|世界一|日本唯一|世界唯一|日本最古|日本初|東洋一|"
                    r"入浴してください|入らないでください|飲んでください|妊[娠婦]|乳幼児")
HIMITSU = re.compile(r"gh[pousr]_\w{20,}|ya29\.[\w-]{20,}|github_pat_\w{20,}|AIza[\w-]{30,}|sk-[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY")
KOTOWARI = (401, 403, 429)
# 安全の見回りで使う決まり。ここに無いものが見つかったら知らせる。わざと足したときは、ここにも足す
SOTO = {"script": {"www.googletagmanager.com", "pagead2.googlesyndication.com"}, "link": {"fonts.googleapis.com", "fonts.gstatic.com", "yuzukan.net"},
        "form": {"formspree.io"}, "iframe": {"www.youtube-nocookie.com", "www.youtube.com"}, "object": set(), "embed": set()}
KAKU = {"yuzukan", "github-actions[bot]"}                      # master を更新してよい名前
PAGES = {f"185.199.{n}.153" for n in (108, 109, 110, 111)}     # GitHub Pages の番地
NOTTORI = re.compile(r"オンラインカジノ|オンカジ|ブックメーカー|入金不要ボーナス|slot\s?gacor|judi\s?online|situs\s?slot", re.I)
GENGO = [("令和", 2019), ("平成", 1989), ("昭和", 1926), ("大正", 1912), ("明治", 1868)]


def honbun(s):
    """読まれる文だけを取り出す（共通の頭・足・目次・参考文献を除く）。"""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<(script|style|header|footer|nav|aside|svg|select)\b[\s\S]*?</\1>", "", s)
    s = re.sub(r'<div class="(?:ref-section|disclaimer-bar)[\s\S]*?</div>', "", s)
    s = re.sub(r'<section[^>]*class="art-refs"[\s\S]*?</section>', "", s)
    s = re.sub(r"<(?:br|/p|/li|/h\d|/tr|/td|/th|/div|/summary|/dd|/dt|/figcaption|/section)[^>]*>", "\n", s)
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def bun(t):
    out = []
    for l in t.split("\n"):
        for x in re.findall(r"[^。]+。?", re.sub(r"\s+", " ", l).strip()):
            x = x.strip()
            if len(x) >= 8 and x not in out:
                out.append(x)
    return out


def norm(t):
    return re.sub(r"(?<=\d),(?=\d{3})", "", unicodedata.normalize("NFKC", t))


def kazu(t):
    """本文から、出典と見くらべる数字を取り出す。"""
    t = re.sub(r"20\d\d年\d+月(?:\d+日)?(?:に?確認|時点|現在)", "", norm(t))   # 確かめた日は出典の数字ではない
    k = set()
    # 2024年より後は見ない（出典の日付や「© 2026」と区別できず、年が変わると一度に全部ゆれる）
    k |= {("年", m) for m in re.findall(r"(?<![\d約])([5-9]\d\d|1\d{3}|20[01]\d|202[0-3])年(?!前|間|以上|ほど|分|の歴史)", t)}
    k |= {("円", m) for m in re.findall(r"(\d{3,6})円", t)}
    k |= {("℃", m) for m in re.findall(r"(\d+(?:\.\d+)?)(?=(?:℃|度)|[〜~]\d+(?:\.\d+)?℃)", t)}
    k |= {("pH", m) for m in re.findall(r"pH\s*(\d+(?:\.\d+)?)", t)}
    k |= {("時刻", f"{int(a)}:{b or '00'}") for a, b in re.findall(r"(?<!\d)([01]?\d|2[0-4])時(?:([0-5]\d)分)?(?!間)", t)}
    return k


def aru(shu, v, t):
    """出典の文 t に、数字 v があるか。"""
    if shu == "時刻":
        h, m = v.split(":")
        p = rf"(?<!\d)0?{h}(?::{m}|時{m}分)" + (rf"|(?<!\d)0?{h}時(?!\d|間)|(?:午後|PM|pm)\s*{int(h) - 12}(?:時|:{m})" if m == "00" or int(h) > 12 else "")
        return bool(re.search(p, t))
    if re.search(rf"(?<![\d.]){re.escape(v)}(?![\d]|\.\d)", t):
        return True
    if shu == "年":
        y = int(v)
        for g, st in GENGO:
            if y >= st and y - st < 65:
                n = y - st + 1
                return bool(re.search(rf"{g}\s*{'(?:元|1)' if n == 1 else n}\s*年?", t))
    return False


_host = {}
_saki = {}
_lock = threading.Lock()


def toru(url):
    """出典を開いて (番号, 文) を返す。同じ相手には同時に2つまで。"""
    h = urllib.parse.urlsplit(url).hostname or ""
    with _lock:
        sem = _host.setdefault(h, threading.Semaphore(2))
    with sem:
        for kai in range(2):
            try:
                u = urllib.parse.quote(html.unescape(url).split("#")[0], safe=":/?&=%+,;@~!$'()*[]")
                r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "ja"}), timeout=20)
                b, ct = r.read(12_000_000), r.headers.get("Content-Type", "")
                _saki[url] = r.geturl()
                break
            except urllib.error.HTTPError as ex:
                if ex.code in (404, 410) or kai:
                    return ex.code, ""
            except Exception as ex:
                if kai:
                    r = getattr(ex, "reason", ex)
                    return ("住所なし" if isinstance(r, socket.gaierror) else type(r).__name__), ""
    if b[:4] == b"%PDF":
        if not shutil.which("pdftotext"):
            return 200, ""
        try:
            t = subprocess.run(["pdftotext", "-q", "-", "-"], input=b, capture_output=True, timeout=60).stdout.decode("utf-8", "ignore")
        except Exception:
            t = ""
        return 200, norm(t)
    m = re.search(r"charset=[\"']?([\w-]+)", ct + b[:3000].decode("ascii", "ignore"), re.I)
    try:
        t = b.decode(m.group(1) if m else "utf-8", "ignore")
    except LookupError:
        t = b.decode("utf-8", "ignore")
    t = re.sub(r"<style\b[\s\S]*?</style>", "", t)
    return 200, norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))


def nottori(u, t):
    """リンク先が、賭けごとの宣伝や、関係のない外国のサイトに変わっていないか。"""
    if len(NOTTORI.findall(t)) >= 2 and not re.search(r"違法|犯罪|依存症", t):
        return "賭けごとの宣伝になっているかもしれない"
    h = [urllib.parse.urlsplit(x).hostname or "" for x in (u, _saki.get(u, u))]
    if h[0].split(".")[-2:] != h[1].split(".")[-2:] and len(t) > 500 and not re.search(r"[ぁ-んァ-ヶ]", t):
        return f"日本語の無い別のサイト（{h[1]}）へ飛ぶ"
    return ""


def mimawari(ps):
    """安全の見回り。おかしい所だけを返す。値は書かない。"""
    ng = []
    for p in ps:
        for t, u in re.findall(r'<(script|iframe|form|link|object|embed)\b[^>]*?\s(?:src|href|action|data)="(?:https?:)?//([^/"]+)', yz.read(p)):
            if u not in SOTO[t]:
                ng.append(f"{p}: 知らない外のもの（{t} {u}）を読みこんでいる")
    git = lambda *a: subprocess.run(["git", "-C", yz.ROOT, *a], capture_output=True, text=True)
    for f in git("ls-files", "-z").stdout.split("\0"):
        if re.search(r"\.(env|pem|key|p12)$|credential", f, re.I):
            ng.append(f"{f}: 鍵のようなファイルがある")
        elif re.search(r"\.(js|json|py|yml|css|txt|md|xml|html)$", f):
            try:
                if HIMITSU.search(open(os.path.join(yz.ROOT, f), encoding="utf-8", errors="ignore").read()):
                    ng.append(f"{f}: 秘密の値が混じっている")
            except OSError:
                pass
    if git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        git("fetch", "-q", "--shallow-since=2 days ago", "origin", "master")   # 手元の全部入りの写しでは動かさない
    # 2026-12-28 より前は、いまとちがう名前で更新していたので見ない
    for n in sorted(set(git("log", f"--since={max(int(time.time()) - 172800, 1798383600)}", "--format=%an", "HEAD").stdout.split("\n")) - KAKU - {""}):
        ng.append("知らない名前の人が、サイトを更新している")
        break
    try:
        ip = {x[4][0] for x in socket.getaddrinfo("yuzukan.net", 443, socket.AF_INET)}
        if not ip <= PAGES:
            ng.append("yuzukan.net の行き先が、GitHub ではなくなっている")
        with socket.create_connection(("yuzukan.net", 443), 15) as c, ssl.create_default_context().wrap_socket(c, server_hostname="yuzukan.net") as k:
            hi = (ssl.cert_time_to_seconds(k.getpeercert()["notAfter"]) - time.time()) / 86400
        if hi < 14:
            ng.append(f"証明書が、あと{int(hi)}日で切れる")
    except OSError as ex:
        ng.append(f"yuzukan.net に安全につながらない（{type(ex).__name__}）")
    # 本番のページが、GitHub に置いたものと同じか
    for p in ("index.html", "tabi.html", "privacy.html"):
        for kai in range(3):
            try:
                r = urllib.request.urlopen(urllib.request.Request(f"https://yuzukan.net/{p}?t={int(time.time())}", headers={"User-Agent": UA}), timeout=20).read().decode("utf-8", "ignore")
            except OSError:
                r = None
            if r == yz.read(p):
                break
            time.sleep(20)
        else:
            ng.append(f"{p}: 本番のページが、置いたものとちがう" if r is not None else f"{p}: 本番のページが開けない")
    return ng


TABI = "https://tabi.yuzukan.workers.dev/"


def tabi(mae):
    """みんなで進める旅の受け口（Cloudflare）を見る。札は引かず、読むだけ。(今の数字, 一言, おかしい所) を返す。"""
    def yobu(h):
        try:
            r = urllib.request.urlopen(urllib.request.Request(TABI, headers={"User-Agent": UA, **h}), timeout=15)
            return r.status, str(r.headers) + r.read(5000).decode("utf-8", "ignore")
        except urllib.error.HTTPError as ex:
            return ex.code, str(ex.headers) + ex.read(5000).decode("utf-8", "ignore")
        except Exception as ex:
            return type(ex).__name__, ""
    c, t = yobu({"Origin": "https://yuzukan.net"})
    if c != 200:
        time.sleep(20)
        c, t = yobu({"Origin": "https://yuzukan.net"})
    c2, t2 = yobu({})
    ng = []
    if re.search(r"[\w.+-]+@[\w-]+\.\w+", t + t2):
        ng.append("受け口の返事に、メールアドレスの形がある")   # 値は書かない
    if c2 == 200:
        ng.append("ゆずかん以外からの呼び出しを、断っていない")
    if c != 200:
        return mae, "つながらない", ng + [f"受け口につながらない（{c}）。ページは1人の旅で動いている"]
    try:
        o = json.loads(t.rsplit("\n", 1)[-1])   # 頭の部分にも { があるので、最後の行だけを読む
        ok = set(o) <= set("pwmdngl") | {"gw"} and all(type(v) is int for v in o.values()) and 0 <= o["p"] < 100
    except (ValueError, KeyError):
        ok = False
    if not ok:
        return mae, "数字がおかしい", ng + ["受け口の数字の形が、決めたものとちがう"]
    if len(json.loads(yz.read("_tools/michi.json"))["R"]) != 100:
        ng.append("町の数が、受け口の100とちがう")
    if mae and o["w"] * 100 + o["p"] < mae["w"] * 100 + mae["p"]:
        ng.append("旅が、前の日より戻っている")
    if o["n"] >= 300:
        ng.append("1日の上限の300回まで引かれた。いたずらかもしれない")
    elif o["n"] >= 100 and o["n"] >= 5 * max(1, mae.get("n", 0) if mae else 0):
        ng.append(f"1日に{o['n']}回引かれた。前の日の5倍より多い")
    return o, f"{o['w'] + 1}周め・{o['p'] + 1}か所め・朝6時から{o['n']}回", ng


def main():
    oki = sys.argv[1]
    os.makedirs(oki, exist_ok=True)
    jp = os.path.join(oki, "joutai.json")
    mae = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
    hajime = not mae
    kyou = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    maenet = mae.get("net")
    net = "--no-net" not in sys.argv and ("--net" in sys.argv or not maenet or (kyou - datetime.date.fromisoformat(maenet)).days >= 7)
    ps = [p for p in yz.pages() if p not in yz.NO_INDEX]
    B, K, L, X = {}, {}, {}, {}
    out = {"himitsu": [], "chigai": [], "iisugi": [], "kawatta": [], "kieta": [], "nai": [], "link": []}
    for p in ps:
        s = yz.read(p)
        if HIMITSU.search(s):
            out["himitsu"].append(p)          # 値は書かない
        t = honbun(s)
        B[p], K[p] = bun(t), kazu(t)
        L[p] = list(dict.fromkeys(html.unescape(u) for u in re.findall(r'<li[^>]*>(?:\s*<span[^>]*>[^<]*</span>)?\s*<a[^>]*href="(https?://[^"]+)"', s)
                                  if not re.search(r"a8\.net|yuzukan\.net", u)))
        X[p] = {html.unescape(u) for u in re.findall(r'<a\b[^>]*href="(https?://[^"]+)"', s) if not re.search(r"a8\.net|yuzukan\.net", u)} | set(L[p])
    # ページどうしの食いちがい（温泉地ページの表・一覧・湯ふだ）
    cards = json.loads(yz.read("_tools/cards.json"))
    for e in yz.onsen_entries():
        if e["url"] not in B:
            continue
        td = norm(" ".join(re.findall(r"<td>.*?</td>", yz.read(e["url"]), re.S)))
        c = cards.get(e["url"][6:-5], {})
        for na, v in (("一覧の pH", e.get("ph")), ("一覧の泉温", e.get("temp")), ("湯ふだの pH", c.get("ph")), ("湯ふだの泉温", c.get("temp"))):
            for n in re.findall(r"\d+(?:\.\d+)?", norm(v or "")):
                if not re.search(rf"(?<![\d.]){re.escape(n)}(?!\d|\.\d)", td):
                    out["chigai"].append(f'{e["url"]}: {na}「{v}」の {n} が、ページの表にない')
    # 前回から変わった文と、言いすぎかもしれない文
    H = {p: [hashlib.md5(x.encode()).hexdigest()[:10] for x in B[p]] for p in ps}
    furui = {h for v in mae.get("bun", {}).values() for h in v}
    for p in ps:
        for x, h in zip(B[p], H[p]):
            if h in furui:
                continue
            m = IISUGI.search(x)
            if m:
                out["iisugi"].append(f"{p}: [{m.group(0)}] {x}")
            elif not hajime:
                out["kawatta"].append(f"{p}: {x}")
    # 出典
    link, att, nt = {}, {}, []
    if net:
        us = sorted({u for v in X.values() for u in v})
        with cf.ThreadPoolExecutor(24) as ex:
            R = dict(zip(us, ex.map(toru, us)))
        ml = mae.get("link", {})
        for u, (c, t) in R.items():
            n = 0 if c == 200 else ml.get(u, {}).get("n", 0) + 1
            link[u] = {"c": c, "n": n}
            # ページが無い・住所が無いは直すまで毎回出す。機械を断る返事（403 など）は数だけ。ほかは2回続いたときに1度だけ出す
            if c in (404, 410, "住所なし") or (n == 2 and c not in KOTOWARI):
                out["link"].append(f"{c} {u}（{'、'.join(p for p in ps if u in X[p])}）")
            if t and nottori(u, t):
                nt.append(f"{'、'.join(p for p in ps if u in X[p])}: リンク先が{nottori(u, t)} {u}")
        for p in ps:
            T = " ".join(R[u][1] for u in L[p])
            yomenai = [u for u in L[p] if len(R[u][1]) < 200]
            att[p] = sorted(f"{a}{v}" for a, v in K[p] if aru(a, v, T))
            ma = set(mae.get("kazu", {}).get(p, []))
            for a, v in sorted(K[p]):
                k = f"{a}{v}"
                if k in att[p]:
                    continue
                if k in ma and yomenai:
                    att[p].append(k)          # 開けなかった出典があるので、消えたとは決めない
                elif k in ma:
                    out["kieta"].append(f"{p}: {k}")
                else:
                    out["nai"].append(f"{p}: {k}" + ("（読めない出典あり）" if yomenai else ""))
    else:
        link, att = mae.get("link", {}), mae.get("kazu", {})
    ls = subprocess.run([sys.executable, os.path.join(yz.ROOT, "_tools", "yz.py"), "lint"], capture_output=True, text=True).stdout.strip().split("\n")
    to, tb, tng = tabi(mae.get("tabi")) if "--no-net" not in sys.argv else (mae.get("tabi"), "見ていない", [])
    mng = (mimawari(ps) if "--no-net" not in sys.argv else []) + nt
    D = [f"# ゆずかんの点検 {kyou}", "", f"- 見たページ: {len(ps)}（全ページ）",
         f"- 見た出典: {len(link)}本（うち、機械からは見られないもの {sum(v['c'] in KOTOWARI for v in link.values())}本）" if net else f"- 見た出典: なし（週に1回。前に開いたのは {maenet}）",
         f"- 前回の点検: {mae.get('hi', 'なし（はじめて）')}", f"- 機械の検査: {ls[-1]}", f"- みんなの旅: {tb}", f"- 安全の見回り: {f'{len(mng)}件' if mng else '問題なし'}", ""]
    def sec(t, k, n, setsu=""):
        v = out[k]
        D.extend([f"## {t}: {len(v)}件", *([setsu] if setsu and v else []), *("- " + x[:220] for x in v[:n]), *([f"- ほか {len(v) - n}件"] if len(v) > n else []), ""])
    er = [l for l in ls if l.startswith("エラー")] + ["ゆずかんくんの旅: " + x for x in tng] + ["安全: " + x for x in mng]
    if er:
        D += ["## 機械の検査のエラー", *("- " + l for l in er), ""]
    sec("秘密の値が混じっているページ", "himitsu", 20)
    sec("開けない出典", "link", 40, "404・410・住所なしは、読者も開けない。")
    sec("出典から消えた数字", "kieta", 60, "前回は出典にあった数字。出典の内容が変わったかもしれない。")
    sec("ページどうしの食いちがい", "chigai", 40)
    sec("言いすぎかもしれない文", "iisugi", 100000 if hajime else 80, "引っかかった言葉を [ ] に入れた。だめとは限らない。読んで決める。")
    sec("前回から変わった文", "kawatta", 120)
    # 出典に見つからない数字は、前回より増えた分だけを出す（前からあるものは数だけ）
    mn = set(mae.get("nai", []))
    atarashii = [x for x in out["nai"] if x.split("（")[0] not in mn]
    nai = sorted(x.split("（")[0] for x in out["nai"] + out["kieta"]) if net else sorted(mn)
    if net:
        D += [f"## 出典に見つからない数字: 全部で {len(out['nai'])}件、新しいもの {len(atarashii)}件",
              "本や、画像だけのページが出典のこともある。", *("- " + x for x in (out["nai"] if hajime else atarashii)[:100000 if hajime else 60]), ""]
    open(os.path.join(oki, "kekka.md"), "w", encoding="utf-8").write("\n".join(D))
    json.dump({"hi": str(kyou), "net": str(kyou) if net else maenet, "bun": H, "kazu": att, "link": link, "nai": nai, "tabi": to},
              open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("\n".join(l for l in D if l.startswith(("- 見た", "- 前回", "- 機械", "##"))))


if __name__ == "__main__":
    main()
