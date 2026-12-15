---
title: "服务器管理神器 Nexterm：SSH / RDP / PVE 一个面板全搞定"
date: 2026-12-10
weight: -2
tags: ["PVE", "Homelab", "开源", "服务器"]
---

玩 Homelab 的人手头一定有一堆工具：SSH 用一个 app、RDP 又一个、看 PVE 又开浏览器，还有 SFTP 传文件……现在介绍个好东西给大家——**[Nexterm](https://github.com/gnmyt/Nexterm)**，开源（MIT 协议）的服务器管理面板，全部收进一个网页搞定，GitHub 已有 5.2k+ stars。

## 它能做到什么

- **SSH / VNC / RDP 远程连接**：浏览器里直接开终端和远程桌面，不用逐个装 client
- **SFTP 文件管理**：拖拖拽拽就传好文件
- **Proxmox VE 直接管理**：接入 PVE 后台就能管 **LXC 容器和 QEMU 虚拟机**——开机房、关机房、看状态，不用再开 PVE WebUI（这点对 Homelab 党最实用）
- **Docker 应用部署**：面板里直接装 Docker 应用
- **会话录像 + 监控**：操作留底，服务器状态一目了然
- **2FA + OIDC SSO**：开放给家里人用也不怕裸奔

## 部署有多轻量

一个 Docker 容器（`nexterm/aio` 镜像）就包了 server、网页端和连接引擎，**不用装一堆依赖、不用配数据库**，跑起来很省资源——有台家里的小主机就养得起：

```bash
docker run -d --name nexterm \
  -p 6989:6989 \
  -e ENCRYPTION_KEY=<用 openssl rand -hex 32 生成> \
  --restart unless-stopped \
  nexterm/aio:latest
```

开 `http://<你机器的IP>:6989` 就能用。数据持久化、反代等进阶配置，官方安装页 [nexterm.dev/install](https://nexterm.dev/install) 写得很清楚。想先试试味道？它有[在线 Demo](https://demo.nexterm.dev)。

## 小结

和之前介绍的 [PVE AI 专家](/posts/2026-12-09-pve-expert-agents/)是两种玩法：AI 专家适合「讲口令」自动做事，Nexterm 适合日常**手动管理**——两者配合，PVE 的日常运维基本可以和传统 WebUI 说拜拜。有兴趣的不妨自己搭一个玩玩，觉得好用记得去 GitHub 点个 star。
