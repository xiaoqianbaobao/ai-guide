<script setup lang="ts">
import { computed, ref } from 'vue'

type Scenario = 'recovered' | 'uncertain' | 'not-reproduced'
type Step = { actor: string; title: string; detail: string; gate: string }
type Case = { label: string; summary: string; steps: Step[] }

const scenarios: Record<Scenario, Case> = {
  recovered: {
    label: '证据充分，复核后恢复',
    summary: '诊断有可复查的证据，工程师审查补丁；部署后再用独立检查确认恢复。',
    steps: [
      { actor: '系统', title: '告警进入任务', detail: '生成任务 ID，记录服务、时间范围与受影响指标。', gate: '输入：告警 + 脱敏关联 ID' },
      { actor: 'Agent', title: '收集证据并诊断', detail: '比较变更前后 trace、指标和配置；把证据链接与不确定点写入任务。', gate: '门槛：结论能被另一位工程师复查' },
      { actor: '工程师', title: '审查建议与补丁', detail: '确认因果链、回滚方案和风险；必要时要求 Agent 补充实验。', gate: '门槛：人工批准' },
      { actor: '系统 / 人', title: '部署并等待观测', detail: '部署事件唤醒任务；此时 Agent 暂停，不靠轮询或空转等待。', gate: '事件：部署完成' },
      { actor: 'Agent', title: '验证是否回到基线', detail: '检查同一组指标与时间窗。恢复、部分恢复或仍异常都要留下证据。', gate: '终态：已验证 / 需继续调查' },
    ],
  },
  uncertain: {
    label: '因果不清，交给人判断',
    summary: '相关变化不等于根因。证据不足时应停在审查点，不能把猜测包装成已修复。',
    steps: [
      { actor: '系统', title: '告警进入任务', detail: '生成任务 ID，记录服务、时间范围与受影响指标。', gate: '输入：告警 + 脱敏关联 ID' },
      { actor: 'Agent', title: '列出候选原因', detail: '发现一次配置变化，但影响范围和时间关联都不足以证明因果。', gate: '结果：证据不足，显式标注不确定' },
      { actor: '工程师', title: '补充判断或实验', detail: '工程师选择补采样、回放流量或检查其他依赖；任务保留上下文后等待。', gate: '门槛：由人决定下一项验证' },
      { actor: 'Agent / 人', title: '验证结果后再决策', detail: '新证据回到同一任务；只有因果链成立，才进入变更审查。', gate: '状态：等待证据，不是已解决' },
    ],
  },
  'not-reproduced': {
    label: '回放不完整，拒绝下结论',
    summary: '若历史事故复盘或未来日志混入输入，评测分数就不能说明 Agent 真会诊断。',
    steps: [
      { actor: '系统', title: '准备历史案例', detail: '选择事故发生时可见的告警、指标和代码版本。', gate: '检查：输入时间边界' },
      { actor: 'Agent', title: '执行盲测调查', detail: 'Agent 只能访问当时可用的信息，报告假设、证据和置信边界。', gate: '禁止：事故复盘、未来日志、标准答案' },
      { actor: '评估器 / 人', title: '审查数据泄漏', detail: '发现复盘文档晚于事故，却被打包进上下文；本次结果作废。', gate: '结论：评测无效，不能计分' },
      { actor: '工程师', title: '清理样本并重跑', detail: '按时间重建可见数据，再用盲测和独立评分标准重跑。', gate: '状态：等待重新评测' },
    ],
  },
}

const options: { id: Scenario; title: string }[] = [
  { id: 'recovered', title: scenarios.recovered.label },
  { id: 'uncertain', title: scenarios.uncertain.label },
  { id: 'not-reproduced', title: scenarios['not-reproduced'].label },
]
const scenario = ref<Scenario>('recovered')
const activeIndex = ref(0)
const current = computed(() => scenarios[scenario.value])
const active = computed(() => current.value.steps[activeIndex.value])
const finished = computed(() => activeIndex.value === current.value.steps.length - 1)
const progress = computed(() => `${activeIndex.value / Math.max(current.value.steps.length - 1, 1) * 100}%`)
function choose(next: Scenario) { scenario.value = next; activeIndex.value = 0 }
function advance() { if (!finished.value) activeIndex.value += 1 }
function reset() { activeIndex.value = 0 }
</script>

