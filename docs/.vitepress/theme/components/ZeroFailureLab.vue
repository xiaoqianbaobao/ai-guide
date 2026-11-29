<script setup lang="ts">
import { computed, ref } from 'vue'

const trials = ref(20)
const failurePercent = ref(5)
const z = 1.959963984540054
const zeroProbability = computed(() => Math.exp(trials.value * Math.log1p(-failurePercent.value / 100)))
// For zero observed failures, the two-sided Wilson upper bound simplifies to z² / (n + z²).
const wilsonUpper = computed(() => z * z / (trials.value + z * z))
const percent = (value: number) => value > 0 && value < 0.0001 ? '<0.01%' : `${(value * 100).toFixed(2)}%`
function reset() { trials.value = 20; failurePercent.value = 5 }
</script>

<template>
  <section class="zero-lab" aria-labelledby="zero-lab-title">
    <div class="heading"><div><span class="kicker">动手实验 · 概率与评估</span><h3 id="zero-lab-title">20 次都没失败，说明什么？</h3></div><span class="badge">浏览器内计算</span></div>
    <p>想象每次测试相互独立，且失败概率保持不变。调整假设，观察两种不同的问题。</p>
    <div class="controls">
      <label for="zero-lab-trials">测试次数 <strong>{{ trials }} 次</strong></label>
      <input id="zero-lab-trials" v-model.number="trials" type="range" min="10" max="500" step="10" :aria-valuetext="`${trials} 次`">
      <label for="zero-lab-rate">假设的单次失败率 <strong>{{ failurePercent }}%</strong></label>
      <input id="zero-lab-rate" v-model.number="failurePercent" type="range" min="0.5" max="20" step="0.5" :aria-valuetext="`${failurePercent}%`">
    </div>
    <div class="results" aria-live="polite">
      <article><span>先假设失败率，再看结果</span><strong>{{ percent(zeroProbability) }}</strong><p>若每次失败率确为 {{ failurePercent }}%，{{ trials }} 次都没有失败的概率。</p><code>(1 − p)ⁿ</code></article>
      <article><span>先观察零失败，再估计区间</span><strong>{{ percent(wilsonUpper) }}</strong><p>观察到 0 / {{ trials }} 次失败时，双侧 95% Wilson 置信区间的上界。</p><code>z² / (n + z²)</code></article>
    </div>
    <p class="insight">试试把次数从 20 增加到 200：上界会收窄，但更多重复测试仍不能弥补任务抽样偏差、共享故障或没有覆盖到的风险。</p>
    <button type="button" @click="reset">恢复初始条件</button>
    <p class="note">第一个数字依赖输入的假设失败率；第二个只由零失败计数和所选区间方法决定，并不是失败概率有 95% 的机会低于该上界。两者都依赖模型假设，不能作为上线安全保证。</p>
  </section>
</template>

<style scoped>
.zero-lab{margin:2rem 0;padding:clamp(1rem,3vw,1.5rem);border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);color:var(--next-text)}.heading{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;align-items:flex-start}.kicker{color:var(--next-accent);font-size:.875rem;font-weight:700}.heading h3{font-size:1.25rem;margin:.35rem 0 0}.badge{border:1px solid var(--next-border);border-radius:999px;padding:.35rem .65rem;color:var(--next-muted);font-size:.8rem;white-space:nowrap}.controls{display:grid;gap:.6rem;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.controls label{display:flex;justify-content:space-between;gap:1rem;font-weight:600}.controls input{width:100%;accent-color:var(--next-accent);margin:0 0 .7rem}.controls input:last-child{margin-bottom:0}.results{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem;margin:1rem 0}.results article{padding:1rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel);min-width:0}.results span{display:block;color:var(--next-muted);font-size:.875rem}.results strong{display:block;color:var(--next-accent);font-size:1.7rem;margin:.4rem 0}.results p{font-size:.9rem;line-height:1.6;margin:.4rem 0}.results code{font-size:.85rem}.insight{border-left:4px solid var(--next-accent);padding:.7rem 1rem;background:var(--next-panel)}button{padding:.65rem .9rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);color:var(--next-text)}button:hover{border-color:var(--next-accent)}.note{color:var(--next-muted);font-size:.9rem;line-height:1.7;margin-bottom:0}@media(max-width:500px){.results{grid-template-columns:1fr}}
</style>
