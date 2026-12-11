<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import KVCacheScene from './KVCacheScene.vue'
import TransformerStackScene from './TransformerStackScene.vue'
import { rotate2d, cacheProjectionCount, topKProbabilities, sampleIndex } from '../utils/labs-math.mjs'

const chapters = ['位置与向量', '注意力遮罩', '层与残差', 'KV Cache', '采样']
const chapter = ref(0)
const progressKey = 'zaoyujian-transformer-chapter'
const savedChapter = ref<number | null>(null)
const progressMessage = ref('')
onMounted(() => {
  try {
    const value = localStorage.getItem(progressKey)
    if (value !== null && /^[0-4]$/.test(value)) savedChapter.value = Number(value)
  } catch { /* A disabled store leaves the lab fully usable. */ }
})
function saveChapter() {
  try {
    localStorage.setItem(progressKey, String(chapter.value))
    savedChapter.value = chapter.value
    progressMessage.value = `已保存第 ${chapter.value + 1} 节`
  } catch { progressMessage.value = '保存失败，请检查浏览器存储设置' }
}
function clearChapter() {
  try {
    localStorage.removeItem(progressKey)
    savedChapter.value = null
    progressMessage.value = '已清除保存的章节'
  } catch { progressMessage.value = '清除失败，请检查浏览器存储设置' }
}
const workshop = ref<HTMLElement | null>(null)
const attentionCurrent = ref(1)
const attentionCausal = ref(true)
const attentionValueSet = ref<'basis' | 'alternate'>('basis')
async function goToChapter(index: number) {
  if (index < 0 || index >= chapters.length || index === chapter.value) return
  chapter.value = index
  await nextTick()
  const title = workshop.value?.querySelector<HTMLElement>('.panel h2')
  if (!title) return
  title.setAttribute('tabindex', '-1')
  title.focus({ preventScroll: true })
  title.scrollIntoView({ block: 'start', behavior: 'auto' })
}
const token = ref(0)
const positionOn = ref(false)
const words = ['小猫', '看到', '小猫']
const embeddings = [[1, 0], [0, 1], [1, 0]]
const rotated = computed(() => {
  const angle = positionOn.value ? token.value * 0.6 : 0
  return rotate2d(embeddings[token.value], angle)
})
const layer = ref(1)
const pulseVersion = ref(0)
const blockStep = ref(0)
const blockSteps = [
  { name: '输入表示', value: '[1.0, 2.0]', detail: '把这个二维向量当作当前位置进入本层的表示。数字是为了演示手工设定的。', calculation: '输入 x = [1.0, 2.0]' },
  { name: '注意力', value: '[0.5, -0.5]', detail: '注意力先利用可见位置的信息计算一个更新量；这里直接给出假设结果，不展示 Q、K、V 的计算。', calculation: '假设注意力更新 a = [0.5, -0.5]' },
  { name: '第一次残差', value: '[1.5, 1.5]', detail: '把注意力更新逐项加回输入：原来的表示有一条直接传递的路径。', calculation: 'x + a = [1.0, 2.0] + [0.5, -0.5]' },
  { name: '前馈与残差', value: '[1.8, 1.3]', detail: '前馈网络对当前位置的表示做变换，再把假设的更新量逐项加回。该输出交给下一层。', calculation: '[1.5, 1.5] + [0.3, -0.2]' }
]
const contextLength = ref(8)
const cacheOn = ref(true)
const projections = computed(() => cacheProjectionCount(contextLength.value, cacheOn.value))
const visiblePositions = computed(() => [...Array.from({ length: Math.min(11, contextLength.value - 1) }, (_, i) => i + 1), contextLength.value])
const hiddenPositions = computed(() => Math.max(0, contextLength.value - 12))
const temperature = ref(1)
const topK = ref(3)
const candidates = ['睡觉', '奔跑', '发光']
const logits = [1.2, 0.7, -0.3]
const probabilities = computed(() => topKProbabilities(logits, temperature.value, topK.value))
const sampled = ref('')
watch([temperature, topK], () => { sampled.value = '' })
function sample() {
  const index = sampleIndex(probabilities.value, Math.random())
  sampled.value = candidates[index]
}
const fmt = (n: number) => n.toFixed(3)
</script>

