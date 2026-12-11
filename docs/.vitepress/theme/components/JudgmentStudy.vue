<script setup lang="ts">
import { computed, ref } from 'vue'

type View = 'choices' | 'recommendation' | 'prior'

const view = ref<View>('choices')
const views: { id: View; label: string }[] = [
  { id: 'choices', label: '分析过程' },
  { id: 'recommendation', label: '最终建议' },
  { id: 'prior', label: '先表态的人' }
]

const dataset = computed(() => {
  if (view.value === 'recommendation') {
    return {
      eyebrow: '最终建议 · 两组对照',
      title: 'Agent 倾向扩大项目时，专家更常建议扩大',
      note: '54% 对 36%，相差 18 个百分点。最终建议受此前分析选择影响，也受 3–4% 的决策阈值约束。',
      rows: [
        { label: 'Agent 倾向扩大', value: 54, detail: '54% 建议扩大项目' },
        { label: 'Agent 倾向不扩大', value: 36, detail: '36% 建议扩大项目' }
      ]
    }
  }
  if (view.value === 'prior') {
    return {
      eyebrow: '先表达偏好 · 38 次选择',
      title: 'Agent 与原判断冲突时，改选更常发生',
      note: '只有 38 次选择符合“先表态”的条件；样本小，差值估计不精确。此结果不能当作单个员工会被影响的概率。',
      rows: [
        { label: 'Agent 与原偏好冲突', value: 60, detail: '60% 改为 Agent 倾向的选项' },
        { label: 'Agent 与原偏好一致', value: 6, detail: '6% 改为另一个选项' }
      ]
    }
  }
  return {
    eyebrow: '四项分析选择 · 50 位使用 Agent 的分析师',
    title: '不同选择都朝 Agent 的随机倾向移动',
    note: '合并四项选择后，分析师 86% 的选择与 Agent 倾向一致。研究者刻意加强了 Agent 的倾向，以便测量影响。',
    rows: [
      { label: '结果指标', value: 92, detail: '产量 / 公顷，或产量 / 成本' },
      { label: '比较方法', value: 82, detail: '双重差分，或调整后的组间比较' },
      { label: '覆盖农场', value: 81, detail: '已参加项目，或全体成员' },
      { label: '农场权重', value: 90, detail: '每个农场等权，或按产量加权' }
    ]
  }
})
</script>

<template>
  <section class="judgment-study" aria-labelledby="judgment-study-title">
    <div class="study-topline"><span>研究拆解 / 2026</span><span>Anthropic · 单项实验</span></div>
    <div class="study-intro">
      <div class="study-mark" aria-hidden="true"><span></span><span></span><span></span><i></i></div>
      <div><p class="study-kicker">一小时的统计分析任务</p><h3 id="judgment-study-title">先看影响发生在哪里</h3></div>
    </div>
    <div class="study-flow" aria-label="实验流程">
      <div><small>01 / 任务</small><strong>专家做分析</strong><span>四项有合理分歧的选择</span></div>
      <b aria-hidden="true">→</b>
      <div><small>02 / 随机倾向</small><strong>Agent 主张一边</strong><span>研究者用抛硬币分配倾向</span></div>
      <b aria-hidden="true">→</b>
      <div><small>03 / 观察</small><strong>记录最终选择</strong><span>比较选择与 Agent 倾向</span></div>
    </div>
    <div class="study-tabs" role="tablist" aria-label="选择研究结果视角">
      <button v-for="item in views" :id="`study-tab-${item.id}`" :key="item.id" type="button" role="tab" aria-controls="judgment-study-panel" :aria-selected="view === item.id" @click="view = item.id">{{ item.label }}</button>
    </div>
    <div id="judgment-study-panel" class="study-chart" role="tabpanel" :aria-labelledby="`study-tab-${view}`" aria-live="polite">
      <div class="chart-heading"><div><span>{{ dataset.eyebrow }}</span><h4>{{ dataset.title }}</h4></div><span class="chart-unit">选择比例</span></div>
      <div class="chart-rows">
        <div v-for="row in dataset.rows" :key="row.label" class="chart-row">
          <div class="chart-label"><strong>{{ row.label }}</strong><span>{{ row.detail }}</span></div>
          <div class="chart-track" role="img" :aria-label="`${row.label}：${row.value}%`"><span class="chart-fill" :style="{ '--bar-width': `${row.value}%` }"></span></div>
          <strong class="chart-value">{{ row.value }}%</strong>
        </div>
      </div>
      <p class="chart-note">{{ dataset.note }}</p>
    </div>
    <div class="study-foot"><span>读图提醒</span><p>这是特定任务中的群体统计。它提示我们检查决策过程，不用来预测某位使用者的行为。</p></div>
  </section>
</template>

