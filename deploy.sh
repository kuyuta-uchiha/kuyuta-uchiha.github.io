#!/bin/bash
# ゆずかん GitHub Pages 公開スクリプト
# 使い方: bash deploy.sh kuyuta-uchiha
# 実行前に: gh auth login

set -e

USERNAME="${1:-kuyuta-uchiha}"
REPO="kuyuta-uchiha.github.io"
SITE_URL="https://kuyuta-uchiha.github.io/"

echo "▶ GitHubユーザー名: $USERNAME"
echo "▶ 公開URL: $SITE_URL"
echo ""

# GitHubリポジトリ作成 & push
echo "1. GitHubリポジトリを作成してpush中..."
gh repo create "$REPO" --public --source . --remote origin --push --branch master 2>/dev/null || {
  echo "   リポジトリが既存のためpushのみ実行"
  git push -u origin HEAD:master
}

# GitHub Pages 有効化
echo ""
echo "2. GitHub Pages を有効化中..."
gh api "repos/${USERNAME}/${REPO}/pages" \
  --method POST \
  --field source[branch]=master \
  --field source[path]=/ \
  2>/dev/null || echo "   (既に有効化済みの可能性があります)"

echo ""
echo "✅ 完了！"
echo "   公開URL: $SITE_URL"
echo "   ※ GitHub Pages の反映には 2〜5 分かかります"
echo ""
echo "次のステップ: Formspreeフォームのエンドポイントを設定"
echo "  contact.html の FORMSPREE_ID を実際のIDに置換してください"
