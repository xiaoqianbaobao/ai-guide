---
title: 第一个 Agent 工作流怎么选：能力边界、复核成本与价值验证
description: 把宽泛的 AI 想法拆成可评估的工作单元，区分模型成功、人工验收与真实经济价值，并运行一个透明的容量测算示例。
---

# 第一个 Agent 工作流怎么选：能力边界、复核成本与价值验证

<ArticleHeader module="产品与 FDE" :tags="['产品', '工程', '实战']" reading-time="16 分钟" prerequisite="读过《客户访谈实战》更好；不要求机器学习背景" summary="别先问 Agent 能做什么，先挑一段重复、可检查、可止损的真实工作。本文把任务拆成可试点的单元，教你同时测成功率、复核成本与可兑现价值。" />

> **本文目标：** 读完后，选出一个可以用历史样本或影子模式验证的工作流，写清成功条件、人工责任、失败处理和每周容量价值。所有示例组织、数据与金额均为教学假设。

## 一、不要先自动化一个岗位，先圈定一段工作

“做一个客服 Agent”“让 AI 帮财务”都太宽。一个岗位里通常混着不同风险、不同输入和不同完成标准的任务。把整份工作交给模型，相当于把“收集材料”“判断例外”和“批准付款”一并当作同一件事。

更好的起点是一张**任务卡**：

| 字段 | 需要说清的问题 | 示例：退款规则查询 |
| --- | --- | --- |
| 触发 | 什么时候开始？ | 客服收到退款政策问题 |
| 输入 | Agent 实际能看到什么？ | 已授权的订单摘要与政策文档 |
| 动作 | 它可以做什么？ | 检索政策、整理答案草稿、标注文档版本 |
| 完成条件 | 谁能判断做对了？ | 规则正确、引用可打开、适用版本有效 |
| 失败去向 | 不确定或资料不足时怎么办？ | 停止给结论，转交资深客服 |
| 影响范围 | 错误会造成什么？能否撤回？ | 错误说明可能误导客户；系统不得直接批准退款 |

这张卡把“帮忙查规则”与“决定并执行退款”分开。前者可以先做只读检索；后者涉及钱、授权与不可逆后果，需要独立的业务授权和审批设计。模型提出工具调用，不等于它获得了权限。

```mermaid
flowchart LR
    A[收到问题] --> B[检查身份和资料权限]
    B --> C[检索已授权规则]
    C --> D{证据完整且版本有效？}
    D -->|是| E[生成带引用的草稿]
    D -->|否| F[说明缺少证据并转人工]
    E --> G[客服核对后回复]
    G -.不在本试点范围.-> H[退款审批与执行]
```

第一版应尽量让系统**读、整理、建议**，把写入、批准、付款等副作用留在明确的人类流程里。只有在你能识别身份、检查权限、记录版本、撤销或对账时，才评估是否扩大自治范围。技术细节见[Agent 安全边界](../02-agent-core/agent-security-boundaries)和[企业级 Agent 实战路线](../agent/cases/enterprise-agent-roadmap)。

## 二、读研究报告时，分清“模型能做”与“某团队选择交给它做”

2026 年 11 月 18 日，OpenAI 发布了其研究团队内部 Agent 使用情况报告。报告把任务按研究者估计的人工耗时和工作类别分组，报告中“成功”指模型在**没有人工介入的情况下完成任务**。在 2026 年 8 月 1 日至 10 月 18 日的样本里，`Communicate` 类任务估计成功率为 69%，`Analyze` 为 58%，`Build` 为 43%；任务层面差异更大，例如监控训练运行问题为 79%，编写推理和服务栈代码为 25%。报告也称，估计需要 2–4 小时人工工作的任务，其零干预成功率从 3 月的 23% 升到 10 月的 46%。

这不是“市场上 Agent 的普遍成功率”，更不是你的客户项目会达到的数值。它来自 OpenAI 自己的研究组织、内部工具和任务分布；按时间分组的任务类别也可能改变，报告明确说，成功率变化不全是模型能力变化，也可能是研究者改变了委派任务的选择。使用者判断、抽样、工具环境和验收口径都影响结果。

这个案例真正能教我们的，是**不要用平均数替代任务级证据**。把下面三种结果分开记：

1. **零干预完成：** Agent 在规定条件下独立通过检查，没有人修正或补步骤。
2. **经人工处理后验收：** Agent 给了有帮助的草稿，但人花时间核对、补充或返工后才完成任务。
3. **业务结果改善：** 任务完成更快或更稳，且安全、质量、客户体验等约束没有变差。