<template>
  <div ref="workshop" class="workshop">
    <nav class="chapters" aria-label="Transformer 实验章节">
      <button v-for="(name, i) in chapters" :key="name" type="button" :aria-current="chapter === i ? 'step' : undefined" @click="goToChapter(i)">{{ i + 1 }}. {{ name }}</button>
    </nav>
    <div class="chapter-progress">
      <button type="button" @click="saveChapter">保存当前章节</button>
      <template v-if="savedChapter !== null">
        <button type="button" :disabled="savedChapter === chapter" @click="goToChapter(savedChapter)">继续第 {{ savedChapter + 1 }} 节</button>
        <button type="button" @click="clearChapter">清除记录</button>
      </template>
      <span aria-live="polite">{{ progressMessage || '仅保存在当前浏览器；实验参数不保存' }}</span>
    </div>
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
    <section v-else-if="chapter === 1" class="panel"><p class="eyebrow">第二步 · 注意力</p><h2>当前位置可以读取谁？</h2><p>从固定的 Q、K、V 出发，观察因果遮罩如何改变 softmax 权重与输出。</p><AttentionMaskLab v-model:current="attentionCurrent" v-model:causal="attentionCausal" v-model:value-set="attentionValueSet" /></section>
    <section v-else-if="chapter === 2" class="panel">
      <p class="eyebrow">第三步 · 层叠结构</p><h2>一层做什么，多层又意味着什么？</h2>
      <p>这个 3D 堆栈把一层拆成注意力、残差、前馈网络和残差。拖动画面改变观察角度，点某一层或下方 L1–L6 切换；随后在下面逐步追踪教学向量。</p>
      <TransformerStackScene v-model:layer="layer" :pulse-version="pulseVersion" />
      <div class="tower-controls"><button type="button" @click="pulseVersion++">演示 token 逐层传递</button><span aria-live="polite">{{ pulseVersion ? `token 从输入端经过 6 层到达输出；当前展开第 ${layer} 层` : `信息向上经过 6 个 Transformer 层；当前展开第 ${layer} 层` }}</span></div>
      <div class="block-walkthrough" aria-label="选中层的计算步骤">
        <p class="walkthrough-title">展开第 {{ layer }} 层 · 跟着同一个向量走</p>
        <p class="block-flow-caption">这一层把输入表示 <code>x</code> 传给注意力，再将更新量加回；随后通过前馈网络，再做一次残差相加。</p>
        <div class="transformer-flow" role="group" aria-label="Transformer 单层内部的数据流，选择一个步骤查看数值变化">
          <template v-for="(step, index) in blockSteps" :key="step.name">
            <button class="transformer-flow__step" type="button" :aria-current="blockStep === index ? 'step' : undefined" @click="blockStep = index">
              <span class="transformer-flow__index">0{{ index + 1 }}</span>
              <strong>{{ step.name }}</strong>
              <code>{{ step.value }}</code>
            </button>
            <span v-if="index < blockSteps.length - 1" class="transformer-flow__arrow" aria-hidden="true">→</span>
          </template>
        </div>
        <div class="step-detail" aria-live="polite"><strong>{{ blockSteps[blockStep].name }}：{{ blockSteps[blockStep].value }}</strong><p>{{ blockSteps[blockStep].detail }}</p><code>{{ blockSteps[blockStep].calculation }}</code></div>
        <div class="step-actions"><button type="button" :disabled="blockStep === 0" @click="blockStep--">上一步</button><span>{{ blockStep + 1 }} / {{ blockSteps.length }}</span><button type="button" :disabled="blockStep === blockSteps.length - 1" @click="blockStep++">下一步</button></div>
      </div>
      <p class="note">3D 堆栈只展示常见 decoder block 的概念关系，不表示精确比例、张量大小或某个具体模型的完整结构。数值是每层复用的独立教学例子，不会随层号改变，也不计算模型激活。这里省略归一化；归一化位置、激活函数和具体结构随架构而异。系统设置为减少动态效果时，token 动画会静止显示。</p>
    </section>
    <section v-else-if="chapter === 3" class="panel">
      <p class="eyebrow">第四步 · 推理缓存</p><h2>为什么要保存已经算过的 K、V？</h2>
      <p>生成下一个 token 时，模型需要用当前查询 Q 与各位置的 K 计算注意力权重，再用权重汇总对应的 V。K 可以理解成供匹配的索引，V 是被汇总的信息；两者都是向量，不是数据库里的键值对。</p>
      <p>试着先把长度设为 8，再关闭并打开“复用历史 K/V”：不复用时，8 个位置的 K/V 都重新投影；复用时，前 7 个位置读取已保存的结果，只为第 8 个位置计算新 K/V。这里假设从空序列开始逐个处理 token。</p>
      <label class="control" for="workshop-length">序列长度：{{ contextLength }}</label><input id="workshop-length" v-model.number="contextLength" type="range" min="1" max="64" step="1">
      <label class="control"><input v-model="cacheOn" type="checkbox"> 复用历史 K/V</label>
      <KVCacheScene :length="contextLength" :cache-on="cacheOn" />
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
    <div class="chapter-actions"><button type="button" :disabled="chapter === 0" @click="goToChapter(chapter - 1)">上一节</button><span>{{ chapter + 1 }} / {{ chapters.length }}</span><button type="button" :disabled="chapter === chapters.length - 1" @click="goToChapter(chapter + 1)">下一节</button></div>
  </div>
