import type { Theme } from 'vitepress'
import { defineAsyncComponent } from 'vue'
import Layout from './next/NextLayout.vue'
import './styles/vars.css'
import './styles/custom.css'
import './styles/studio-layout.css'
import './next/next.css'
import './styles/brand-refresh.css'
import StudioHome from './components/StudioHome.vue'
import WechatCard from './components/WechatCard.vue'
import ArticleHeader from './components/ArticleHeader.vue'
import DeferredMermaid from './components/DeferredMermaid.vue'
import KnowledgeMap from './components/KnowledgeMap.vue'
import Quiz from './components/Quiz.vue'
import ResourceCard from './components/ResourceCard.vue'

export default {
  Layout,
  enhanceApp({ app }) {
    app.component('StudioHome', StudioHome)
    app.component('WechatCard', WechatCard)
    app.component('ArticleHeader', ArticleHeader)
    app.component('DeferredMermaid', DeferredMermaid)
    app.component('KnowledgeMap', KnowledgeMap)
    app.component('Quiz', Quiz)
    app.component('ResourceCard', ResourceCard)
    app.component('AgentFlow', defineAsyncComponent(() => import('./components/AgentFlow.vue')))
    app.component('WriteRecoveryLab', defineAsyncComponent(() => import('./components/WriteRecoveryLab.vue')))
    app.component('ZeroFailureLab', defineAsyncComponent(() => import('./components/ZeroFailureLab.vue')))
    app.component('LabsIndex', defineAsyncComponent(() => import('./components/LabsIndex.vue')))
    app.component('AttentionMaskLab', defineAsyncComponent(() => import('./components/AttentionMaskLab.vue')))
    app.component('TransformerWorkshop', defineAsyncComponent(() => import('./components/TransformerWorkshop.vue')))
    app.component('DerivedMemoryLab', defineAsyncComponent(() => import('./components/DerivedMemoryLab.vue')))
    app.component('TimelineCoverageLab', defineAsyncComponent(() => import('./components/TimelineCoverageLab.vue')))
    app.component('WorkflowControlRoom', defineAsyncComponent(() => import('./components/WorkflowControlRoom.vue')))
    app.component('RelianceMatrixLab', defineAsyncComponent(() => import('./components/RelianceMatrixLab.vue')))
    app.component('QuoteScenarioLab', defineAsyncComponent(() => import('./components/QuoteScenarioLab.vue')))
    app.component('JudgmentStudy', defineAsyncComponent(() => import('./components/JudgmentStudy.vue')))
    app.component('CourseCapacityLab', defineAsyncComponent(() => import('./components/CourseCapacityLab.vue')))
    app.component('CoursePathfinder', defineAsyncComponent(() => import('./components/CoursePathfinder.vue')))
    app.component('CourseJourney', defineAsyncComponent(() => import('./components/CourseJourney.vue')))
    app.component('IdeaToCustomerNotebook', defineAsyncComponent(() => import('./components/IdeaToCustomerNotebook.vue')))
    app.component('WorkflowBottleneckLab', defineAsyncComponent(() => import('./components/WorkflowBottleneckLab.vue')))
    app.component('EvaluationEvidenceExplorer', defineAsyncComponent(() => import('./components/EvaluationEvidenceExplorer.vue')))
    app.component('AgentReviewQueueLab', defineAsyncComponent(() => import('./components/AgentReviewQueueLab.vue')))
  }
} satisfies Theme
