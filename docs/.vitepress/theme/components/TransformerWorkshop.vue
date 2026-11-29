<script setup lang="ts">
import { computed, ref, watch } from 'vue'

const chapters = ['位置与向量', '注意力遮罩', '层与残差', 'KV Cache', '采样']
const chapter = ref(0)
const token = ref(0)
const positionOn = ref(false)
const words = ['小猫', '看到', '小猫']
const embeddings = [[1, 0], [0, 1], [1, 0]]
const rotated = computed(() => {
  const [x, y] = embeddings[token.value]
  const angle = positionOn.value ? token.value * 0.6 : 0
  return [x * Math.cos(angle) - y * Math.sin(angle), x * Math.sin(angle) + y * Math.cos(angle)]
})
const layer = ref(1)
const towerAngle = ref(0)
const pulseVersion = ref(0)
const contextLength = ref(8)
const cacheOn = ref(true)
const projections = computed(() => cacheOn.value ? contextLength.value : contextLength.value * (contextLength.value + 1) / 2)
const visiblePositions = computed(() => [...Array.from({ length: Math.min(11, contextLength.value - 1) }, (_, i) => i + 1), contextLength.value])
const hiddenPositions = computed(() => Math.max(0, contextLength.value - 12))
const temperature = ref(1)
const topK = ref(3)
const candidates = ['睡觉', '奔跑', '发光']
const logits = [1.2, 0.7, -0.3]
const probabilities = computed(() => {
  const selected = new Set(logits.map((_, i) => i).sort((a, b) => logits[b] - logits[a]).slice(0, topK.value))
  const scaled = logits.map((x, i) => selected.has(i) ? x / temperature.value : -Infinity)
  const max = Math.max(...scaled)
  const weights = scaled.map(x => Math.exp(x - max))
  const total = weights.reduce((a, b) => a + b, 0)
  return weights.map(x => x / total)
})
const sampled = ref('')
watch([temperature, topK], () => { sampled.value = '' })
function sample() {
  const x = Math.random()
  let sum = 0
  const index = probabilities.value.findIndex(p => { sum += p; return x < sum })
  sampled.value = candidates[index < 0 ? candidates.length - 1 : index]
}
const fmt = (n: number) => n.toFixed(3)
</script>

