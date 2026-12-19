"""
J-STAGE API（無料・API キー不要）から温泉関連論文を取得し、
各温泉地 HTML ページの参考文献リストに追記する。
"""
import re
import sys
import json
from datetime import datetime, timezone, timedelta

try:
    import requests
except ImportError:
    sys.exit("requests が必要です")

JST = timezone(timedelta(hours=9))
TODAY = datetime.now(JST).strftime("%Y-%m")

# J-STAGE OpenSearch API（無料）
JSTAGE_URL = "https://api.jstage.jst.go.jp/searchapi/do"

# 各ページの設定：対象クエリ・参照先ファイル・既存参考文献の目印
TARGETS = [
    {
        "file": "onsen-kusatsu.html",
        "queries": ["草津温泉", "酸性泉 硫黄"],
        "marker": "草津",
    },
    {
        "file": "onsen-noboribetsu.html",
        "queries": ["登別温泉", "硫黄泉 温泉"],
        "marker": "登別",
    },
    {
        "file": "onsen-yufuin.html",
        "queries": ["由布院温泉", "単純温泉 炭酸水素塩"],
        "marker": "由布院",
    },
]

def fetch_papers(query: str, count: int = 5):
    params = {
        "service": 3,
        "l": count,
        "q": query,
        "sortorder": "1",  # 新しい順
    }
    try:
        resp = requests.get(JSTAGE_URL, params=params, timeout=15)
        data = json.loads(resp.content)
        papers = []
        for item in data.get("response", {}).get("items", [])[:count]:
            title   = item.get("title", "").strip()
            authors = item.get("authorName", [])
            author  = authors[0] if authors else "著者不明"
            journal = item.get("issnprint", item.get("cdjournal", ""))
            year    = item.get("pubyearfrom", "")
            url     = item.get("articleUrl", "")
            if title and url:
                papers.append({
                    "title": title,
                    "author": author,
                    "journal": journal,
                    "year": year,
                    "url": url,
                })
        return papers
    except Exception as e:
        print(f"  J-STAGE 取得失敗 ({query}): {e}")
        return []

def find_ref_section(html: str):
    """参考文献セクションの終端位置を返す"""
    # <section> や <ul> など参考文献リストの末尾を探す
    patterns = [
        r'(<(?:ul|ol)[^>]*class="[^"]*ref[^"]*"[^>]*>[\s\S]*?</(?:ul|ol)>)',
        r'(<div[^>]*class="[^"]*ref[^"]*"[^>]*>[\s\S]*?</div>)',
    ]
    for pat in patterns:
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            return m
    return None

def paper_to_li(paper: dict) -> str:
    title   = paper["title"][:80]
    author  = paper["author"]
    journal = paper["journal"]
    year    = paper["year"]
    url     = paper["url"]
    label = f"{author}「{title}」"
    if journal:
        label += f" {journal}"
    if year:
        label += f"（{year}）"
    return f'<li><a href="{url}" target="_blank" rel="noopener">{label}</a></li>'

for target in TARGETS:
    fname = target["file"]
    try:
        with open(fname, encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:
        print(f"{fname} が見つかりません。スキップします。")
        continue

    # 論文を収集（重複 URL 除去）
    papers = []
    seen = set()
    for q in target["queries"]:
        for p in fetch_papers(q, 5):
            if p["url"] not in seen and len(papers) < 3:
                # すでに HTML に含まれる URL はスキップ
                if p["url"] not in html:
                    seen.add(p["url"])
                    papers.append(p)

    if not papers:
        print(f"{fname}: 追加する新規論文なし")
        continue

    # 参考文献リストの末尾 </li> の手前に挿入
    # まず <ul> か <ol> の closing tag を探す
    ref_match = re.search(r'(</(?:ul|ol)>)', html)
    if not ref_match:
        print(f"{fname}: 参考文献リストが見つかりません。スキップします。")
        continue

    new_items = "\n".join(paper_to_li(p) for p in papers)
    insert_pos = ref_match.start()
    html = html[:insert_pos] + new_items + "\n" + html[insert_pos:]

    with open(fname, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"{fname}: {len(papers)} 件の論文を追加")
    for p in papers:
        print(f"  [{p['year']}] {p['title'][:50]}")
