---
title: "服务器管理神器 Nexterm：SSH / RDP / PVE 一个面板搞掂"
date: 2026-12-10
weight: -1
tags: ["PVE", "Homelab", "开源", "服务器"]
---

玩 Homelab 嘅人手头一定有一堆工具：SSH 用一个 app、RDP 又一个、看 PVE 又开浏览器，仲有 SFTP 传档……而家介紹个嘢畀大家——**[Nexterm](https://github.com/gnmyt/Nexterm)**，开源（MIT 协议）嘅服务器管理面板，全部收埋一个网页搞掂，GitHub 已有 5.2k+ stars。

## 佢做到咩

- **SSH / VNC / RDP 远程连接**：浏览器入面直接开终端同远程桌面，唔使逐个装 client
- **SFTP 文件管理**：拖拖曳曳就传好档
- **Proxmox VE 直接管理**：接入 PVE 后台就管到 **LXC 容器同 QEMU 虚拟机**——开机房、关机房、睇状态，唔使再开 PVE WebUI（呢点对 Homelab 党最实用）
- **Docker 应用部署**：面板入面直接落 Docker 应用
- **会话录像 + 监控**：操作留底，服务器状态一眼睇晒
- **2FA + OIDC SSO**：开畀屋企人用都唔怕裸奔

## 部署有几轻量

一个 Docker 容器（`nexterm/aio` 镜像）就包晒 server、网页端同连接引擎，**唔使装一堆依赖、唔使配数据库**，跑起嚟好省资源——有部屋企小主机就养得起：

```bash
docker run -d --name nexterm \
  -p 6989:6989 \
  -e ENCRYPTION_KEY=<用 openssl rand -hex 32 生成> \
  --restart unless-stopped \
  nexterm/aio:latest
```

开 `http://<你部机IP>:6989` 就用得。数据持久化、反代等进阶配置，官方安装页 [nexterm.dev/install](https://nexterm.dev/install) 写得好清楚。想试味先？佢有[在线 Demo](https://demo.nexterm.dev)。

## 小结

同之前介绍嘅 [PVE AI 专家](/posts/2026-12-09-pve-expert-agents/)係两种玩法：AI 专家适合「讲口令」自动做嘢，Nexterm 适合日常**人手管理**——两者夹埋，PVE 嘅日常运维基本可以同传统 WebUI 講拜拜。有興趣嘅不妨自己搭个玩下，觉得好用记得去 GitHub 留个 star。
