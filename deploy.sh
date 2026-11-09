#!/bin/sh
# Hugo 博客一键构建 + 部署上 Cloudflare Pages
# 用法: ./deploy.sh [提交信息]
set -e
cd "$(dirname "$0")"

# 1. 构建
hugo --gc --minify

# 2. 部署 public/ 到 Cloudflare Pages（需环境变量 CF_API_TOKEN / CF_ACCOUNT_ID）
PROJECT_NAME="${CF_PAGES_PROJECT:-blog}"
npx -y wrangler pages deploy public --project-name="$PROJECT_NAME" --branch=main --commit-dirty=true

echo "部署完成 ✅"
