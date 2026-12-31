#!/usr/bin/env python3
"""読みもの（articles/ の記事と 掛け流し）の外枠を、共通の決まりにそろえる。

共通の決まり（幅・余白・文字）は css/yomimono.css にある。このスクリプトは各ページの
ヘッダー・免責の帯・パンくず・参考出典・フッターを同じ形に直し、共通スタイルを読み込ませる。
何度実行しても同じ結果になる。使い方: python3 _tools/yomimono.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 手で書いた読みもの。泉質の解説は _tools/senshitsu_template.html が同じ外枠を持つ
PAGES = {
    "gensen-kakehagashi.html": "源泉掛け流しとは",
    "articles/nyuyoku-manner.html": "入浴マナー",
    "articles/yukata-kikata.html": "浴衣の着方",
    "articles/toji-toha.html": "湯治とは",
    "articles/hiyu-toha.html": "秘湯とは",
    "articles/toji-yuzuyu.html": "冬至のゆず湯",
    "articles/hakudaku-riyu.html": "白くなる理由",
    "articles/nigoriyu.html": "にごり湯の温泉地",
    "articles/tokyo-2jikan.html": "東京から2時間の温泉",
    "articles/fuyu-onsen.html": "冬に行きたい温泉",
    "articles/hitori-onsen.html": "ひとりで行きたい温泉",
    "articles/ph-toha.html": "pHの読み方",
    "articles/senshitsu-kankaku.html": "からだの感触で知る、泉質",
}
# 温泉地を集める記事は、_tools/atsume.json から
_a = os.path.join(ROOT, "_tools", "atsume.json")
if os.path.exists(_a):
    PAGES.update({f"articles/{it['slug']}.html": it["name"] for it in json.load(open(_a, encoding="utf-8"))["items"]})
CSS = '<link rel="stylesheet" href="/css/yomimono.css">'
DISCLAIMER = ('<div class="disclaimer-bar">本サイトの情報は一般的な入浴の参考情報です。<strong>病気の治癒・治療を目的とする'
              'ものではありません。</strong>疾患のある方や体調に不安がある方は、事前に医師にご相談ください。</div>')
NOTICE = ('<div class="art-notice">温泉や施設の決まりは、場所によって異なります。訪れる先の案内をご確認ください。'
          '<br>誤りを見つけたら、<a href="{r}contact.html">お問い合わせ</a>からお知らせください。</div>')


def menu(r, a):
    """上のメニュー。全ページ同じ7つ（2026-12-26 に8つから6つへ。2026-12-29 に「ふたりの診断」と「ゆずかんくんの旅」を足し、同じページへ行く「泉質の解説」は「読みもの」にまとめた。8つ以上にしない）"""
    idx = a if a else "./"
    return (f'<a href="{r}index.html#shindan">温泉診断</a><a href="{r}futari.html">ふたりの診断</a><a href="{r}onsen-list.html">温泉地をさがす</a>'
            f'<a href="{idx}">読みもの</a>'
            f'<a href="{r}yumeguri.html">湯めぐり帳</a><a href="{r}quiz.html">温泉クイズ</a><a href="{r}tabi.html">ゆずかんくんの旅</a>')


def header(r, a):
    """r: トップへの相対パス（'' か '../'）、a: articles/ への相対パス（'articles/' か ''）"""
    idx = a if a else "./"
    return (f'<header class="art-hdr">\n  <a class="art-hdr-logo" href="{r}index.html">ゆずかん</a>\n'
            '  <button class="nav-toggle" id="navToggle" aria-label="メニューを開く"><span></span><span></span><span></span></button>\n'
            f'  <nav id="hdrNav">{menu(r, a)}</nav>\n</header>')


def footer(r, a):
    idx = a if a else "./"
    return ('<footer class="art-footer">\n  <nav aria-label="フッター">'
            f'<a href="{r}index.html">トップ</a><a href="{r}onsen-list.html">温泉地一覧</a><a href="{r}index.html#shindan">温泉診断</a><a href="{r}futari.html">ふたりの診断</a>'
            f'<a href="{idx}">読みもの</a><a href="{r}quiz.html">温泉クイズ</a><a href="{r}yumeguri.html">湯めぐり帳</a><a href="{r}tabi.html">ゆずかんくんの旅</a><a href="{r}kamera.html">いまの温泉街</a><a href="{r}about.html">ゆずかんについて</a><a href="{r}yuzukan-kun.html">ゆずかんくん</a><a href="{r}faq.html">よくある質問</a>'
            f'<a href="{r}contact.html">お問い合わせ</a><a href="{r}privacy.html">プライバシーポリシー</a>'
            f'<a href="{r}terms.html">利用規約</a></nav>\n  <p>© 2026 ゆずかん</p>\n</footer>')


def kakehagashi(s):
    """掛け流しのページだけ、部品の名前がほかの記事と違う。同じ名前に直す。"""
    if 'class="art-hero"' in s:
        return s
    # スタイルと動きの指定も一緒に名前を変える
    for a, b in [("hero-eyebrow", "art-hero-eyebrow"), ("hero-title", "art-hero-title"), ("hero-lead", "art-hero-lead"),
                 ("hero-in", "art-hero-in"), ("sec-title", "art-h2"), ("sec-p", "art-p"), ("sec-lead", "art-p"),
                 ("related-link-arrow", "art-related-link-arrow"), ("related-links", "art-related-links"),
                 ("related-link", "art-related-link"), ("related-label", "art-related-label"), ("related-in", "art-related-in")]:
        s = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", b, s)
    s = re.sub(r"\n\.sec(:nth-child\(even\))?\{[^}]*\}", "", s)
    s = re.sub(r"\n\s*\.sec\{[^}]*\}", "", s)
    s = re.sub(r"\n\.hero\{", "\n.art-hero{", s).replace("\n  .hero{", "\n  .art-hero{")
    s = re.sub(r"\n\.related\{", "\n.art-related{", s).replace("\n  .related{", "\n  .art-related{")
    s = s.replace('<section class="hero">', '<section class="art-hero">')
    s = re.sub(r'<span class="art-hero-eyebrow">(.*?)</span>', r'<p class="art-hero-eyebrow">\1</p>', s)
    s = re.sub(r'\s*<span class="sec-eyebrow">.*?</span>', "", s)
    s = re.sub(r'<section class="sec" id="([\w-]+)"( style="[^"]*")?>', r'<section class="art-section" id="\1">', s)
    s = s.replace('<section class="related">', '<nav class="art-related">')
    # 関連リンクの帯は nav にそろえる（閉じタグを合わせる）
    i = s.find('<nav class="art-related">')
    j = s.find("</section>", i)
    s = s[:j] + "</nav>" + s[j + len("</section>"):]
    s = s.replace('<span class="art-related-label">RELATED</span>', '<p class="art-related-label">関連コンテンツ</p>')
    # 本文を main で包む
    i = s.find('<section class="art-section"')
    c = s.rfind("<!--", 0, i)
    if c != -1 and s[c:i].strip().endswith("-->") and s[c:i].count("<!--") == 1:
        i = c
    j = s.find('<nav class="art-related">')
    s = s[:i] + '<main class="art-body">\n' + s[i:j].rstrip() + "\n</main>\n\n" + s[j:]
    # 予約サイトの帯
    m = re.search(r'<section style="background:var\(--deep\);padding:6vh 10vw;">.*?</section>', s, re.S)
    if m:
        links = re.findall(r'<a href="([^"]+)" rel="sponsored nofollow noopener" target="_blank"[^>]*>([^<]+)</a>', m.group(0))
        btns = "".join(f'<a href="{u}" rel="sponsored nofollow noopener" target="_blank">{t.replace(" →", "")}</a>' for u, t in links)
        s = s.replace(m.group(0), '<section class="art-cta">\n  <div class="art-cta-in">\n'
                      '    <p class="art-cta-title">掛け流しの温泉に行ってみたくなったら<span class="pr-tag" title="広告">PR</span></p>\n'
                      f'    <div class="art-cta-btns">{btns}</div>\n  </div>\n</section>')
    # しめの絵は1つにする。フッターの後ろにあった注意書きは、上の免責の帯と役目が重なるので外す
    s = re.sub(r'<div style="text-align:center;padding:48px 0 0;background:var\(--bg\);">.*?</div>\s*'
               r'<div style="text-align:right;padding:8px 48px 0;">.*?</div>\s*'
               r'<div style="text-align:center;padding:16px 0 32px;">.*?</div>',
               '<div class="art-yuzu"><img loading="lazy" src="img/yuzu-zzz-mono.webp" alt=""></div>', s, flags=re.S)
    s = re.sub(r'\n<aside style="max-width:960px;[^>]*>.*?</aside>', "", s, flags=re.S)
    return s


def normalize(path, label):
    full = os.path.join(ROOT, path)
    s = open(full, encoding="utf-8").read()
    before = s
    in_articles = path.startswith("articles/")
    r, a = ("../", "") if in_articles else ("", "articles/")
    if not in_articles:
        s = kakehagashi(s)
    # ヘッダー
    s = re.sub(r"<header\b.*?</header>", lambda m: header(r, a), s, count=1, flags=re.S)
    # 免責の帯とパンくず（古いものは外して付け直す）
    s = re.sub(r'\n?<div class="disclaimer-bar">.*?</div>', "", s, flags=re.S)
    s = re.sub(r'\n?<div class="bread">.*?</div>', "", s, flags=re.S)
    s = re.sub(r'\n?<nav class="art-bread".*?</nav>', "", s, flags=re.S)
    idx = a if a else "./"
    bread = (f'<nav class="art-bread" aria-label="パンくず"><a href="{r}index.html">トップ</a><span>/</span>'
             f'<a href="{idx}">読みもの</a><span>/</span>{label}</nav>')
    s = s.replace("</header>", "</header>\n" + DISCLAIMER + "\n" + bread, 1)
    # しめの絵
    s = re.sub(r'<div style="text-align:center;padding:48px 0 0;background:#f4f6f5;">\s*(<img[^>]*?)\s*style="[^"]*"\s*>\s*</div>',
               r'<div class="art-yuzu">\1></div>', s, flags=re.S)
    # 参考・出典を1つにまとめる
    refs = []
    for block in re.findall(r'<section class="art-refs">.*?</section>', s, flags=re.S):
        for li in re.findall(r"<li>(.*?)</li>", block, flags=re.S):
            li = re.sub(r"\s+", " ", li).strip()
            if li not in refs:
                refs.append(li)
    s = re.sub(r'\s*<section class="art-refs">.*?</section>', "", s, flags=re.S)
    s = re.sub(r'\s*<div class="art-notice">.*?</div>', "", s, flags=re.S)
    one = ('<section class="art-refs">\n  <div class="art-refs-in">\n    <p class="art-refs-label">参考・出典</p>\n'
           '    <ul class="art-refs-list">\n' + "".join(f"      <li>{x}</li>\n" for x in refs) + "    </ul>\n  </div>\n</section>\n"
           + NOTICE.format(r=r))
    # フッター
    s = re.sub(r"\s*<footer\b.*?</footer>", lambda m: "\n\n" + one + "\n\n" + footer(r, a), s, count=1, flags=re.S)
    # 共通スタイルは、ページ内の <style> より後に読み込む
    s = s.replace(CSS + "\n", "")
    s = s.replace("</head>", CSS + "\n</head>", 1)
    if s != before:
        open(full, "w", encoding="utf-8").write(s)
    return s != before, len(refs)


def main():
    for path, label in PAGES.items():
        changed, n = normalize(path, label)
        print(f"{'直した' if changed else '変更なし'}: {path}（出典 {n} 件）")


if __name__ == "__main__":
    main()
