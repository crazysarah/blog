---
title: "搭建了一个 Cloudflare 多人电子白板"
date: 2026-11-09
tags: ["Cloudflare", "项目"]
---

用 Cloudflare Workers + Durable Objects 写了一个**多人实时电子白板**，开个房间、把链接发出去，大家就可以一起画。

源码开放在 GitHub：[crazysarah/cf-whiteboard](https://github.com/crazysarah/cf-whiteboard)，`wrangler deploy` 一分钟就能开到自己那块板。用法：房间名放在 hash（`https://<你的域>/#房间名`），同一个 hash 就是同一块板。

## 为什么要自己写一个

市面上的白板工具（Miro、Excalidrawlive 那些）要么要注册、要么有墙。自己写一个：

- **零注册**：开链接就画，房间名即开即用
- **一个房间 = 一个 Durable Object**：DO 是全球单实例强一致，天生适合做房间状态
- **WebSocket 用 Hibernation API**：空房间不占 CPU 时间，hibernated 状态免费——不用担心养个白板烧钱
- **笔画历史存 DO 内置 SQLite**：每 3 笔落盘，重新打开还在（上限 5000 笔，旧的自动清）
- **截图直接贴上墙**：方便贴参考图
- **一边聊一边画**：WebRTC 语音 P2P，DO 只转发 SDP/ICE 信令，媒体流不过 CF——**零成本**

## 架构一句话

`/room/<name>` 路由到同名 Durable Object；WebSocket 常驻但 hibernated（不占 CPU 时间）；历史入 SQLite；语音走 P2P 信令通道。

## 已知取舍

- 清空是广播式：任何人按清空，全房清掉（undo 栈留着做后续）
- 坐标是视口坐标，不同屏幕比例看到的画面比例可能不同（缩放适配后续加）

有兴趣可以直接开个房试试，或者拿源码去 `wrangler deploy` 一分钟开一块自己的板。