如果 Agent 把 20 分钟任务变成“生成 2 分钟 + 18 分钟核对”，就不能宣称节省了 18 分钟。反过来，零干预率不高也不代表产品没有价值：高质量草稿、少漏项、让新员工更快进入状态，都可能有价值，但必须用对应指标证明，不能把人工贡献抹掉。

### 用 Hacker News 讨论发现问题，再回到证据

Hacker News 对 OpenAI 前一版内部研究加速报告的讨论里，有工程师提到：Agent 产出的代码和轨迹如果超过团队审阅能力，就会形成新的瓶颈。评论不是经过验证的测量结果，却提出了一个很实用的核对问题：**产出增加以后，谁来检查它，检查又花多久？** 本文把这当作待验证的假设，不当作事实结论。[查看讨论线索](https://news.ycombinator.com/item?id=49587217)，再以[OpenAI 的原始报告](https://openai.com/index/research-acceleration-jagged-frontier/)和自己的任务记录为准。

### Anthropic 的六个月研究：编码更快，为什么没有完成更多论文？

Anthropic Institute 2026 年 12 月的工作论文把焦点从“个别任务能不能做”转向“整段知识工作有没有完成”。研究招募了 1,208 名北美高校的定量社会科学研究者；在尚未使用 coding agents 的研究者中，随机安排一组获得两个月 Claude Max 账号和 Claude Code 教程，六个月后追踪使用和研究产出。研究称，接受这项安排的研究者更常使用 coding agents，也启动了更多实证项目；但六个月内没有提交或公开更多完成的论文，论文的 LLM 评分质量与投入程度也没有显著区别于对照组。已有经验的早期采用者报告了更好的产出，但他们不是随机分配的，不能把这组差异当成 Agent 的因果效果。[阅读 Anthropic 原始工作论文](https://www.anthropic.com/research/working-papers/2026-03/coding-agents-in-the-social-sciences.pdf)。

论文提出的解释之一是互补任务构成瓶颈：Agent 主要增加编码与数据处理环节的使用，数据获取、研究设计、写作和修订等其他工作仍要完成；如果这些步骤没有一起变快，新增项目会排队，未必转成更多完成品。这是研究者对样本结果的解释，不代表每个团队都会出现同样模式。研究对象限于北美高校定量社会科学，观察期为六个月；论文质量和投入程度主要由 Opus 5.5 评分并用可观测相关指标校验，作者也披露与 Anthropic 的雇佣关系。它不是企业 Agent 产品的销售或 ROI 研究，也不能外推到所有行业和模型。

把它带回企业试点，应该同时画出**用户任务的前后步骤**，并区分可被 Agent 改变的时间、等待外部授权的时间、人工检查时间和返工。下面是一个只用于算术说明的串行示例：编码占 4 小时，Agent 将该步骤缩短一半；其余步骤保持不变。单看编码步骤似乎快了 50%，整段历时则只缩短约 7.4%。它不模拟排队、并行、出错或多项目吞吐，也不是研究结果。

```python
steps = {
    "问题界定": 2.0,
    "编码与分析": 4.0,
    "数据授权等待": 16.0,
    "复核与写作": 5.0,
}

baseline = sum(steps.values())
with_agent = sum(
    hours / 2 if name == "编码与分析" else hours
    for name, hours in steps.items()
)

print(f"基线历时：{baseline:.0f} 小时")
print(f"Agent 后历时：{with_agent:.0f} 小时")
print(f"整段历时变化：{(1 - with_agent / baseline) * 100:.1f}%")
```

预期输出是 `27 小时 → 25 小时`，整段历时缩短 `7.4%`。真实流程中，等待可能与其他任务重叠，复核还可能发现错误；所以试点应使用实际事件时间戳与同口径基线，而不是直接套用这个比例。客户访谈时可以追问：**Agent 加速的步骤结束后，下一步由谁接手？它能否接得上？如果没有加速，真正卡住交付的环节是什么？**

<WorkflowBottleneckLab />

试着把授权等待从 16 小时调到 32 小时，再把编码提速从 2× 提到 4×。你会看到局部节省增加了，但总历时改善幅度可能仍然很小。这个模型的用途是找出值得去现场验证的问题：**目前最慢的步骤是不是 Agent 能影响的那一步？** 如果不是，优先解决交接、授权或等待也许更有效。滑块结果仍是串行假设下的算术演示，不可代替试点测量。

## 三、挑试点：看可观测性、风险和重复频率

不要把维度简单加成一个看似科学的分数。先用下表暴露假设，再由业务负责人确定风险门槛：

| 检查项 | 适合作为第一刀的信号 | 需要谨慎的信号 |
| --- | --- | --- |
| 任务边界 | 输入、输出和停止条件清楚 | 目标模糊，执行中不断改变 |
| 结果可检查 | 有来源、规则、测试或第二人能核验 | 只有“看起来不错”作为标准 |
| 频率与等待 | 常见、耗时，且步骤重复 | 极少发生，接入成本超过处理量 |
| 错误后果 | 错误易发现、可纠正、影响有限 | 财务、法律、安全或客户权益受重大影响 |
| 数据与权限 | 有合法授权的最小数据集 | 权限来源不清，资料含敏感信息或注入指令 |
| 人工复核 | 有明确负责人，核对成本可记录 | 没有人负责，或错误很难被发现 |

第一批候选通常是“**有结构的输入 → 信息整理或草稿 → 人工确认**”，例如按模板整理巡检记录、汇总有权限访问的政策片段、把故障日志归入已有分类。它们只是候选，并非天然安全。相同的“分类”如果决定拒贷、医疗分诊或员工处分，风险就完全不同。

给每个任务指定一个上线等级：

- **A / 只读建议：** Agent 搜索、摘要或起草；不改变业务状态。适合先用离线样本和影子模式测。
- **B / 人工确认后执行：** Agent 准备具体变更，授权人员看到目标与内容后批准。要绑定审批人、目标、内容版本和操作 ID。
- **C / 有界自动执行：** 只适用于低风险、可撤销且经过任务级回归验证的操作；设置权限、金额或数量上限、停止条件和人工升级。

等级是工程与业务共同的决策，不是模型自己判断“我有多自信”。高风险时即使模型置信度很高，也不能绕过组织授权。

## 四、先定分母，再做试点

用一周或一批经过授权的历史任务建立基线，再决定试点。记录每个**符合纳入条件**的任务，不要只挑 Agent 看起来擅长的输入：

```text
task_id,eligible,attempted,accepted,manual_minutes,review_minutes,rework_minutes
T-001,true,true,true,12,3,0
T-002,true,true,false,8,4,6
T-003,true,false,false,15,0,0
```

把未尝试、超时、拒答、转人工、权限不足和失败都保留在分母或明确报告排除原因。否则，团队可能只把容易的问题送给 Agent，最后得到一个很好看的成功率，却不知道剩下的工作有多难。

最少同时查看四项：

1. **覆盖率**：符合条件的任务里，实际交给系统尝试的比例。
2. **任务成功率**：按预先定义的验收标准完成的比例；另报零干预完成与人工复核后完成。
3. **全流程人时**：执行、核对、返工、升级、运维分别用了多久。
4. **风险护栏**：越权、错误引用、漏升级、不可撤回副作用等；严重事件不能被平均耗时收益抵消。

小样本的比例会大幅波动。可以用它发现失败模式和决定下一轮要测什么，但不能据此承诺稳定的全年收益。若要对外声称提升，需记录任务如何抽取、对照如何匹配、任务版本、成功判定人和样本限制。评估应覆盖系统、工具和运行外壳，而不仅是模型，参见[Agent 评估设计](../06-eval-evolution/agentic-eval-design)与[线上评估与回归](../06-eval-evolution/production-evaluation-loop)。

## 五、算清释放的容量，但别把它直接叫“省下的现金”

考虑一支每周处理 500 个同类任务的虚构团队：本周有 350 个任务送给 Agent，315 个经复核通过。原任务每个平均需要 12 分钟；每次尝试平均复核 3 分钟；35 个未通过任务各返工 6 分钟；维护工作流每周 2 小时。假设人力时间价值 120 元/小时，运行费用每周 1,000 元，8,000 元的一次性接入工作按 8 周摊算。

按这些假设：315 个通过任务替代的原始工作约为 63 小时；复核需 17.5 小时，失败返工需 3.5 小时，运维 2 小时，接入摊销相当于约 8.33 小时。净释放容量约 **31.67 小时/周**。按 120 元折算并扣除运行费用，得到约 **2,800 元/周的容量价值估算**。这不是裁员、现金节省、利润或客户愿意支付的证据。团队可能把容量用于更快响应，也可能因复核和维护抵消收益；必须观察实际业务结果。

这里没有把未通过的 35 个和未尝试的 150 个任务算作节省：它们仍由原流程处理。复核与返工按 Agent 尝试量计入，只有人工验收通过的任务才计入被替代的基线工作时间。

下面的脚本把口径写出来。`accepted_tasks` 是人工验收后最终通过的数量；`weekly_run_cost` 是实际费用。函数有意叫 `capacity_value`，不把释放的人时伪装成现金节省。

```bash
python3 examples/delegation-economics/estimate.py
python3 -m unittest discover -s examples/delegation-economics -v
```

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Pilot:
    eligible_tasks: int
    attempted_tasks: int
    accepted_tasks: int
    manual_minutes_per_task: float
    review_minutes_per_attempt: float
    rework_tasks: int
    rework_minutes_per_task: float
    weekly_operations_hours: float
    weekly_run_cost: float
    setup_cost: float
    amortization_weeks: int
    loaded_hourly_cost: float


def estimate_capacity(pilot: Pilot) -> dict[str, float | int]:
    if not (0 <= pilot.accepted_tasks <= pilot.attempted_tasks <= pilot.eligible_tasks):
        raise ValueError("必须满足 accepted ≤ attempted ≤ eligible")
    if not (0 <= pilot.rework_tasks <= pilot.attempted_tasks):
        raise ValueError("返工任务数不能超过尝试任务数")
    nonnegative = (
        pilot.manual_minutes_per_task,
        pilot.review_minutes_per_attempt,
        pilot.rework_minutes_per_task,
        pilot.weekly_operations_hours,
        pilot.weekly_run_cost,
        pilot.setup_cost,
        pilot.loaded_hourly_cost,
    )
    if any(value < 0 for value in nonnegative) or pilot.amortization_weeks <= 0:
        raise ValueError("成本、时间不能为负，摊销周数必须大于 0")

    baseline_hours = pilot.accepted_tasks * pilot.manual_minutes_per_task / 60
    review_hours = pilot.attempted_tasks * pilot.review_minutes_per_attempt / 60
    rework_hours = pilot.rework_tasks * pilot.rework_minutes_per_task / 60
    setup_hours = pilot.setup_cost / pilot.amortization_weeks / pilot.loaded_hourly_cost
    net_hours = baseline_hours - review_hours - rework_hours - pilot.weekly_operations_hours - setup_hours
    capacity_value = net_hours * pilot.loaded_hourly_cost - pilot.weekly_run_cost
    return {
        "attempted_tasks": pilot.attempted_tasks,
        "accepted_tasks": pilot.accepted_tasks,
        "baseline_hours_replaced": baseline_hours,
        "review_hours": review_hours,
        "rework_hours": rework_hours,
        "setup_hours_per_week": setup_hours,
        "net_capacity_hours": net_hours,
        "capacity_value_not_cash_savings": capacity_value,
    }


if __name__ == "__main__":
    example = Pilot(
        eligible_tasks=500,
        attempted_tasks=350,
        accepted_tasks=315,
        manual_minutes_per_task=12,
        review_minutes_per_attempt=3,
        rework_tasks=35,
        rework_minutes_per_task=6,
        weekly_operations_hours=2,
        weekly_run_cost=1000,
        setup_cost=8000,
        amortization_weeks=8,
        loaded_hourly_cost=120,
    )
    for name, value in estimate_capacity(example).items():
        print(f"{name}: {value:.2f}" if isinstance(value, float) else f"{name}: {value}")
```

预期关键输出为：`net_capacity_hours: 31.67`，`capacity_value_not_cash_savings: 2800.00`。示例没有计入业务错误损失、超时重试、折现、采用率变化或现金流；它只是检查测算口径是否把复核、返工和持续维护漏掉了。

### 运行测试

```python
import unittest

from estimate import Pilot, estimate_capacity


class EstimateCapacityTests(unittest.TestCase):
    def setUp(self):
        self.pilot = Pilot(500, 350, 315, 12, 3, 35, 6, 2, 1000, 8000, 8, 120)

    def test_example_includes_review_rework_operations_and_setup(self):
        result = estimate_capacity(self.pilot)
        self.assertAlmostEqual(result["net_capacity_hours"], 31 + 2 / 3)
        self.assertAlmostEqual(result["capacity_value_not_cash_savings"], 2800)

    def test_no_accepted_tasks_does_not_claim_manual_work_replaced(self):
        result = estimate_capacity(Pilot(10, 10, 0, 12, 2, 0, 0, 0, 0, 0, 1, 100))
        self.assertEqual(result["baseline_hours_replaced"], 0)

    def test_inconsistent_denominator_is_rejected(self):
        with self.assertRaises(ValueError):
            estimate_capacity(Pilot(10, 8, 9, 12, 2, 0, 0, 0, 0, 0, 1, 100))


if __name__ == "__main__":
    unittest.main()
```

把数字换成真实试点数据前，先和客户约定“任务完成”的定义、计时边界、哪些任务属于分母、谁来验收和成本包含什么。若人员固定工资没有下降，就报告“可重新分配的人时”或“容量价值”；只有预算、加班、承包费用等真实支出改变时，才计算现金节省。对客户报价还要计入交付、支持、合规与风险缓冲，参见[第一次报价](./pricing-first-offer)。

## 六、从只读影子运行到有限自动化

第一次上线不要一口气把权限开满。用同一批经过批准的样本走三个阶段：

1. **离线回放：** 不连真实写接口，检查引用、格式、拒答和失败原因。保留原始样本、版本、预期结果和人工评分。
2. **影子运行：** 在真实任务上生成建议，但不展示或执行；比较 Agent 输出与业务人员真实处理，记录隐私与权限，不把敏感数据另行复制到测试平台。
3. **人工辅助：** 把草稿给授权员工核对，记录接受、修改、拒绝、耗时和后果。审批要显示确切目标与内容；审批后内容变化必须重新确认。

当任务边界清晰、证据可检查、失败处理可复现后，再讨论有限自动化。每次升级都要保留停止开关和回滚路径。跨上下文的长任务还要留可恢复的进展记录；Anthropic 的[长任务 Harness 研究](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)展示了用初始化与增量交接帮助 Agent 跨会话推进的设计。它解决的是任务连续性，不能替代业务授权或结果验收。

## 七、做完后，留下能反驳自己的试点报告

试点报告至少回答：

- 纳入了哪些任务，哪些没纳入？筛选规则在看结果之前写好了吗？
- Agent 独立完成多少，经人工修改后完成多少，转人工和失败多少？
- 结果质量和原流程如何比较？错误代价是否单独报告？
- 全流程复核、返工、运营与接入成本是多少？谁实际拥有释放出的容量？
- 依据什么证据继续、缩小范围、重做或停止？

若答案只有“模型看起来变聪明了”“平均快了很多”或“Token 花得值”，下一步应该是补齐分母、对照与复核时间，而不是扩权限或讲 ROI。好的 FDE 工作不是证明 Agent 什么都能做，而是找到客户最愿意验证、团队有能力维护的一小段工作。

## 延伸阅读

- OpenAI，[Research acceleration: The jagged frontier](https://openai.com/index/research-acceleration-jagged-frontier/)（2026-11-18）。内部任务级测量；指标、样本和自报价值都有组织与方法边界，不能直接外推为市场 ROI。
- Anthropic Institute，[Coding agents in the social sciences](https://www.anthropic.com/research/working-papers/2026-03/coding-agents-in-the-social-sciences.pdf)（2026-12）。工作论文；随机分组研究中，提供 coding agent 使用条件增加了工具使用和项目启动，但六个月时没有观测到完成论文数与质量的相应提升；样本和行业范围有限，作者披露与 Anthropic 的关系。
- OpenAI，[A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)（2026-01-15）。从业务场景、编排到安全和可靠性的官方实践指南。
- Anthropic，[Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)（2025-11-26）。关注跨上下文的初始化、增量进展和交接。
- Hacker News，[Research acceleration: The view inside OpenAI 讨论](https://news.ycombinator.com/item?id=49587217)。社区意见只用于发现需要核验的问题，不作为效果数据。

**核验记录：** OpenAI 报告按公开页面于 2026-12-10 核对，报告覆盖的最新任务窗口到 2026-10-18；Anthropic 工作论文于 2026-12-11 核对。本文串行步骤时长是教学演算，不是外部实测，也不代表任何客户结果。

## 下一步

先回到[客户访谈实战](./customer-discovery)，确认这段任务确实存在、发生频率高并有明确负责人；再按[产品试点设计与评估](./pilot-to-first-customer)约定对照、验收与退出条件。
