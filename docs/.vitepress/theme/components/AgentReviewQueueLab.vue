<script setup lang="ts">
import { computed, ref } from 'vue'

const reviewers = ref(4)
const focusedMinutes = ref(75)
const tasksPerDay = ref(36)
const reviewMinutes = ref(7.5)
const targetUtilization = ref(80)

const capacity = computed(() => reviewers.value * focusedMinutes.value)
const demand = computed(() => tasksPerDay.value * reviewMinutes.value)
const utilization = computed(() => capacity.value > 0 ? demand.value / capacity.value : 0)
const maxTasks = computed(() => reviewMinutes.value > 0
  ? Math.floor(capacity.value * (targetUtilization.value / 100) / reviewMinutes.value)
  : 0)
const barWidth = computed(() => `${Math.min(utilization.value * 100, 100)}%`)
const loadState = computed(() => {
  if (utilization.value > 1) return 'overloaded'
  if (utilization.value >= targetUtilization.value / 100) return 'near-limit'
  return 'within-buffer'
})
const loadMessage = computed(() => {
  if (loadState.value === 'overloaded') return '平均需求已经超过你设定的人工复核容量。'
  if (loadState.value === 'near-limit') return '尚未超过平均容量，但缓冲不足以吸收突发和复杂任务。'
  return '按当前平均输入，仍有空间留给波动与其他工作。'
})
</script>

<template>
  <section class="agent-review-queue" aria-labelledby="agent-review-queue-title">
    <header class="agent-review-queue__header">
      <span>BUILDER FIELD LAB · 现场实验</span>
      <h3 id="agent-review-queue-title">别先加 Agent，先算人审得过来吗？</h3>
      <p>拖动参数，观察每天新增的复核需求与团队预留容量。这里算的是平均分钟预算，不是预测排队等待时间。</p>
    </header>

    <div class="agent-review-queue__controls">
      <label>
        <span><b>复核人员</b><output>{{ reviewers }} 人</output></span>
        <input v-model.number="reviewers" type="range" min="1" max="12" step="1" aria-label="人工复核人员数量">
      </label>
      <label>
        <span><b>每人每天专注复核</b><output>{{ focusedMinutes }} 分钟</output></span>
        <input v-model.number="focusedMinutes" type="range" min="15" max="180" step="15" aria-label="每位复核人员每天可用于专注复核的分钟数">
      </label>
      <label>
        <span><b>Agent 每日交付</b><output>{{ tasksPerDay }} 项</output></span>
        <input v-model.number="tasksPerDay" type="range" min="0" max="100" step="2" aria-label="Agent 每天交付并需要人工复核的任务数">
      </label>
      <label>
        <span><b>每项平均复核</b><output>{{ reviewMinutes.toFixed(1) }} 分钟</output></span>
        <input v-model.number="reviewMinutes" type="range" min="1" max="20" step="0.5" aria-label="每项任务的平均人工复核分钟数">
      </label>
      <label class="agent-review-queue__target">
        <span><b>你设定的负载缓冲目标</b><output>{{ targetUtilization }}%</output></span>
        <input v-model.number="targetUtilization" type="range" min="50" max="100" step="5" aria-label="由团队自行设定的计划负载目标百分比">
        <small>这只是可调整的规划假设，不是通用行业标准。</small>
      </label>
    </div>

    <div class="agent-review-queue__results" :class="`is-${loadState}`" aria-live="polite">
      <div class="agent-review-queue__metrics">
        <div><span>可用容量</span><strong>{{ capacity }}<small> 分钟/日</small></strong></div>
        <div><span>预计需求</span><strong>{{ demand.toFixed(0) }}<small> 分钟/日</small></strong></div>
        <div><span>容量占用</span><strong>{{ (utilization * 100).toFixed(0) }}<small>%</small></strong></div>
        <div><span>按缓冲目标可接收</span><strong>{{ maxTasks }}<small> 项/日</small></strong></div>
      </div>
      <div class="agent-review-queue__bar" role="img" :aria-label="`复核需求占容量 ${(utilization * 100).toFixed(0)}%`">
        <div><i :style="{ width: barWidth }"></i></div>
        <span>复核需求 {{ (utilization * 100).toFixed(0) }}%</span>
      </div>
      <p class="agent-review-queue__message">{{ loadMessage }}</p>
    </div>

    <p class="agent-review-queue__footnote"><strong>模型边界：</strong>假设每个人的专注时间和单项复核时长可以用平均值表示；没有模拟高峰、任务差异、上下文切换、返工和高风险双人复核。先用真实事件日志校准输入，再决定并发与审批策略。</p>
  </section>