<template>
  <section class="control-room" aria-labelledby="control-room-title">
    <div class="control-room__topline"><span>FIELD SIMULATOR / 现场推演</span><span>教学模拟 · 非生产数据</span></div>
    <div class="control-room__intro">
      <div><p class="control-room__eyebrow">从告警，到可验证的恢复</p><h3 id="control-room-title">让任务跨过等待，也跨过交接。</h3></div>
      <p>切换情境，然后逐步推进。观察 Agent 在哪里暂停、谁持有决策权，以及系统如何证明任务真的结束。</p>
    </div>
    <div class="control-room__scenarios" role="group" aria-label="选择推演情境">
      <button v-for="option in options" :key="option.id" type="button" :aria-pressed="scenario === option.id" @click="choose(option.id)"><span aria-hidden="true">{{ scenario === option.id ? '●' : '○' }}</span>{{ option.title }}</button>
    </div>
    <p class="control-room__summary" aria-live="polite">{{ current.summary }}</p>
    <div class="control-room__map" :style="{ '--step-count': current.steps.length, '--progress': progress }">
      <div class="control-room__rail" aria-hidden="true"><i></i></div>
      <button v-for="(step, index) in current.steps" :key="`${scenario}-${index}`" type="button" class="control-room__node" :class="{ 'is-done': index < activeIndex, 'is-active': index === activeIndex }" :aria-current="index === activeIndex ? 'step' : undefined" @click="activeIndex = index">
        <span class="control-room__node-number">{{ String(index + 1).padStart(2, '0') }}</span><strong>{{ step.title }}</strong><small>{{ step.actor }}</small>
      </button>
    </div>
    <Transition name="room-step" mode="out-in">
      <article :key="`${scenario}-${activeIndex}`" class="control-room__detail" aria-live="polite">
        <div class="control-room__detail-head"><span>当前步骤 / {{ String(activeIndex + 1).padStart(2, '0') }}</span><b>{{ active.actor }}</b></div>
        <h4>{{ active.title }}</h4><p>{{ active.detail }}</p><div class="control-room__gate"><span>检查点</span><strong>{{ active.gate }}</strong></div>
      </article>
    </Transition>
    <div class="control-room__actions"><p v-if="finished" role="status">{{ scenario === 'recovered' ? '任务有了可核验的终态；“已部署”本身不等于“已恢复”。' : '任务停在需要证据或人工决策的位置；没有伪造一个成功终态。' }}</p><p v-else>选择下一步继续推演。也可以点击任意节点回看交接。</p><div><button type="button" class="control-room__advance" :disabled="finished" @click="advance">{{ finished ? '已到当前终点' : '推进到下一步 →' }}</button><button type="button" class="control-room__reset" @click="reset">从头开始</button></div></div>
  </section>
</template>