<template>
  <div class="workshop">
    <nav class="chapters" aria-label="Transformer 实验章节">
      <button v-for="(name, i) in chapters" :key="name" type="button" :aria-current="chapter === i ? 'step' : undefined" @click="chapter = i">{{ i + 1 }}. {{ name }}</button>
    </nav>
    <section v-if="chapter === 0" class="panel">
      <p class="eyebrow">第一步 · 输入</p><h2>相同的词，如何携带不同位置？</h2>
      <p>这里将三个预设 token 映射为二维教学向量，两个“小猫”有相同初始向量。选择位置，再打开旋转，比较它们。</p>
      <div class="buttons"><button v-for="(word, i) in words" :key="i" type="button" :aria-pressed="token === i" @click="token = i">{{ i + 1 }} · {{ word }}</button></div>
      <label class="control"><input v-model="positionOn" type="checkbox"> 加入位置旋转</label>
      <div class="vector-visual">
        <svg viewBox="0 0 220 220" role="img" :aria-label="`原向量 [${embeddings[token].join(', ')}]；当前位置向量 [${rotated.map(fmt).join(', ')}]`">
          <defs><marker id="vector-original-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="var(--next-muted)" /></marker><marker id="vector-result-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="var(--next-accent)" /></marker></defs>
          <circle cx="110" cy="110" r="70" fill="none" stroke="var(--next-border)" stroke-width="1" />
          <path d="M 25 110 H 195 M 110 25 V 195" fill="none" stroke="var(--next-border)" stroke-width="1" />
          <line x1="110" y1="110" :x2="110 + 70 * embeddings[token][0]" :y2="110 - 70 * embeddings[token][1]" stroke="var(--next-muted)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#vector-original-arrow)" />
          <line x1="110" y1="110" :x2="110 + 70 * rotated[0]" :y2="110 - 70 * rotated[1]" stroke="var(--next-accent)" stroke-width="3" marker-end="url(#vector-result-arrow)" />
          <circle cx="110" cy="110" r="3" fill="var(--next-text)" />
        </svg>
        <div class="vector-legend"><span><i class="original"></i> 原始向量</span><span><i class="result"></i> 当前向量</span><small>箭头重合时，当前向量覆盖原始向量。</small></div>
      </div>
      <div class="output" aria-live="polite"><span>位置 {{ token + 1 }} · {{ words[token] }}</span><strong>[{{ rotated.map(fmt).join(', ') }}]</strong></div>
      <p class="note">这是二维旋转的简化演示：角度按位置递增；它不是完整的 RoPE 实现，也没有运行分词器或真实词嵌入。</p>
    </section>
    <section v-else-if="chapter === 1" class="panel"><p class="eyebrow">第二步 · 注意力</p><h2>当前位置可以读取谁？</h2><p>从固定的 Q、K、V 出发，观察因果遮罩如何改变 softmax 权重与输出。</p><AttentionMaskLab /></section>
    <section v-else-if="chapter === 2" class="panel">
      <p class="eyebrow">第三步 · 层叠结构</p><h2>一层做什么，多层又意味着什么？</h2>
      <p>选择一层，沿着示意路径看信息如何经过注意力、残差和前馈网络。</p>
      <label class="control" for="workshop-layer">当前层：{{ layer }} / 6</label><input id="workshop-layer" v-model.number="layer" type="range" min="1" max="6" step="1">
      <label class="control" for="workshop-angle">调整观察角度：{{ towerAngle }}°</label><input id="workshop-angle" v-model.number="towerAngle" type="range" min="-35" max="35" step="5">
      <div class="tower-stage" aria-hidden="true">
        <div :key="pulseVersion" class="tower-scene" :class="{ 'is-pulsing': pulseVersion > 0 }" :style="{ '--tower-angle': `${towerAngle}deg` }">
          <div v-for="i in 6" :key="i" class="tower-plate" :class="{ selected: i === layer }" :style="{ transform: `translateZ(${(i - 1) * 20}px)`, animationDelay: `${(i - 1) * 0.16}s` }"><span>第 {{ i }} 层</span></div>
        </div>
      </div>
      <div class="tower-controls"><button type="button" @click="pulseVersion++">播放信息流示意</button><span aria-live="polite">{{ pulseVersion ? '示意动画已触发' : `已选择第 ${layer} 层` }}</span></div>
      <div class="blocks"><div>输入表示</div><div>注意力 + 残差</div><div>前馈网络 + 残差</div><div>输出到下一层</div></div>
      <p class="note">层塔和光效仅展示常见的层级关系，不计算模型激活；归一化位置、激活函数和具体结构随架构而异，不能把示意图当作所有 Transformer 的实现。系统设置为减少动态效果时，动画会关闭。</p>
    </section>
    <section v-else-if="chapter === 3" class="panel">
      <p class="eyebrow">第四步 · 推理缓存</p><h2>为什么要保存已经算过的 K、V？</h2>
      <p>假设从空序列逐个处理 N 个 token：比较重复计算全部历史位置的投影次数，与复用已有 K/V 的次数。</p>
      <label class="control" for="workshop-length">序列长度：{{ contextLength }}</label><input id="workshop-length" v-model.number="contextLength" type="range" min="1" max="64" step="1">
      <label class="control"><input v-model="cacheOn" type="checkbox"> 复用历史 K/V</label>
      <div class="cache-visual" aria-live="polite">
        <strong>第 {{ contextLength }} 步：{{ cacheOn ? '复用历史，只投影当前位置' : '重新投影全部可见位置' }}</strong>
        <div class="cache-grid"><template v-for="(position, index) in visiblePositions" :key="position"><span v-if="hiddenPositions && index === visiblePositions.length - 1" class="cache-ellipsis">… {{ hiddenPositions }} 项</span><span class="cache-cell" :class="{ current: position === contextLength, reused: cacheOn && position !== contextLength, recalculated: !cacheOn && position !== contextLength }"><b>{{ position }}</b><small>{{ position === contextLength ? '当前' : cacheOn ? '复用' : '重算' }}</small></span></template></div>
        <p>本步投影 {{ cacheOn ? 1 : contextLength }} 个位置的 K/V；注意力仍需要读取可见的历史 K/V。</p>
      </div>
      <div class="output" aria-live="polite"><span>示例中累计 K/V 位置投影次数</span><strong>{{ projections }}</strong></div>
      <p class="note">每个位置的一组 K 和 V 作为一个计数单位。本例假设从空序列逐个处理：无缓存按 1 + … + N，有缓存按 N；图中省略中间位置时仍计入总数。它不是完整计算量、真实延迟或显存测量；实际系统会按层与头维护缓存，且通常还有预填充阶段。</p>
    </section>
    <section v-else class="panel">
      <p class="eyebrow">第五步 · 下一个 token</p><h2>温度与 top-k 如何改变采样？</h2>
      <p>固定三个虚构候选项的 logits：top-k 先限制候选范围，温度调整保留项的相对概率，再用 softmax 和随机抽样选择一项。</p>
      <label class="control" for="workshop-temperature">温度：{{ temperature.toFixed(1) }}</label><input id="workshop-temperature" v-model.number="temperature" type="range" min="0.2" max="2" step="0.1">
      <label class="control" for="workshop-top-k">保留概率最高的候选数 top-k：{{ topK }}</label><input id="workshop-top-k" v-model.number="topK" type="range" min="1" max="3" step="1">
      <div class="distribution" aria-live="polite"><div v-for="(word, i) in candidates" :key="word"><span>{{ word }} <small>logit {{ logits[i] }}{{ probabilities[i] === 0 ? ' · 已过滤' : '' }}</small></span><strong>{{ (probabilities[i] * 100).toFixed(1) }}%</strong><div class="track"><div :style="{ width: `${probabilities[i] * 100}%` }"></div></div></div></div>
      <button type="button" class="sample" @click="sample">抽样一次</button><span v-if="sampled" class="sampled" role="status">本次：{{ sampled }}</span>
      <p class="note">本例中温度始终大于 0，top-k 按固定 logits 排序；当 k=1 时只剩一个候选，调温度不会改变结果。这是三个固定分数上的随机实验，不调用语言模型；单次结果不能代表长期频率，也没有实现 top-p 等其他策略。</p>
    </section>
    <div class="chapter-actions"><button type="button" :disabled="chapter === 0" @click="chapter--">上一节</button><span>{{ chapter + 1 }} / {{ chapters.length }}</span><button type="button" :disabled="chapter === chapters.length - 1" @click="chapter++">下一节</button></div>
  </div>
