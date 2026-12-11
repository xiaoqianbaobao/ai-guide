<script setup lang="ts">
import { withBase } from 'vitepress'
import { onMounted, ref } from 'vue'
import { clearBookmark, readBookmark, type ReadingBookmark } from '../utils/readingBookmark'
import JourneyNotebook from './JourneyNotebook.vue'
import { ideaToCustomerPrompts, ideaToCustomerStages } from '../utils/ideaToCustomerJourney'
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
const stages = ideaToCustomerStages
const lensRoutes = {
  build: [
    ['01', '理解原理'],
    ['02', '搭出闭环'],
    ['03', '验证可靠']
  ],
  sell: [
    ['01', '找到客户'],
    ['02', '讲清价值'],
    ['03', '推进成交']
  ]
} as const
</script>
<template>
  <main class="studio">
    <section class="studio-hero wrap">
      <div class="hero-copy">
        <p class="eyebrow"><span></span> AI × 创造 × 商业</p>
        <h1>从想法到<br><em>第一个真实客户。</em></h1>
        <p class="hero-intro">借助 AI，融合 <strong>Builder</strong> 的产品与交付能力，以及 <strong>Seller</strong> 的销售能力。从真实问题出发，做出产品，再把它带给第一个客户。</p>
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
              <template v-if="activeLens === 'build'"><span>从理解问题到上线运营的完整创造过程</span><h2>研究、设计、<br>构建并持续改进。</h2><ol class="route-map" aria-label="Builder 学习路径"><li v-for="(step, index) in lensRoutes.build" :key="step[0]" :style="{ '--route-index': index }"><span>{{ step[0] }}</span><b>{{ step[1] }}</b></li></ol><a :href="href('/builder/')">进入 Builder 路线 <b>↗</b></a></template>
              <template v-else><span>把成熟方案带到合适的客户面前</span><h2>找到客户、<br>谈清价值并成交。</h2><ol class="route-map" aria-label="Seller 学习路径"><li v-for="(step, index) in lensRoutes.sell" :key="step[0]" :style="{ '--route-index': index }"><span>{{ step[0] }}</span><b>{{ step[1] }}</b></li></ol><a :href="href('/seller/')">进入 Seller 路线 <b>↗</b></a></template>
            </div>
          </Transition>
        </div>
        <div class="workbench-bottom"><span>LEARN / MAKE / SHARE</span><span>01 — 05</span></div>
      </div>
    </section>
    <section class="manifesto"><div class="wrap manifesto-inner"><span>OUR BELIEF / 我们相信</span><p>未来属于既能<strong>理解人</strong>，<br>又能<strong>创造解决方案</strong>的人。</p><p>技术让想法成为可能。对人的理解，让它真正有用。这里用系统知识和真实练习，把两者连接起来。</p></div></section>
    <section class="wrap section journey"><div class="section-heading"><div><p class="eyebrow">THE PATH / 学习路径</p><h2>从想法，走向真实世界。</h2></div><p>不是一串孤立的课程，而是一条不断获得证据、做出选择、交付价值的路。</p></div><p class="stage-hint">左右滑动或点按阶段，查看对应任务与练习 →</p><div class="stage-grid" role="group" aria-label="选择学习阶段"><button v-for="(s, index) in stages" :key="s[0]" type="button" class="stage" :aria-pressed="activeStage === index" @click="activeStage = index"><span class="stage-no">{{ s[0] }} <i>↗</i></span><h3>{{ s[1] }}</h3><p>{{ s[2] }}</p></button></div><JourneyNotebook v-model:active-stage="activeStage" :stages="stages" :prompts="ideaToCustomerPrompts" /><a class="text-link" :href="href('/guide/idea-to-customer')">查看完整路线与每一步的交付物 →</a><p><a class="text-link" :href="href('/guide/enterprise-agent-course')">企业 Agent 项目课规划 · 查看免费试读 →</a></p></section>
    <noscript><div class="wrap stage-fallback"><p>交互功能需要 JavaScript。你仍然可以直接进入学习路线：</p><ul><li><a href="10-product-fde/customer-discovery">01 / 研究问题 →</a></li><li><a href="10-product-fde/customer-discovery#_5-从访谈进入小型验证">02 / 定义需求 →</a></li><li><a href="agent/cases/enterprise-agent-local-lab">03 / 研发与测试 →</a></li><li><a href="10-product-fde/pilot-to-first-customer">04 / 上线与运营 →</a></li><li><a href="10-product-fde/pricing-first-offer">05 / 销售成交 →</a></li></ul></div></noscript>
    <section class="abilities"><div class="wrap section"><div class="section-heading"><div><p class="eyebrow">TWO CAPABILITIES / 两种能力</p><h2>做出产品，也把它卖出去。</h2></div><p>Builder 和 Seller 在商业闭环中协作，工作边界清晰，客户承诺由证据支撑。</p></div><div class="ability-grid"><article class="ability build"><div class="ability-num">01 / BUILDER <span>↗</span></div><h3>把问题<br>变成产品。</h3><p>产品、用户研究、FDE、研发、测试、评估与运维，共同负责把方案做出来并持续跑好。</p><a :href="href('/builder/')">进入 Builder 知识体系 →</a></article><article class="ability sell"><div class="ability-num">02 / SELLER <span>↗</span></div><h3>把产品<br>卖给客户。</h3><p>找到适合的客户，讲清价值与边界，设计报价、推进谈判并促成真实合作。</p><a :href="href('/seller/')">进入 Seller 销售路线 →</a></article></div></div></section>
    <section id="knowledge" class="wrap section"><div class="section-heading"><div><p class="eyebrow">KNOWLEDGE MAP / 知识地图</p><h2>找到你的起点。</h2></div><p>两条角色路线，共享一套知识。企业团队可以按项目需要组合 Builder 和 Seller 的能力。</p></div><div class="entry-grid"><a :href="href('/builder/')"><span>01 / BUILDER ↗</span><h3>研究、构建、运营</h3><p>从需求研究与产品定义，到数学模型、Agent 工程、测试、评估和上线运营。</p><b>探索 Builder 路线 →</b></a><a :href="href('/seller/')"><span>02 / SELLER ↗</span><h3>获客与销售</h3><p>从客户线索到价值沟通、试点报价、商务谈判和课程产品销售。</p><b>探索 Seller 路线 →</b></a><a :href="href('/agent/cases/enterprise-agent-roadmap')"><span>03 / 团队协作 ↗</span><h3>企业实践</h3><p>按真实项目组合产品、工程、测试、运维和销售能力，明确责任与验收。</p><b>查看企业实战路线 →</b></a></div></section>
    <section class="featured"><div class="wrap section"><div class="section-heading"><div><p class="eyebrow">START READING / 精选内容</p><h2>从一个问题开始。</h2></div><p>理论要能指导行动。每个主题都尽量回到具体问题、取舍与练习。</p></div><div class="reading-list"><a :href="href('/10-product-fde/customer-discovery')"><span>BUILDER / 01</span><strong>客户访谈：找到一个值得解决的问题</strong><i>↗</i></a><a :href="href('/10-product-fde/pilot-to-first-customer')"><span>BUILDER / 02</span><strong>设计并评估产品试点：从任务基线到交付决策</strong><i>↗</i></a><a :href="href('/agent/cases/enterprise-agent-local-lab')"><span>BUILDER / 03</span><strong>动手运行企业知识助手：本地教学闭环</strong><i>↗</i></a><a :href="href('/05-tools-frameworks/interoperable-context')"><span>BUILDER / 04</span><strong>可互操作的上下文：Agent 如何带走工作方式</strong><i>↗</i></a></div></div></section>
    <section class="learning-offer" aria-labelledby="learning-offer-title">
      <div class="wrap learning-offer__inner">
        <div class="learning-offer__copy">
          <p class="eyebrow">HOW LEARNING BECOMES PRACTICE / 学习如何走向交付</p>
          <h2 id="learning-offer-title">知识保持开放。<br><em>陪你做完一件事，才值得收费。</em></h2>
          <p>基础原理、路线图和核心教程继续公开。未来的实战课会把价值放在有节奏的项目推进、代码与方案评审、失败复盘和可检查的交付物上。</p>
          <a class="learning-offer__link" :href="href('/10-product-fde/learning-product')">读课程产品设计与验证方案 <span>↗</span></a>
        </div>
        <div class="learning-offer__board" aria-label="课程学习方式示意">
          <div class="learning-offer__board-head"><span>LEARNING / DELIVERY</span><span class="offer-status"><i></i> 设计验证中</span></div>
          <a class="offer-step" :href="href('/guide/')"><span class="offer-step__no">01</span><span class="offer-step__body"><b>公开知识</b><small>理解原理，找到适合自己的起点</small></span><span class="offer-step__tag">OPEN</span></a>
          <a class="offer-step" :href="href('/agent/cases/enterprise-agent-local-lab')"><span class="offer-step__no">02</span><span class="offer-step__body"><b>项目练习</b><small>运行代码，记录失败与取舍</small></span><span class="offer-step__tag">BUILD</span></a>
          <a class="offer-step offer-step--review" :href="href('/10-product-fde/learning-product#三、公开内容与付费内容怎么分工')"><span class="offer-step__no">03</span><span class="offer-step__body"><b>反馈与验收</b><small>评审作品，确认下一步怎么改</small></span><span class="offer-step__tag">PILOT</span></a>
          <div class="learning-offer__board-foot"><span>付费方案尚在验证</span><span>先看完整设计 →</span></div>
        </div>
      </div>
    </section>
    <section class="wrap section lab-studio" aria-labelledby="lab-studio-title">
      <div class="section-heading">
        <div><p class="eyebrow">LEARN BY DOING / 互动实验</p><h2 id="lab-studio-title">动手之后，再理解。</h2></div>
        <p>先亲手改变一个条件，再观察系统为什么给出不同结果。每个实验都配有解释、边界和后续阅读。</p>
      </div>
      <div class="lab-gallery">
        <a class="lab-card lab-card--attention" :href="href('/guide/transformer-lab')">
          <div class="lab-card__visual" aria-hidden="true">
            <div class="attention-query"><b>Q</b><span>当前问题</span></div>
            <div class="attention-links"><i></i><i></i><i></i></div>
            <div class="attention-tokens"><span>我</span><span class="is-hot">喜欢</span><span>学习</span><span>Agent</span></div>
            <div class="attention-weight">注意力权重 <strong>0.72</strong></div>
          </div>
          <div class="lab-card__body"><span>模型基础 · 约 8 分钟</span><h3>让注意力“看见”关系</h3><p>移动查询向量，观察它如何从上下文中挑选信息，再追踪信息如何进入下一层。</p><b>打开 Transformer 实验 <i>↗</i></b></div>
        </a>
        <a class="lab-card lab-card--evaluation" :href="href('/models/probability-for-agent-evals#zero-lab-title')">
          <div class="lab-card__visual" aria-hidden="true">
            <div class="eval-stamp">样本会说话<span>SIMULATION</span></div>
            <div class="eval-bars"><i style="--bar:36%"></i><i style="--bar:55%"></i><i style="--bar:47%"></i><i style="--bar:76%"></i><i style="--bar:64%"></i><i style="--bar:89%"></i><i style="--bar:70%"></i><i style="--bar:100%"></i></div>
            <div class="eval-axis"><span>少量尝试</span><span>更多样本</span></div>
          </div>
          <div class="lab-card__body"><span>概率与评估 · 约 6 分钟</span><h3>20 次零失败，说明什么？</h3><p>调整样本量，理解“没观察到失败”和“失败率为零”之间的距离。</p><b>开始概率实验 <i>↗</i></b></div>
        </a>
        <a class="lab-card lab-card--recovery" :href="href('/agent/cases/cross-service-write-recovery#recovery-lab-title')">
          <div class="lab-card__visual" aria-hidden="true">
            <div class="recovery-step"><span>01</span><b>提交写入</b><small>请求超时</small></div>
            <div class="recovery-branch"><i></i><i></i></div>
            <div class="recovery-outcomes"><span>直接重试<small>可能重复</small></span><strong>先对账<small>核实原操作</small></strong></div>
            <div class="recovery-status"><i></i> 状态未知 ≠ 操作失败</div>
          </div>
          <div class="lab-card__body"><span>工程实践 · 约 10 分钟</span><h3>超时之后，先重试还是对账？</h3><p>改变下游状态和回执条件，练习区分“没成功”与“结果还不知道”。</p><b>演练故障恢复 <i>↗</i></b></div>
        </a>
      </div>
      <a class="text-link lab-index-link" :href="href('/guide/labs')">查看全部互动实验 →</a>
    </section>
    <div class="wrap studio-wechat"><WechatCard /></div>
    <section class="wrap closing"><p class="eyebrow">KEEP BUILDING, KEEP LEARNING</p><h2>从一个真实的问题开始。</h2><p>先把知识变成行动，再用行动带来新的理解。</p><a class="btn primary" :href="href('/guide/idea-to-customer')">开始学习 →</a><small>开放知识持续完善中 · 社区与企业服务仍在规划</small></section>
  </main>
</template>
