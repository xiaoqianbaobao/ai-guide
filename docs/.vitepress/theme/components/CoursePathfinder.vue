<script setup lang="ts">
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'

type Coding = 'ready' | 'learning' | 'new'
type Goal = 'problem' | 'build' | 'pilot'

const coding = ref<Coding | ''>('')
const hasUser = ref<boolean | null>(null)
const goal = ref<Goal | ''>('')
const answered = computed(() => [coding.value !== '', hasUser.value !== null, goal.value !== ''].filter(Boolean).length)
const recommendation = computed(() => {
  if (!coding.value || hasUser.value === null || !goal.value) return null
  if (coding.value === 'new') {
    return { eyebrow: '先建立编程基础', title: '先做出一个小程序，再进入 Agent 项目。', body: '这门课程面向会读写代码、调用 API 的开发者。你可以先补 Python、API 和命令行基础；入门材料目前免费开放。', link: '/models/python-basics/', linkText: '从 Python 基础开始' }
  }
  if (hasUser.value === false || goal.value === 'problem') {
    return { eyebrow: '先验证问题', title: '先找到一个真实任务，再选 Agent 方案。', body: '先复盘具体使用者最近一次怎么完成工作。用访谈练习区分观察、推断和待验证假设；暂时没有目标用户也没关系，先练习找访谈对象。', link: '/10-product-fde/customer-discovery', linkText: '打开客户访谈实战' }
  }
  if (goal.value === 'pilot') {
    return { eyebrow: '先规划试点', title: '用基线、授权和验收条件谈下一步。', body: '先把成本假设、数据授权、成功指标和失败处理写清楚。试点计划不是成交承诺；关键业务数字需要与你的潜在客户共同核验。', link: '/10-product-fde/pilot-to-first-customer', linkText: '设计一个可验证的试点' }
  }
  return { eyebrow: coding.value === 'ready' ? '适合从项目练习开始' : '边补基础，边做项目', title: '从只读闭环开始，逐步加上可靠性。', body: '先运行知识查询，再补证据拒答、权限、人审、评估和恢复。课程仍在规划；项目任务书、代码和验收练习现在可以免费体验。', link: '/guide/enterprise-agent-project-brief', linkText: '打开免费项目任务书' }
})

function selectCoding(value: Coding) { coding.value = value }
function selectUser(value: boolean) { hasUser.value = value }
function selectGoal(value: Goal) { goal.value = value }
function reset() { coding.value = ''; hasUser.value = null; goal.value = '' }
</script>

<template>
  <section class="course-pathfinder" aria-labelledby="pathfinder-title">
    <header class="course-pathfinder__header"><div><p>COURSE FIT / 课程入口向导</p><h2 id="pathfinder-title">先选一个适合自己的起点。</h2></div><span>01 — 03 · 本地计算</span></header>
    <div class="course-pathfinder__layout">
      <div class="course-pathfinder__questions">
        <fieldset>
          <legend><span>01</span>你的编程基础如何？</legend>
          <div class="course-pathfinder__choices">
            <button id="pf-code-ready" type="button" :aria-pressed="coding === 'ready'" @click="selectCoding('ready')">能读写代码、调用 API</button>
            <button id="pf-code-learning" type="button" :aria-pressed="coding === 'learning'" @click="selectCoding('learning')">正在补基础</button>
            <button id="pf-code-new" type="button" :aria-pressed="coding === 'new'" @click="selectCoding('new')">目前还不会写代码</button>
          </div>
        </fieldset>
        <fieldset>
          <legend><span>02</span>你能接触到一个具体任务的使用者吗？</legend>
          <div class="course-pathfinder__choices course-pathfinder__choices--short">
            <button id="pf-user-yes" type="button" :aria-pressed="hasUser === true" @click="selectUser(true)">能，或可以约到访谈</button>
            <button id="pf-user-no" type="button" :aria-pressed="hasUser === false" @click="selectUser(false)">暂时不能</button>
          </div>
        </fieldset>
        <fieldset>
          <legend><span>03</span>现在最想推进什么？</legend>
          <div class="course-pathfinder__choices">
            <button id="pf-goal-problem" type="button" :aria-pressed="goal === 'problem'" @click="selectGoal('problem')">找到值得解决的问题</button>
            <button id="pf-goal-build" type="button" :aria-pressed="goal === 'build'" @click="selectGoal('build')">做出可靠的 Agent</button>
            <button id="pf-goal-pilot" type="button" :aria-pressed="goal === 'pilot'" @click="selectGoal('pilot')">准备客户试点</button>
          </div>
        </fieldset>
        <div class="course-pathfinder__footer"><span>{{ answered }}/3 项已选择</span><button type="button" @click="reset">重新选择</button></div>
      </div>
      <Transition name="pathfinder" mode="out-in">
        <aside v-if="recommendation" :key="recommendation.eyebrow + recommendation.title" class="course-pathfinder__result" aria-live="polite">
          <p>{{ recommendation.eyebrow }}</p><h3>{{ recommendation.title }}</h3><span>{{ recommendation.body }}</span><a :href="withBase(recommendation.link)">{{ recommendation.linkText }} <b aria-hidden="true">↗</b></a>
        </aside>
        <aside v-else key="empty" class="course-pathfinder__result course-pathfinder__result--empty" aria-live="polite">
          <p>YOUR NEXT MOVE / 下一步</p><h3>三项选完后，<br>这里会给你一条学习入口。</h3><span>选择不会上传或保存。它只根据你的答案推荐现有免费内容，不会替你判断是否应该买课。</span><div class="course-pathfinder__meter" aria-hidden="true"><i :style="{ width: `${answered / 3 * 100}%` }"></i></div>
        </aside>
      </Transition>
    </div>
    <p class="course-pathfinder__disclaimer">课程尚未开放购买；本向导不收集联系方式，也不记录你的选择。你可以直接阅读所有已开放的免费材料。</p>
  </section>
