#!/bin/bash
# ゆずかん 公開スクリプト
# 使い方: bash publish.sh "更新内容のメモ（省略可）"

MSG="${1:-サイト更新 $(date +%Y-%m-%d)}"

git add -A
git commit -m "$MSG" 2>/dev/null || { echo "変更なし"; exit 0; }
git push origin HEAD:master

echo ""
echo "✅ 公開完了！ 1〜2分後に反映されます"
echo "   https://kuyuta-uchiha.github.io/"
