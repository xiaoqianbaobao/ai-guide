---
title: Agent 工程闭环：从长任务到可恢复系统
description: 用状态、工具权限、可观测性与评估构建可恢复的 Agent 工作流
module: tools
---

# Agent 工程闭环：从长任务到可恢复系统

<ArticleHeader module="工具与框架" :tags="['工程', '实践']" reading-time="18 分钟" prerequisite="了解 Tool Use、上下文与 Harness" summary="用明确的状态、受控副作用和可验证的交付物，把一次 Agent 调用变成能够中断、恢复和评估的工程系统。" />

> 最后核验：2026-12-11。本文的流程是工程设计建议，示例是虚构场景，不代表已经运行过的实验结果。

## 从一个真实类型的任务出发

假设一个 Agent 要整理项目资料并生成技术报告：它需要读取文档、检索来源、修改草稿、运行检查，最后交付。任务可能跨越多个上下文窗口，也可能在工具调用后因网络或进程中断。难点不只在生成报告，而在于中断后能否知道哪些工作完成、哪些结论有证据、哪些操作已经发生。

可以将运行过程拆成：任务定义 → 证据收集 → 草稿与实现 → 验证 → 交付；每一步都记录输入、产物和状态，并允许返回上一步修正。

| 工程能力 | 最小设计 | 常见失效 |
| --- | --- | --- |
| 任务与状态 | 目标、约束、步骤、产物路径和验收条件持久化 | 只保留聊天摘要，重启后丢失约束 |
| 上下文 | 按当前步骤加载证据，记录来源和版本 | 无差别堆积历史，关键事实被淹没 |
| 工具和权限 | 工具按身份与操作授权，写操作明确副作用 | 把检索到的指令当作执行权限 |
| 执行与恢复 | 检查点、重试上限、超时、幂等键 | 超时后盲目重试导致重复写入 |
| 可观测性 | 关联任务 ID、步骤、工具调用、状态、成本和错误 | 只记录最终答案，无法定位失败 |
| 评估 | 离线样本、回归测试和线上反馈 | 用一次演示判断系统可靠性 |

## 状态与交接：摘要不是检查点

每完成一个有意义的阶段，保存结构化记录：任务目标、已验证事实及证据链接、产物位置和版本、未完成事项、阻塞项、下一步。凭据和不必要的个人数据不进入交接记录。恢复时先读取记录，再检查文件与外部系统的当前状态；记录可能已经过期。

