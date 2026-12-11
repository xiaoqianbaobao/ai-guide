<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { withBase } from 'vitepress'

type Stage = readonly [string, string, string, string]
const props = defineProps<{ stages: readonly Stage[]; prompts: readonly string[]; activeStage: number }>()
const emit = defineEmits<{ 'update:activeStage': [value: number] }>()

const storageKey = 'zaoyujian-field-notes-v1'
const notes = ref<Record<string, string>>({})
const completed = ref<Record<string, boolean>>({})
const draft = ref('')
const ready = ref(false)
const saveStatus = ref<'idle' | 'saved' | 'error'>('idle')
const stage = computed(() => props.stages[props.activeStage])
const completedCount = computed(() => props.stages.filter(item => completed.value[item[0]]).length)
const progress = computed(() => Math.round(completedCount.value / props.stages.length * 100))
const stageHref = computed(() => stage.value ? withBase(stage.value[3]) : '')
const saveMessage = computed(() => {
  if (saveStatus.value === 'saved') return '已保存在此浏览器 · 内容不会上传'
  if (saveStatus.value === 'error') return '浏览器拒绝保存；请导出手记后再关闭页面'
  return '内容只存在于此浏览器，不会上传'
})
let saveStatusTimer: number | undefined

function persist() {
  if (!ready.value) return
  window.clearTimeout(saveStatusTimer)
  try {
    localStorage.setItem(storageKey, JSON.stringify({ notes: notes.value, completed: completed.value }))
    saveStatus.value = 'saved'
    saveStatusTimer = window.setTimeout(() => { saveStatus.value = 'idle' }, 1800)
  } catch {
    saveStatus.value = 'error'
  }
}

function saveDraft() {
  if (!stage.value) return
  notes.value[stage.value[0]] = draft.value
  persist()
}

function toggleCompleted() {
  if (!stage.value) return
  saveDraft()
  completed.value[stage.value[0]] = !completed.value[stage.value[0]]
  persist()
}

