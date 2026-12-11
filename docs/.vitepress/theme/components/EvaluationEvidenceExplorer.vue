<script setup lang="ts">
import { computed, ref } from 'vue'

const evidence = [
  { id: 'static', label: '静态评估集', question: '已知失败修复了吗？新版本有没有退化？', artifact: '版本化任务、固定环境、逐项评分与回归差异。', blindspot: '固定样本会被反复调优；没进样本的失效不会自己出现。', signal: '回归趋势' },
  { id: 'production', label: '工作流观察', question: '真实工具、权限与用户约束下，系统实际怎么行动？', artifact: '经授权的脱敏轨迹、服务端授权决策、实际副作用和缺失字段。', blindspot: '采样会漏掉罕见行为；监控只看得到已记录的部分。', signal: '实际行为' },
  { id: 'audit', label: '对抗审计', question: '主动改变线索和输入后，能否找到未覆盖的失效？', artifact: '攻击假设、尝试预算、完整轨迹、可复现的新失败模式。', blindspot: '审计未发现问题，只代表给定方法和预算下未发现。', signal: '新失效模式' },
] as const

const activeId = ref<(typeof evidence)[number]['id']>('static')
const active = computed(() => evidence.find(item => item.id === activeId.value) ?? evidence[0])

function moveSelection(event: KeyboardEvent) {
  if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return
  event.preventDefault()
  const current = evidence.findIndex(item => item.id === activeId.value)
  const next = event.key === 'Home' ? 0 : event.key === 'End' ? evidence.length - 1
    : (current + (event.key === 'ArrowRight' ? 1 : -1) + evidence.length) % evidence.length
  activeId.value = evidence[next].id
  document.getElementById(`evidence-tab-${evidence[next].id}`)?.focus()
}
</script>

<template>
  <section class="evidence-explorer" aria-labelledby="evidence-explorer-title">
    <header class="evidence-explorer__header">
      <span>FIELD GUIDE / 评估证据台</span>
      <h3 id="evidence-explorer-title">选择一种证据，看看它能回答什么</h3>
      <p>没有单一分数能代表 Agent 的可靠性。选一类证据，检查它的用途、产物与盲区。</p>
    </header>
    <div class="evidence-explorer__tabs" role="tablist" aria-label="评估证据类型" @keydown="moveSelection">
      <button v-for="(item, index) in evidence" :id="`evidence-tab-${item.id}`" :key="item.id" type="button" role="tab"
        :aria-selected="activeId === item.id" aria-controls="evidence-panel" :tabindex="activeId === item.id ? 0 : -1"
        @click="activeId = item.id">
        <span class="evidence-explorer__index">0{{ index + 1 }}</span>{{ item.label }}
      </button>
    </div>
    <div id="evidence-panel" class="evidence-explorer__panel" role="tabpanel" :aria-labelledby="`evidence-tab-${active.id}`" tabindex="0">
      <div class="evidence-explorer__signal"><span>它主要提供</span><strong>{{ active.signal }}</strong></div>
      <dl>
        <div><dt>要回答</dt><dd>{{ active.question }}</dd></div>
        <div><dt>应留下</dt><dd>{{ active.artifact }}</dd></div>
        <div><dt>容易误读</dt><dd>{{ active.blindspot }}</dd></div>
      </dl>
      <p class="evidence-explorer__rule">发布结论要带上样本、时间、版本与观察范围。<b>“没看到”不等于“不会发生”。</b></p>
    </div>
  </section>
</template>

<style scoped>
.evidence-explorer{--ee-ink:#292b3c;--ee-muted:#69616a;--ee-border:#e1d8ce;--ee-accent:#914222;--ee-panel:#fffdf9;margin:26px 0 34px;overflow:hidden;border:1px solid var(--ee-border);border-radius:10px;background:radial-gradient(ellipse at 100% 0,#d8d4e51f,transparent 38%),var(--ee-panel);color:var(--ee-ink);box-shadow:0 16px 42px #33283a0d}
.evidence-explorer__header{padding:clamp(20px,3vw,30px) clamp(18px,3vw,32px) 18px}.evidence-explorer__header>span{color:var(--ee-accent);font:800 10px/1.5 ui-monospace,monospace;letter-spacing:.14em}.evidence-explorer h3{margin:9px 0 7px;font-size:clamp(20px,2.4vw,27px);letter-spacing:-.025em;line-height:1.35}.evidence-explorer__header p{max-width:68ch;margin:0;color:var(--ee-muted);font-size:13px;line-height:1.7}
.evidence-explorer__tabs{display:flex;gap:8px;padding:0 clamp(18px,3vw,32px) 16px}.evidence-explorer__tabs button{display:flex;align-items:center;gap:8px;min-height:42px;padding:0 13px;border:1px solid var(--ee-border);border-radius:6px;background:transparent;color:var(--ee-muted);font-size:13px;font-weight:650;cursor:pointer;transition:color .16s,border-color .16s,background .16s,transform .16s}.evidence-explorer__tabs button:hover{transform:translateY(-1px);border-color:var(--ee-accent);color:var(--ee-accent)}.evidence-explorer__tabs button[aria-selected=true]{border-color:var(--ee-accent);background:color-mix(in srgb,var(--ee-accent) 8%,var(--ee-panel));color:var(--ee-accent);box-shadow:inset 0 -2px var(--ee-accent)}
.evidence-explorer__tabs button:focus-visible,.evidence-explorer__panel:focus-visible{outline:3px solid color-mix(in srgb,var(--ee-accent) 48%,transparent);outline-offset:2px}.evidence-explorer__index{font:700 10px/1 ui-monospace,monospace;opacity:.7}.evidence-explorer__panel{padding:20px clamp(18px,3vw,32px) 24px;border-top:1px solid var(--ee-border);background:color-mix(in srgb,var(--ee-panel) 80%,#eee8df)}.evidence-explorer__signal{display:flex;align-items:baseline;gap:10px;margin-bottom:16px}.evidence-explorer__signal span{color:var(--ee-muted);font-size:12px}.evidence-explorer__signal strong{color:var(--ee-accent);font-size:18px}
.evidence-explorer dl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0}.evidence-explorer dl>div{padding:13px 14px;border:1px solid var(--ee-border);border-radius:6px;background:var(--ee-panel)}.evidence-explorer dt{margin-bottom:6px;color:var(--ee-accent);font-size:11px;font-weight:750;letter-spacing:.04em}.evidence-explorer dd{margin:0;color:var(--ee-ink);font-size:13px;line-height:1.65}.evidence-explorer__rule{margin:16px 0 0;padding:11px 14px;border-left:3px solid var(--ee-accent);background:color-mix(in srgb,var(--ee-accent) 6%,var(--ee-panel));color:var(--ee-muted);font-size:12px;line-height:1.65}.evidence-explorer__rule b{color:var(--ee-ink)}
:global(.dark) .evidence-explorer{--ee-ink:#f2ece6;--ee-muted:#c7bcb7;--ee-border:#48424b;--ee-accent:#ffc096;--ee-panel:#242331;background:radial-gradient(ellipse at 100% 0,#a59ab320,transparent 38%),var(--ee-panel);box-shadow:0 16px 42px #0003}:global(.dark) .evidence-explorer__panel{background:color-mix(in srgb,var(--ee-panel) 82%,#171720)}
@media(max-width:620px){.evidence-explorer__tabs{display:grid;grid-template-columns:1fr}.evidence-explorer__tabs button{justify-content:flex-start}.evidence-explorer dl{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){.evidence-explorer__tabs button{transition:none}.evidence-explorer__tabs button:hover{transform:none}}
</style>
