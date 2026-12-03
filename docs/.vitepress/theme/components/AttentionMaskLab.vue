<script setup lang="ts">
import { computed, ref } from 'vue'
import { attention } from '../utils/labs-math.mjs'
import AttentionScene from './AttentionScene.vue'

// Fixed two-dimensional examples: Q, K and V are teaching inputs, not model outputs.
const names = ['A', 'B', 'C']
const queries = [[1, 0], [0, 1], [1, 1]]
const keys = [[1, 0], [0, 1], [1, 1]]
const values = [[1, 0], [0, 1], [1, 1]]
const current = ref(1)
const causal = ref(true)
const calculation = computed(() => attention(queries[current.value], keys, values, current.value, causal.value))
const rows = computed(() => calculation.value.scores.map((score, i) => ({ name: names[i], score, weight: calculation.value.weights[i], value: values[i], contribution: values[i].map(component => component * calculation.value.weights[i]) })))
const output = computed(() => calculation.value.output)
const fmt = (value: number) => value.toFixed(3)
</script>

<template>
  <section class="attention-lab" aria-labelledby="attention-lab-title">
    <div class="heading"><div><span class="kicker">动手实验 · 模型基础</span><h3 id="attention-lab-title">打开因果遮罩，会改变什么？</h3></div><span class="badge">实时计算</span></div>
    <p>固定三个位置及其二维 Q、K、V。选择当前查询位置，再切换遮罩，观察分数、权重和加权结果。</p>
    <fieldset class="selection"><legend>当前查询位置</legend><label v-for="(name, index) in names" :key="name"><input v-model.number="current" type="radio" :value="index"> {{ name }}</label></fieldset>
    <label class="toggle"><input v-model="causal" type="checkbox"> 启用因果遮罩：不读取当前位置之后的 K / V</label>
    <AttentionScene :current="current" :weights="calculation.weights" :blocked="calculation.scores.map(score => score === null)" />
    <div class="lab-table-wrap" role="region" aria-label="注意力计算结果，可左右滚动" tabindex="0">
      <table><thead><tr><th scope="col">位置</th><th scope="col">K</th><th scope="col">V</th><th scope="col">缩放分数</th><th scope="col">权重</th></tr></thead><tbody><tr v-for="row in rows" :key="row.name"><th scope="row">{{ row.name }}</th><td>[{{ keys[names.indexOf(row.name)].join(', ') }}]</td><td>[{{ row.value.join(', ') }}]</td><td>{{ row.score === null ? '屏蔽' : fmt(row.score) }}</td><td>{{ fmt(row.weight) }}</td></tr></tbody></table>
    </div>
    <div class="result" aria-live="polite"><span>查询 Q{{ names[current] }} = [{{ queries[current].join(', ') }}]</span><strong>加权输出 [{{ output.map(fmt).join(', ') }}]</strong></div>
    <div class="contributions" aria-label="输出向量的逐项计算">
      <h4>从连线到输出：每个位置贡献了多少？</h4>
      <p>把每个位置的 V 向量乘以对应权重，再把这些结果逐项相加。连线越粗，对应的权重越大；被遮罩的位置贡献为零。</p>
      <ol><li v-for="row in rows" :key="row.name"><strong>{{ row.name }}</strong><span>{{ fmt(row.weight) }} × [{{ row.value.join(', ') }}] = [{{ row.contribution.map(fmt).join(', ') }}]</span><small v-if="row.score === null">已遮罩</small></li></ol>
      <div class="contribution-total">各项相加 ≈ <strong>[{{ output.map(fmt).join(', ') }}]</strong></div>
      <small>显示值保留三位小数；实际计算使用未四舍五入的权重，因此手算显示值的和可能相差 0.001。</small>
    </div>
    <p class="hint">试一试：选择 B，先预测 C 的权重，再关闭遮罩比较。选择 C 时，后面没有位置，因此切换遮罩不会改变这组结果。</p>
    <p class="note">本实验使用人为指定的向量，按 Q·K / √2 计算分数，对可见位置做 softmax，再对 V 加权。被屏蔽位置的权重为 0；它没有训练模型，也不说明真实模型的语义关注或因果解释。</p>
  </section>
</template>

<style scoped>
.attention-lab{margin:2rem 0;padding:clamp(1rem,3vw,1.5rem);border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);color:var(--next-text)}.heading{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}.heading h3{font-size:1.25rem;margin:.35rem 0 0}.kicker{color:var(--next-accent);font-size:.875rem;font-weight:700}.badge{border:1px solid var(--next-border);border-radius:999px;padding:.35rem .65rem;color:var(--next-muted);font-size:.8rem;white-space:nowrap}.selection{display:flex;gap:1rem;flex-wrap:wrap;margin:1rem 0;padding:.8rem 1rem;border:1px solid var(--next-border);border-radius:8px}.selection legend{padding:0 .3rem;font-weight:700}.selection label,.toggle{display:flex;align-items:center;gap:.45rem}.toggle{line-height:1.6}.attention-lab input{accent-color:var(--next-accent)}.lab-table-wrap{max-width:100%;overflow-x:auto;margin:1rem 0}.lab-table-wrap table{display:table;margin:0;min-width:100%;white-space:nowrap;background:var(--next-panel);font-size:.9rem}.lab-table-wrap th,.lab-table-wrap td{padding:.6rem .7rem}.result{display:flex;justify-content:space-between;gap:.8rem;flex-wrap:wrap;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.result strong{color:var(--next-accent)}.hint{padding:.7rem 1rem;border-left:4px solid var(--next-accent);background:var(--next-panel)}.note{color:var(--next-muted);font-size:.9rem;line-height:1.7;margin-bottom:0}
.contributions{margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel)}.contributions h4{margin:0;font-size:1rem}.contributions p{margin:.5rem 0;line-height:1.6}.contributions ol{display:grid;gap:.4rem;padding:0;list-style:none}.contributions li{display:flex;align-items:baseline;gap:.6rem;flex-wrap:wrap;padding:.5rem .7rem;border-radius:5px;background:var(--next-bg);font-variant-numeric:tabular-nums}.contributions li span{overflow-wrap:anywhere}.contributions li small,.contributions>small{color:var(--next-muted)}.contribution-total{padding:.35rem 0;font-weight:600}.contribution-total strong{color:var(--next-accent)}
</style>
