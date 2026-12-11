import { existsSync, readFileSync } from 'node:fs'
import path from 'node:path'
import ts from 'typescript'

const project = process.cwd()
const output = path.join(project, 'dist')
const configPath = path.join(project, 'docs/.vitepress/config.ts')
const configText = readFileSync(configPath, 'utf8')
const source = ts.createSourceFile(configPath, configText, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS)
let configObject

function visit(node) {
  if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 'defineConfig') {
    if (node.arguments[0] && ts.isObjectLiteralExpression(node.arguments[0])) configObject = node.arguments[0]
  }
  ts.forEachChild(node, visit)
}
visit(source)

function property(object, name) {
  if (!object || !ts.isObjectLiteralExpression(object)) return undefined
  return object.properties.find(item => ts.isPropertyAssignment(item) &&
    (ts.isIdentifier(item.name) || ts.isStringLiteral(item.name)) && item.name.text === name)?.initializer
}

const themeConfig = property(configObject, 'themeConfig')
const nav = property(themeConfig, 'nav')
if (!nav || !ts.isArrayLiteralExpression(nav)) throw new Error('找不到静态 themeConfig.nav 数组')

const links = []
function collect(node, group = '主导航') {
  if (ts.isArrayLiteralExpression(node)) {
    node.elements.forEach(child => collect(child, group))
  } else if (ts.isObjectLiteralExpression(node)) {
    const link = property(node, 'link')
    if (link) {
      if (!ts.isStringLiteral(link)) throw new Error(`导航链接必须是字符串字面量：${link.getText(source)}`)
      links.push({ link: link.text, group })
      return
    }
    const text = property(node, 'text')
    const label = text && ts.isStringLiteral(text) ? text.text : group
    for (const child of node.properties) {
      if (ts.isPropertyAssignment(child) && child.name.getText(source) === 'items') collect(child.initializer, label)
    }
  }
}
collect(nav)

const failures = []
function navItem(label) {
  return nav.elements.find(item => ts.isObjectLiteralExpression(item) &&
    property(item, 'text') && ts.isStringLiteral(property(item, 'text')) &&
    property(item, 'text').text === label)
}
function linksWithin(node) {
  if (!node) return []
  if (ts.isArrayLiteralExpression(node)) return node.elements.flatMap(linksWithin)
  if (!ts.isObjectLiteralExpression(node)) return []
  const link = property(node, 'link')
  const own = link && ts.isStringLiteral(link) ? [link.text] : []
  return [...own, ...linksWithin(property(node, 'items'))]
}

const builder = navItem('Builder')
const seller = navItem('Seller')
if (!builder || !seller) failures.push('主导航必须同时包含 Builder 和 Seller 路线')
const builderLinks = new Set(linksWithin(builder))
for (const route of [
  '/builder/', '/10-product-fde/', '/models/', '/models/python-basics/', '/01-llm-foundations/',
  '/models/cnn-from-pixels-to-features', '/models/gnn-message-passing', '/models/gradient-descent-from-error',
  '/02-agent-core/', '/03-memory/', '/04-multi-agent/',
  '/05-tools-frameworks/', '/05-tools-frameworks/agent-skills/', '/05-tools-frameworks/interoperable-context',
  '/06-eval-evolution/', '/07-ontology/', '/08-self-evolving-skills/', '/09-data-governance/',
  '/11-economics/', '/11-economics/agent-attention-queue',
  '/05-tools-frameworks/agent-engineering-loop/', '/agent/',
  '/guide/enterprise-agent-course'
]) {
  if (!builderLinks.has(route)) failures.push(`Builder 导航缺少全链路入口 ${route}`)
}

const sellerLinks = linksWithin(seller).sort()
const expectedSellerLinks = [
  '/seller/',
  '/10-product-fde/content-to-first-customer',
  '/10-product-fde/pricing-first-offer',
  '/seller/evidence-led-fundraising'
].sort()
if (JSON.stringify(sellerLinks) !== JSON.stringify(expectedSellerLinks)) {
  failures.push(`Seller 只能放销售与成交内容；当前链接：${sellerLinks.join(', ') || '无'}`)
}

for (const entry of links) {
  if (!entry.link.startsWith('/') || entry.link.startsWith('//')) {
    failures.push(`${entry.group}: 只支持站内绝对路径，收到 ${entry.link}`)
    continue
  }
  const route = entry.link.replace(/^\/+|\/+$/g, '')
  const candidates = route
    ? [path.join(output, `${route}.html`), path.join(output, route, 'index.html')]
    : [path.join(output, 'index.html')]
  if (!candidates.some(existsSync)) failures.push(`${entry.group}: ${entry.link} 没有对应的构建页面`)
}

if (failures.length) {
  console.error(failures.join('\n'))
  process.exitCode = 1
} else {
  console.log(`已检查 ${links.length} 个导航目标，均对应构建页面。`)
}
