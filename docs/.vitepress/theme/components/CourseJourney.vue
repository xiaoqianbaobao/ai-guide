<script setup lang="ts">
import { ref } from 'vue'
import { withBase } from 'vitepress'

const stages = [
  {
    number: '01', name: '发现问题', lens: 'BUILDER / 需求研究',
    outcome: '一张带有事实、反例和待验证假设的问题卡。',
    question: '谁正在经历这个问题？他们现在怎样完成这项工作？',
    link: '/10-product-fde/customer-discovery', linkText: '先练一次客户访谈'
  },
  {
    number: '02', name: '搭出原型', lens: 'BUILDER / 产品与原型',
    outcome: '一个可在本地运行的知识查询、审批与模拟工单闭环。',
    question: '哪些步骤适合自动化，哪些决定仍应由人做？',
    link: '/agent/cases/enterprise-agent-local-lab', linkText: '运行本地企业助手'
  },
  {
    number: '03', name: '接入模型', lens: 'BUILDER / 模型工程',
    outcome: '一份调用轨迹，说明模型何时选择工具、何时应停止。',
    question: '模型输出怎样被转成受约束、可检查的动作？',
    link: '/agent/cases/enterprise-agent-model-tool-loop', linkText: '拆解只读工具调用'
  },
  {
    number: '04', name: '加上护栏', lens: 'BUILDER / 测试与治理',
    outcome: '权限、拒答、评估与故障恢复的测试记录。',
    question: '怎样证明系统只对正确的人、在正确的范围内做事？',
    link: '/agent/cases/delegated-identity-access', linkText: '检查委托身份与权限'
  },
  {
    number: '05', name: '验证结果', lens: 'BUILDER / 评估与运维',
    outcome: '有基线、失败样本、恢复证据和成本假设的验收表。',
    question: '这次改动让任务更可靠了吗？失败时能否安全恢复？',
    link: '/agent/cases/cross-service-write-recovery', linkText: '演练跨服务恢复'
  },
  {
    number: '06', name: '推进销售', lens: 'SELLER / 销售',
    outcome: '在 Builder 核实交付范围与验收能力后，形成包含预算、责任、期限和退出条件的合作提案。',
    question: '谁参与购买决策？哪些已验证结果支持采购，合作条件如何落到合同？',
    link: '/10-product-fde/pilot-to-first-customer', linkText: '查看 Builder / Seller 试点交接'
  }
] as const

const active = ref(0)
</script>

<template>
  <section class="course-journey" aria-labelledby="course-journey-title">
    <div class="course-journey__top">
      <div>
        <p class="course-journey__eyebrow">PROJECT ARC / 项目主线</p>
        <h3 id="course-journey-title">六个阶段，共享一个真实任务。</h3>
      </div>
      <span class="course-journey__status"><i></i>课程规划中 · 免费材料可直接学习</span>
    </div>

    <div class="course-journey__steps" role="group" aria-label="选择项目阶段">
      <button
        v-for="(stage, index) in stages"
        :key="stage.number"
        type="button"
        class="course-journey__step"
        :aria-pressed="active === index"
        @click="active = index"
      >
        <span class="course-journey__step-number">{{ stage.number }}</span>
        <span class="course-journey__step-name">{{ stage.name }}</span>
      </button>
    </div>

    <Transition name="course-stage" mode="out-in">
      <div :key="stages[active].number" class="course-journey__detail" aria-live="polite">
        <div class="course-journey__detail-copy">
          <p>{{ stages[active].lens }}</p>
          <h4>{{ stages[active].question }}</h4>
          <a :href="withBase(stages[active].link)">{{ stages[active].linkText }} <span aria-hidden="true">↗</span></a>
        </div>
        <div class="course-journey__deliverable">
          <span>阶段产出 · 课程规划</span>
          <strong>{{ stages[active].outcome }}</strong>
        </div>
      </div>
    </Transition>
    <p class="course-journey__note">每一步都链接到本站已经开放的免费文章或练习。这是拟议中的课程结构，不表示付费班已经招生或所有阶段已经合并成一套产品。</p>
  </section>
</template>