</template>

<style scoped>
.workshop{margin:1.5rem 0;border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);overflow:hidden}.chapters{display:flex;gap:.5rem;overflow:auto;padding:1rem;border-bottom:1px solid var(--next-border)}button{padding:.6rem .8rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);color:var(--next-text);font:inherit;white-space:nowrap}button[aria-current],button[aria-pressed="true"]{border-color:var(--next-accent);color:var(--next-accent);font-weight:700}button:disabled{opacity:.4;cursor:not-allowed}.panel{padding:clamp(1rem,3vw,1.5rem)}.panel h2{font-size:1.45rem;margin:.5rem 0 1rem;padding:0;border:0}.eyebrow{color:var(--next-accent);font-size:.875rem;font-weight:700}.buttons{display:flex;flex-wrap:wrap;gap:.5rem}.control{display:flex;align-items:center;gap:.5rem;margin:1rem 0;font-weight:600}.panel input[type="range"]{width:100%;accent-color:var(--next-accent)}.panel input[type="checkbox"]{accent-color:var(--next-accent)}.output{display:flex;justify-content:space-between;gap:.8rem;flex-wrap:wrap;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.output strong{color:var(--next-accent);font-size:1.3rem}.note{color:var(--next-muted);font-size:.9rem;line-height:1.7}.blocks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem}.blocks div{padding:.8rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:6px}.distribution{display:grid;gap:.75rem}.distribution span,.distribution strong{display:inline-block}.distribution strong{float:right}.distribution small{color:var(--next-muted)}.track{clear:both;height:8px;background:var(--next-border);border-radius:10px;overflow:hidden}.track div{height:100%;background:var(--next-accent)}.sample{margin-top:1rem}.sampled{margin-left:.8rem;font-weight:700}.chapter-actions{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1rem;border-top:1px solid var(--next-border)}.chapter-actions span{color:var(--next-muted)}@media(max-width:500px){.blocks{grid-template-columns:1fr}}
</style>

