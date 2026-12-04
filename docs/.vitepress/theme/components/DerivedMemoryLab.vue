<script setup lang="ts">
import { computed, ref } from 'vue'

// Fictional state only. Real authorization belongs on a trusted server.
const viewer = ref<'a' | 'b'>('a')
const sourceBAllowed = ref(true)
const sourceBChanged = ref(false)
const provenanceKnown = ref(true)
const reasons = computed(() => {
  const result: string[] = []
  if (!provenanceKnown.value) result.push('摘要的完整来源未知')
  if (viewer.value === 'b') result.push('用户乙无权读取来源 A')
  if (!sourceBAllowed.value || viewer.value === 'b') result.push('当前用户无权读取来源 B')
  if (sourceBChanged.value) result.push('来源 B 已更新，摘要仍引用旧版本')
  return result
})
function reset() {
  viewer.value = 'a'
  sourceBAllowed.value = true
  sourceBChanged.value = false
  provenanceKnown.value = true
}
</script>

<template>
  <section class="memory-lab" aria-labelledby="memory-lab-title">
    <p class="eyebrow">互动实验 · 虚构数据</p>
    <h3 id="memory-lab-title">撤销一个来源，摘要还能读吗？</h3>
    <p>假设摘要由来源 A 和 B 的第 1 版共同生成。用户甲最初能读两个来源；用户乙没有获得授权。切换条件，查看保守的读取决策。</p>
    <fieldset><legend>当前用户</legend><label><input v-model="viewer" type="radio" value="a"> 用户甲</label><label><input v-model="viewer" type="radio" value="b"> 用户乙</label></fieldset>
    <div class="controls">
      <label><input v-model="sourceBAllowed" type="checkbox"> 用户甲仍有来源 B 的读取权限</label>
      <label><input v-model="sourceBChanged" type="checkbox"> 来源 B 已更新到第 2 版</label>
      <label><input v-model="provenanceKnown" type="checkbox"> 摘要来源记录完整</label>
    </div>
    <div class="decision" :class="{ denied: reasons.length }" role="status" aria-live="polite">
      <strong>{{ reasons.length ? '拒绝读取摘要' : '允许读取摘要' }}</strong>
      <ul v-if="reasons.length"><li v-for="reason in reasons" :key="reason">{{ reason }}</li></ul>
      <p v-else>当前用户可读取两个来源，且版本与摘要记录一致。</p>
    </div>
    <button type="button" @click="reset">恢复初始条件</button>
    <p class="note">这里只展示规则，没有访问任何真实资料。完整来源记录不等于摘要一定正确；真实系统仍需可信身份、当前授权、缓存失效和竞态处理。</p>
  </section>
</template>

<style scoped>
.memory-lab{margin:1.5rem 0;padding:clamp(1rem,3vw,1.5rem);border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);color:var(--next-text)}.memory-lab h3{margin:.4rem 0 .8rem;font-size:1.25rem}.memory-lab p{line-height:1.7}.eyebrow{color:var(--next-accent);font-weight:700;font-size:.85rem}fieldset{display:flex;flex-wrap:wrap;gap:1rem;margin:1rem 0;padding:.7rem 1rem;border:1px solid var(--next-border);border-radius:8px}legend{padding:0 .3rem;font-weight:700}.controls{display:grid;gap:.7rem;margin:1rem 0}.memory-lab label{display:flex;align-items:baseline;gap:.5rem;line-height:1.5}.memory-lab input{accent-color:var(--next-accent);flex:none}.decision{margin:1rem 0;padding:1rem;border-left:4px solid var(--next-accent);border-radius:5px;background:var(--next-panel)}.decision.denied{border-left-color:#bd613a}.decision p,.decision ul{margin:.5rem 0 0}.decision ul{padding-left:1.3rem}.memory-lab button{padding:.55rem .8rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);color:var(--next-text);font:inherit}.note{font-size:.875rem;color:var(--next-muted)}
</style>
