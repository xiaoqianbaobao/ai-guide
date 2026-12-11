<script setup lang="ts">
import { computed, ref } from 'vue'

const defaults = { learners: 10, feedbackMinutes: 30, weeks: 4, availableHours: 10 }
const learners = ref(defaults.learners)
const feedbackMinutes = ref(defaults.feedbackMinutes)
const weeks = ref(defaults.weeks)
const availableHours = ref(defaults.availableHours)
const weeklyDemand = computed(() => learners.value * feedbackMinutes.value / 60)
const seatsAtThisService = computed(() => Math.floor(availableHours.value * 60 / feedbackMinutes.value))
const spareHours = computed(() => availableHours.value - weeklyDemand.value)
const loadPercent = computed(() => Math.min(100, weeklyDemand.value / availableHours.value * 100))
const overloaded = computed(() => weeklyDemand.value > availableHours.value)
const hours = (value: number) => `${value.toFixed(1)} 小时`
function reset() {
  learners.value = defaults.learners
  feedbackMinutes.value = defaults.feedbackMinutes
  weeks.value = defaults.weeks
  availableHours.value = defaults.availableHours
}
</script>

<template>
  <section class="course-capacity" aria-labelledby="course-capacity-title">
    <div class="capacity-head">
      <div><span class="capacity-kicker">交付设计 / 本地计算</span><h3 id="course-capacity-title">你承诺的点评，导师接得住吗？</h3></div>
      <button type="button" class="capacity-reset" @click="reset">恢复示例</button>
    </div>
    <p class="capacity-lead">只计算逐人点评时间，不包含备课、直播、社群答疑与行政事务。数字只在当前页面计算，不会上传或保存。</p>
    <div class="capacity-controls">
      <label for="course-learners"><span>学员人数 <strong>{{ learners }} 人</strong></span><input id="course-learners" v-model.number="learners" type="range" min="1" max="30" step="1"></label>
      <label for="course-feedback"><span>每人每周点评 <strong>{{ feedbackMinutes }} 分钟</strong></span><input id="course-feedback" v-model.number="feedbackMinutes" type="range" min="10" max="90" step="5"></label>
      <label for="course-weeks"><span>课程长度 <strong>{{ weeks }} 周</strong></span><input id="course-weeks" v-model.number="weeks" type="range" min="1" max="8" step="1"></label>
      <label for="course-hours"><span>导师每周可用于点评 <strong>{{ availableHours }} 小时</strong></span><input id="course-hours" v-model.number="availableHours" type="range" min="1" max="24" step="1"></label>
    </div>
    <div class="capacity-results" aria-live="polite">
      <div class="capacity-result"><span>每周点评需求</span><strong>{{ hours(weeklyDemand) }}</strong><small>{{ learners }} 人 × {{ feedbackMinutes }} 分钟</small></div>
      <div class="capacity-result"><span>按此服务可接人数</span><strong>{{ seatsAtThisService }} 人</strong><small>仅按点评工时估算</small></div>
      <div class="capacity-result" :class="{ warning: overloaded }"><span>{{ overloaded ? '每周超出' : '每周余量' }}</span><strong>{{ hours(Math.abs(spareHours)) }}</strong><small>{{ overloaded ? '需减少人数、点评或增加导师工时' : '还未计入其他教学工作' }}</small></div>
    </div>
    <div class="capacity-meter" role="img" :aria-label="`每周点评需求 ${hours(weeklyDemand)}，可用工时 ${availableHours} 小时，${overloaded ? '超过容量' : '未超过容量'}`">
      <div class="meter-label"><span>点评工时占用</span><strong>{{ loadPercent.toFixed(0) }}%{{ overloaded ? ' · 超出可用工时' : '' }}</strong></div>
      <div class="meter-track"><span :class="{ warning: overloaded }" :style="{ width: `${loadPercent}%` }"></span></div>
      <small>每周可用 {{ availableHours }} 小时；按 {{ weeks }} 周课程估算，点评总量约 {{ hours(weeklyDemand * weeks) }}。</small>
    </div>
    <p class="capacity-note">人数不是营销稀缺数字，应由真实的点评、答疑和运营容量倒推。若要扩班，先重新估计反馈时间与助教负担，再更新服务说明。</p>
  </section>