</template>

<style scoped>
.workshop{margin:1.5rem 0;border:1px solid var(--next-border);border-radius:12px;background:var(--next-bg);overflow:hidden}.chapters{display:flex;gap:.5rem;overflow:auto;padding:1rem;border-bottom:1px solid var(--next-border)}button{padding:.6rem .8rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-panel);color:var(--next-text);font:inherit;white-space:nowrap}button[aria-current],button[aria-pressed="true"]{border-color:var(--next-accent);color:var(--next-accent);font-weight:700}button:disabled{opacity:.4;cursor:not-allowed}.panel{padding:clamp(1rem,3vw,1.5rem)}.panel h2{font-size:1.45rem;margin:.5rem 0 1rem;padding:0;border:0}.eyebrow{color:var(--next-accent);font-size:.875rem;font-weight:700}.buttons{display:flex;flex-wrap:wrap;gap:.5rem}.control{display:flex;align-items:center;gap:.5rem;margin:1rem 0;font-weight:600}.panel input[type="range"]{width:100%;accent-color:var(--next-accent)}.panel input[type="checkbox"]{accent-color:var(--next-accent)}.output{display:flex;justify-content:space-between;gap:.8rem;flex-wrap:wrap;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.output strong{color:var(--next-accent);font-size:1.3rem}.note{color:var(--next-muted);font-size:.9rem;line-height:1.7}.blocks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem}.blocks div{padding:.8rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:6px}.distribution{display:grid;gap:.75rem}.distribution span,.distribution strong{display:inline-block}.distribution strong{float:right}.distribution small{color:var(--next-muted)}.track{clear:both;height:8px;background:var(--next-border);border-radius:10px;overflow:hidden}.track div{height:100%;background:var(--next-accent)}.sample{margin-top:1rem}.sampled{margin-left:.8rem;font-weight:700}.chapter-actions{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1rem;border-top:1px solid var(--next-border)}.chapter-actions span{color:var(--next-muted)}@media(max-width:500px){.blocks{grid-template-columns:1fr}}
.chapter-progress{display:flex;gap:.5rem;align-items:center;flex-wrap:wrap;padding:.75rem 1rem;border-bottom:1px solid var(--next-border)}.chapter-progress button{font-size:.85rem;padding:.4rem .6rem}.chapter-progress span{color:var(--next-muted);font-size:.8rem;line-height:1.5}
</style>

