#!/bin/sh
# Hugo 博客一键构建 + 部署上 Cloudflare Pages
# 用法: ./deploy.sh [提交信息]
set -e
cd "$(dirname "$0")"

# 1. 构建
# 注意：唔可以加 --minify——Hugo 0.169 嘅 minifier 处理 JSON-LD 内嵌结构化数据
# 嘅中文字符（UTF-8 多字节）有 bug，会报 "expected comma" 构建失败。
hugo --gc --cleanDestinationDir

# 2. 部署 public/ 到 Cloudflare Pages（需环境变量 CF_API_TOKEN / CF_ACCOUNT_ID）
# 项目已建好：blog-8xq.pages.dev（wrangler pages project create blog）
# wrangler 必须用 v3（node_modules/.bin/wrangler），最新 v4 要 Node 22
PROJECT_NAME="${CF_PAGES_PROJECT:-blog}"
/tmp/ggj-deploy/node_modules/.bin/wrangler pages deploy public --project-name="$PROJECT_NAME" --branch=main --commit-dirty=true

echo "部署完成 ✅"
