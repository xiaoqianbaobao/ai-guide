<script setup lang="ts">
import { computed, ref } from 'vue'
import { projectQuoteEstimate } from '../utils/labs-math.mjs'

const defaults = ['30', '160', '400', '500', '500', '7500']
const values = ref([...defaults])
const fields = [
  { id: 'hours', label: '工作量（小时）' },
  { id: 'rate', label: '内部计价（元／小时）' },
  { id: 'expenses', label: '工具与环境（元）' },
  { id: 'support', label: '支持预留（元）' },
  { id: 'reserve', label: '风险缓冲（元）' },
  { id: 'quote', label: '试点报价（元）' }
]
const valid = computed(() => values.value.every(value => /^\d+$/.test(value) && Number(value) <= 1000000))
const result = computed(() => valid.value ? projectQuoteEstimate(values.value.map(Number)) : null)
const format = (value: number) => value.toLocaleString('zh-CN')
</script>

<template>
  <section class="quote-lab" aria-labelledby="quote-lab-title">
    <div class="heading"><div><span class="eyebrow">动手实验 · 本地计算</span><h3 id="quote-lab-title">试点超时后，报价还覆盖成本吗？</h3></div><button type="button" @click="values = [...defaults]">重置示例</button></div>
    <p>调整虚构数字，比较已经列出的成本与报价；每项填写 0 到 1,000,000 的整数。</p>
    <div class="inputs">
      <label v-for="(field, index) in fields" :key="field.id" :for="`quote-${field.id}`">{{ field.label }}<input :id="`quote-${field.id}`" v-model="values[index]" type="number" min="0" max="1000000" step="1" inputmode="numeric" aria-describedby="quote-help"></label>
    </div>
    <p id="quote-help" class="help">{{ valid ? '输入仅用于当前页面，不会上传或保存。' : '请在每一项输入 0 到 1,000,000 的整数。' }}</p>
    <div v-if="result" class="results" aria-live="polite">
      <div><span>已列成本</span><strong data-quote="cost">{{ format(result.cost) }} 元</strong></div>
      <div><span>报价减已列成本</span><strong data-quote="difference">{{ format(result.difference) }} 元</strong></div>
    </div>
    <p class="help">差额尚未计入税费、获客、管理、付款延迟等，不能称为净利润；此练习也不替代真实报价。</p>
  </section>
</template>

<style scoped>
.quote-lab{margin:1.8rem 0;padding:1.4rem;border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg)}.heading{display:flex;justify-content:space-between;align-items:start;gap:1rem}.eyebrow{color:var(--next-accent);font-size:.85rem;font-weight:700}.quote-lab h3{margin:.35rem 0 0;font-size:1.25rem}.quote-lab p{margin:.8rem 0;line-height:1.65}.heading button{flex-shrink:0;border:1px solid var(--next-border);border-radius:7px;padding:.45rem .7rem;background:var(--next-panel);color:inherit;cursor:pointer}.inputs,.results{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem}.inputs label{display:flex;flex-direction:column;gap:.35rem;font-size:.9rem;font-weight:600}.inputs input{width:100%;padding:.55rem .65rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);color:inherit;font:inherit}.results>div{padding:.8rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel)}.results span,.results strong{display:block}.results span{font-size:.86rem}.results strong{margin-top:.3rem;color:var(--next-accent);font-size:1.3rem}.quote-lab .help{font-size:.85rem;color:var(--next-muted)}button:focus-visible,input:focus-visible{outline:2px solid var(--next-accent);outline-offset:2px}@media(max-width:500px){.quote-lab{padding:1rem}.heading{flex-wrap:wrap}.inputs,.results{grid-template-columns:1fr}}
</style>