<style scoped>
.vector-visual{display:flex;align-items:center;justify-content:center;gap:1rem;flex-wrap:wrap;margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel)}.vector-visual svg{width:min(100%,220px);height:auto}.vector-legend{display:grid;gap:.5rem;max-width:12rem;color:var(--next-muted);font-size:.85rem}.vector-legend span{display:flex;align-items:center;gap:.5rem}.vector-legend i{display:inline-block;width:1.5rem;border-top:3px solid var(--next-accent)}.vector-legend i.original{border-top:2px dashed var(--next-muted)}.vector-legend small{line-height:1.5}
.cache-visual{margin:1rem 0;padding:1rem;background:var(--next-panel);border:1px solid var(--next-border);border-radius:8px}.cache-visual>strong{display:block;line-height:1.5}.cache-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(55px,1fr));gap:.45rem;margin:.8rem 0}.cache-cell{display:grid;gap:.15rem;text-align:center;padding:.5rem .25rem;border:1px solid var(--next-border);border-radius:6px;background:var(--next-bg)}.cache-cell small{font-size:.75rem}.cache-cell.current{border-color:var(--next-accent);color:var(--next-accent);font-weight:700}.cache-cell.recalculated{border-color:#b66e3c}.cache-ellipsis{align-self:center;text-align:center;font-size:.8rem;color:var(--next-muted)}.cache-visual p{margin:.5rem 0 0;font-size:.9rem;line-height:1.6;color:var(--next-muted)}
.panel h2:focus-visible{outline:3px solid var(--next-accent);outline-offset:4px}
.tower-controls{display:flex;align-items:center;gap:1rem;flex-wrap:wrap;margin:1rem 0}.tower-controls span{font-size:.9rem;color:var(--next-muted)}
.block-walkthrough{margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:8px;background:var(--next-panel)}.walkthrough-title{margin:0 0 .8rem;font-weight:700}.blocks button{display:grid;gap:.3rem;text-align:left;white-space:normal}.blocks button small{color:var(--next-muted);font-variant-numeric:tabular-nums}.step-detail{margin-top:1rem;padding:1rem;border-left:3px solid var(--next-accent);background:var(--next-bg);border-radius:4px}.step-detail p{margin:.5rem 0;line-height:1.7}.step-detail code{white-space:normal;overflow-wrap:anywhere}.step-actions{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin-top:.8rem}.step-actions span{color:var(--next-muted)}
</style>

<style scoped>
.block-flow-caption {
  margin: 0.25rem 0 0.8rem;
  color: var(--next-muted);
  font-size: 0.9rem;
  line-height: 1.7;
}

.block-flow-caption code {
  color: var(--next-accent);
}

.transformer-flow {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr) auto minmax(0, 1fr) auto minmax(0, 1fr);
  align-items: center;
  gap: 0.45rem;
  margin: 1rem 0;
}

.transformer-flow__step {
  display: grid;
  min-width: 0;
  min-height: 112px;
  align-content: start;
  justify-items: start;
  gap: 0.55rem;
  padding: 0.75rem;
  text-align: left;
  white-space: normal;
  background: var(--next-bg);
  transition: transform 0.16s ease, border-color 0.16s ease, background-color 0.16s ease, box-shadow 0.16s ease;
}

.transformer-flow__step:hover {
  transform: translateY(-2px);
}

.transformer-flow__step[aria-current="step"] {
  border-color: var(--next-accent);
  background: color-mix(in srgb, var(--next-accent) 9%, var(--next-panel));
  box-shadow: inset 0 3px var(--next-accent), 0 6px 18px #292b3c0c;
}

.transformer-flow__index {
  color: var(--next-accent);
  font: 700 0.7rem/1 ui-monospace, monospace;
  letter-spacing: 0.08em;
}

.transformer-flow__step strong {
  line-height: 1.35;
}

.transformer-flow__step code {
  max-width: 100%;
  overflow-wrap: anywhere;
  background: var(--next-panel);
  font-size: 0.8rem;
}

.transformer-flow__arrow {
  color: var(--next-muted);
  font-size: 1rem;
}

.transformer-flow__step:focus-visible {
  outline: 3px solid var(--next-accent);
  outline-offset: 3px;
}

@media (max-width: 850px) {
  .transformer-flow {
    display: flex;
    flex-direction: column;
    align-items: stretch;
  }

  .transformer-flow__step {
    min-height: auto;
  }

  .transformer-flow__arrow {
    align-self: center;
    transform: rotate(90deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .transformer-flow__step {
    transition: none;
  }

  .transformer-flow__step:hover {
    transform: none;
  }
}
</style>
