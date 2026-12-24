#!/usr/bin/env python3
"""blog Discussions 每日巡查：新留言扫描 → spam 判定 → 删评论 + block 账号
token 用 git config 现场提取，唔落脚本。日志 append 去同目录 moderation.log
"""
import json, subprocess, sys, os
import urllib.request

REPO = "crazysarah/blog"
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".moderation_state")
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "moderation.log")

# spam 关键词（标题/正文命中任一即判定）
SPAM_KEYWORDS = [
    "博彩", "棋牌", "彩票", "外汇", "代刷", "兼职", "加微", "加V", "威信",
    "casino", "loan", "forex", "porn", "xxx", "viagra", "seo服务",
    "刷单", "点赞购买", "粉丝购买", "开票", "代开发票", "网赚",
    "slot", "betting", "crypto signal", "pump group",
]

def get_token():
    url = subprocess.run(["git", "config", "--get", "remote.origin.url"],
                         cwd=os.path.dirname(os.path.abspath(__file__)),
                         capture_output=True, text=True).stdout.strip()
    import re
    m = re.search(r'https://([^@]+)@', url)
    return m.group(1) if m else None

def gh_graphql(query, token, variables=None):
    body = {"query": query}
    if variables:
        body["variables"] = variables
    r = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "blog-moderator"})
    d = json.loads(urllib.request.urlopen(r).read())
    if "errors" in d:
        raise RuntimeError("GraphQL errors: " + json.dumps(d["errors"], ensure_ascii=False)[:500])
    return d["data"]

def gh_rest(method, path, token):
    r = urllib.request.Request(f"https://api.github.com{path}", method=method,
        headers={"Authorization": f"token {token}", "Accept": "application/vnd.github+json", "User-Agent": "blog-moderator"})
    return urllib.request.urlopen(r).status

QUERY = '''
query($name:String!,$owner:String!){
  repository(name:$name,owner:$owner){
    discussions(first:30,orderBy:{field:UPDATED_AT,direction:DESC}){
      nodes{
        number title url author{login}
        comments(first:50){
          nodes{ id body createdAt author{... on User{login}} }
        }
      }
    }
  }
}'''

BLOCK_TOKEN_PATH = "/root/.secrets/github_block.token"  # classic PAT（user scope），仅用于 block


def get_block_token():
    try:
        return open(BLOCK_TOKEN_PATH).read().strip()
    except Exception:
        return None


def log(msg):
    line = f"{__import__('time').strftime('%F %T')} {msg}"
    print(line)
    with open(LOG, "a") as f:
        f.write(line + "\n")

def main():
    token = get_token()
    if not token:
        log("[ERR] 无法从 git remote 提取 token")
        sys.exit(1)

    data = gh_graphql(QUERY, token, {"name": "blog", "owner": "crazysarah"})
    discussions = data["repository"]["discussions"]["nodes"]

    import time
    try:
        st = json.load(open(STATE))
    except Exception:
        st = {}
    last_seen = st.get("last_seen", 0.0)
    last_run = st.get("last_run", 0.0)
    if time.time() - last_run < 6 * 3600:  # 节流：6小时内跳过（cron 每小时补检）
        sys.exit(0)
    new_comments = []
    for d in discussions:
        for c in d["comments"]["nodes"]:
            try:
                ts = __import__("datetime").datetime.fromisoformat(c["createdAt"].replace("Z", "+00:00")).timestamp()
            except Exception:
                continue
            if ts > last_seen and c.get("author"):
                new_comments.append({"id": c["id"], "body": c["body"], "author": c["author"]["login"],
                                     "disc": d["number"], "title": d["title"], "url": d["url"]})

    open(STATE, "w").write(json.dumps({"last_seen": time.time(), "last_run": time.time()}))
    if not new_comments:
        log("[OK] 无新留言")
        return

    log(f"[SCAN] 新留言 {len(new_comments)} 条")
    spammers = set()
    for c in new_comments:
        body = c["body"]
        urls = body.count("http://") + body.count("https://")
        kw = next((k for k in SPAM_KEYWORDS if k.lower() in body.lower()), None)
        is_spam = (kw is not None) or (urls >= 3) or (len(body.strip()) < 15 and urls >= 1)
        tag = "SPAM" if is_spam else "OK  "
        log(f"  [{tag}] @{c['author']} in #{c['disc']}《{c['title']}》: {body[:60]!r}")
        if is_spam:
            # 删评论
            try:
                gh_graphql('mutation($id:ID!){deleteDiscussionComment(input:{id:$id}){clientMutationId}}',
                           token, {"id": c["id"]})
                log(f"  [DEL] 已删评论 {c['id']} (@{c['author']})")
            except Exception as e:
                log(f"  [DEL-ERR] 删除失败（可能 PAT 无 moderation 权限，需手动删）: {e}")
            spammers.add(c["author"])

    for login in spammers:
        if login == "crazysarah":
            log(f"  [SKIP] 不 block 自己 @{login}")
            continue
        btoken = get_block_token()
        if not btoken:
            log(f"  [BLOCK-ERR] 未找到 {BLOCK_TOKEN_PATH}（classic PAT），需手动 block @{login}")
            continue
        try:
            gh_rest("PUT", f"/user/blocks/{login}", btoken)
            log(f"  [BLOCK] 已封禁账号 @{login}")
        except Exception as e:
            log(f"  [BLOCK-ERR] 封禁 @{login} 失败: {e}")

    log("[DONE] 本轮巡查完成")

if __name__ == "__main__":
    main()
