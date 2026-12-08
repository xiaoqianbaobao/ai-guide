<script setup lang="ts">
import { computed, ref } from 'vue'
import { relianceMetrics } from '../utils/labs-math.mjs'

const defaults = ['9', '3', '3', '5']
const counts = ref([...defaults])
const fields = [
  { id: 'correct-accept', label: '正确建议被采纳' },
  { id: 'correct-reject', label: '正确建议被拒绝或修改' },
  { id: 'wrong-accept', label: '错误建议被采纳' },
  { id: 'wrong-reject', label: '错误建议被拒绝或修改' }
]
const valid = computed(() => counts.value.every(value => /^\d+$/.test(value) && Number(value) <= 100))
const metrics = computed(() => valid.value ? relianceMetrics(counts.value.map(Number)) : null)
const percent = (value: number | null) => value === null ? '—' : `${(value * 100).toFixed(1)}%`
</script>

<template>
  <section class="reliance-lab" aria-labelledby="reliance-lab-title">
    <div class="lab-heading"><div><span class="eyebrow">动手实验 · 本地计算</span><h3 id="reliance-lab-title">当采纳率变化时，风险变化了吗？</h3></div><button type="button" @click="counts = [...defaults]">重置示例</button></div>
    <p>输入已由业务人员核验的建议数量；每格限 0–100 条。待核验样本不计入这张表。</p>
    <div class="inputs">
      <label v-for="(field, index) in fields" :key="field.id" :for="`reliance-${field.id}`">{{ field.label }}<input :id="`reliance-${field.id}`" v-model="counts[index]" type="number" min="0" max="100" step="1" inputmode="numeric" aria-describedby="reliance-help"></label>
    </div>
    <p id="reliance-help" class="help">{{ valid ? '数字仅在当前页面计算，不会上传或保存。' : '请在每一格输入 0 到 100 的整数。' }}</p>
    <div v-if="metrics" class="results" aria-live="polite">
      <div><span>总采纳率</span><strong data-metric="adoption">{{ percent(metrics.adoption) }}</strong></div>
      <div><span>错误建议被采纳</span><strong data-metric="wrong">{{ percent(metrics.wrongAdoption) }}</strong></div>
      <div><span>正确建议被拒绝或修改</span><strong data-metric="correct">{{ percent(metrics.correctRejection) }}</strong></div>
      <div><span>建议判断一致</span><strong data-metric="agreement">{{ percent(metrics.agreement) }}</strong></div>
    </div>
    <p class="help">共 {{ metrics?.total ?? '—' }} 条已核验建议。分母为零时显示“—”；判断一致不等于最终业务结果正确。</p>
  </section>
</template>

<style scoped>
.reliance-lab{margin:1.8rem 0;padding:1.4rem;border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg)}.lab-heading{display:flex;justify-content:space-between;align-items:start;gap:1rem}.eyebrow{color:var(--next-accent);font-size:.85rem;font-weight:700}.reliance-lab h3{margin:.35rem 0 0;font-size:1.25rem}.reliance-lab p{margin:.8rem 0;line-height:1.65}.lab-heading button{flex-shrink:0;border:1px solid var(--next-border);border-radius:7px;padding:.45rem .7rem;background:var(--next-panel);color:inherit;cursor:pointer}.inputs,.results{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem}.inputs label{display:flex;flex-direction:column;gap:.35rem;font-size:.9rem;font-weight:600}.inputs input{width:100%;padding:.55rem .65rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);color:inherit;font:inherit}.results>div{padding:.8rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel)}.results span,.results strong{display:block}.results span{font-size:.86rem}.results strong{margin-top:.3rem;color:var(--next-accent);font-size:1.3rem}.reliance-lab .help{font-size:.85rem;color:var(--next-muted)}button:focus-visible,input:focus-visible{outline:2px solid var(--next-accent);outline-offset:2px}@media(max-width:500px){.reliance-lab{padding:1rem}.lab-heading{flex-wrap:wrap}.inputs,.results{grid-template-columns:1fr}}
</style>