<style scoped>
.course-journey {
  --journey-ink: #292b3c;
  --journey-muted: #69616a;
  --journey-border: #e1d8ce;
  --journey-accent: #914222;
  --journey-paper: #fffdf9;
  margin: 2rem 0;
  padding: clamp(1rem, 3vw, 2rem);
  border: 1px solid var(--journey-border);
  background: var(--journey-paper);
  color: var(--journey-ink);
  box-shadow: 0 16px 42px #33283a0a;
}
.course-journey__top {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 1rem;
  padding-bottom: 1.15rem;
  border-bottom: 1px solid var(--journey-border);
}
.course-journey__eyebrow,
.course-journey__detail-copy > p {
  margin: 0;
  color: var(--journey-accent);
  font-size: .67rem;
  font-weight: 800;
  letter-spacing: .13em;
}
.course-journey__top h3 {
  margin: .4rem 0 0;
  color: var(--journey-ink);
  font-size: clamp(1.2rem, 2vw, 1.65rem);
  line-height: 1.35;
}
.course-journey__status { flex: none; color: var(--journey-muted); font-size: .7rem; }
.course-journey__status i {
  display: inline-block;
  width: 7px;
  height: 7px;
  margin-right: .35rem;
  border-radius: 50%;
  background: #aa704f;
  box-shadow: 0 0 0 4px #aa704f20;
}
.course-journey__steps {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  margin: 1.25rem 0 0;
}
.course-journey__step {
  position: relative;
  display: grid;
  justify-items: start;
  gap: .6rem;
  min-width: 0;
  padding: .25rem .45rem .75rem;
  border: 0;
  border-bottom: 2px solid var(--journey-border);
  background: transparent;
  color: var(--journey-muted);
  text-align: left;
  cursor: pointer;
  transition: color .16s, border-color .16s, background-color .16s;
}
.course-journey__step::after {
  position: absolute;
  top: 14px;
  left: 36px;
  width: calc(100% - 40px);
  border-top: 1px solid var(--journey-border);
  content: "";
}
.course-journey__step:last-child::after { display: none; }
.course-journey__step-number {
  position: relative;
  z-index: 1;
  display: grid;
  width: 29px;
  height: 29px;
  place-items: center;
  border: 1px solid #c8b9af;
  border-radius: 50%;
  background: var(--journey-paper);
  font: 700 .65rem/1 ui-monospace, SFMono-Regular, Menlo, monospace;
  transition: background-color .16s, border-color .16s, color .16s, transform .16s;
}
.course-journey__step-name { font-size: .75rem; font-weight: 700; }
.course-journey__step:hover { color: var(--journey-accent); }
.course-journey__step:hover .course-journey__step-number { transform: translateY(-2px); }
.course-journey__step[aria-pressed="true"] {
  border-bottom-color: var(--journey-accent);
  color: var(--journey-accent);
}
.course-journey__step[aria-pressed="true"] .course-journey__step-number {
  border-color: var(--journey-accent);
  background: var(--journey-accent);
  color: #fff8ef;
}
.course-journey :is(button, a):focus-visible {
  outline: 3px solid #bc7756;
  outline-offset: 3px;
  border-radius: 3px;
}
.course-journey__detail {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(220px, .75fr);
  gap: 1.4rem;
  margin-top: 1.2rem;
  padding: clamp(1.1rem, 3vw, 1.6rem);
  background: #292b3c;
  color: #fff8ef;
}
.course-journey__detail-copy h4 {
  max-width: 48ch;
  margin: .6rem 0 0;
  color: #fff8ef;
  font-size: clamp(1.05rem, 2vw, 1.35rem);
  line-height: 1.55;
}
.course-journey__detail-copy > p { color: #ffc096; }
.course-journey__detail-copy a {
  display: inline-flex;
  gap: .75rem;
  margin-top: 1.1rem;
  color: #ffd0aa;
  font-size: .8rem;
  font-weight: 750;
  text-decoration: none;
}
.course-journey__detail-copy a:hover { text-decoration: underline; text-underline-offset: 4px; }
.course-journey__deliverable {
  display: grid;
  align-content: center;
  gap: .65rem;
  padding: 1rem 1.15rem;
  border-left: 2px solid #c29bca;
  background: #ffffff0a;
}
.course-journey__deliverable span {
  color: #dfc9eb;
  font-size: .65rem;
  font-weight: 750;
  letter-spacing: .1em;
}
.course-journey__deliverable strong { color: #f8f0ec; font-size: .85rem; font-weight: 600; line-height: 1.75; }
.course-journey__note { margin: .75rem 0 0; color: var(--journey-muted); font-size: .68rem; line-height: 1.65; }
.course-stage-enter-active,
.course-stage-leave-active { transition: opacity .15s ease, transform .15s ease; }
.course-stage-enter-from { opacity: 0; transform: translateY(5px); }
.course-stage-leave-to { opacity: 0; transform: translateY(-4px); }
.dark .course-journey {
  --journey-ink: #f2ece6;
  --journey-muted: #c7bcb7;
  --journey-border: #48424b;
  --journey-accent: #ffc096;
  --journey-paper: #242331;
}
.dark .course-journey__detail { background: #191923; }
.dark .course-journey__step-number { border-color: #746b71; }
.dark .course-journey__deliverable { border-left-color: #bba1cc; background: #ffffff09; }
@media (max-width: 760px) {
  .course-journey__top { align-items: flex-start; flex-direction: column; }
  .course-journey__steps { grid-template-columns: repeat(3, minmax(0, 1fr)); row-gap: .4rem; }
  .course-journey__detail { grid-template-columns: 1fr; }
  .course-journey__deliverable { border-top: 1px solid #ffffff1c; border-left: 2px solid #c29bca; }
}
@media (max-width: 480px) {
  .course-journey__steps {
    grid-template-columns: none;
    grid-auto-flow: column;
    grid-auto-columns: minmax(92px, 1fr);
    overflow-x: auto;
    overscroll-behavior-x: contain;
    scroll-snap-type: x proximity;
    padding: 0 0 .35rem;
  }
  .course-journey__step { scroll-snap-align: start; }
  .course-journey__step::after { width: calc(100% - 38px); }
  .course-journey__detail { padding: 1rem; }
  .course-journey__deliverable { padding: .85rem; }
}
@media (prefers-reduced-motion: reduce) {
  .course-journey *,
  .course-stage-enter-active,
  .course-stage-leave-active { transition: none !important; }
  .course-stage-enter-from,
  .course-stage-leave-to { transform: none; }
}
</style>
