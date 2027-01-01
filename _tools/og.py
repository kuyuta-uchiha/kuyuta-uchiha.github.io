"""SNS に貼ったときに出る画像（1200x630）。

  python3 _tools/og.py          足りない・中身が変わったカードだけ撮る（形は og_card.html、撮るのは og_card.js）
  python3 _tools/og.py --all    全部撮り直す（見た目を変えたとき）

カードの中身は、名前を温泉地一覧から、県・泉質・ご当地ゆずかんくんを温泉地ページから読みとる。手で書かない。
撮った中身は _tools/og_card.json に控え、yz.py lint が「ページと控えがずれていないか」「画像のファイルがあるか」を見る。
yz.py build が、各ページの og:image・twitter:image・構造化データの image をカードに向ける。
"""
import json
import os
import re
import subprocess
import sys

HIKAE = "_tools/og_card.json"
# 記事のカード: 小さい見出し・大きい題
KIJI = {"yukata-kikata": ["温泉の作法", "浴衣の着方"], "nyuyoku-manner": ["温泉の作法", "入浴マナー"],
        "toji-toha": ["温泉文化", "湯治とは"], "hiyu-toha": ["温泉文化", "秘湯とは"],
        "toji-yuzuyu": ["温泉文化", "ゆず湯の由来"], "onsen-sento-chigai": ["湯のしくみ", "温泉と銭湯の違い"], "nyutozei-toha": ["旅のしたく", "入湯税とは"],
        "hakudaku-riyu": ["湯のしくみ", "白い湯のひみつ"], "ph-toha": ["湯のしくみ", "pHって何？"],
        "senshitsu-kankaku": ["湯のしくみ", "感触で知る泉質"], "yu-no-iro": ["遊ぶ", "湯の色あそび"], "nigoriyu": ["湯の色で選ぶ", "にごり湯の温泉地"], "tokyo-2jikan": ["時間で選ぶ", "東京から2時間の湯"], "fuyu-onsen": ["季節で選ぶ", "冬に行きたい温泉"], "hitori-onsen": ["ひとりで選ぶ", "ひとり旅の温泉"],
        "kusatsu-manza-chigai": ["くらべる", "草津と万座"], "kusatsu-ikaho-chigai": ["くらべる", "草津と伊香保"],
        "beppu-yufuin-chigai": ["くらべる", "別府と由布院"]}
# 記事のほかのページ
PAGE = {"index.html": ["いまの気分で", "温泉さがし"], "about.html": ["このサイトの", "ゆずかんについて"], "news.html": ["ゆずかんの", "お知らせ"],
        "onsen-list.html": ["全国100か所", "温泉地一覧"], "quiz.html": ["遊ぶ", "温泉クイズ"], "yumeguri.html": ["残す", "湯めぐり帳"], "tabi.html": ["100か所の湯へ", "ゆずかん旅"], "futari.html": ["ふたりの", "温泉診断"], "kamera.html": ["のぞいてみる", "いまの温泉街"],
        "yuzukan-kun.html": ["案内役", "ゆずかんくん"], "faq.html": ["温泉の", "よくある質問"], "articles/index.html": ["温泉の", "読みもの"],
        "gensen-kakehagashi.html": ["湯のしくみ", "源泉掛け流し"]}


def kiji_zenbu(yz):
    """記事のカード。集める記事とくらべる記事は、元データ（atsume.json・hikaku.json）から足す"""
    import atsume
    kura = {h["slug"]: ["くらべる", "と".join(h[x]["name"].removesuffix("温泉") for x in "ab")] for h in json.loads(yz.read("_tools/hikaku.json"))["items"] if isinstance(h["a"], dict)}
    return {**kura, **{it["slug"]: [it["eyebrow"], it["card"]] for it in atsume.load(yz)}, **KIJI}


