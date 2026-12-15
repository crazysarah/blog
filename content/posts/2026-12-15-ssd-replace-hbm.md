---
title: "SSD 代替 HBM：Kimi 嗰条「以存代算」路线，同一场容易认错嘅热搜"
date: 2026-12-15
tags: ["AI", "推理架构", "SSD", "KV Cache", "Kimi"]
---

最近 AI 圈刷屏嘅一个话题：**用 SSD 代替昂贵的 HBM 显存做推理**。如果你听到嘅版本係「Kimi 用 SSD 代替 HBM」，事实要理清楚——Kimi（月之暗面）确实有呢条技术路线，而且已经实测到「NVMe 追平 DRAM」嘅程度；但传播最广嗰啲震撼数字（176 倍价差、47.6K tok/s），真正主角其实係 MiniMax。呢篇帮你拆开两条线，唔好张冠李戴。

## Kimi 主线一：Mooncake——「以存换算」嘅底座

月之暗面同清华大学发表嘅 [Mooncake 论文](https://arxiv.org/abs/2407.00079)係 Kimi 服务平台嘅架构根基：把「读 prompt（Prefill）」同「生成回答（Decode）」拆成两个集群，再拿 GPU 集群里闲住嘅 **CPU、DRAM、SSD** 组成一个分布式 KVCache 池。核心 Scheduler（Conductor）负责缓存复用、调度、热点复制同过载时嘅提前拒绝。

论文口径：特定长上下文仿真场景相对基线**最高 +525% 吞吐**；真实负载下 Kimi 多处理约 **75% 请求**。注意 525% 係仿真最佳值唔係生产平均值，75% 係「同预算下多接单」，唔係单请求变快。呢个架构入面，SSD 係冷层/大容量层——係「分层」，唔係「完全替换 HBM」。

## Kimi 主线二：MoRI UMBP——SSD 直接跑 Agentic KV，追平 DRAM

[vLLM 官方博客](https://vllm-project.github.io/vllm-project.github.io/_posts/2026-11-23-skip-the-dram-tier.md)（2026-11-23，AMD × Moonshot AI 合作）做咗一个更激进嘅实验：喺 AMD Instinct MI355X 上，用开源 MoRI 库嘅 **UMBP**（统一内存带宽池）把 Kimi-K3 嘅 Agentic KV 缓存**直接放上 NVMe**——跳过 DRAM 大缓存层，DRAM 净留约 80GB 写缓冲（<5%），1.8TB 全 NVMe 池（2× Micron 7450 PRO，`io_uring + Direct I/O` 绕开页缓存）。

结果：同等 1.8TB 容量下，**NVMe 同 DRAM 性能相差不到 1%**（48 并发 +0.3%、70 并发 +0.8%、96 并发 −0.2%），TTFT p90 甚至更好。

点解 SSD 可以追平 DRAM？三个条件叠加：
1. **场景啱**：Agent 会话输入中位 142K token，**96% 以上係重复前缀**——KV 命中率每升 1 个百分点，吞吐约 +10%；
2. **异步预取**：vLLM 把 NVMe 读取藏进 Prefill 排队窗口，解码时数据已经就位；
3. **成本差距夸张**：同样预算，$59k 嘅 SSD 可以存「一整日嘅 KV」，而 $76k 嘅 1.8TB DRAM 只够存 **31 分钟**。

博客明确写住 UMBP 也 powers **Kimi's agentic serving** on AMD Instinct GPUs——呢条係 AMD 同月之暗面共同设计嘅正式路线，唔係第三方脑补。

## 插曲澄清：热搜嗰啲数字，主角係 MiniMax

如果你刷到嘅係「SSD 单 GB $1.25 vs HBM $220（176 倍价差）」「1152 并发全 HBM 崩到 2.1K tok/s，SSD 方案撑住 47.6K tok/s」——嗰套係 **MiniMax** 嘅 MFlashKV（M4，12 月初开源 MIT + 论文）：计算时直接从 SSD 异步读 KV，配合稀疏注意力预取，768 并发下达全 HBM 方案 99.3% 吞吐、延迟同为 14.2ms/token。DeepSeek 嘅 3FS/DeepInfer 亦早就在大规模用 SSD 存 KV。

三条路线（Mooncake 集群级分层、UMBP 单机 NVMe 池、MFlashKV 计算时直读）经常被媒体塞进同一篇「国产大模型用 SSD 降本」叙事，但技术组件同归属完全不同。

## 冷思考：三个保留意见

1. **单价降 99% ≠ 账单降 99%**——HBM 贵在带宽唔只容量，SSD 方案省嘅係「存」嗰部分，I/O、磨损、运维要计入 TCO；
2. **条件苛刻**——呢啲结果高度依赖 Agent 场景嘅重复前缀特征；重负载（池要供给大部分 prompt token）未充分对比；轻负载时 NVMe 加载仲会加约 0.4s TTFT；
3. **复现性**——多数结果係单次运行，M4 权重未公开令外部难以完整复现，部分对比测试口径唔一致。

## 总结

算力受限正在倒逼国产大模型公司「榨干每一滴硬件」：Mooncake 展示咗集群级 KV 分离架构，UMBP 实测证明 NVMe 可以喺 Agent 场景追平 DRAM，MiniMax 则把「计算时直读 SSD」推到开源。呢场「以存代算」嘅本质，係用便宜嘅容量换昂贵嘅带宽——当模型上下文越嚟越长、Agent 会话越嚟越久，呢条路线只会越重要。
