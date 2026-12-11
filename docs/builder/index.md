---
title: Builder：从问题研究到可靠交付
description: Builder 负责把问题变成产品：研究用户与流程、设计方案、研发实现、测试评估、上线运维并持续改进。
---

# Builder：把问题变成可靠产品

在「造与见」里，**Builder 是把问题研究清楚并把解决方案做出来的人**。产品经理、设计师、FDE、研究者、工程师、测试和运维都属于 Builder：他们从不同专业位置共同完成发现、定义、设计、研发、验证、发布和运营。

Builder 不等于“只写代码”。选错问题、漏掉用户流程、没有测失败路径、上线后没人看告警，都可能让一个技术上聪明的方案变成没人敢用的产品。完整的 Builder 能力既包含数学、模型、软件工程，也包含用户研究、产品判断、质量、组织协作和运营。

## 一条 Builder 工作链

```mermaid
flowchart LR
  A[观察用户与工作] --> B[定义问题与需求]
  B --> C[设计产品与系统]
  C --> D[研发与集成]
  D --> E[测试、评估与安全审查]
  E --> F[发布、监测与运维]
  F --> G[复盘并改进]
  G --> B
```

这条链是协作过程，不意味着每个角色必须由一个人承担。每个阶段都要留下证据：用户问题和边界、设计决策、可复现代码、测试结果、运行数据和复盘结论。

## 按你要解决的问题进入

### 01 · 发现问题与定义产品

- [产品与 FDE 模块](/10-product-fde/)：从用户访谈、任务选择到试点假设；这些是 Builder 的问题发现与产品验证工作。
- [设计并评估产品试点](/10-product-fde/pilot-to-first-customer)：建立对照、成本、安全边界和停止条件，让后续销售承诺有可检查的产品证据。
- [从想法到第一个真实客户实践路线](/guide/idea-to-customer)：沿一个教学案例完成发现、定义、构建和试点准备，最后把销售成交交给 Seller 路线。
- [结果优先于功能清单](/10-product-fde/outcome-over-output)：把功能、用户行为和业务结果分开测量。

### 02 · 数学、编程与模型基础

- [数学与模型基础](/models/)：线性代数、概率、优化、CNN 与 GNN，按工作问题选学。
- [Python 入门](/models/python-basics/)：为运行小实验、读懂工程示例建立编程基础。
- [语言模型基础](/01-llm-foundations/)：从 Token、Embedding、Attention 到推理机制。
- [CNN](/models/cnn-from-pixels-to-features)、[图神经网络](/models/gnn-message-passing)与[梯度下降](/models/gradient-descent-from-error)：从计算过程理解现代 AI 系统使用的模型与优化。

### 03 · Agent、知识与上下文

- [Agent 核心机制](/02-agent-core/)、[Memory 体系](/03-memory/)与[多 Agent 系统](/04-multi-agent/)：理解工具、状态、记忆以及分工协作的边界。
- [Agent Skills](/05-tools-frameworks/agent-skills)：把一套可重复的任务流程整理成可发现、可维护的能力包。
- [可互操作的上下文](/05-tools-frameworks/interoperable-context)：阅读行业倡议的中文译意，分析跨 Agent 复用资料时的格式、语义、权限、撤回和验收问题。

### 04 · 工程、测试与运行

- [工具与框架](/05-tools-frameworks/)：MCP、Skills、Harness、框架设计和真实实现。
- [本体论与知识表示](/07-ontology/)：将业务概念、关系和约束表达为可供系统使用的知识结构。
- [自进化 Skills](/08-self-evolving-skills/)：理解如何从执行记录中改进技能，同时控制变更风险。
- [评估与进化](/06-eval-evolution/)：用任务结果、失败样例和线上回归验证系统质量。
- [数据治理](/09-data-governance/)：处理权限、数据边界、留存与审计。
- [Agent 工程闭环](/05-tools-frameworks/agent-engineering-loop)：把长任务、权限、可观测性和故障恢复串起来。

### 05 · 经济学、心理与组织

- [经济、组织与策略专题](/11-economics/)：理解能力、研发投入、组织采用与客户价值之间的转换关系。
- [递归自我改进与 AI 进步速度](/11-economics/recursive-self-improvement-and-ai-progress)：拆解 Anthropic Institute 的反馈模型和预测边界，练习把宏观能力趋势转成能验证、也能被证伪的产品假设。
- [Agent 工作中的注意力瓶颈](/11-economics/agent-attention-queue)：用容量预算、人工复核队列和质量结果，判断增加 Agent 并发是否让真实工作更顺畅。

### 06 · 企业交付与实战

- [企业 Agent 实战路线](/agent/cases/enterprise-agent-roadmap)：从可运行切片走向受控试点与上线验收。
- [互动学习实验室](/guide/labs)：用可操作的实验理解模型、Agent 与产品决策。

## Builder 与 Seller 怎么协作

Builder 对产品和交付负责：理解用户任务、定义需求、设计与研发产品、测试质量、运营系统并持续改进。Seller 在产品具备可讨论的价值主张后负责销售：寻找潜在客户、讲清价值、推进商务沟通、处理异议、谈判并促成合作。

两者会一起面对客户，但工作的目的不同。Builder 的访谈是为了做出正确产品；Seller 的沟通是为了推进购买决策。谈到商业化不代表产品研究就变成销售工作。

## 建议的第一周练习

选一个你熟悉的重复工作，先访谈或观察真实执行者，写下当前流程、现有替代方案、失败代价和权限边界。再做一页需求与验收标准，构建最小版本，至少测试正常路径、无证据、权限不足和工具失败。上线前写清监测指标、人工接管和回滚方式。

如果已经有可试用的方案，再去 [Seller 路线](/seller/) 学如何向合适的客户介绍、报价和推进成交。