</template>

<style scoped>
.course-pathfinder{--pf-ink:#27283a;--pf-muted:#6c6570;--pf-paper:#f3ede5;--pf-line:#ded3c8;--pf-copper:#934828;margin:2rem 0;padding:clamp(1rem,3vw,1.65rem);border:1px solid var(--pf-line);border-radius:7px;background:var(--pf-paper);color:var(--pf-ink)}.course-pathfinder__header{display:flex;justify-content:space-between;align-items:end;gap:1rem;padding-bottom:1rem;border-bottom:1px solid var(--pf-line)}.course-pathfinder__header p,.course-pathfinder__result>p{margin:0;color:var(--pf-copper);font-size:.7rem;font-weight:800;letter-spacing:.12em}.course-pathfinder__header h2{margin:.35rem 0 0;color:var(--pf-ink);font-size:clamp(1.2rem,2.5vw,1.65rem);line-height:1.35}.course-pathfinder__header>span{flex:none;color:var(--pf-muted);font-size:.68rem;letter-spacing:.08em}.course-pathfinder__layout{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(250px,.92fr);gap:1.1rem;padding-top:1.1rem}.course-pathfinder__questions{display:flex;flex-direction:column;gap:.85rem}.course-pathfinder fieldset{min-width:0;margin:0;padding:0;border:0}.course-pathfinder legend{display:flex;align-items:center;gap:.65rem;margin-bottom:.5rem;color:var(--pf-ink);font-size:.87rem;font-weight:750}.course-pathfinder legend>span{color:var(--pf-copper);font-size:.7rem;font-weight:800;font-variant-numeric:tabular-nums}.course-pathfinder__choices{display:flex;flex-wrap:wrap;gap:.4rem}.course-pathfinder__choices button{min-height:38px;padding:.45rem .65rem;border:1px solid #cfc2b7;border-radius:4px;background:#fffdf9;color:#403d46;text-align:left;font:inherit;font-size:.75rem;cursor:pointer;transition:border-color .16s,background-color .16s,transform .16s}.course-pathfinder__choices button:hover{border-color:var(--pf-copper);transform:translateY(-1px)}.course-pathfinder__choices button[aria-pressed=true]{border-color:var(--pf-copper);background:#934828;color:#fff8ef;box-shadow:inset 0 -2px #612f1e}.course-pathfinder button:focus-visible,.course-pathfinder a:focus-visible{outline:3px solid #bc7756;outline-offset:3px}.course-pathfinder__result{display:flex;flex-direction:column;align-items:flex-start;min-height:100%;padding:1.15rem;border:1px solid #494252;border-left:3px solid #efad7d;border-radius:4px;background:radial-gradient(ellipse at 100% 0%,#8958492b,transparent 45%),linear-gradient(145deg,#292b3c,#20212e);color:#f5efe8}.course-pathfinder__result>p{color:#f1ad7c}.course-pathfinder__result h3{margin:.6rem 0 .5rem;color:#fff8ee;font-size:clamp(1.15rem,2vw,1.5rem);line-height:1.35}.course-pathfinder__result>span{color:#d9cfc9;font-size:.82rem;line-height:1.75}.course-pathfinder__result>a{display:inline-flex;align-items:center;gap:.7rem;margin-top:auto;padding-top:1.05rem;color:#ffd0ad;font-size:.82rem;font-weight:750;text-decoration:none}.course-pathfinder__result>a:hover{text-decoration:underline;text-underline-offset:4px}.course-pathfinder__result--empty h3{margin-top:1rem}.course-pathfinder__meter{width:100%;height:3px;margin-top:auto;background:#554d59}.course-pathfinder__meter i{display:block;height:100%;background:#f1ad7c;transition:width .2s}.course-pathfinder__footer{display:flex;justify-content:space-between;align-items:center;color:var(--pf-muted);font-size:.72rem}.course-pathfinder__footer button{padding:.3rem .15rem;border:0;background:transparent;color:var(--pf-copper);font:inherit;cursor:pointer}.course-pathfinder__disclaimer{margin:.8rem 0 0;color:var(--pf-muted);font-size:.7rem;line-height:1.6}.pathfinder-enter-active,.pathfinder-leave-active{transition:opacity .15s ease,transform .15s ease}.pathfinder-enter-from{opacity:0;transform:translateY(5px)}.pathfinder-leave-to{opacity:0;transform:translateY(-4px)}@media(max-width:740px){.course-pathfinder__layout{grid-template-columns:1fr}.course-pathfinder__result{min-height:210px}.course-pathfinder__result>a,.course-pathfinder__meter{margin-top:1rem}}@media(max-width:480px){.course-pathfinder__header{align-items:flex-start;flex-direction:column;gap:.3rem}.course-pathfinder__choices{display:grid;grid-template-columns:1fr}.course-pathfinder__choices button{width:100%;min-height:42px}.course-pathfinder__result{min-height:0}.course-pathfinder__result>a{margin-top:1rem}}@media(prefers-reduced-motion:reduce){.course-pathfinder *,.pathfinder-enter-active,.pathfinder-leave-active{transition:none!important}.pathfinder-enter-from,.pathfinder-leave-to{opacity:1;transform:none}}
</style>