<style scoped>
.judgment-study{--study-ink:#29283a;--study-muted:#69636b;--study-line:#ded5ca;--study-paper:#fcf8f1;--study-accent:#9d4c2c;--study-cool:#52566f;margin:2rem 0;padding:clamp(1.1rem,3vw,2rem);border:1px solid var(--study-line);border-radius:6px;background:var(--study-paper);color:var(--study-ink);box-shadow:0 16px 42px #29283a0b}.study-topline{display:flex;justify-content:space-between;gap:12px;padding-bottom:12px;border-bottom:1px solid var(--study-line);color:var(--study-muted);font:600 .72rem/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.06em;text-transform:uppercase}.study-intro{display:flex;align-items:center;gap:16px;margin:24px 0 20px}.study-mark{position:relative;display:flex;align-items:end;gap:4px;width:44px;height:38px;padding:5px;border-bottom:1px solid var(--study-ink)}.study-mark span{width:7px;background:#d3ad95}.study-mark span:nth-child(1){height:12px}.study-mark span:nth-child(2){height:23px}.study-mark span:nth-child(3){height:16px}.study-mark i{position:absolute;right:2px;top:6px;width:9px;height:9px;border-radius:50%;background:var(--study-accent)}.study-kicker{margin:0;color:var(--study-accent);font-size:.78rem;font-weight:700;letter-spacing:.04em}.study-intro h3{margin:3px 0 0;font-size:1.45rem;letter-spacing:-.03em}.study-flow{display:grid;grid-template-columns:1fr auto 1fr auto 1fr;align-items:center;gap:12px;padding:16px;border:1px solid var(--study-line);background:#f4ede3}.study-flow div{display:grid;gap:4px}.study-flow small{color:var(--study-accent);font:600 .68rem/1.3 ui-monospace,SFMono-Regular,Menlo,monospace}.study-flow strong{font-size:.92rem}.study-flow span{color:var(--study-muted);font-size:.76rem;line-height:1.5}.study-flow b{color:#a99b91;font-size:1.1rem}.study-tabs{display:flex;gap:7px;margin:23px 0 0;border-bottom:1px solid var(--study-line)}.study-tabs button{padding:9px 12px;border:0;border-bottom:2px solid transparent;color:var(--study-muted);font-size:.84rem}.study-tabs button[aria-selected=true]{border-bottom-color:var(--study-accent);color:var(--study-ink);font-weight:700}.study-chart{min-height:245px;padding:19px 0 9px}.chart-heading{display:flex;align-items:end;justify-content:space-between;gap:12px;margin-bottom:17px}.chart-heading>div>span{color:var(--study-accent);font-size:.7rem;font-weight:700;letter-spacing:.04em}.chart-heading h4{margin:5px 0 0;font-size:1rem;line-height:1.5}.chart-unit{color:var(--study-muted);font-size:.7rem;white-space:nowrap}.chart-rows{display:grid;gap:13px}.chart-row{display:grid;grid-template-columns:minmax(145px,1fr) minmax(90px,2fr) 42px;align-items:center;gap:13px}.chart-label{display:grid;gap:3px}.chart-label strong{font-size:.8rem}.chart-label span{color:var(--study-muted);font-size:.68rem;line-height:1.4}.chart-track{height:12px;overflow:hidden;background:#e8e0d7}.chart-fill{display:block;width:var(--bar-width);height:100%;background:linear-gradient(90deg,var(--study-cool),var(--study-accent));transform-origin:left;animation:fill-in .45s cubic-bezier(.2,.7,.2,1) both}.chart-value{text-align:right;font:700 .83rem/1 ui-monospace,SFMono-Regular,Menlo,monospace}.chart-note{margin:17px 0 3px;color:var(--study-muted);font-size:.78rem;line-height:1.65}.study-foot{display:grid;grid-template-columns:90px 1fr;gap:12px;padding:13px 0 0;border-top:1px solid var(--study-line)}.study-foot>span{color:var(--study-accent);font:700 .68rem/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;text-transform:uppercase}.study-foot p{margin:0;color:var(--study-muted);font-size:.77rem;line-height:1.6}@keyframes fill-in{from{transform:scaleX(.08)}to{transform:scaleX(1)}}@media(max-width:620px){.study-flow{grid-template-columns:1fr;gap:8px}.study-flow b{transform:rotate(90deg);justify-self:center}.chart-row{grid-template-columns:minmax(0,1fr) 42px;gap:6px 10px}.chart-track{grid-column:1;grid-row:2}.chart-value{grid-column:2;grid-row:1 / span 2}.study-foot{grid-template-columns:1fr;gap:3px}.study-tabs{overflow:auto}.study-tabs button{flex:none;padding-inline:8px;font-size:.76rem}.chart-heading h4{font-size:.9rem}}@media(prefers-reduced-motion:reduce){.chart-fill{animation:none}}
.dark .judgment-study{--study-ink:#f3e9e0;--study-muted:#c5b8b2;--study-line:#514850;--study-paper:#26232c;--study-accent:#ffc096;--study-cool:#a8a7c0;box-shadow:0 16px 42px #0003}.dark .study-flow{background:#302b33}.dark .study-mark span{background:#70594f}.dark .study-flow b{color:#877a80}.dark .chart-track{background:#49424a}
</style>
