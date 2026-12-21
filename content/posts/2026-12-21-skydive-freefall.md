---
title: "30 分钟复刻 Skydive：拆得掉的是客户端，拆不掉的是那套实时接口"
date: 2026-12-21
tags: ["AI", "Agent", "Computer Use", "Skydive", "Freefall", "开源"]
---

2026 年 12 月 14 日，OpenAI 发布 Skydive——让 ChatGPT 通过语音或文字**实时操作电脑**的功能。不到 24 小时，开发者 Walid Boulanouar 宣称用 Skydive 自己逆向自己，30 分钟做出开源平替 [Freefall](https://github.com/walidboulanouar/freefall)，GitHub star 一路冲到 1.8 万。紧接着又冒出个 [Opensky](https://github.com/)，90 分钟搓出三端版本。

网上最响的标题是「护城河 30 分钟被拆」。但热闹看完，真正值得拆的问题不是「快不快」，而是：**被拆的到底是什么？拆不掉的又是什么？** 把这两件事分清楚，才知道这波「computer use 平替」对我们自己折腾的人意味着什么。

## 先把三件被媒体搅混的事钉死

第一，**开源的不是 Skydive**。Skydive 至今闭源，Freefall 是第三方独立重写，README 里明写「not made by OpenAI and is not affiliated with OpenAI」。准确说法是：OpenAI 发布了闭源的 Skydive，有人拿它逆向，另写了一个同类实现。

第二，**「30 分钟」是 AI 辅助写出初版骨架的时间，不是产品成熟度**。作者原话是用 Astra 6.3 和 Fable 5.2 两个模型「构建」出来的。仓库现状是 88 个 open issue、51 个未合并 PR，Windows 支持还停在实验性 CLI——这是一个跑得起来、但仍在早期迭代的项目。

第三，**「用 Astra 6.3 和 Fable 5.2 构建」说的是造它用的模型，不是它运行时用的模型**。这个区别恰恰是 Freefall 的核心卖点：它不绑定任何厂商。

## Skydive 改的不是「能点击」，是「等待时间」

以前的 computer use 是一个离散循环：截一张图 → 交给模型理解 → 等模型给出动作 → 点击 → 再截一张图。任何一环要等，智能体就停在原地，你坐在屏幕前看着它慢慢挪鼠标，恨不得把鼠标抢回来自己点。

Skydive 把这个循环拉成两条**连续流**：桌面以视频流持续喂给模型（官方口径 30 FPS），麦克风声音以原始音频 token 直接送入。于是用户还没把话说完，它就能开始第一步操作；执行动作的同时还在看屏幕的新变化。

官方给的速度口径是：对比同模型（GPT-6.1 Terra）的旧版 computer use，默认档快 17 倍、最快档快 26 倍；OSWorld 2.1 基准里单任务从约 11 分钟压到约 2 分钟；最快档每分钟能点击 300 多次。

这里要看清一个口径陷阱：这些数字比的是**「看到新信息到完成点击」的响应时间**，不是所有任务的总体完成质量。前 Cloudflare 工程师 Christian Sparks 的盲测给了一个更接地气的数：Fast 档下有效感知约 3–5 FPS，画面变化到首次点击稳定在 502 毫秒内。宣传的 30 FPS 推流，和模型实际「有效看到」的帧率，不是一回事。

## 关键转折：交互范式是「可观察的」

这才是整个故事的技术核心。Skydive 的突破是一种**交互范式**——连续屏幕流 + 边说边执行 + 流式动作。而范式这东西，是能从外部观察出来的。

Walid 的做法很直白：开着真正的 Skydive 去驱动模型，一边观察它的运行方式，一边用抓包工具 REA 拦截客户端请求，看清它的流式调度和 API 逻辑。换句话说，让 Skydive 亲手造出了自己的竞争对手。Opensky 作者 Saad 则用 Codex 挂上 GPT-6.3 Astra，让 AI 包揽桌面端代码、测试框架、流式调试和三端打包，90 分钟完成。

**客户端被拆开，这件事本身不神秘。** 你用得到它、抓得到包、看得到流式调度，就有机会重写一个交互层。真正的问题是：重写出来的东西，和原版差在哪？

## Freefall 的架构：把「看得见的交互」拆成四层

Freefall 公开的流程图很值得看，它把这件事拆成了清晰的几层：

```
屏幕流(只发变化帧,带时间戳) ─┐
                              ├→ Decision model(是说给我听吗/做完了吗/有风险吗)
语音(partial transcripts) ───┘         │
                                        ↓
                              Planner model(每行一条命令,流式输出)
                                        ↓
                              Safety gate(规则/风险/确认)
                                        ↓
                              Executor(鼠标键盘) → 你的系统
```

四个设计点决定了它的性格：

1. **命令流式逐行执行**。planner 每写出一行命令（`click` / `type` / `press` / `scroll`），那一行立刻过 safety gate、立刻执行，不等整段回复写完。风险检查也和流式输出重叠——命令一行到达就评估一行，安全不等待整个回答。

2. **快速判断交给小模型**。「是不是对我说」「做完了没」「有没有风险」这类判断，交给一个轻量 decision model，不占大模型 planner 的算力。README 给了一组单次测试：五个打字判断，OpenAI Decisions API 用 736 ms，而 Responses API 到首个文本要 2619 ms。

3. **本地短路**。滚动、切标签、缩放、按 `cmd+t` 这类固定动作，语音转文字后直接触发系统命令，不截屏、不调模型，约 1 ms 执行。不是所有操作都值得过一遍大模型——这个设计哲学很实在。

4. **模型无关 + 本地可跑**。一个 `vendor:model` 字符串就能切换 planner：OpenAI、Anthropic、Gemini、OpenRouter、DeepSeek、Ollama、LM Studio、vLLM、任意 OpenAI-compatible server，甚至已登录的 ChatGPT plan。语音也能走本地 Whisper，音频只发 `127.0.0.1`，拒绝 redirect 和 proxy。

## 数据拆开看：快在哪里，慢在哪里

Freefall 的 [BENCHMARKS.md](https://github.com/walidboulanouar/freefall/blob/main/BENCHMARKS.md) 给了一组很诚实的延迟数据（Apple M1 Pro，从语音结束算起，p50）：

| 场景 | 模型/决策即时响应 | 注入真实模型耗时后 | 瓶颈在哪 |
|---|---:|---:|---|
| 即时命令（滚动） | 4 ms | 6 ms | 本地短路，不受模型影响 |
| 输入字段（element） | 7 ms | 1194 ms | 模型首 token ~1.2 s |
| 像素点击（等 safety） | 26 ms | 1660 ms | 模型 1.2 s + 决策 0.4 s |

结论非常清楚：**Freefall 自己引入的开销极低（几十毫秒级），真正的延迟几乎全在模型 API 的首 token 和安全决策上。**

这反过来说明了一件重要的事——这波竞速的胜负手，**不在客户端代码写得有多巧，而在模型 API 的流式能力**。客户端可以大幅优化（把目标预览提前到 safety 决策期间显示，点击 pointer 延迟就从 2435 ms 降到 2030 ms），但只要模型首 token 要 1.2 秒，你就在那里卡着。

## 真正的差距：那套没开放的实时接口

所以开源平替同真身差在哪？不差在代码，差在**接口**。

OpenAI 至今没有公开与 Skydive 同等能力的实时会话接口。外界能调用的公开实时 API 仍被限帧——接入 Gemini Live 后视频流被锁在每秒 1 帧，从语音结束到首个动作请求的时延中位数约 1.16–1.31 秒。而原版 Skydive 的有效感知能做到 3–5 FPS、首击 500 毫秒内。

这 1 FPS 的限制有个很具体的后果：如果桌面菜单在两帧之间打开又关上，模型根本看不到这个过程。盲测里那种「看着连续流做判断」的即时感，开源版能做到「能用」，但距离「一样快」还有一段路。

一句话总结：**客户端可以拆开，模型可以换成本地，交互可以改写，但「持续把屏幕和语音实时喂进模型」这条能力，OpenAI 留在云上、至今没开放。** 复刻止步于此。

## 对我们这些自己折腾的人意味着什么

抛开「护城河」的叙事，回到实际使用。如果你是 Homelab 玩家、自建服务折腾佬，Freefall 这类项目真正诱人的点有三个：

- **白嫖或本地跑**。可以复用已有的 ChatGPT 订阅，也能通过 Ollama 在本地接 DeepSeek 这类开源模型，不必付每月 100 美元、每周限 5 小时的 Skydive 门槛；
- **不抢鼠标**。默认 Background 模式，直接调系统无障碍元素在后台静默点击，你同时还能在别的 App 干活——这点体验比官方版还贴心；
- **可被 agent 接管**。内置 MCP Server，`claude mcp add freefall -- freefall mcp` 一行就能让 Claude Code、Cursor 接管电脑，还能通过 HTTP + Bearer token 远程调用。

代价也要认：macOS 版要 macOS 14+ 且 Apple silicon（Intel Mac 不支持），Windows/Linux 仍是 preview，Homebrew 包还没发布，ad-hoc 签名每次变化会让 macOS 权限失效（作者提供了 `make app-stable` 自签名方案来保权限）。真要日常用，还得等它把签名公证和 Windows 支持做完。

## 冷思考

「30 分钟拆掉护城河」是个好故事，但故事的正确读法不是「大公司的技术不过如此」。真正发生的是：computer use 正在从「模型独占的产品能力」，迅速变成由**屏幕采集、动作规划、执行器、安全闸门**共同组成的开放架构。客户端这一层已经很难构成壁垒。

剩下没被拆的，是那套实时流式输入接口，以及模型本身流式响应的速度。前者 OpenAI 没放，后者是整个行业在卷的东西。

对想上车的人，我的建议是：**现在可以用 Freefall 体验「语音操作电脑」这个范式，但别指望它立刻替代你的鼠标。** 把它当成一个能跑通架构、能接本地模型、能塞进 MCP 工作流的实验品，价值已经足够大。等哪天公开实时接口的帧率限制放开，或者本地视觉模型的响应压进 500 毫秒，那才是真正「贾维斯时刻」的起点。

> 参考：
> - [Freefall GitHub](https://github.com/walidboulanouar/freefall) / [BENCHMARKS.md](https://github.com/walidboulanouar/freefall/blob/main/BENCHMARKS.md)
> - [IT之家：Skydive 刚发就被逆向](https://www.ithome.com/1/043/225.htm)
> - [钛媒体：Freefall 为何 30 分钟就出现](https://www.tmtpost.com/agent/ai-article?id=24666)
> - [凤凰网：开源平替接连登场](https://feng.ifeng.com/c/8z1uo54o1Ez)
