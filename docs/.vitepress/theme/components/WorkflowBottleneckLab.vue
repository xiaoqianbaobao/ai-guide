<script setup lang="ts">
import { computed, ref } from 'vue'

const codingSpeedup = ref(2)
const authorizationWait = ref(16)
const fixedHours = 2 + 5
const codingHours = 4
const baselineHours = computed(() => fixedHours + codingHours + authorizationWait.value)
const assistedHours = computed(() => fixedHours + codingHours / codingSpeedup.value + authorizationWait.value)
const savedHours = computed(() => baselineHours.value - assistedHours.value)
const reduction = computed(() => baselineHours.value > 0 ? savedHours.value / baselineHours.value * 100 : 0)

function formatHours(value: number) {
  return `${value.toFixed(1)} 小时`
}
</script>

<template>
  <section class="workflow-bottleneck" aria-labelledby="workflow-bottleneck-title">
    <header class="workflow-bottleneck__header">
      <p class="workflow-bottleneck__eyebrow">INTERACTIVE MODEL / 交互实验</p>
      <h3 id="workflow-bottleneck-title">局部快了，整条流程快多少？</h3>
      <p>拖动参数，观察同一条串行流程的总历时。数字只用于理解瓶颈效应，不是业务预测。</p>
    </header>

    <div class="workflow-bottleneck__controls">
      <label>
        <span><b>编码与分析的提速倍数</b><output>{{ codingSpeedup.toFixed(1) }}×</output></span>
        <input v-model.number="codingSpeedup" type="range" min="1" max="8" step="0.5" aria-label="编码与分析步骤的 Agent 提速倍数">
        <small>1× 表示没有提速；只改变 4 小时的编码与分析步骤。</small>
      </label>
      <label>
        <span><b>等待数据授权</b><output>{{ authorizationWait }} 小时</output></span>
        <input v-model.number="authorizationWait" type="range" min="0" max="48" step="1" aria-label="数据授权等待时间">
        <small>等待时间不由这个 Agent 控制，其余固定步骤共 7 小时。</small>
      </label>
    </div>

    <div class="workflow-bottleneck__result" aria-live="polite">
      <div class="workflow-bottleneck__totals">
        <div><span>原流程</span><strong>{{ formatHours(baselineHours) }}</strong></div>
        <div><span>加速后</span><strong>{{ formatHours(assistedHours) }}</strong></div>
        <div class="workflow-bottleneck__delta"><span>端到端缩短</span><strong>{{ reduction.toFixed(1) }}%</strong><small>约节省 {{ formatHours(savedHours) }}</small></div>
      </div>
      <div class="workflow-bottleneck__bars" aria-label="端到端流程历时比较">
        <div class="workflow-bottleneck__bar-row"><span>原流程</span><div><i class="is-baseline" style="width:100%"></i></div><b>{{ formatHours(baselineHours) }}</b></div>
        <div class="workflow-bottleneck__bar-row"><span>加速后</span><div><i class="is-assisted" :style="{ width: `${baselineHours ? assistedHours / baselineHours * 100 : 0}%` }"></i></div><b>{{ formatHours(assistedHours) }}</b></div>
      </div>
    </div>

    <p class="workflow-bottleneck__note"><strong>模型边界：</strong>假设各步骤串行，编码步骤稳定缩短，其余时长不变；未模拟并行、排队、返工、质量与成本。真实试点要用同口径事件数据重算。</p>
  </section>
</template>