</template>

<style scoped>
.course-capacity{--capacity-paper:#faf5ed;--capacity-line:#ddd2c6;--capacity-ink:#29283a;--capacity-muted:#6d6570;--capacity-accent:#9d4c2c;--capacity-cool:#52566f;margin:1.7rem 0;padding:clamp(1rem,3vw,1.6rem);border:1px solid var(--capacity-line);border-left:4px solid var(--capacity-accent);background:var(--capacity-paper);color:var(--capacity-ink);box-shadow:0 12px 32px #29283a0a}.capacity-head{display:flex;align-items:start;justify-content:space-between;gap:12px}.capacity-kicker{color:var(--capacity-accent);font:700 .7rem/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.06em;text-transform:uppercase}.capacity-head h3{margin:.3rem 0 0;font-size:1.22rem;line-height:1.4;letter-spacing:-.025em}.capacity-reset{flex:none;padding:.45rem .65rem;border:1px solid var(--capacity-line);background:transparent;color:inherit;font-size:.75rem}.capacity-lead{margin:.8rem 0 1.2rem;color:var(--capacity-muted);font-size:.82rem;line-height:1.65}.capacity-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.85rem 1.2rem}.capacity-controls label{display:grid;gap:.45rem}.capacity-controls label>span{display:flex;justify-content:space-between;gap:8px;color:var(--capacity-muted);font-size:.76rem}.capacity-controls strong{color:var(--capacity-ink);font-size:.76rem;font-variant-numeric:tabular-nums}.capacity-controls input{width:100%;accent-color:var(--capacity-accent)}.capacity-results{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.65rem;margin:1.2rem 0}.capacity-result{min-width:0;padding:.8rem;border:1px solid var(--capacity-line);background:#fffdf9}.capacity-result>span,.capacity-result>strong,.capacity-result>small{display:block}.capacity-result>span{color:var(--capacity-muted);font-size:.72rem}.capacity-result>strong{margin:.3rem 0;color:var(--capacity-cool);font:700 1.1rem/1.25 ui-monospace,SFMono-Regular,Menlo,monospace;font-variant-numeric:tabular-nums}.capacity-result>small{color:var(--capacity-muted);font-size:.65rem;line-height:1.45}.capacity-result.warning>strong{color:#a34231}.capacity-meter{padding:.8rem 0 .6rem;border-top:1px solid var(--capacity-line)}.meter-label{display:flex;justify-content:space-between;gap:8px;font-size:.75rem}.meter-label strong{font-variant-numeric:tabular-nums}.meter-track{height:10px;margin:.5rem 0;background:#e5dcd2}.meter-track span{display:block;height:100%;background:linear-gradient(90deg,var(--capacity-cool),var(--capacity-accent));transition:width .2s ease}.meter-track span.warning{background:#b34b39}.capacity-meter>small{color:var(--capacity-muted);font-size:.68rem;line-height:1.5}.capacity-note{margin:.8rem 0 0;padding:.7rem .8rem;border-left:2px solid var(--capacity-line);color:var(--capacity-muted);font-size:.75rem;line-height:1.6}.dark .course-capacity{--capacity-paper:#26232c;--capacity-line:#514850;--capacity-ink:#f3e9e0;--capacity-muted:#c5b8b2;--capacity-accent:#ffc096;--capacity-cool:#a8a7c0;box-shadow:0 12px 32px #0003}.dark .capacity-result{background:#302b33}.dark .meter-track{background:#49424a}.dark .capacity-result.warning>strong,.dark .meter-track span.warning{color:#ffc096;background:#c75d4a}.capacity-reset:focus-visible,.capacity-controls input:focus-visible{outline:3px solid var(--capacity-accent);outline-offset:3px}@media(max-width:560px){.capacity-controls{grid-template-columns:1fr}.capacity-results{grid-template-columns:1fr}.capacity-result{display:grid;grid-template-columns:1fr auto;gap:3px 8px}.capacity-result>strong{grid-column:2;grid-row:1 / span 2;text-align:right}.capacity-head h3{font-size:1.05rem}}@media(prefers-reduced-motion:reduce){.meter-track span{transition:none}}
</style>
