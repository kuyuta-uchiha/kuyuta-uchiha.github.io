#!/bin/bash
# ゆずかん GitHub Pages 公開スクリプト
# 使い方: bash deploy.sh <GitHubユーザー名>
# 例: bash deploy.sh ihcukik

set -e

USERNAME="${1:-}"
if [ -z "$USERNAME" ]; then
  echo "エラー: GitHubユーザー名を引数で渡してください"
  echo "使い方: bash deploy.sh <ユーザー名>"
  exit 1
fi

REPO="onsen-torisetsu"
SITE_URL="https://${USERNAME}.github.io/${REPO}"

echo "▶ GitHubユーザー名: $USERNAME"
echo "▶ 公開URL予定: $SITE_URL"
echo ""

# GITHUB_USERNAME を実際のユーザー名に一括置換
echo "1. URLプレースホルダーを置換中..."
for f in index.html onsen-kusatsu.html onsen-noboribetsu.html onsen-yufuin.html onsen-list.html privacy.html terms.html faq.html contact.html sitemap.xml robots.txt; do
  if [ -f "$f" ]; then
    sed -i '' "s|GITHUB_USERNAME|${USERNAME}|g" "$f"
    echo "   ✓ $f"
  fi
done

# コミット
echo ""
echo "2. 変更をコミット中..."
git add index.html onsen-kusatsu.html onsen-noboribetsu.html onsen-yufuin.html onsen-list.html privacy.html terms.html faq.html contact.html sitemap.xml robots.txt
git commit -m "公開: GITHUB_USERNAME → ${USERNAME} に置換"

# GitHubリポジトリ作成 & push
echo ""
echo "3. GitHubリポジトリを作成してpush中..."
gh repo create "$REPO" --public --source . --remote origin --push --branch master 2>/dev/null || {
  echo "   リポジトリが既存の場合はpushのみ実行"
  git push -u origin HEAD:master
}

# GitHub Pages 有効化
echo ""
echo "4. GitHub Pages を有効化中..."
gh api "repos/${USERNAME}/${REPO}/pages" \
  --method POST \
  --field source[branch]=master \
  --field source[path]=/ \
  2>/dev/null || echo "   (既に有効化済みの可能性があります)"

echo ""
echo "✅ 完了！"
echo "   公開URL: $SITE_URL"
echo "   ※ GitHub Pages の反映には 2〜5 分かかる場合があります"
echo ""
echo "次のステップ:"
echo "  1. formspree.io で無料登録 → フォームID取得"
echo "  2. contact.html の FORMSPREE_ID を実際のIDに置換"
echo "  3. git add contact.html && git commit -m 'フォームID設定' && git push origin master"
