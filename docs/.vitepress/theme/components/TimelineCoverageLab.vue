<script setup lang="ts">
import { computed, ref } from 'vue'

// Fixed synthetic run: A is [100, 700], B lasts 500 ms.
const startB = ref(400)
const endB = computed(() => startB.value + 500)
const overlap = computed(() => Math.max(0, Math.min(700, endB.value) - Math.max(100, startB.value)))
const covered = computed(() => 600 + 500 - overlap.value)
const uncovered = computed(() => 1000 - covered.value)
</script>

<template>
  <section class="timeline-lab" aria-labelledby="timeline-lab-title">
    <p class="eyebrow">互动实验 · 虚构时间线</p>
    <h3 id="timeline-lab-title">拖动 B，比较耗时之和与覆盖时间</h3>
    <p>任务固定为 1000 毫秒。A 固定在 100～700 毫秒；B 持续 500 毫秒，拖动滑块改变它的开始时间。</p>
    <label for="timeline-b">B 的开始时间：{{ startB }} ms</label>
    <input id="timeline-b" v-model.number="startB" type="range" min="0" max="500" step="50">
    <div class="timeline" aria-hidden="true">
      <div class="track-row"><span>A</span><div class="track"><i class="bar first" style="left:10%;width:60%"></i></div></div>
      <div class="track-row"><span>B</span><div class="track"><i class="bar second" :style="{ left: `${startB / 10}%`, width: '50%' }"></i></div></div>
      <div class="axis"><span>0 ms</span><span>1000 ms</span></div>
    </div>
    <div class="metrics" aria-live="polite">
      <span>A：100～700 ms</span><span>B：{{ startB }}～{{ endB }} ms</span>
      <span>两项耗时之和：1100 ms</span><span>重叠：{{ overlap }} ms</span>
      <strong>已记录区间覆盖：{{ covered }} ms</strong><span>未覆盖：{{ uncovered }} ms</span>
    </div>
    <p class="note">时间线只显示这两项虚构操作。未覆盖不等于框架耗时；覆盖时间也不等于关键路径。真实轨迹还可能不完整或包含跨机器时钟误差。</p>
  </section>
</template>

<style scoped>
.timeline-lab{margin:1.5rem 0;padding:clamp(1rem,3vw,1.5rem);border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);color:var(--next-text)}.timeline-lab h3{margin:.4rem 0 .8rem;font-size:1.25rem}.timeline-lab p{line-height:1.7}.eyebrow{color:var(--next-accent);font-weight:700;font-size:.85rem}.timeline-lab label{display:block;margin:.8rem 0 .3rem;font-weight:600}.timeline-lab input{width:100%;accent-color:var(--next-accent)}.timeline{margin:1rem 0;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.track-row{display:flex;align-items:center;gap:.6rem;margin:.5rem 0}.track-row span{width:1.2rem;font-weight:700}.track{position:relative;flex:1;height:1.2rem;border-radius:4px;background:var(--next-border)}.bar{position:absolute;top:0;bottom:0;border-radius:4px}.first{background:#278b70}.second{background:#b47a33}.axis{display:flex;justify-content:space-between;margin-left:1.8rem;font-size:.8rem;color:var(--next-muted)}.metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem;padding:1rem;border:1px solid var(--next-border);border-radius:8px}.metrics strong{color:var(--next-accent)}.note{font-size:.875rem;color:var(--next-muted)}@media(max-width:500px){.metrics{grid-template-columns:1fr}}
</style>
