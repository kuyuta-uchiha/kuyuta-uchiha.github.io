"""
Google News RSS から温泉ニュースを取得して index.html の NEWS 配列を更新する。
費用ゼロ・API キー不要。
"""
import re
import sys
from datetime import datetime, timezone, timedelta

try:
    import feedparser
    import requests
except ImportError:
    sys.exit("feedparser / requests が必要です")

JST = timezone(timedelta(hours=9))
TODAY = datetime.now(JST).strftime("%Y-%m-%d")

# Google News RSS で温泉ニュースを取得（複数クエリ）
QUERIES = [
    "温泉+泉質+OR+効能+OR+研究",
    "草津温泉+OR+登別温泉+OR+由布院温泉",
    "温泉+療養+OR+健康",
]

def fetch_news(query: str, count: int = 5):
    url = f"https://news.google.com/rss/search?q={query}&hl=ja&gl=JP&ceid=JP:ja"
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        feed = feedparser.parse(resp.content)
        items = []
        for e in feed.entries[:count]:
            title = e.get("title", "").strip()
            link  = e.get("link", "").strip()
            src   = e.get("source", {}).get("title", "Google News")
            pub   = e.get("published", TODAY[:10])
            # 日付を YYYY-MM-DD に正規化
            try:
                from email.utils import parsedate_to_datetime
                pub = parsedate_to_datetime(pub).strftime("%Y-%m-%d")
            except Exception:
                pub = TODAY
            if title and link:
                items.append({"date": pub, "title": title, "src": src, "url": link})
        return items
    except Exception as e:
        print(f"  フィード取得失敗: {e}")
        return []

# ニュースを収集（重複 URL を除去して最大 5 件）
all_items = []
seen_urls = set()
for q in QUERIES:
    for item in fetch_news(q, 5):
        if item["url"] not in seen_urls and len(all_items) < 5:
            seen_urls.add(item["url"])
            all_items.append(item)

if not all_items:
    print("ニュースが取得できませんでした。スキップします。")
    sys.exit(0)

# JS オブジェクト形式に変換
def escape_js(s):
    return s.replace("\\", "\\\\").replace("'", "\\'")

js_items = []
for item in all_items:
    tag = "ニュース"
    title = escape_js(item["title"][:60])
    date  = item["date"]
    src   = escape_js(item["src"])
    url   = escape_js(item["url"])
    js_items.append(f"  {{date:'{date}',tag:'{tag}',title:'{title}',src:'{src}',url:'{url}'}}")

new_array = "const NEWS=[\n" + ",\n".join(js_items) + "\n];"

# index.html を書き換え
with open("index.html", encoding="utf-8") as f:
    html = f.read()

# NEWS 配列を置換（const NEWS=[...]; の形式）
pattern = r"const NEWS=\[[\s\S]*?\];"
if not re.search(pattern, html):
    print("index.html に NEWS 配列が見つかりません。スキップします。")
    sys.exit(0)

updated = re.sub(pattern, new_array, html)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(updated)

print(f"NEWS 配列を {len(all_items)} 件に更新しました ({TODAY})")
for item in all_items:
    print(f"  [{item['date']}] {item['title'][:50]}")