</template>

<style scoped>
.agent-review-queue {
  --arq-ink: #282a3b;
  --arq-muted: #6e6872;
  --arq-line: #d9d0c5;
  --arq-accent: #a54e2d;
  --arq-panel: #fffdf9;
  margin: 24px 0;
  padding: clamp(18px, 3vw, 28px);
  border: 1px solid var(--arq-line);
  background: linear-gradient(145deg, #f3ede4, #fffdf9 66%);
  color: var(--arq-ink);
  box-shadow: 0 16px 42px #312b370d;
}
.agent-review-queue__header { max-width: 66ch; }
.agent-review-queue__header > span { color: var(--arq-accent); font-size: 10px; font-weight: 800; letter-spacing: .13em; }
.agent-review-queue__header h3 { margin: 8px 0; font-size: clamp(20px, 2.5vw, 27px); line-height: 1.35; letter-spacing: -.025em; }
.agent-review-queue__header p { margin: 0; color: var(--arq-muted); font-size: 13px; line-height: 1.7; }
.agent-review-queue__controls { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px 24px; margin: 22px 0; padding: 20px 0; border-block: 1px solid var(--arq-line); }
.agent-review-queue__controls label { display: grid; gap: 9px; }
.agent-review-queue__controls label > span { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; }
.agent-review-queue__controls b { font-size: 12px; }
.agent-review-queue__controls output { color: var(--arq-accent); font: 700 14px/1.2 ui-monospace, monospace; font-variant-numeric: tabular-nums; white-space: nowrap; }
.agent-review-queue__controls input { width: 100%; accent-color: var(--arq-accent); cursor: pointer; }
.agent-review-queue__controls input:focus-visible { outline: 3px solid var(--arq-accent); outline-offset: 4px; }
.agent-review-queue__controls small { color: var(--arq-muted); font-size: 11px; line-height: 1.55; }
.agent-review-queue__target { grid-column: 1 / -1; }
.agent-review-queue__results { padding: 16px; border: 1px solid var(--arq-line); background: var(--arq-panel); }
.agent-review-queue__metrics { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.agent-review-queue__metrics > div { display: grid; gap: 7px; padding: 12px; border: 1px solid var(--arq-line); background: #fbf7f1; }
.agent-review-queue__metrics span { color: var(--arq-muted); font-size: 10px; line-height: 1.4; }
.agent-review-queue__metrics strong { font: 700 clamp(16px, 2vw, 22px)/1.2 ui-monospace, monospace; font-variant-numeric: tabular-nums; }
.agent-review-queue__metrics small { font-size: 10px; font-weight: 500; line-height: 1.2; }
.agent-review-queue__bar { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 12px; margin-top: 16px; color: var(--arq-muted); font-size: 10px; }
.agent-review-queue__bar > div { height: 10px; overflow: hidden; background: #e8e0d7; }
.agent-review-queue__bar i { display: block; height: 100%; background: var(--arq-accent); transition: width .18s ease; }
.is-near-limit .agent-review-queue__bar i { background: #bd7b38; }
.is-overloaded .agent-review-queue__bar i { background: #9f3f40; }
.agent-review-queue__message { margin: 13px 0 0; font-size: 12px; font-weight: 650; }
.agent-review-queue__footnote { margin: 16px 0 0; padding: 12px 14px; border-left: 3px solid var(--arq-accent); background: #eee7dc; color: var(--arq-muted); font-size: 11px; line-height: 1.7; }
.agent-review-queue__footnote strong { color: var(--arq-ink); }
.dark .agent-review-queue { --arq-ink: #f4eee8; --arq-muted: #c7bcb7; --arq-line: #4a4551; --arq-accent: #ffc096; --arq-panel: #242331; background: linear-gradient(145deg, #242331, #302c37); box-shadow: 0 16px 42px #0002; }
.dark .agent-review-queue__metrics > div { background: #302c37; }
.dark .agent-review-queue__footnote { background: #38313a; }
@media (max-width: 650px) {
  .agent-review-queue__controls { grid-template-columns: 1fr; }
  .agent-review-queue__target { grid-column: auto; }
  .agent-review-queue__metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .agent-review-queue__bar { grid-template-columns: 1fr; }
}
</style>
