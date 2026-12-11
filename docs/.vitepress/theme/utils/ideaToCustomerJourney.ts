export type IdeaToCustomerStage = readonly [string, string, string, string]

export const ideaToCustomerStages = [
  ['01', '研究问题', 'Builder 观察真实工作，找出值得解决的用户问题。', '/10-product-fde/customer-discovery'],
  ['02', '定义需求', 'Builder 用证据、替代方案和约束筛选产品假设。', '/10-product-fde/customer-discovery#_5-从访谈进入小型验证'],
  ['03', '研发与测试', 'Builder 设计方案，构建最小系统并验证失败路径。', '/agent/cases/enterprise-agent-local-lab'],
  ['04', '上线与运营', 'Builder 观察真实使用，评估质量并持续迭代。', '/10-product-fde/pilot-to-first-customer'],
  ['05', '销售成交', 'Seller 讲清价值、讨论报价并推进合作。', '/10-product-fde/pricing-first-offer']
] as const satisfies readonly IdeaToCustomerStage[]

export const ideaToCustomerPrompts = [
  'Builder 写下一位具体使用者、触发问题的情境，以及他们现在如何解决。',
  'Builder 用访谈与反例筛选产品假设：什么证据会让团队改变方案？',
  'Builder 先运行一个本地闭环，测试输入、输出和失败边界。',
  'Builder 观察真实使用、质量和运维数据，决定下一轮改进。',
  'Seller 和 Builder 一起核对试点范围、验收标准、成本假设与客户承诺。'
] as const
