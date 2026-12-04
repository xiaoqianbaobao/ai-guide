# 造与见 · AI Agent 全栈知识体系

造与见是一个中文开源知识站点，围绕「从想法到第一个真实客户」，连接 Builder 的技术能力与 Seller 的产品和商业能力。内容从数学、模型与 Agent 工程延伸到客户发现、试点和企业交付。

## 项目定位

- 面向对象：AI 学习者、Agent 开发者、全栈工程师、对 AI 工程化感兴趣的社区贡献者
- 核心目标：把分散的模型原理、Agent 机制、工具框架、评估体系和工程案例整理成可连续学习的中文知识地图
- 内容特点：强调系统性、工程性、可落地性，尽量让每篇文章既能讲清概念，也能解释真实工程判断

## 访问地址

- 服务器站点：`https://aiguide.org.cn/ai-guide/`（域名接入状态需以实际访问及备案配置为准）
- GitHub Pages：`https://xiaoqianbaobao.github.io/ai-guide/`
- 仓库地址：`https://github.com/xiaoqianbaobao/ai-guide`

## 当前结构

- 学习指南：整套知识体系的入口页和推荐阅读路径
- 序章：建立范式转移与 AI 原生开发者思维
- 语言模型基础：系统讲解 Transformer、Attention、KV Cache、RoPE、GQA 等底层机制
- Agent 核心机制：覆盖 Tool Use、Context Engineering 等核心主题
- Memory 体系：四种记忆形态、写入与遗忘、向量 vs 图、Episodic→Semantic 蒸馏
- 多 Agent 系统：Orchestrator-Subagent、失败恢复、成本延迟、Blackboard/Debate 拓扑
- 工具与框架：Harness 商品化、协议层、LangGraph、Spring AI、DeerFlow Harness 深拆、Agent Skills
- 评估与进化：Agentic Eval、奖励函数、评估与进化闭环
- 本体论与知识表示：总览破题、四条边界、Foundry 语义六件套、Cruxible YAML 本体、受治理写入、跨模块集成、Hypergraph 高阶关系（7/7 已发布）
- 自进化 Skills 与 Agent 自我改进：Skill 自动发现与打包、自我修正闭环、失控风险与护栏设计（核心 3 篇已发布，实战 scaffold 待写）
- 数据治理：覆盖血缘、审计、敏感隔离与合规落地
- Agent 实战案例：编程助手 Agent、DeerFlow Harness 深读拆解等真实工程案例
- 产品与 FDE：客户发现、试点评估、产品成效与从内容到客户

## 项目目录

```text
docs/                     # VitePress 内容目录
docs/.vitepress/          # 站点配置与主题组件
docs/00-preface/          # 序章
docs/01-llm-foundations/  # 语言模型基础
docs/02-agent-core/       # Agent 核心机制
docs/03-memory/           # Memory 体系
docs/04-multi-agent/      # 多 Agent 系统
docs/05-tools-frameworks/ # 工具与框架
docs/06-eval-evolution/   # 评估与进化
docs/07-ontology/         # 本体论与知识表示
docs/08-self-evolving-skills/ # 自进化 Skills
docs/09-data-governance/  # 数据治理
docs/agent/               # 实战案例
```

## 本地开发

要求：

- Node.js `>= 18`
- Python 3.10+（运行教学示例和检查脚本）；部分 SDK 契约测试需要额外安装对应 SDK，否则会标记跳过

安装与启动：

```bash
npm ci
npm run dev
```

生产构建：

```bash
npm run build
```

检查构建页面、课程分页、站内链接、公式和所有带测试的教学示例：

```bash
npm run check:navigation
npm run check:navigation-unit
npm run check:links
npm run check:math
npm run check:types
npm run check:examples
```

分页、链接和公式检查需要先运行 `npm run build`。示例测试在各自目录中独立运行；跳过的可选测试不代表真实模型 API 或生产环境已经验证。

Mermaid 等浏览器检查需要 Node.js 22+、已构建的站点和本机 Chrome；GitHub Pages 发布前也会运行这些检查。分别在两个终端启动预览和临时浏览器（`CHROME_BIN` 指向 Chrome 可执行文件）：

```bash
audit_dir="$(mktemp -d)"
ln -s "$PWD/dist" "$audit_dir/ai-guide"
python3 -m http.server 18937 --bind 127.0.0.1 --directory "$audit_dir"
```

```bash
"$CHROME_BIN" --headless --remote-debugging-address=127.0.0.1 --remote-debugging-port=18938 --user-data-dir=/tmp/ai-guide-mermaid-chrome about:blank
```

然后在项目根目录执行 `npm run check:mermaid-browser` 和 `npm run check:reading-browser`。前者使用 390px 手机视口逐页检查 Mermaid 数量、渲染错误、页面横向溢出及图表滚动区域的焦点标记；后者以 320px 视口检查内容页溢出、代码行号对齐及横向滚动区域能否聚焦。这些检查不能代替人工检查图内文字、语法高亮、复制功能或表格内容是否易读。若端口或站点地址不同，可设置 `CHROME_DEBUG_URL` 和以 `/` 结尾的 `MERMAID_SITE_URL` / `READING_SITE_URL`。检查完成后关闭临时浏览器；不要将 Chrome 调试端口暴露到公网。

同一环境下可执行 `npm run check:copy-browser`，抽查四种代码块的复制内容、降级逻辑和失败提示。脚本拦截浏览器剪贴板接口，不读取或修改系统剪贴板，因此不验证操作系统剪贴板及所有浏览器的实际行为。VitePress 渲染时省略代码围栏结束前的最后一个换行，检查会保留并比较正文中的其他换行与缩进。

同一环境下运行 `npm run check:interactive-browser`，在桌面和手机宽度检查来源撤权、并发时间线及注意力实验的主要交互与页面溢出。GitHub Pages 发布前也会运行该检查。可通过 `LABS_SITE_URL` 和 `CHROME_DEBUG_URL` 指定站点和本机调试端口；该自动检查不代替人工评估可读性、实际图形效果或辅助技术体验。

## 部署方式

- 服务器站点通过版本目录部署，发布前运行检查并保留可回滚版本
- 仓库仍保留 GitHub Pages 自动构建和发布工作流
- 生产环境使用 `/ai-guide/` 作为基础路径
- GitHub Pages 工作流位于 [deploy.yml](.github/workflows/deploy.yml)
- 发布验证、服务器切换与回滚步骤见 [DEPLOYMENT.md](DEPLOYMENT.md)

## 如何参与

- 阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，了解贡献范围、提交流程和内容规范
- 阅读 [CHANGELOG.md](CHANGELOG.md)，查看项目近期更新与重要结构调整
- 通过 Issue 提出选题建议、结构优化、错误修正和资料补充
- 通过 Pull Request 参与文章编写、案例补充、图示修复、样式优化和工程配置改进

## 参与方向

- 新增或补写核心文章
- 修正文案、错别字、死链与格式问题
- 补充图示、示例、代码片段与参考来源
- 优化导航、模块结构、阅读路径和页面体验
- 补充案例拆解、评估方法和工程实践经验

## 路线图

- 内容规划请参考 [ROADMAP.md](ROADMAP.md)
- 历史更新请参考 [CHANGELOG.md](CHANGELOG.md)
