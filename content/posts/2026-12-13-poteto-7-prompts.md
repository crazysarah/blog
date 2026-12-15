---
title: "土豆姐的 7 条顶级 AI 提示词：看完就能直接用的一套心法"
date: 2026-12-13
tags: ["AI", "提示词", "Prompt", "方法论"]
---

最近 AI 圈刷爆屏的一个话题：「土豆姐」（Lauren Tan，@poteto）——SpaceX 旗下 Grok Bot 团队 Principal Engineer、前 Meta React Compiler 核心作者。她在 X 上散发的一批提示词帖 4 个月狂揽 1200 万浏览，团队靠 AI 一个月合并上万代码改动。我按她的一手帖子全集（[poteto.fyi/prompts](https://poteto.fyi/prompts)）和流传的图文版，帮你拆成 7 条可以直接抄的心法。

## 1. 动手前，先让 AI 复述目标

```
restate in your own words what you think my goals are and
what the problem i'm trying to solve is
```

很多时候不是模型笨，是你漏了交代前提。看一眼 AI 的复述，立刻知道它的理解有没有跑偏、你漏了什么——省下大量返工时间。土豆姐本人的惯例是：先开语音闲聊十分钟把碎片想法全倒出来，最后叫 AI 复述。复述只解决「漏交代」，解决不了「连自己想要什么都讲不清」——所以有下一招。

## 2. 反过来让 AI 采访你

```
help me figure out what I haven't told you about this process yet.
Ask me questions about how I make decisions, where I get my information,
how I check the work, and when you should ask me for help.
Ask one question at a time...
```

把隐性经验挖出来：让 AI 一次问一个问题，围绕你怎么做决策、信息从哪里来、怎么验收、什么时候该找你——一轮轮问到你能讲清楚为止。和热门技能 `/grill-me`（拷问我）同源。把业务流程移交 AI 之前必做。

## 3. 敢提「痴人说梦」的夸张目标（最爆的一条）

```
your prompts should feel a little delusional
• make this 100x faster
• delete half the codebase without breaking anything
• turn every bug we've ever fixed into a property test
• find all implicit invariants, formally prove them or find counterexamples
```

450 万浏览。你要求 80 分它交 70 分，要求 120 分反而逼它跳出常规思路交 99 分。**这条不是验收标准，是搜索方向放大器**——目标夸张才会逼 AI 重新审视算法、架构和死代码，而不是换个索引就交差。Anthropic 的 Addy Osmani 也转评：「把目标定到比你以为合理的高 10–100 倍，今天的模型可能比你想象中更能做到。」

但有一条边界：**「删一半代码」「100 倍提速」的前提是有测试、能随时回滚**——没这两样照抄，等于把「删坏了也没人知道」写成指令。我自己试过把这 4 条直接写进团队工程师提示词，实测有效。

## 4. 缺词就摊牌「我缺少词汇」

```
i lack the vocabulary to describe what i want
```

土豆姐没有作曲基础，只能讲「想要 Game Boy 那种切场景丝滑衔接的配乐」——直接摊牌让 AI 教术语，再重写需求。她的金句：**「你只能问出你想象得到的东西」**。实例：「打击感调爽一点」AI 无从下手；说出 `hitstop`（顿帧）它立刻知道加几十毫秒停顿再弹开。**提示词的上限是你的词汇量。**

## 5. 让 AI 说人话

```
Restate your last message. Stop using jargon and speak coherently.
State it more simply and concisely, like one human talking to another.
```

同时跑十几个 AI 窗口的救星——`/bro` 技能治 AI 爱讲黑话的毛病；切回窗口最常用的是叫它「用大白话同步上次之后所有进展，要拍板的东西只给够做决定的精简背景」。

## 6. 让 AI 拿实证，不接受「我修好了」

```
be empirical
```

光听口头保证没用——录屏截图、性能基线对比、真跑起来才算数。土豆姐名言：**「截图、视频这类产物，胜过一段听起来合理但可能是错的解释。」**靠这套实证机制，她的团队单月合并上万改动之余，Grok Bot 冷启动耗时还降了 31%。

## 7. 大胆删掉膨胀的规则文档

```
Audit all unstructured agent-facing text in this repo (AGENTS.md, skills,
cursor rules...) and replace as much of it as possible with executable
code, types, lints, and tests. Then prove empirically what text actually
earns its context window.
```

四步：清点所有面向 AI 的文字（含字节数）→ 分三类（复述代码的删／可机器执行的转成 lint+测试后删／不可约判断的先留）→ **盲测消融实验**（全量 vs 仅领域 vs 最小指令，各跑 3 次、预注册剪枝规则、独立评委打分）→ 删掉所有没通过的。佐证数据：Claude Code 官方砍 80% 系统提示词跑分没降；规则文件 50 行遵循率 94%，堆到 400 行跌到 71%。

配套的「纠错倒金字塔」（投入产出比从高到低）：改代码架构让错误不可能发生 > 类型/Lint/测试 > 实证验证 > AGENTS.md 纯文字（倒数第二）> 人工逐行看代码（垫底）。

## 总结

7 条串起来其实是一套完整心法：**先对齐意图（1、2）→ 再放大目标（3、4）→ 管理 AI 规模（5）→ 用实证收货（6）→ 最后连规则本身都拿实证治理（7）**。记住土豆姐最反直觉的一句：不要再手把手教 AI 怎么做事（塞做菜步骤），直接告诉它你要一盘什么味道的苹果派。

想看全部 39 条一手 Prompt 和出处：[poteto.fyi/prompts](https://poteto.fyi/prompts)。
