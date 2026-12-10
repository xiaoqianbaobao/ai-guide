<script setup lang="ts">
import { withBase } from 'vitepress'
import { onMounted, ref } from 'vue'
import { clearBookmark, readBookmark, type ReadingBookmark } from '../utils/readingBookmark'
const href = (path: string) => withBase(path)
const bookmark = ref<ReadingBookmark | null>(null)
const bookmarkError = ref('')
const activeLens = ref<'build' | 'sell'>('build')
const activeStage = ref(0)
onMounted(() => { bookmark.value = readBookmark() })
function removeBookmark() {
  if (clearBookmark()) bookmark.value = null
  else bookmarkError.value = '清除失败，请检查浏览器存储设置'
}
const stages = [
  ['01', '发现问题', '走进具体场景，找到值得解决的痛点。', '/10-product-fde/customer-discovery'],
  ['02', '验证需求', '用访谈、现有替代方案和试点筛选假设。', '/10-product-fde/customer-discovery#_5-从访谈进入小型验证'],
  ['03', '做出产品', '用工程、AI 与评估，交付可运行方案。', '/agent/cases/enterprise-agent-local-lab'],
  ['04', '真实使用', '让真实用户参与，观察行为与反馈。', '/10-product-fde/pilot-to-first-customer'],
  ['05', '争取成交', '计算价值、讨论报价，形成可交付合作。', '/10-product-fde/pilot-to-first-customer#_4-从试点承诺走向合作提案']
]
const stagePrompts = [
  '写下一位具体使用者、触发问题的情境，以及他们现在如何解决。',
  '用一次访谈寻找反例：什么观察会让你改变或放弃这个假设？',
  '先运行一个本地闭环，记录输入、输出和它还不能处理的情况。',
  '观察真实使用行为，区分用户说想要什么与实际做了什么。',
  '写下试点范围、验收标准与成本假设，再和决策者逐项核对。'
]
</script>
<template>
  <main class="studio">
    <section class="studio-hero wrap">
      <div class="hero-copy">
        <p class="eyebrow"><span></span> AI × 创造 × 商业</p>
        <h1>从想法到<br><em>第一个真实客户。</em></h1>
        <p class="hero-intro">借助 AI，融合 <strong>Builder</strong> 的创造力与 <strong>Seller</strong> 的洞察力。理解问题，做出产品，让价值走进真实世界。</p>
        <div class="hero-actions"><a class="btn primary" :href="href('/guide/idea-to-customer')">开始这段旅程 <span>↗</span></a><a class="btn secondary" href="#knowledge">探索知识地图 <span>↓</span></a></div>
        <div v-if="bookmark" class="resume-reading"><span>已保存的文章</span><a :href="href(bookmark.path)">继续阅读：{{ bookmark.title }} →</a><button type="button" @click="removeBookmark">清除</button><small v-if="bookmarkError" role="status">{{ bookmarkError }}</small></div>
        <p class="hero-note">开源知识体系 · 从 Agent 出发 · 面向所有创造者</p>
      </div>
      <div class="hero-art" aria-label="学习路径预览">
        <div class="workbench-top"><span>FIELD NOTES / 创造笔记</span><span>VOL. 01</span></div>
        <p class="workbench-kicker">同一个问题，两种视角。</p>
        <div class="workbench-tabs" role="group" aria-label="选择学习视角">
          <button type="button" :aria-pressed="activeLens === 'build'" @click="activeLens = 'build'">01 / BUILDER</button>
          <button type="button" :aria-pressed="activeLens === 'sell'" @click="activeLens = 'sell'">02 / SELLER</button>
        </div>
        <div class="workbench-content" aria-live="polite">
          <Transition name="workbench">
            <div :key="activeLens" class="workbench-content__panel">
              <template v-if="activeLens === 'build'"><span>把想法变成可以运行的东西</span><h2>构建、测试，<br>再交到人手里。</h2><p>模型原理 → Agent 工程 → 真实场景</p><a :href="href('/agent/cases/enterprise-agent-local-lab')">运行第一个项目 <b>↗</b></a></template>
              <template v-else><span>从客户的处境开始理解价值</span><h2>倾听、验证，<br>再谈怎么成交。</h2><p>客户访谈 → 价值验证 → 试点报价</p><a :href="href('/10-product-fde/customer-discovery')">开始客户访谈 <b>↗</b></a></template>
            </div>
          </Transition>
        </div>
        <div class="workbench-bottom"><span>LEARN / MAKE / SHARE</span><span>01 — 05</span></div>
      </div>
    </section>
    <section class="manifesto"><div class="wrap manifesto-inner"><span>OUR BELIEF / 我们相信</span><p>未来属于既能<strong>理解人</strong>，<br>又能<strong>创造解决方案</strong>的人。</p><p>技术让想法成为可能。对人的理解，让它真正有用。这里用系统知识和真实练习，把两者连接起来。</p></div></section>
    <section class="wrap section journey"><div class="section-heading"><div><p class="eyebrow">THE PATH / 学习路径</p><h2>从想法，走向真实世界。</h2></div><p>不是一串孤立的课程，而是一条不断获得证据、做出选择、交付价值的路。</p></div><p class="stage-hint">左右滑动选择阶段 →</p><div class="stage-grid" role="group" aria-label="选择学习阶段"><button v-for="(s, index) in stages" :key="s[0]" type="button" class="stage" :aria-pressed="activeStage === index" @click="activeStage = index"><span class="stage-no">{{ s[0] }} <i>↗</i></span><h3>{{ s[1] }}</h3><p>{{ s[2] }}</p></button></div><div class="stage-detail" aria-live="polite"><div><span>YOUR NEXT MOVE / 下一步</span><h3>{{ stages[activeStage][1] }}</h3><p>{{ stagePrompts[activeStage] }}</p></div><a :href="href(stages[activeStage][3])">进入这一阶段 <span aria-hidden="true">↗</span></a></div><a class="text-link" :href="href('/guide/idea-to-customer')">查看完整路线与每一步的交付物 →</a><p><a class="text-link" :href="href('/guide/enterprise-agent-course')">企业 Agent 项目课规划 · 查看免费试读 →</a></p></section>
    <noscript><div class="wrap stage-fallback"><p>交互功能需要 JavaScript。你仍然可以直接进入学习路线：</p><ul><li v-for="s in stages" :key="s[0]"><a :href="href(s[3])">{{ s[0] }} / {{ s[1] }} →</a></li></ul></div></noscript>
    <section class="abilities"><div class="wrap section"><div class="section-heading"><div><p class="eyebrow">TWO CAPABILITIES / 两种能力</p><h2>会创造，也会连接。</h2></div><p>你不需要先定义自己是哪一种人。让两种能力在同一个项目里互相生长。</p></div><div class="ability-grid"><article class="ability build"><div class="ability-num">01 / BUILDER <span>↗</span></div><h3>把问题<br>变成产品。</h3><p>从模型原理到 Agent、系统架构与评估，学习构建可靠的解决方案。</p><a :href="href('/guide/')">进入技术知识体系 →</a></article><article class="ability sell"><div class="ability-num">02 / SELLER <span>↗</span></div><h3>让价值<br>抵达客户。</h3><p>学习客户访谈、价值验证与企业交付，让好的解决方案被理解、使用和购买。</p><a :href="href('/10-product-fde/')">进入产品与商业化 →</a></article></div></div></section>
    <section id="knowledge" class="wrap section"><div class="section-heading"><div><p class="eyebrow">KNOWLEDGE MAP / 知识地图</p><h2>找到你的起点。</h2></div><p>三种视角，共享一套知识。先从眼前的问题出发，再按需深入。</p></div><div class="entry-grid"><a :href="href('/guide/')"><span>01 / 技术创造者 ↗</span><h3>AI 技术体系</h3><p>模型、Agent、记忆、工程架构与评估。从原理到可运行系统。</p><b>探索技术体系 →</b></a><a :href="href('/10-product-fde/customer-discovery')"><span>02 / 所有创造者 ↗</span><h3>创造与商业化</h3><p>从客户的问题出发，练习访谈、验证、试点与价值沟通。</p><b>从发现问题开始 →</b></a><a :href="href('/agent/cases/enterprise-agent-roadmap')"><span>03 / 企业团队 ↗</span><h3>企业实践</h3><p>了解企业 Agent 的治理、评估与交付路线。团队课程正在规划。</p><b>查看企业实战路线 →</b></a></div></section>
    <section class="featured"><div class="wrap section"><div class="section-heading"><div><p class="eyebrow">START READING / 精选内容</p><h2>从一个问题开始。</h2></div><p>理论要能指导行动。每个主题都尽量回到具体问题、取舍与练习。</p></div><div class="reading-list"><a :href="href('/guide/transformer-lab')"><span>互动实验</span><strong>Transformer 如何工作？动手探索注意力与缓存</strong><i>↗</i></a><a :href="href('/models/probability-for-agent-evals#zero-lab-title')"><span>互动实验</span><strong>20 次零失败，说明什么？</strong><i>↗</i></a><a :href="href('/agent/cases/cross-service-write-recovery#recovery-lab-title')"><span>互动实验</span><strong>工单超时后：对账还是重试？</strong><i>↗</i></a><a :href="href('/10-product-fde/customer-discovery')"><span>SELLER / 01</span><strong>客户访谈：找到一个值得解决的问题</strong><i>↗</i></a><a :href="href('/10-product-fde/pilot-to-first-customer')"><span>SELLER / 02</span><strong>从试点到第一个客户：如何验证价值</strong><i>↗</i></a><a :href="href('/agent/cases/enterprise-agent-local-lab')"><span>BUILDER / 01</span><strong>动手运行企业知识助手：本地教学闭环</strong><i>↗</i></a><a :href="href('/03-memory/wiki-and-runtime-context')"><span>BUILDER / 02</span><strong>知识、记忆与上下文：各自负责什么</strong><i>↗</i></a></div></div></section>
    <section class="wrap section"><div class="section-heading"><div><p class="eyebrow">LEARN BY DOING / 互动实验</p><h2>动手之后，再理解。</h2></div><p>改变条件、观察结果，把知识变成可以解释的判断。</p></div><a class="text-link" :href="href('/guide/labs')">查看全部互动实验 →</a></section>
    <div class="wrap studio-wechat"><WechatCard /></div>
    <section class="wrap closing"><p class="eyebrow">KEEP BUILDING, KEEP LEARNING</p><h2>从一个真实的问题开始。</h2><p>先把知识变成行动，再用行动带来新的理解。</p><a class="btn primary" :href="href('/guide/idea-to-customer')">开始学习 →</a><small>开放知识持续完善中 · 社区与企业服务仍在规划</small></section>
  </main>
</template>
