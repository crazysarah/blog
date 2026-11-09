#!/bin/sh
# blog 每日备份：有改动就 commit + push 上 GitHub（唔做构建部署）
cd /root/blog || exit 1
git add -A
if git diff --cached --quiet; then
  echo "$(date '+%F %T') 无改动"
else
  git -c user.name=crazysarah -c user.email=404848650@qq.com commit -m "backup: auto $(date '+%F %T')"
  git push -q origin main && echo "$(date '+%F %T') 已备份到 GitHub" || echo "$(date '+%F %T') push 失败"
fi