<style scoped>
.workflow-bottleneck {
  --wb-ink: #292b3c;
  --wb-muted: #6f6870;
  --wb-border: #ddd2c6;
  --wb-accent: #914222;
  --wb-panel: #fffdf9;

  margin: 24px 0;
  padding: clamp(18px, 3vw, 28px);
  border: 1px solid var(--wb-border);
  background: linear-gradient(145deg, #f8f3eb, #fffdf9 68%);
  color: var(--wb-ink);
  box-shadow: 0 14px 36px #33283a0a;
}

.workflow-bottleneck__header {
  max-width: 62ch;
}

.workflow-bottleneck__eyebrow {
  margin: 0;
  color: var(--wb-accent);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.14em;
}

.workflow-bottleneck__header h3 {
  margin: 8px 0;
  font-size: clamp(20px, 2.5vw, 27px);
  line-height: 1.35;
  letter-spacing: -0.025em;
}

.workflow-bottleneck__header > p:last-child {
  margin: 0;
  color: var(--wb-muted);
  font-size: 13px;
  line-height: 1.7;
}

.workflow-bottleneck__controls {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  margin: 24px 0;
  padding: 18px 0;
  border-block: 1px solid var(--wb-border);
}

.workflow-bottleneck__controls label {
  display: grid;
  gap: 10px;
}

.workflow-bottleneck__controls label > span {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
}

.workflow-bottleneck__controls b {
  font-size: 13px;
}

.workflow-bottleneck__controls output {
  color: var(--wb-accent);
  font: 700 16px/1.2 ui-monospace, monospace;
  font-variant-numeric: tabular-nums;
}

.workflow-bottleneck__controls input {
  width: 100%;
  accent-color: var(--wb-accent);
  cursor: pointer;
}

.workflow-bottleneck__controls small {
  color: var(--wb-muted);
  font-size: 11px;
  line-height: 1.55;
}

.workflow-bottleneck__controls input:focus-visible {
  outline: 3px solid var(--wb-accent);
  outline-offset: 4px;
}

.workflow-bottleneck__totals {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.workflow-bottleneck__totals > div {
  display: grid;
  gap: 7px;
  padding: 14px 15px;
  border: 1px solid var(--wb-border);
  background: var(--wb-panel);
}

.workflow-bottleneck__totals span {
  color: var(--wb-muted);
  font-size: 11px;
}

.workflow-bottleneck__totals strong {
  font: 700 clamp(18px, 2.5vw, 25px)/1.1 ui-monospace, monospace;
  font-variant-numeric: tabular-nums;
}

.workflow-bottleneck__totals .workflow-bottleneck__delta {
  border-color: #bf886f;
  background: #f5e8de;
}

.workflow-bottleneck__delta strong {
  color: var(--wb-accent);
}

.workflow-bottleneck__delta small {
  color: var(--wb-muted);
  font-size: 10px;
}

.workflow-bottleneck__bars {
  display: grid;
  gap: 12px;
  margin-top: 18px;
}

.workflow-bottleneck__bar-row {
  display: grid;
  grid-template-columns: 76px minmax(0, 1fr) 82px;
  align-items: center;
  gap: 12px;
  font-size: 11px;
}

.workflow-bottleneck__bar-row > span {
  color: var(--wb-muted);
}

.workflow-bottleneck__bar-row > div {
  height: 9px;
  overflow: hidden;
  border-radius: 99px;
  background: #e8dfd6;
}

.workflow-bottleneck__bar-row i {
  display: block;
  height: 100%;
  border-radius: inherit;
  transition: width 0.25s ease;
}

.workflow-bottleneck__bar-row i.is-baseline {
  background: #3d4667;
}

.workflow-bottleneck__bar-row i.is-assisted {
  background: linear-gradient(90deg, #914222, #d8885d);
}

.workflow-bottleneck__bar-row > b {
  text-align: right;
  font: 600 11px/1 ui-monospace, monospace;
  font-variant-numeric: tabular-nums;
}

.workflow-bottleneck__note {
  margin: 19px 0 0;
  padding: 12px 14px;
  border-left: 3px solid var(--wb-accent);
  background: #f1ebe2;
  color: var(--wb-muted);
  font-size: 11px;
  line-height: 1.7;
}

.workflow-bottleneck__note strong {
  color: var(--wb-ink);
}

.dark .workflow-bottleneck {
  --wb-ink: #f4eee8;
  --wb-muted: #c7bcb7;
  --wb-border: #4a4551;
  --wb-accent: #ffc096;
  --wb-panel: #242331;

  background: linear-gradient(145deg, #242331, #302c37);
  box-shadow: 0 14px 36px #0002;
}

.dark .workflow-bottleneck__totals .workflow-bottleneck__delta {
  border-color: #76543f;
  background: #44352f;
}

.dark .workflow-bottleneck__bar-row > div {
  background: #45414a;
}

.dark .workflow-bottleneck__bar-row i.is-baseline {
  background: #8a90ad;
}

.dark .workflow-bottleneck__note {
  background: #302c37;
}

@media (max-width: 600px) {
  .workflow-bottleneck__controls {
    grid-template-columns: 1fr;
    gap: 17px;
  }

  .workflow-bottleneck__totals {
    grid-template-columns: 1fr 1fr;
  }

  .workflow-bottleneck__totals .workflow-bottleneck__delta {
    grid-column: 1 / -1;
  }

  .workflow-bottleneck__bar-row {
    grid-template-columns: 64px minmax(0, 1fr) 75px;
    gap: 8px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .workflow-bottleneck__bar-row i {
    transition: none;
  }
}
</style>