function exportNotes() {
  const lines = ['# 造与见 · 从想法到第一个真实客户：项目手记', '', `导出日期：${new Intl.DateTimeFormat('zh-CN').format(new Date())}`, '', '> 这份手记保存在你的浏览器中。分享前请检查并移除客户、公司和个人敏感信息。', '']
  props.stages.forEach((item, index) => {
    lines.push(`## ${item[0]} / ${item[1]}`, '', `状态：${completed.value[item[0]] ? '已完成' : '进行中'}`, '', props.prompts[index] || item[2], '', notes.value[item[0]] || '（尚无记录）', '')
  })
  const blob = new Blob([lines.join('\n')], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = '造与见-项目手记.md'
  link.click()
  window.setTimeout(() => URL.revokeObjectURL(url), 1000)
}

function move(delta: number) {
  emit('update:activeStage', Math.min(props.stages.length - 1, Math.max(0, props.activeStage + delta)))
}

onMounted(() => {
  try {
    const raw = localStorage.getItem(storageKey)
    if (raw) {
      const parsed = JSON.parse(raw) as { notes?: Record<string, string>; completed?: Record<string, boolean> }
      if (parsed && typeof parsed === 'object') {
        const validStages = new Set(props.stages.map(item => item[0]))
        notes.value = Object.fromEntries(Object.entries(parsed.notes ?? {}).filter(([key, value]) => validStages.has(key) && typeof value === 'string').map(([key, value]) => [key, value.slice(0, 1600)]))
        completed.value = Object.fromEntries(Object.entries(parsed.completed ?? {}).filter(([key, value]) => validStages.has(key) && typeof value === 'boolean'))
      }
    }
  } catch {
    notes.value = {}
    completed.value = {}
  }
  ready.value = true
  draft.value = notes.value[stage.value?.[0] || ''] || ''
})

onBeforeUnmount(() => window.clearTimeout(saveStatusTimer))

watch(() => props.activeStage, index => {
  draft.value = notes.value[props.stages[index]?.[0] || ''] || ''
}, { flush: 'sync' })
</script>

<template>
  <section class="field-notebook" aria-labelledby="field-notebook-title">
    <div class="field-notebook__head">
      <div><p>FIELD NOTES / 项目手记</p><h3 id="field-notebook-title">把学习变成一份可带走的工作记录。</h3></div>
      <div class="field-notebook__progress" role="progressbar" :aria-valuenow="completedCount" :aria-valuemin="0" :aria-valuemax="stages.length" :aria-label="`已完成 ${completedCount} 个学习阶段，共 ${stages.length} 个`">
        <span>{{ String(completedCount).padStart(2, '0') }} <i>/ {{ String(stages.length).padStart(2, '0') }}</i></span><div><b :style="{ width: `${progress}%` }"></b></div><small>阶段有证据，再标记完成</small>
      </div>
    </div>
    <div v-if="stage" class="field-notebook__body">
      <div class="field-notebook__prompt"><span>{{ stage[0] }} / {{ stage[1] }}</span><p>{{ prompts[activeStage] || stage[2] }}</p><a class="field-notebook__lesson" :href="stageHref">打开这一阶段的学习内容 <span aria-hidden="true">↗</span></a><small>提示：记观察和证据；涉及真实客户时，请先去掉可识别信息。</small></div>
      <label class="field-notebook__input"><span class="sr-only">{{ stage[1] }}的个人记录</span><textarea v-model="draft" maxlength="1600" :placeholder="`写下你在「${stage[1]}」阶段看到的事实、做过的动作或尚未验证的问题……`" @input="saveDraft"></textarea><span>{{ draft.length }} / 1600</span></label>
    </div>
    <div class="field-notebook__footer">
      <div class="field-notebook__controls"><button type="button" :disabled="activeStage === 0" @click="move(-1)">← 上一阶段</button><button type="button" :disabled="activeStage === stages.length - 1" @click="move(1)">下一阶段 →</button></div>
      <div class="field-notebook__actions"><small class="field-notebook__save-status" :class="{ 'is-error': saveStatus === 'error' }" role="status" aria-live="polite">{{ saveMessage }}</small><button type="button" class="field-notebook__mark" :aria-pressed="!!completed[stage?.[0] || '']" :disabled="!completed[stage?.[0] || ''] && !draft.trim()" @click="toggleCompleted">{{ completed[stage?.[0] || ''] ? '撤销阶段完成' : '保存并标记完成' }}</button><button type="button" class="field-notebook__export" @click="saveDraft(); exportNotes()">导出手记 ↓</button></div>
    </div>
  </section>
</template>

<style scoped>
.field-notebook{--fn-ink:#292b3c;--fn-muted:#716872;--fn-line:#d8c9bc;--fn-copper:#914222;position:relative;margin:1rem 0 1.4rem;padding:clamp(18px,3vw,28px);overflow:hidden;border:1px solid var(--fn-line);background:linear-gradient(135deg,#fbf7f0 0%,#f0e8de 100%);color:var(--fn-ink)}.field-notebook::before{position:absolute;top:0;left:0;width:4px;height:100%;background:linear-gradient(#d67b4b,#3d4667);content:""}.field-notebook__head{display:flex;justify-content:space-between;align-items:flex-start;gap:24px;padding-bottom:18px;border-bottom:1px solid var(--fn-line)}.field-notebook__head p{margin:0;color:var(--fn-copper);font-size:10px;font-weight:800;letter-spacing:.15em}.field-notebook__head h3{max-width:30ch;margin:7px 0 0;font-size:clamp(19px,2.4vw,26px);line-height:1.35;letter-spacing:-.025em}.field-notebook__progress{width:min(220px,32%);flex:none}.field-notebook__progress>span{display:block;color:var(--fn-copper);font:700 20px/1 ui-monospace,monospace}.field-notebook__progress i{color:var(--fn-muted);font-style:normal;font-size:14px}.field-notebook__progress>div{height:3px;margin:10px 0 7px;background:#d9cec5}.field-notebook__progress b{display:block;height:100%;background:linear-gradient(90deg,#914222,#3d4667);transition:width .25s ease}.field-notebook__progress small,.field-notebook__prompt small{color:var(--fn-muted);font-size:11px;line-height:1.5}.field-notebook__body{display:grid;grid-template-columns:minmax(180px,.72fr) minmax(0,1.28fr);gap:24px;padding:20px 0}.field-notebook__prompt>span{display:block;color:var(--fn-copper);font-size:12px;font-weight:800;letter-spacing:.06em}.field-notebook__prompt p{margin:10px 0;color:var(--fn-ink);font-size:15px;line-height:1.7}.field-notebook__input{display:grid;gap:6px}.field-notebook__input textarea{width:100%;min-height:128px;resize:vertical;padding:13px 15px;border:1px solid #d5c8bd;border-radius:2px;background:#fffdf9;color:var(--fn-ink);font-family:inherit;font-size:14px;line-height:1.7;box-shadow:inset 0 1px 2px #2c21300a}.field-notebook__input textarea::placeholder{color:#8b8389}.field-notebook__input>span:last-child{justify-self:end;color:var(--fn-muted);font-size:11px;font-variant-numeric:tabular-nums}.field-notebook__footer{display:flex;justify-content:space-between;align-items:center;gap:14px;padding-top:15px;border-top:1px solid var(--fn-line)}.field-notebook__controls,.field-notebook__actions{display:flex;align-items:center;flex-wrap:wrap;gap:8px}.field-notebook button{min-height:36px;padding:7px 10px;border:1px solid var(--fn-line);border-radius:3px;background:#fffaf4;color:var(--fn-ink);font-family:inherit;font-size:12px;font-weight:600;line-height:1.3;cursor:pointer;transition:transform .16s,border-color .16s,background-color .16s}.field-notebook button:hover:not(:disabled){transform:translateY(-1px);border-color:var(--fn-copper)}.field-notebook button:disabled{opacity:.45;cursor:not-allowed}.field-notebook button:focus-visible,.field-notebook textarea:focus-visible{outline:3px solid #a65d3c;outline-offset:2px}.field-notebook__actions{justify-content:flex-end}.field-notebook__actions small{max-width:220px;color:var(--fn-muted);font-size:10px;line-height:1.5}.field-notebook .field-notebook__mark{border-color:#914222;background:#914222;color:#fff8ef}.field-notebook .field-notebook__export{background:transparent}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}.dark .field-notebook{--fn-ink:#f4eee8;--fn-muted:#c2b7b2;--fn-line:#51454b;--fn-copper:#ffc096;background:linear-gradient(135deg,#2c2a32,#252632)}.dark .field-notebook__input textarea,.dark .field-notebook button{background:#302e37;color:var(--fn-ink);border-color:#5b4e53}.dark .field-notebook .field-notebook__mark{background:#ffc096;color:#2c2731;border-color:#ffc096}.dark .field-notebook__progress>div{background:#514a50}
@media(max-width:700px){.field-notebook__head{flex-direction:column}.field-notebook__progress{width:100%}.field-notebook__body{grid-template-columns:1fr;gap:12px}.field-notebook__footer{align-items:flex-start;flex-direction:column}.field-notebook__actions{justify-content:flex-start}.field-notebook__actions small{flex-basis:100%;max-width:none}}
@media(prefers-reduced-motion:reduce){.field-notebook *{transition:none!important}}
</style>

<style scoped>
.field-notebook__lesson {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  margin: 0 0 0.6rem;
  color: var(--fn-copper);
  font-size: 0.85rem;
  font-weight: 700;
  text-decoration: underline;
  text-decoration-color: color-mix(in srgb, var(--fn-copper) 45%, transparent);
  text-underline-offset: 3px;
}

.field-notebook__lesson span {
  transition: transform 0.16s ease;
}

.field-notebook__lesson:hover span {
  transform: translate(2px, -2px);
}

.field-notebook__lesson:focus-visible {
  outline: 3px solid var(--fn-copper);
  outline-offset: 3px;
}

.field-notebook__save-status.is-error {
  color: #a34231;
  font-weight: 700;
}

.dark .field-notebook__save-status.is-error {
  color: #ffb3a4;
}

@media (prefers-reduced-motion: reduce) {
  .field-notebook__lesson span {
    transition: none;
  }
}
</style>