def text(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def onsen_files(yz):
    return sorted(f for f in os.listdir(yz.ROOT) if re.fullmatch(r"onsen-(?!list)[a-z0-9-]+\.html", f))


def cards(yz):
    out = {}
    # 名前は温泉地一覧のものを使う（ページの題は「有馬」「蔵王」のように「温泉」を略すことがある）
    names = dict(re.findall(r"\{name:'([^']+)'[^\n]*?url:'(onsen-[a-z0-9-]+\.html)'", yz.read("onsen-list.html")))
    names = {u: n for n, u in names.items()}
    for f in onsen_files(yz):
        s = yz.read(f)
        name = names[f]
        pref = re.search(r'class="art-loc">\s*(北海道|東京都|京都府|大阪府|.{2,3}県)', s).group(1)
        ul = re.search(r'<ul class="sq-chips">(.*?)</ul>', s, re.S)
        chips = [text(x) for x in re.findall(r"<li>(.*?)</li>", ul.group(1), re.S)] if ul else []
        out[f[:-5]] = {"label": pref, "name": name, "chips": chips, "img": re.search(r"img/gotochi/[a-z]+\.webp", s).group(0)}
    kiji = kiji_zenbu(yz)
    for k, (label, name) in kiji.items():
        out["kiji-" + k] = {"label": label, "name": name, "chips": [], "img": "img/yuzu-happy-mono.webp"}
    for it in json.loads(yz.read("_tools/senshitsu.json"))["items"]:
        out["kiji-" + it["slug"]] = {"label": "泉質のはなし", "name": it["name"], "chips": [], "img": "img/yuzu-steam-mono.webp"}
    for f, (label, name) in PAGE.items():
        out["page-" + f[:-5].replace("/", "-")] = {"label": label, "name": name, "chips": [], "img": "img/yuzu-happy-mono.webp"}
    return out


def targets(yz):
    kiji = list(kiji_zenbu(yz)) + [it["slug"] for it in json.loads(yz.read("_tools/senshitsu.json"))["items"]]
    return {**{f: f[:-5] for f in onsen_files(yz)}, **{f"articles/{k}.html": "kiji-" + k for k in kiji},
            **{f: "page-" + f[:-5].replace("/", "-") for f in PAGE}}


def _setsumei(t):
    """画像の説明と、サイトの名前。画像の説明は、ページの題名から作る（読み上げと、共有先での説明に使われる）"""
    dai = re.search(r'<meta property="og:title" content="([^"]*)"', t)
    if dai:
        alt = f'<meta property="og:image:alt" content="ゆずかんのカード「{re.split("——|—|｜| [|] |(?<=とは)？|(?<=pH)って", dai.group(1))[0].strip(" 「」")}」">'
        t = re.sub(r'<meta property="og:image:alt" content="[^"]*">', lambda m: alt, t, count=1) if "og:image:alt" in t \
            else re.sub(r'(<meta property="og:image" content="[^"]*">\n)', lambda m: m.group(1) + alt + "\n", t, count=1)
    if 'property="og:site_name"' not in t:
        t = re.sub(r'(<meta property="og:title")', r'<meta property="og:site_name" content="ゆずかん">\n\1', t, count=1)
    return t


def build(yz):
    n = 0
    for f, k in targets(yz).items():
        s = yz.read(f)
        # カードをまだ撮っていないページは、サイト共通の画像にしておく
        rel = f"img/og/{k}.jpg" if os.path.exists(os.path.join(yz.ROOT, "img", "og", k + ".jpg")) else "img/ogp.jpg"
        n += rel.startswith("img/og/")
        t = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + yz.BASE_URL + rel, s)
        t = re.sub(r'("image":\s*")' + re.escape(yz.BASE_URL) + r'img/(?:shindan-bg\.jpg|ogp[a-z-]*\.(?:jpg|png)|og/[a-z0-9-]+\.jpg)"', lambda m: m.group(1) + yz.BASE_URL + rel + '"', t)
        if "og:image:width" not in t:
            t = re.sub(r'(<meta property="og:image" content="[^"]*">\n)', r'\1<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n', t, count=1)
        t = _setsumei(t)
        if t != s:
            yz.write(f, t)
    # カードを個別に作らないページ（トップ・診断のタイプ・このサイトについて など）
    for f in sorted(set(yz.pages()) - set(targets(yz))):
        s = yz.read(f)
        if 'property="og:image"' in s and _setsumei(s) != s:
            yz.write(f, _setsumei(s))
    return n


def lint(yz):
    errs, warns = [], []
    for p in yz.pages():
        f = os.path.relpath(p, yz.ROOT) if os.path.isabs(p) else p
        s = yz.read(f)
        urls = re.findall(r'<meta (?:property="og:image"|name="twitter:image") content="([^"]*)"', s) + re.findall(r'"image":\s*"([^"]*)"', s)
        for u in sorted(set(urls)):
            if u.startswith(yz.BASE_URL) and not os.path.exists(os.path.join(yz.ROOT, u[len(yz.BASE_URL):])):
                errs.append(f"{f}: 共有したときの画像のファイルが無い: {u[len(yz.BASE_URL):]}")
    path = os.path.join(yz.ROOT, HIKAE)
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    zure = [k for k, v in cards(yz).items() if old.get(k) != v]
    if zure:
        warns.append(f"共有カードがページの中身とずれている（python3 _tools/og.py で撮り直す）: {'、'.join(zure[:5])}{' ほか' if len(zure) > 5 else ''}")
    return errs, warns


def main():
    import yz
    path = os.path.join(yz.ROOT, HIKAE)
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    want = cards(yz)
    todo = {k: v for k, v in want.items() if "--all" in sys.argv or old.get(k) != v or not os.path.exists(os.path.join(yz.ROOT, "img", "og", k + ".jpg"))}
    if todo:
        subprocess.run(["node", "_tools/og_card.js"], input=json.dumps(todo, ensure_ascii=False), text=True, cwd=yz.ROOT, check=True)
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(json.dumps(want, ensure_ascii=False, indent=0) + "\n")
    print(f"共有カード: 撮った {len(todo)} 枚 / 全部で {len(want)} 枚。続けて python3 _tools/yz.py all")


if __name__ == "__main__":
    main()