<style scoped>
.vector-visual{display:flex;align-items:center;justify-content:center;gap:1rem;flex-wrap:wrap;margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel)}.vector-visual svg{width:min(100%,220px);height:auto}.vector-legend{display:grid;gap:.5rem;max-width:12rem;color:var(--next-muted);font-size:.85rem}.vector-legend span{display:flex;align-items:center;gap:.5rem}.vector-legend i{display:inline-block;width:1.5rem;border-top:3px solid var(--next-accent)}.vector-legend i.original{border-top:2px dashed var(--next-muted)}.vector-legend small{line-height:1.5}
.cache-visual{margin:1rem 0;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.cache-visual>strong{display:block;line-height:1.5}.cache-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(55px,1fr));gap:.45rem;margin:.8rem 0}.cache-cell{display:grid;gap:.15rem;text-align:center;padding:.5rem .25rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-bg)}.cache-cell small{font-size:.75rem}.cache-cell.current{border-color:var(--next-accent);color:var(--next-accent);font-weight:700}.cache-cell.recalculated{border-color:#b66e3c}.cache-ellipsis{align-self:center;text-align:center;font-size:.8rem;color:var(--next-muted)}.cache-visual p{margin:.5rem 0 0;font-size:.9rem;line-height:1.6;color:var(--next-muted)}
.tower-stage{height:250px;display:grid;place-items:center;margin:1rem 0;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px;overflow:hidden;perspective:800px}
.tower-scene{position:relative;width:150px;height:90px;transform-style:preserve-3d;transform:translateY(38px) rotateX(58deg) rotateZ(-30deg) rotateY(var(--tower-angle));transition:transform .2s ease}
.tower-plate{position:absolute;inset:0;display:grid;place-items:center;border:2px solid var(--next-accent);border-radius:10px;background:var(--next-panel);color:var(--next-text);font-weight:700;opacity:.86;box-shadow:0 5px 12px #0002}
.tower-plate.selected{background:var(--next-accent);color:var(--next-panel);opacity:1}
.is-pulsing .tower-plate{animation:tower-pulse .65s ease 1}
.tower-controls{display:flex;align-items:center;gap:1rem;flex-wrap:wrap;margin:1rem 0}.tower-controls span{font-size:.9rem;color:var(--next-muted)}
@keyframes tower-pulse{50%{background:#e9b95f;color:#1b2420;opacity:1}}
@media(max-width:400px){.tower-scene{transform:translateY(32px) scale(.8) rotateX(58deg) rotateZ(-30deg) rotateY(var(--tower-angle))}}
@media(prefers-reduced-motion:reduce){.tower-scene{transition:none}.is-pulsing .tower-plate{animation:none}}
</style>