<style scoped>
.control-room{--room-ink:#f5efe6;--room-muted:#c7b8ad;--room-line:#514a54;--room-copper:#f1ad7c;margin:2rem 0;padding:clamp(1.2rem,3.4vw,2.4rem);overflow:hidden;border:1px solid #524852;border-radius:8px;background:radial-gradient(ellipse at 90% 0%,#7c554533,transparent 34%),linear-gradient(145deg,#292b3c,#20212e 72%);color:var(--room-ink);box-shadow:0 18px 55px #26203318}.control-room__topline,.control-room__detail-head{display:flex;justify-content:space-between;align-items:center;gap:1rem}.control-room__topline{padding-bottom:1rem;border-bottom:1px solid var(--room-line);color:var(--room-muted);font-size:.68rem;font-weight:700;letter-spacing:.12em}.control-room__intro{display:grid;grid-template-columns:1.15fr .85fr;gap:2rem;align-items:end;padding:1.8rem 0 1rem}.control-room__eyebrow,.control-room__detail-head span{margin:0;color:var(--room-copper);font-size:.74rem;font-weight:700;letter-spacing:.08em}.control-room__intro h3{margin:.45rem 0 0;color:var(--room-ink);font-size:clamp(1.35rem,2.8vw,2rem);line-height:1.25;letter-spacing:-.035em}.control-room__intro>p,.control-room__summary{margin:0;color:#d4c8c2;font-size:.92rem;line-height:1.75}.control-room__scenarios{display:flex;flex-wrap:wrap;gap:.55rem;margin:1rem 0 .75rem}.control-room__scenarios button{display:flex;align-items:center;gap:.55rem;min-height:42px;padding:.55rem .75rem;border:1px solid #71646a;border-radius:4px;background:#ffffff08;color:#e8ded7;text-align:left;font:inherit;font-size:.82rem;cursor:pointer;transition:background .18s,border-color .18s,transform .18s}.control-room__scenarios button span{color:#b8a8a0}.control-room__scenarios button[aria-pressed=true]{border-color:var(--room-copper);background:#f1ad7c1b;color:#fff0e4}.control-room__scenarios button:hover{transform:translateY(-1px);border-color:var(--room-copper)}.control-room button:focus-visible{outline:3px solid #ffd4b6;outline-offset:3px}.control-room__summary{min-height:3.2em;padding:.65rem .9rem;border-left:2px solid var(--room-copper);background:#ffffff08}.control-room__map{position:relative;display:grid;grid-template-columns:repeat(var(--step-count),minmax(0,1fr));gap:.6rem;margin:2rem 0 1.35rem}.control-room__rail{position:absolute;top:16px;left:7%;right:7%;height:2px;background:#665b64}.control-room__rail i{display:block;width:var(--progress);height:100%;background:var(--room-copper);transition:width .25s ease}.control-room__node{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:.38rem;min-width:0;padding:0 .25rem .2rem;border:0;background:none;color:#a99d9d;text-align:left;cursor:pointer}.control-room__node-number{display:grid;place-items:center;z-index:1;width:34px;height:34px;border:1px solid #82757a;border-radius:50%;background:#292b3c;color:#d8cac1;font-size:.7rem;font-weight:700}.control-room__node strong{margin-top:.35rem;color:#d4c8c2;font-size:.8rem;line-height:1.4}.control-room__node small{color:#ac9e9e;font-size:.7rem}.control-room__node.is-done .control-room__node-number,.control-room__node.is-active .control-room__node-number{border-color:var(--room-copper);background:var(--room-copper);color:#292637}.control-room__node.is-active strong{color:#fff0e4}.control-room__node.is-active small{color:var(--room-copper)}.control-room__detail{padding:1.1rem 1.25rem;border:1px solid #554a54;border-radius:5px;background:#17192380}.control-room__detail-head{font-size:.75rem}.control-room__detail-head b{padding:.3rem .55rem;border:1px solid #857379;border-radius:99px;color:#f4d1ba;font-size:.7rem}.control-room__detail h4{margin:.7rem 0 .3rem;color:#fff8ee;font-size:1.15rem}.control-room__detail>p{margin:0;color:#d2c5c1;font-size:.91rem;line-height:1.7}.control-room__gate{display:flex;gap:.75rem;align-items:baseline;margin-top:1rem;padding-top:.75rem;border-top:1px solid #514751;font-size:.8rem;line-height:1.6}.control-room__gate span{flex:none;color:var(--room-copper);font-weight:700}.control-room__gate strong{color:#f2e5db;font-weight:500}.control-room__actions{display:flex;justify-content:space-between;align-items:center;gap:1rem;margin-top:1rem}.control-room__actions p{margin:0;color:#c6b7b2;font-size:.8rem;line-height:1.6}.control-room__actions>div{display:flex;gap:.55rem;flex:none}.control-room__advance,.control-room__reset{min-height:42px;padding:.55rem .8rem;border:1px solid #a28b82;border-radius:4px;background:transparent;color:#f7e8db;font:inherit;font-size:.8rem;cursor:pointer}.control-room__advance{border-color:var(--room-copper);background:var(--room-copper);color:#282635;font-weight:700}.control-room__advance:disabled{opacity:.65;cursor:default}.control-room__reset:hover,.control-room__advance:not(:disabled):hover{filter:brightness(1.08)}.room-step-enter-active,.room-step-leave-active{transition:opacity .16s ease,transform .16s ease}.room-step-enter-from{opacity:0;transform:translateY(5px)}.room-step-leave-to{opacity:0;transform:translateY(-4px)}@media(max-width:720px){.control-room__intro{grid-template-columns:1fr;gap:.7rem}.control-room__map{grid-template-columns:1fr;gap:.55rem;margin:1.3rem 0}.control-room__rail{top:14px;bottom:14px;left:16px;right:auto;width:2px;height:auto}.control-room__rail i{width:2px;height:var(--progress);transition:height .25s ease}.control-room__node{display:grid;grid-template-columns:34px minmax(0,1fr) auto;align-items:center;gap:.25rem .7rem;min-height:42px;padding:0}.control-room__node-number{grid-row:span 2}.control-room__node strong{margin:0}.control-room__node small{grid-column:2;grid-row:2}.control-room__actions{align-items:flex-start;flex-direction:column}.control-room__actions>div{width:100%}.control-room__actions button{flex:1}}@media(max-width:420px){.control-room__topline{font-size:.58rem}.control-room__scenarios{display:grid}.control-room__scenarios button{width:100%}.control-room__gate{align-items:flex-start;flex-direction:column;gap:.15rem}.control-room__actions>div{flex-direction:column}}@media(prefers-reduced-motion:reduce){.control-room *, .room-step-enter-active,.room-step-leave-active{transition:none!important}.room-step-enter-from,.room-step-leave-to{opacity:1;transform:none}}
</style>