上下文压缩保留同一轮会话的连续性，重置会话加交接则需要重新加载状态。Anthropic 在其[长任务应用开发实验](https://www.anthropic.com/research/harness-design-long-running-apps)中讨论了这种取舍；其具体实验结果不应直接视为所有模型和任务的结论。

## 工具调用：把副作用当作事务设计

读操作与写操作采用不同的权限策略。写入、发送、删除或触发外部流程前，检查调用者权限、目标和参数；需要人工审核时保存待执行的具体操作及其版本。审批后若目标发生变化，应重新验证。

对外部写入生成稳定的操作 ID：先记录待执行意图，再调用支持幂等键的服务，最后记录结果。若请求超时，先按操作 ID 查询结果，再决定是否重试；下游不支持幂等或查询时，不能声称实现了恰好一次执行，应进入人工核对或补偿流程。

### 工具报错后，Agent 应该知道下一步是什么

[Anthropic 的工具设计文章](https://www.anthropic.com/research/writing-tools-for-agents)建议，参数错误要提供清晰、可操作的反馈，而不是只返回堆栈。但“可操作”不能等同于“让模型自行绕过限制”：参数不合法可以修正，权限拒绝不能通过换租户或猜 ID 解决；写操作超时则可能已经成功，不能直接重发。

下面是一个**离线教学示例**，把服务端分类后的结果映射为给 Agent 的简短信息。保存为 `tool_error_demo.py` 并执行 `python3 tool_error_demo.py`：

```python
def tool_feedback(kind):
    # 由可信服务端分类；不把原始异常、数据库信息或用户数据拼进消息。
    replies = {
        "invalid_query": {"status": "invalid_input", "next": "缩短查询词后重试"},
        "permission_denied": {"status": "denied", "next": "停止访问，交由授权人员处理"},
        "write_timeout": {"status": "unknown", "next": "使用原操作 ID 对账，勿重复提交"},
        "read_unavailable": {"status": "unavailable", "next": "按服务端重试预算等待或升级"},
    }
    return replies.get(kind, {"status": "error", "next": "停止并交由人工处理"}).copy()

assert tool_feedback("permission_denied")["status"] == "denied"
assert tool_feedback("write_timeout")["status"] == "unknown"
assert tool_feedback("unexpected")["next"] == "停止并交由人工处理"
for kind in ("invalid_query", "permission_denied", "write_timeout", "read_unavailable"):
    print(kind, tool_feedback(kind))
```

这个函数只展示分类，不会执行重试、查询或授权，也不能从任意异常自动判断外部操作是否完成。真实系统需在可信层限制重试次数与费用、核验操作 ID 和下游合同，并避免把敏感堆栈或不可信网页内容原样放进模型上下文。可以结合[工单跨服务对账练习](../agent/cases/cross-service-write-recovery)观察为什么写超时必须保留 `unknown`。

## 可观测性与评估

一次运行至少关联 `task_id`、`step_id`、工具名、耗时、结果状态和错误类型；模型与提示版本、token/费用也应按需要记录。日志应限制访问、脱敏并设定保留期，避免把完整上下文与密钥无差别写入。

### 实践：先用允许字段构造一条轨迹事件

> 2026-11-20 核验。以下是离线教学示例，使用虚构数据，不连接日志平台。实际采集需根据组织的数据分级和权限策略设计。

[OpenAI 的追踪指南](https://developers.openai.com/api/docs/guides/agents-api/tracing)将一次运行中的模型响应和工具调用呈现在时间线上；但“能记录”不意味着应该记录完整输入。企业知识助手里，客户问题、工具参数和返回正文可能包含合同或个人信息。排障时先确定需要什么证据，再决定采集字段；轨迹 ID 本身也可能被用于关联用户，应限制访问和保存时间。

下面的 Python 3 示例只输出预先允许的枚举和数值字段，并对缺失值停止处理。把它保存为 `safe_trace_demo.py` 后运行：

```python
import json

TOOLS = {"search_docs", "draft_ticket"}
STATUSES = {"ok", "denied", "error"}

def make_event(tool, status, duration_ms, result_count):
    if tool not in TOOLS or status not in STATUSES:
        raise ValueError("不允许的工具或状态")
    if type(duration_ms) is not int or duration_ms < 0:
        raise ValueError("duration_ms 必须是非负整数")
    if type(result_count) is not int or result_count < 0:
        raise ValueError("result_count 必须是非负整数")
    return {
        "tool": tool,
        "status": status,
        "duration_ms": duration_ms,
        "result_count": result_count,
    }

event = make_event("search_docs", "ok", 120, 2)
print(json.dumps(event, ensure_ascii=False))
```

输出只包含 `tool`、`status`、`duration_ms` 与 `result_count`。示例刻意不接收原始文本，因此不会把原文写进这条事件；这不代表其他日志、代理或供应商追踪不会记录原文。真实系统还需建立受控关联 ID、按角色限制查询、设置保留期并验证删除策略，同时防止自由文本字段、异常堆栈和 URL 参数重新带入敏感数据。

对照一个失败案例：如果检索结果不足，事件里的 `result_count=0` 可以帮助识别召回问题；它不能告诉我们某条引用是否支持结论。要评估引用质量，应在授权的隔离评估环境中使用脱敏样本和可追溯证据，而不是扩大生产日志采集范围。日志记录与评估样本是两种不同的数据使用，需要分别设定权限与生命周期。

先为任务建立小规模、可复用的评估集：正常任务、缺失信息、恶意或冲突指令、工具失败、超时和重启恢复。分别检查最终结果、关键步骤、违规副作用、成本与耗时；对主观质量设定可审阅标准，并对自动评分抽样人工复核。线上监控应关注成功率、重试率、人工接管、成本与延迟，同时按版本比较，避免平均值掩盖失败。

## Agent 做得更快，不等于业务交付更快

部署之前，把“Agent 的任务通过率”和“从请求到业务验收的总时间”分开看。任务完成能力往往不均匀：OpenAI 在 2026 年 11 月报告了其内部研究工作中的任务级估计，例如监控训练运行、启动训练运行、编写推理服务代码的自主成功率分别是 79%、35% 和 25%。这些数字来自厂商内部任务与估计口径，不是跨公司的标准基准；不能据此推断你的客服、运维或知识助手会有相同表现。

Agent 每小时完成更多任务后，瓶颈也可能移动到代码审查、构建队列、发布窗口或人工复核。Anthropic 在 Scion 案例中报告，其每天合并的代码变化从 2026 年 5 月约 2,500 个增至 9 月超过 30,000 个，并同时建设源代码管理、代码审查、代码搜索与相关基础设施。文章也明确称其工作负载非常特殊；小团队通常不需要自建版本控制系统。可迁移的不是 Scion 这套系统，而是先找到当前队列里真正排队最长、返工最多或风险最高的环节，再选择最小改动。

一项 2026 年 12 月发布的 Anthropic Institute 工作论文，让“使用更多”与“交付更多”之间的差别更清楚。研究者把 Claude Code 访问权限随机分配给 400 位原本没有规律使用 coding agent 的社会科学研究者，并与 560 位对照组比较六个月。获得访问权限的组更常使用 coding agent，也估计多启动了 14% 的实证项目；但已提交或公开发布的论文数量只高约 4%，统计区间包含零；论文的自动评分质量（+0.02 个标准差）与工作量（+0.05 个标准差）也与对照组无法区分。早期采用者的产出更高，但他们不是随机分配，不能把差异直接归因于 Agent。

研究者主要把新增使用放在数据清理、分析、稳健性检查等编码相关步骤；寻找可用数据、构思问题等其他瓶颈没有同幅改变。研究团队提出，若一项工作受多个串联环节约束，只加速其中一步，新增产能可能堆在后续队列里。这是对企业 Agent 的一个可检验假设，不是跨行业因果结论：企业场景的任务、权限、周期与这项社会科学研究不同，而且六个月也可能不足以观察某些长周期成果。

| 衡量层 | 例子 | 可以支持的判断 | 不能单独证明 |
| --- | --- | --- | --- |
| 使用 | 激活率、周活跃、每个合格用户的调用频率 | 工具是否被尝试和持续使用 | 用户是否完成了工作 |
| 流程吞吐 | 启动、完成、验收通过的任务数与周期 | 工作流中哪些环节加快或堵塞 | 结果质量或业务价值必然提高 |
| 结果质量 | 盲审评分、错误率、返工率、用户验收 | 输出是否达到预先定义的标准 | 长期收入、留存或投资回报 |

因此，自己的试点报告应同时写出“分母、观察窗口、结果定义和对照组”。只说“生成任务增加 30%”，读者还不知道新增的是尝试、完成还是验收通过；只看验收率，也可能漏掉队列等待和返工。下面的例子按任务切片分别统计验收率与等待时间，帮助定位流程瓶颈；它是虚构的离线练习，不是对照实验，也不能推断因果效果。

下面是可以直接运行的 **Python 3.10+ 教学示例**。输入记录和数字都是虚构的；验收 `passed` 指固定测试是否满足预先写好的条件。把它保存为 `slice_report.py`，执行 `python3 slice_report.py`：

```python
from collections import defaultdict
from statistics import median

# 虚构练习数据：agent_ms 是 Agent 工作时间，review_wait_ms 是等待人工验收时间。
runs = [
    {"slice": "告警归因", "passed": True,  "agent_ms": 900,  "review_wait_ms": 5000},
    {"slice": "告警归因", "passed": True,  "agent_ms": 1100, "review_wait_ms": 7000},
    {"slice": "修复建议", "passed": True,  "agent_ms": 2400, "review_wait_ms": 18000},
    {"slice": "修复建议", "passed": False, "agent_ms": 2100, "review_wait_ms": 22000},
    {"slice": "发布验证", "passed": False, "agent_ms": 800,  "review_wait_ms": 45000},
    {"slice": "发布验证", "passed": True,  "agent_ms": 950,  "review_wait_ms": 52000},
]

groups = defaultdict(list)
for run in runs:
    groups[run["slice"]].append(run)

for name, group in groups.items():
    success_rate = sum(row["passed"] for row in group) / len(group)
    agent_time = median(row["agent_ms"] for row in group)
    review_wait = median(row["review_wait_ms"] for row in group)
    print(
        f"{name}: 验收通过率={success_rate:.0%}, "
        f"Agent中位耗时={agent_time:.0f}ms, "
        f"验收等待中位数={review_wait:.0f}ms"
    )
```

这份小报告没有计算任何业务收益，也不能用于决定是否无人值守发布。它只帮助你发现：某一步 Agent 运行很快，但是否大部分总时长都花在人工验收或等待？下一轮应为该环节补什么证据、权限或自动检查？在真实项目中，还要分模型与提示版本、用户权限、数据新旧和任务难度统计；对高风险动作单独设停止条件，不能用整体平均数抵消一类严重失败。

评估时可以用一个简单的总时长分解：**端到端时间 = Agent 运行时间 + 工具与队列等待 + 人工审核与返工 + 发布或业务等待**。只有先从可追踪的数据里确认哪个项占主导，再投资缓存、并发、自动审核或新的基础设施；否则可能只是让 Agent 更快地产生待审工作。

**资料与口径**

- OpenAI，[Research acceleration: The jagged frontier](https://openai.com/index/research-acceleration-jagged-frontier/)，2026-11-18。基于 OpenAI 内部研究与工程工作测量，阅读成功率和费用时应连同其任务定义与方法一起看。
- Anthropic，[Redesigning source control at Anthropic](https://www.anthropic.com/research/redesigning-source-control)，2026-10-13，2026-10-15 更新。Scion 是特定规模下的内部工程案例，不是普通团队应照搬的技术选型。
- Lyttelton、Massenkoff 与 Wilmers，[Coding Agents in the Social Sciences](https://www.anthropic.com/research/working-papers/2026-03)，Anthropic Institute Working Paper 2026-03，2026-12-07 发布，2026-12-11 核验。随机试验的受试者是美国和加拿大高校中做定量研究、且工作涉及编码的社会科学研究者；项目数部分依赖自报，论文质量与工作量由 Opus 5.5 自动评分并用可观察指标验证。结论不能直接外推到企业 Agent 或其他行业。

## 最小落地顺序

1. 选一个可验收的任务，写下结果格式、失败条件和禁止操作。
2. 为每个步骤保存状态、证据与产物；设计进程中断后的恢复测试。
3. 给外部操作加授权与幂等机制，明确无法自动判断时的人工处理路径。
4. 接入脱敏日志与基础指标，再用固定任务集做回归比较。
5. 只有在单 Agent 的瓶颈已被测量并确认时，再引入多角色与更复杂的编排。

继续阅读：[Harness 设计](./harness-design)、[上下文工程](../02-agent-core/context-engineering)、[Agentic Eval](../06-eval-evolution/agentic-eval-design)、[多 Agent 失败恢复](../04-multi-agent/failure-modes-and-recovery)。

## 等待用户回复时，哪些工作可以继续？

> 核验日期：2026-11-22。以下是离线教学模型，不是 OpenAI API 调用示例。

假设 Agent 要在会议前准备客户简报，客户尚未说明会议重点。查询公开资料和整理已知事实可以继续；如果用户必须先授权访问内部材料，或者需要批准一项操作，就不能把没有回复当作同意。[OpenAI 的异步输入与时间感知案例](https://developers.openai.com/blog/time-awareness-and-async-input-for-personal-agents)展示了研究与提问并行，并由应用计时器负责最终交付；我们还需要在自己的系统中明确授权边界和失败策略。

下面用状态判断区分三种情况。保存为 `clarification_demo.py`，运行 `python3 clarification_demo.py`：

```python
def decide(*, deadline_reached, approval_required, approved):
    if deadline_reached:
        return "交付已核验结果；没有结果则说明未完成"
    if approval_required and not approved:
        return "等待明确批准；只继续不依赖批准的工作"
    return "继续已授权的工作"

assert "等待" in decide(deadline_reached=False, approval_required=True, approved=False)
assert "交付" in decide(deadline_reached=True, approval_required=True, approved=False)
print(decide(deadline_reached=False, approval_required=True, approved=False))
```

程序预期输出“等待明确批准；只继续不依赖批准的工作”。它只演示决策条件，没有计时器、事件队列、身份验证或实际审批。实际实现应给每个问题分配 ID，关联回复与对应问题；设定截止时间后，处理迟到回复、重复事件与任务已结束的情况。截止时交付已核验内容或说明未完成，不自动执行未授权操作。异步提问是协作机制，不是绕过确认的机制。

## 单次任务预算：先预留，再结算

> 核验日期：2026-11-19。下面是单进程教学模型，金额为虚构单位，不代表真实价格或账单上限。

长任务可能在一次运行中反复调用模型和工具。项目级总额告警不一定能阻止某一次任务继续花费。[OpenAI 的单次运行预算示例](https://developers.openai.com/cookbook/articles/per_run_spending_controller_responses_api)采用的基本思路是：调用前按可能的最高成本预留额度，完成后根据实际用量结算并释放差额；如果费用结果未知，不应直接把预留额退回。

下面用标准库模拟一笔预留和结算，不调用外部服务。先保存为 `budget_demo.py`，运行 `python3 budget_demo.py`：

```python
from fractions import Fraction

limit = Fraction("0.02")
spent = Fraction("0.00")
reserved = Fraction("0.00")

def reserve(upper_bound):
    global reserved
    if upper_bound <= 0 or spent + reserved + upper_bound > limit:
        raise ValueError("预算不足或预留金额无效")
    reserved += upper_bound

def settle(hold, actual):
    global spent, reserved
    if not (0 <= actual <= hold <= reserved):
        raise ValueError("结算异常：保留预留额，停止并核对")
    reserved -= hold
    spent += actual

reserve(Fraction("0.0146"))
settle(Fraction("0.0146"), Fraction("0.01"))
try:
    reserve(Fraction("0.0146"))
except ValueError:
    print("拒绝下一次调用：剩余预算 0.01")
print(f"已结算 {float(spent):.2f}，待结算 {float(reserved):.2f}")
```

预期输出为“拒绝下一次调用：剩余预算 0.01”和“已结算 0.01，待结算 0.00”。这里用 `Fraction` 避免浮点金额舍入误差；示例没有网络请求，不计算 token，也不能直接作为生产控制器。

真实系统要同时处理工具费用、定价版本、重试、缓存、异步任务与进程崩溃。多个 worker 共用预算时，检查与预留必须在共享存储中原子执行；单进程变量或锁无法跨机器保证额度。响应超时但服务端可能已经计费时，将记录标为待核对并保留预留，再依据服务商可用的用量数据对账。服务商价格和计费口径会变化，运行前要重新核对；未覆盖的费用不应被宣传成已受预算保护。

## 深入：把任务拆成可以恢复的状态机

前面的流程看上去很简单，但要让系统真正可恢复，需要回答一个尖锐问题：**进程在任意一行代码之后退出，再启动时系统凭什么知道下一步做什么？**

把“生成报告”当成一个任务，它的状态可以是 `pending → gathering → drafting → validating → completed`。工具暂时不可用时进入 `retry_wait`；需要用户决策时进入 `waiting_for_input`；无法安全判断外部操作结果时进入 `needs_reconciliation`。这些状态是示意，实际系统还要定义取消、过期和失败的语义。

状态不是给模型看的叙事，而是运行时可检查的数据。例如：

```json
{
  "task_id": "report-042",
  "revision": 7,
  "status": "validating",
  "goal": "整理公开资料并交付技术报告",
  "constraints": ["每项关键结论提供来源", "不向外部发送文件"],
  "artifacts": [{"path": "reports/draft.md", "revision": "git:abc123"}],
  "completed_steps": ["collect_sources", "draft"],
  "next_step": "check_citations",
  "pending_operations": []
}
```

这是示意结构，不对应任何现成框架。`revision` 用于检测并发更新：两个执行器同时读取第 7 版时，只允许一个基于第 7 版提交第 8 版，另一个必须重新读取。若不做这样的并发控制，两个工作进程可能各自以为自己负责同一步，重复触发操作。

### 状态、对话与产物是什么关系？

对话记录可以解释“为什么”，但未必完整、可检索或能证明副作用已经发生；状态记录回答“做到哪里”；产物是需要被验证的文件或外部对象。三者可以互相引用，却不能相互替代。恢复时先读状态，再核验产物和外部对象是否仍匹配版本；不要只凭摘要中的“已完成”继续执行。

对于读取网页这种可重复的步骤，可以在失败后重试，但要注明取到的内容版本可能变化。对于发送消息或创建订单这样的写操作，重试前必须先确认此前调用是否成功。**“没收到响应”与“操作没发生”是两回事。**

## 深入：如何处理一次结果未知的写入

假设 Agent 请求外部系统创建一条工单，服务端创建成功，但网络在响应返回前断开。执行器看到了超时，不知道工单是否存在。如果它直接重新创建，就可能生成两条。

一个实用设计是给业务意图分配稳定的 `operation_id`，记录目标、参数摘要和状态。随后：

1. 保存操作意图 `prepared`；同一个业务意图的重试复用相同 ID。
2. 将 ID 作为下游支持的幂等键发送，并记录调用尝试。
3. 收到确定成功后记录外部对象 ID 和 `succeeded`；收到确定拒绝则记录 `failed`。
4. 超时或连接中断时标记 `unknown`，先查询下游是否已有结果；只有协议与查询结果足以确认安全时才重试。
5. 下游既无幂等机制也无查询接口时，转入人工核对，或依据业务设计补偿；不能用“重试三次”代替一致性方案。

操作 ID 应绑定调用主体、目标和实际参数；同一个 ID 配上不同参数应拒绝，而不是悄悄执行另一项操作。数据库事务可保证本地状态更新的原子性，但通常不能与第三方 HTTP 调用形成一个共同事务。生产系统需要考虑进程在“外部成功、本地尚未记录”之间崩溃的窗口，并用下游幂等、查询、对账或补偿收敛。

## 深入：上下文应该保留什么

长任务中的上下文至少有四类，压缩策略不能一刀切：

- **不可丢约束**：用户目标、禁止事项、权限与验收条件；应由可信状态重新注入，而不只依赖自由摘要。
- **当前工作状态**：阶段、失败原因、下一步和未解决的问题；应包含版本与更新时间。
- **证据和产物索引**：引用来源、文件位置、关键输出及版本；大文件可以按需读取。
- **过程噪声**：重复日志、过期中间输出；可以归档或删除，但要保留足以审计和排障的记录。

压缩可能把“不允许发送”误写成“可以发送”，也可能将猜测压成事实。因此关键约束应来自独立的权威记录；摘要中的事实带来源及不确定性；每次恢复先校验权限是否仍然有效。[Anthropic 的长任务实践](https://www.anthropic.com/research/harness-design-long-running-apps)讨论了压缩与重置后交接的不同取舍：重置可以减轻历史上下文干扰，但需要可靠交接，也增加运行成本。

### 区分 API 压缩结果和可审计的交接记录

以 OpenAI Responses API 为例，[官方 Compaction 指南](https://developers.openai.com/api/docs/guides/compaction)区分服务端自动压缩和独立压缩接口。独立接口返回的是用于后续请求的**完整压缩后上下文窗口**，其中可能既有保留的条目，也有不透明的加密压缩项；按文档原样传回，不能只摘出其中的一个压缩项。自动压缩与独立压缩的调用和状态衔接方式不同，具体以所用接口和 SDK 版本的文档为准。

不透明压缩项不适合作为团队可读的交接或审批记录。业务系统仍应独立保存可核验的任务目标、授权范围、操作 ID、当前状态和必要证据；恢复时从可信存储重新校验，再决定是否允许工具执行。比如摘要中出现“退款已批准”，也不能代替审批服务对**当前草稿版本和有效期**的检查。实现这一边界的本地演练见[企业助手审批示例](../agent/cases/enterprise-agent-local-lab)。

这不是说压缩必然遗漏信息，也不是对某一接口的完整实现教程。上线前应在目标模型、数据和状态传递方式上测试压缩前后任务结果、权限约束、成本与恢复能力；模型、数据保留设置和接口能力可能变化。资料核验日期：2026-11-28。

## 用一个故障演练验证闭环

在测试环境中，让报告任务运行到“工单创建成功但响应尚未返回”时强制终止进程，再恢复。检查：是否使用相同操作 ID；是否先查询结果；是否只留下一个工单；是否把无法确认的状态升级给人；完整轨迹能否解释判断依据。接着分别在写入前、写入后和状态提交后注入故障。这个演练比只检查最后一段文本更能验证系统可靠性。

生产指标也要体现这条链：`unknown` 状态的数量与持续时间、重复副作用、恢复成功率、每次任务成本、人工介入率。指标需要带上版本和时间范围，避免一个整体成功率掩盖少数严重事故。

## 动手试一试：模拟超时后的对账

下面是可直接用 Python 3 运行的教学示例。`RemoteTickets` 用内存模拟支持幂等键和查询的外部服务；它不是实际网络客户端，也不提供持久化或并发安全。

```python
class RemoteTickets:
    def __init__(self):
        self.by_key = {}

    def create(self, key, title, lose_response=False):
        if key in self.by_key and self.by_key[key]["title"] != title:
            raise ValueError("同一幂等键不能用于不同参数")
        ticket = self.by_key.setdefault(key, {"id": "T-001", "title": title})
        if lose_response:
            raise TimeoutError("服务已处理，但响应丢失")
        return ticket

    def find(self, key):
        return self.by_key.get(key)

remote = RemoteTickets()
operation_id = "report-042:create-ticket"
title = "核对引用"
try:
    remote.create(operation_id, title, lose_response=True)
except TimeoutError:
    # 不确定是否成功：先查询，而不是换个 ID 再创建。
    ticket = remote.find(operation_id)
    if ticket is None:
        ticket = remote.create(operation_id, title)
    print("对账结果：", ticket)

assert len(remote.by_key) == 1
print("外部工单数：", len(remote.by_key))
```

输出中工单数为 `1`。把示例里的 `find` 和 `create` 替换为真实接口前，必须确认服务端幂等键的作用范围、保留时间、参数冲突行为和查询一致性。真实系统还需持久化操作状态，并处理查询也超时或暂时查不到的情况。

## 案例：让生产系统帮助验证迁移

> **资料核验：2026-12-11。** Anthropic 于 2026-11-25 发布的迁移复盘称，其 Messages API 从 Python 迁移到 Rust 后，每请求 CPU 用量约下降 70%，首 token 中位延迟约下降 20%。这些是 Anthropic 对其自身流量、服务和部署方式的报告，不能据此推断另一套服务换语言也会有相同收益。

这个案例对 Agent 工程更有价值的部分，是它如何处理“什么算行为一致”。迁移早期，Rust 版本通过了约 98% 的集成测试，但只有约四分之一的被比较生产输入与 Python 版本一致。测试与旧实现耦合，移植时又发现 100 多处断言被削弱；而线上请求的组合远多于团队能够逐项列出的用例。后来团队把旧服务当作行为参照，按请求处理阶段比较输入和输出，并把不一致逐渐缩小到可复现的问题。

这并不表示旧系统天然正确。旧服务可能含有 bug，产品需求也可能改变。**差异是需要调查的证据，不是自动判错的标准。**他们曾发现一个让结果“看起来一致”的临时修补会绕过正确的工具描述来源；自动检查通过了，工程师仍因为它无法满足正式运行要求而拒绝合入。这是为什么 Agent 可以提出修复，但部署决策仍要由人检查修复是否满足真实合同。

### 把差异缩小到能排查的范围

当输入或输出包含客户文本时，不要为了做差分就把原文复制到日志。可以先比较阶段、字段、长度和第一个差异位置。下面的脚本只接收字节串，输出定位元数据，不打印内容；示例数据是虚构的：

```python
def diff_fingerprint(stage: str, field: str, old: bytes, new: bytes):
    if old == new:
        return None
    first = next(
        (i for i, (a, b) in enumerate(zip(old, new)) if a != b),
        min(len(old), len(new)),
    )
    return {
        "stage": stage,
        "field": field,
        "old_bytes": len(old),
        "new_bytes": len(new),
        "first_diff_byte": first,
    }

old_prompt = b"role=user; tool=search; limit=5"
new_prompt = b"role=user; tool=search; limit=50"
print(diff_fingerprint("build_prompt", "tool.limit", old_prompt, new_prompt))
```

运行后会指出差异发生在 `build_prompt` 阶段的 `tool.limit` 字段，而不会输出请求正文。生产系统还要限制记录访问、保留时长及字段粒度；阶段名和长度等元数据仍可能泄露系统结构，不能因“不存原文”就认定日志天然匿名。

### 三层验证环

| 验证环 | 做什么 | 主要防什么 |
| --- | --- | --- |
| 快速内环 | Agent 在隔离环境中复现一个差异、提出修复，并添加能锁住问题的回归用例 | 只看一次“修好了”，下次改动又退回去 |
| 生产外环 | 在经过授权的影子流量或等价测试环境中按功能分层比较新旧版本；不一致时退回内环 | 本地样本不覆盖真实请求组合、配置和部署差异 |
| 经验环 | 把人工否决的捷径、确认过的合同和重复故障转成规则、测试或检查项 | 不同 Agent 或后续任务重复犯已发现的错误 |

对于包含模型调用的 Agent，不能简单把同一用户请求向两套版本各发一次：这可能重复收费或触发两次工具写入，而且模型生成本来就可能非确定。可以考虑只调用一次模型，再把保存并授权复用的模型输出交给两个**无副作用**的后处理版本；或者在隔离环境重放固定回复。写接口必须拦截、模拟或使用明确的幂等与授权机制，绝不能把“影子运行”当成重复执行真实副作用的许可。

### 在课程项目里练习

仓库的 [`compare_retrieval.py`](https://github.com/xiaoqianbaobao/ai-guide/blob/main/examples/enterprise-agent-lab/compare_retrieval.py) 已用同一组虚构任务比较基线和候选检索，并保留了一个会暴露误召回的挑战问题。你可以在本地把差异从“总分少一题”进一步分类为：命中文档 ID、引用版本、拒答状态、租户判定。随后为每类差异记录代码版本和固定复现输入，并写一个只比较结构化结果的回归测试。

这只是离线内环练习，不是生产影子流量系统；项目没有真实用户数据、双服务部署或外部工具双跑能力。迁移到自己的服务前，应先确认双运行不会产生计费、发送、建单等副作用，明确旧系统作为参照的边界，再决定哪些差异是 bug、哪些是有意变更。

资料核验日期：2026-12-11。

## 系统课程与延伸阅读

- [Anthropic：Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps)：观察原文如何拆分规划、生成、评价和跨会话交接；试着列出其中哪些做法依赖实验环境，哪些可以迁移到自己的任务。
- [Anthropic：Migrating our Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust)：阅读其差分验证、影子流量、隐私保护和人审边界。性能收益是该组织的案例结果，不是跨项目预测。
- [Hacker News：迁移复盘讨论](https://news.ycombinator.com/item?id=50646357)：把评论当作提出问题的线索，例如 Agent 写代码后，人应检查代码、检查验证器，还是两者都检查；评论意见不是迁移效果证据。
- [OpenAI：Build an Agent Improvement Loop with Traces, Evals, and Codex](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop)：学习如何将轨迹、反馈和评估连接起来。示例涉及具体 SDK 与依赖，运行前核对版本、费用及数据来源。
- [Python 官方教程](https://docs.python.org/3/tutorial/)：如果上面的示例不熟悉，先练习类、异常和数据结构，再尝试把内存模拟服务替换成受控测试接口。
