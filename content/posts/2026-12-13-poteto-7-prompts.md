---
title: "土豆姐嘅 7 条顶级 AI 提示词：睇完即刻可以用嘅一套心法"
date: 2026-12-13
tags: ["AI", "提示词", "Prompt", "方法论"]
---

最近 AI 圈刷爆屏嘅就係「土豆姐」（Lauren Tan，@poteto）——SpaceX 旗下 Grok Bot 团队 Principal Engineer、前 Meta React Compiler 核心作者。佢喺 X 上散发嘅提示词帖 4 个月狂揽 1200 万浏览，团队靠 AI 一个月合并上万代码改动。睇完程序员鱼皮嘅讲解视频同埋一手帖子全集，我帮你拆成 7 条可以直接抄嘅心法。

## 1. 动手前，先让 AI 复述目标

```
restate in your own words what you think my goals are and
what the problem i'm trying to solve is
```

好多时唔係模型笨，係你漏咗交代前提。睇一眼 AI 嘅复述，即刻知道佢理解有冇跑偏、你漏咗乜嘢——省返大把返工时间。土豆姐本人慣例係：先开语音唠十分钟将碎片想法全倒出来，最后叫 AI 复述。复述只解决「漏交代」，解决唔到「连自己想要乜都讲唔清」——所以有下一招。

## 2. 反过来让 AI 采访你

```
help me figure out what I haven't told you about this process yet.
Ask me questions about how I make decisions, where I get my information,
how I check the work, and when you should ask me for help.
Ask one question at a time...
```

将隐性经验挖出来：让 AI 一次问一个问题，围绕你点做决策、信息从边度嚟、点验收、几时要找你——一轮轮问到你讲得出为止。同热门技能 `/grill-me`（拷问我）同源。做业务流程移交 AI 之前必做。

## 3. 敢提「痴人说梦」嘅夸张目标（最爆嘅一条）

```
your prompts should feel a little delusional
• make this 100x faster
• delete half the codebase without breaking anything
• turn every bug we've ever fixed into a property test
• find all implicit invariants, formally prove them or find counterexamples
```

450 万浏览。你要求 80 分佢交 70 分，要求 120 分反而逼佢跳出常规思路交 99 分。**呢条唔係验收标准，係搜索方向放大器**——目标夸张先会逼 AI 重新审视算法、架构同死代码，而唔係换个索引就交差。Anthropic 嘅 Addy Osmani 都转评：「把目标定到比你以为合理嘅高 10–100 倍，今日嘅模型可能比你想象中更能做到。」

但有条边界：**「删一半代码」「100 倍提速」嘅前提係有测试、能随时回滚**——冇呢两样照抄，等于把「删坏咗都冇人知」写成指令。我自己试过将呢 4 条直接写落团队工程师提示词，实测有效。

## 4. 缺词就摊牌「我缺少词汇」

```
i lack the vocabulary to describe what i want
```

土豆姐冇作曲基础，只能讲「想要 Game Boy 那种切场景丝滑衔接嘅配乐」——直接摊牌让 AI 教术语，再重写需求。佢嘅金句：**「你只能问出你想象得到嘅嘢」**。实例：「打击感调爽一点」AI 无从下手；讲出 `hitstop`（顿帧）佢即刻知道加几十毫秒停顿再弹开。**提示词嘅上限係你嘅词汇量。**

## 5. 让 AI 说人话

```
Restate your last message. Stop using jargon and speak coherently.
State it more simply and concisely, like one human talking to another.
```

同时跑十几个 AI 窗口嘅救星——`/bro` 技能治 AI 爱讲黑话嘅毛病；切回窗口最常用係叫佢「用大白话同步上次之后所有进展，要拍板嘅嘢只俾够做决定嘅精简背景」。

## 6. 让 AI 拿实证，唔接受「我修好了」

```
be empirical
```

光听口头保证没用——录屏截图、性能基线对比、真跑起来先算数。土豆姐名言：**「截图、视频呢类产物，胜过一段听起来合理但可能係错嘅解释。」** 靠呢套实证机制，佢团队单月合并上万改动之余，Grok Bot 冷启动耗时仲降 31%。

## 7. 大胆删掉膨胀嘅规则文档

```
Audit all unstructured agent-facing text in this repo (AGENTS.md, skills,
cursor rules...) and replace as much of it as possible with executable
code, types, lints, and tests. Then prove empirically what text actually
earns its context window.
```

四步：清点所有面向 AI 嘅文字（含字节数）→ 分三类（复述代码嘅删／可机器执行嘅转成 lint+测试后删／不可约判断先留）→ **盲测消融实验**（全量 vs 仅领域 vs 最小指令，各跑 3 次、预注册剪枝规则、独立评委打分）→ 删晒冇通过嘅嘢。佐证数据：Claude Code 官方砍 80% 系统提示词跑分冇降；规则文件 50 行遵循率 94%，堆到 400 行跌到 71%。

配套嘅「纠错倒金字塔」（投入产出比高到低）：改代码架构让错误不可能发生 > 类型/Lint/测试 > 实证验证 > AGENTS.md 纯文字（倒数第二）> 人工逐行看代码（垫底）。

## 总结

7 条串起嚟其实係一套完整心法：**先对齐意图（1、2）→ 再放大目标（3、4）→ 管理 AI 规模（5）→ 用实证收货（6）→ 最后连规则本身都拿实证治理（7）**。记住土豆姐最反直觉嘅一句：唔好再手把手教 AI 点做嘢（塞做菜步骤），直接话畀佢知你要一盘咩味道嘅苹果派。

想睇全部 39 条一手 Prompt 同出处：[poteto.fyi/prompts](https://poteto.fyi/prompts)。视频讲解：[B 站 BV1jnCJzkEvD](https://www.bilibili.com/video/BV1jnCJzkEvD/)（程序员鱼皮）。
