<script setup lang="ts">
import { computed, ref } from 'vue'

type Fault = 'before' | 'after'
type Status = 'ready' | 'unknown' | 'confirmed'
const fault = ref<Fault>('after')
const status = ref<Status>('ready')
const records = ref<string[]>([])
const log = ref<string[]>(['选择故障时点，预测下游是否会有工单，然后发送请求。'])
const message = computed(() => status.value === 'ready' ? '尚未发送' : status.value === 'unknown' ? '结果未知' : '已确认')
const count = computed(() => records.value.length)

function send() {
  if (status.value !== 'ready') return
  status.value = 'unknown'
  if (fault.value === 'after') {
    records.value.push('op-17')
    log.value.unshift('下游已创建 op-17，响应丢失；调用方只能记录结果未知。')
  } else {
    log.value.unshift('请求在发送前中断；下游没有创建工单，调用方仍记录结果未知。')
  }
}
function query() {
  if (status.value !== 'unknown') return
  if (records.value.includes('op-17')) {
    status.value = 'confirmed'
    log.value.unshift('按 op-17 查询到匹配记录，调用方确认成功。')
  } else {
    log.value.unshift('查询未找到 op-17；结果仍未知。真实系统可能有查询延迟。')
  }
}
function retrySame() {
  if (status.value !== 'unknown') return
  const existed = records.value.includes('op-17')
  if (!existed) records.value.push('op-17')
  status.value = 'confirmed'
  log.value.unshift(existed ? '下游按原 ID 返回已有工单，没有新增。' : '原 ID 尚无记录；下游创建一条并返回回执。')
}
function retryNew() {
  if (status.value !== 'unknown') return
  const id = `op-new-${records.value.filter(x => x.startsWith('op-new-')).length + 1}`
  records.value.push(id)
  log.value.unshift(`换新 ID ${id} 创建了新工单；原 op-17 的结果仍未知。`)
}
function reset() {
  status.value = 'ready'
  records.value = []
  log.value = ['选择故障时点，预测下游是否会有工单，然后发送请求。']
}
</script>

<template>
  <section class="recovery-lab" aria-labelledby="recovery-lab-title">
    <div class="lab-heading"><div><span class="lab-kicker">动手实验 · 约 3 分钟</span><h3 id="recovery-lab-title">超时后，工单到底创建了吗？</h3></div><span class="lab-badge">浏览器内模拟</span></div>
    <p class="lab-intro">同一次操作使用 <code>op-17</code>。先选择故障，再尝试对账或重试，观察调用方和下游的状态。</p>
    <fieldset class="fault-choice" :disabled="status !== 'ready'">
      <legend>故障发生在什么时候？</legend>
      <label><input v-model="fault" type="radio" value="after"> 下游提交后，响应丢失</label>
      <label><input v-model="fault" type="radio" value="before"> 请求发出前中断</label>
    </fieldset>
    <div class="lab-board" aria-live="polite">
      <div class="state-card"><span>调用方 · op-17</span><strong>{{ message }}</strong><small>超时不等于失败</small></div>
      <div class="state-card"><span>模拟下游 · 工单数</span><strong>{{ count }}</strong><small>{{ count ? records.join('、') : '暂无记录' }}</small></div>
    </div>
    <div class="lab-actions">
      <button class="primary" type="button" :disabled="status !== 'ready'" @click="send">发送请求</button>
      <button type="button" :disabled="status !== 'unknown'" @click="query">按原 ID 对账</button>
      <button type="button" :disabled="status !== 'unknown'" @click="retrySame">用原 ID 重试</button>
      <button type="button" :disabled="status !== 'unknown'" @click="retryNew">换新 ID 重试</button>
      <button class="reset" type="button" @click="reset">重新开始</button>
    </div>
    <p v-if="count > 1" class="lab-warning" role="status">出现多条工单：换 ID 让下游无法识别这是同一次业务意图。</p>
    <div class="lab-log" aria-live="polite"><strong>观察记录</strong><p v-for="(item, index) in log" :key="index">{{ item }}</p></div>
    <p class="lab-note">仅在当前浏览器内模拟，不发送真实请求。本实验假设下游对同 ID、同内容提供可靠幂等和即时查询；实际能否重试须以目标系统的合同、权限和保留期为准。</p>
  </section>
</template>

<style scoped>
.recovery-lab{margin:2rem 0;padding:clamp(1rem,3vw,1.5rem);border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);color:var(--next-text)}
.lab-heading{display:flex;align-items:flex-start;justify-content:space-between;gap:1rem;flex-wrap:wrap}.lab-kicker{color:var(--next-accent);font-size:.875rem;font-weight:700}.lab-heading h3{margin:.35rem 0 0;font-size:1.25rem}.lab-badge{padding:.35rem .65rem;border:1px solid var(--next-border);border-radius:999px;font-size:.8rem;color:var(--next-muted);white-space:nowrap}.lab-intro,.lab-note{font-size:.95rem;line-height:1.7}.fault-choice{display:grid;gap:.7rem;margin:1.2rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:8px}.fault-choice legend{padding:0 .3rem;font-weight:700}.fault-choice label{display:flex;align-items:center;gap:.6rem;cursor:pointer}.fault-choice input{accent-color:var(--next-accent)}
.lab-board{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem}.state-card{display:grid;gap:.5rem;padding:1rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel);min-width:0}.state-card span,.state-card small{color:var(--next-muted);font-size:.85rem;overflow-wrap:anywhere}.state-card strong{font-size:1.25rem}.lab-actions{display:flex;flex-wrap:wrap;gap:.5rem;margin:1.1rem 0}.lab-actions button{border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);padding:.6rem .75rem;color:var(--next-text)}.lab-actions button.primary{background:var(--next-accent);border-color:var(--next-accent);color:var(--next-panel);font-weight:700}.lab-actions button:disabled{opacity:.45;cursor:not-allowed}.lab-actions button:not(:disabled):hover{border-color:var(--next-accent)}.lab-warning{padding:.75rem 1rem;border-left:4px solid #bd7040;background:var(--next-panel)}.lab-log{padding:1rem;border-radius:8px;background:var(--next-panel);border:1px solid var(--next-border)}.lab-log p{margin:.5rem 0 0;font-size:.9rem;line-height:1.6}.lab-note{color:var(--next-muted);margin-bottom:0}@media(max-width:420px){.lab-board{grid-template-columns:1fr}.lab-actions button{flex:1 1 auto}}
</style>
