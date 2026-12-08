import type { Theme } from 'vitepress'
import { defineAsyncComponent } from 'vue'
import Layout from './next/NextLayout.vue'
import './styles/vars.css'
import './styles/custom.css'
import './next/next.css'
import './styles/brand-refresh.css'
import AgentFlow from './components/AgentFlow.vue'
import StudioHome from './components/StudioHome.vue'
import WechatCard from './components/WechatCard.vue'
import ArticleHeader from './components/ArticleHeader.vue'
import KnowledgeMap from './components/KnowledgeMap.vue'
import Quiz from './components/Quiz.vue'
import ResourceCard from './components/ResourceCard.vue'
import WriteRecoveryLab from './components/WriteRecoveryLab.vue'
import ZeroFailureLab from './components/ZeroFailureLab.vue'
import LabsIndex from './components/LabsIndex.vue'
import AttentionMaskLab from './components/AttentionMaskLab.vue'
import TransformerWorkshop from './components/TransformerWorkshop.vue'
import DerivedMemoryLab from './components/DerivedMemoryLab.vue'
import TimelineCoverageLab from './components/TimelineCoverageLab.vue'
import RelianceMatrixLab from './components/RelianceMatrixLab.vue'
import QuoteScenarioLab from './components/QuoteScenarioLab.vue'

export default {
  Layout,
  enhanceApp({ app }) {
    app.component('AgentFlow', AgentFlow)
    app.component('StudioHome', StudioHome)
    app.component('WechatCard', WechatCard)
    app.component('ArticleHeader', ArticleHeader)
    app.component('KnowledgeMap', KnowledgeMap)
    app.component('Quiz', Quiz)
    app.component('ResourceCard', ResourceCard)
    app.component('WriteRecoveryLab', WriteRecoveryLab)
    app.component('ZeroFailureLab', ZeroFailureLab)
    app.component('LabsIndex', LabsIndex)
    app.component('AttentionMaskLab', AttentionMaskLab)
    app.component('TransformerWorkshop', TransformerWorkshop)
    app.component('DerivedMemoryLab', DerivedMemoryLab)
    app.component('TimelineCoverageLab', TimelineCoverageLab)
    app.component('RelianceMatrixLab', RelianceMatrixLab)
    app.component('QuoteScenarioLab', QuoteScenarioLab)
    app.component('Mermaid', defineAsyncComponent(() => import('vitepress-plugin-mermaid/Mermaid.vue')))
  }
} satisfies Theme
