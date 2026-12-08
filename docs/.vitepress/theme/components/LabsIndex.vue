<script setup lang="ts">
import { withBase } from 'vitepress'

const labs = [
  { category: '模型基础', title: 'Transformer 如何工作？', description: '用五个互动环节探索位置、注意力、层结构、KV Cache 和采样。', outcome: '建立从输入到下一个 token 的整体直觉', href: '/guide/transformer-lab', article: '/01-llm-foundations/' },
  { category: '模型基础', title: '因果遮罩如何改变注意力？', description: '切换查询位置和遮罩，实时计算 QK 分数、softmax 权重与输出。', outcome: '理解未来位置为何不可见', href: '/01-llm-foundations/chapter-03-self-attention-qkv#attention-lab-title', article: '/01-llm-foundations/chapter-03-self-attention-qkv' },
  { category: 'Agent 工程', title: '工单超时后，对账还是重试？', description: '选择故障时点，对比原 ID 与新 ID 重试，观察下游是否出现重复工单。', outcome: '理解未知状态、幂等与对账的边界', href: '/agent/cases/cross-service-write-recovery#recovery-lab-title', article: '/agent/cases/cross-service-write-recovery' },
  { category: 'Agent 工程', title: '摘要的来源被撤权，还能读取吗？', description: '切换用户、来源授权与版本，观察多来源摘要的保守读取规则。', outcome: '理解摘要来源、撤权与缓存的关系', href: '/09-data-governance/knowledge-access-lifecycle#memory-lab-title', article: '/09-data-governance/knowledge-access-lifecycle' },
  { category: 'Agent 工程', title: '并发操作耗时为什么不能直接相加？', description: '调整两项操作的重叠范围，观察墙钟时间与耗时之和的差异。', outcome: '理解重叠、覆盖时间和归因边界', href: '/agent/cases/agent-latency-observability#timeline-lab-title', article: '/agent/cases/agent-latency-observability' },
  { category: '数学与评估', title: '20 次都没失败，说明什么？', description: '调整测试次数和假设失败率，比较零失败概率与置信区间上界。', outcome: '区分已观察结果、假设和估计', href: '/models/probability-for-agent-evals#zero-lab-title', article: '/models/probability-for-agent-evals' },
  { category: '产品与 FDE', title: '采纳率高，说明人机协作安全吗？', description: '调整已核验建议的四种结果，比较采纳率与错误建议被采纳的比例。', outcome: '区分不同指标的分母和业务含义', href: '/10-product-fde/human-ai-reliance#reliance-lab-title', article: '/10-product-fde/human-ai-reliance' },
  { category: '产品与 FDE', title: '试点超时后，报价还覆盖成本吗？', description: '调整工作量、报价与预留费用，比较不同假设下的交付成本。', outcome: '识别报价、已列成本和净利润的区别', href: '/10-product-fde/pricing-first-offer#quote-lab-title', article: '/10-product-fde/pricing-first-offer' }
]
</script>

<template>
  <div class="labs-grid">
    <article v-for="lab in labs" :key="lab.href" class="lab-card">
      <span class="category">{{ lab.category }} · 浏览器内实验</span>
      <h3>{{ lab.title }}</h3>
      <p>{{ lab.description }}</p>
      <p class="outcome">练习目标：{{ lab.outcome }}</p>
      <div class="links"><a class="launch" :href="withBase(lab.href)">开始实验</a><a :href="withBase(lab.article)">阅读配套教程</a></div>
    </article>
  </div>
</template>

<style scoped>
.labs-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;margin:1.5rem 0}.lab-card{display:flex;flex-direction:column;gap:.8rem;padding:1.3rem;border:1px solid var(--next-border);border-radius:10px;background:var(--next-bg)}.category{font-size:.875rem;font-weight:700;color:var(--next-accent)}.lab-card h3{font-size:1.2rem;line-height:1.45;margin:0}.lab-card p{line-height:1.7;margin:0}.lab-card .outcome{font-size:.9rem;color:var(--next-muted)}.links{display:flex;align-items:center;gap:1rem;flex-wrap:wrap;margin-top:auto;padding-top:.4rem}.links a{font-weight:600}.next-article .links a.launch{display:inline-block;padding:.6rem .85rem;border-radius:6px;background:var(--next-accent);color:var(--next-panel)}@media(max-width:700px){.labs-grid{grid-template-columns:1fr}}
</style>
