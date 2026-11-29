---
title: Transformer 如何工作：中文互动实验
description: 用五个互动练习理解位置、注意力、层结构、KV Cache 和采样。
prev: false
next: false
---

# Transformer 如何工作：中文互动实验

从输入向量到下一个 token，按顺序操作五个环节。每一节先改变条件，再观察计算或结构变化；示例都在浏览器中运行，不需要账号或 API。

<TransformerWorkshop />

## 继续深入

- [Self-Attention 与 QKV](../01-llm-foundations/chapter-03-self-attention-qkv)：深入推导分数、遮罩和输出。
- [KV Cache 与自回归推理](../01-llm-foundations/chapter-06b-kv-cache-and-autoregressive-decoding)：了解缓存、计算与显存的权衡。
- [Transformer 专题导读](../01-llm-foundations/)：按章节系统学习训练与推理。

本实验参考 [LeeStack 的 Transformer 实验](https://leestack.dev/labs/transformer/)的分步互动思路，由本站独立设计中文说明和计算示例；具体假设和简化范围写在各节中。
