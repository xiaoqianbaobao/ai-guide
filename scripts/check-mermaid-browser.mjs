// Requires a built site, a running static server and a local Chrome debugging endpoint.
import { readdir, readFile } from 'node:fs/promises'
import path from 'node:path'

if (typeof WebSocket === 'undefined') throw new Error('本检查需要 Node.js 22+ 的 WebSocket 支持。')
const site = new URL(process.env.MERMAID_SITE_URL || 'http://127.0.0.1:18937/ai-guide/')
if (!site.pathname.endsWith('/')) throw new Error('MERMAID_SITE_URL 必须以 / 结尾。')
const debug = (process.env.CHROME_DEBUG_URL || 'http://127.0.0.1:18938').replace(/\/$/, '')
if (!['127.0.0.1', 'localhost', '[::1]', '::1'].includes(new URL(debug).hostname)) throw new Error('调试端点必须位于本机。')

async function markdownFiles(dir) {
  const entries = await readdir(dir, { withFileTypes: true })
  return (await Promise.all(entries.map(entry => entry.isDirectory() ? markdownFiles(path.join(dir, entry.name)) : entry.name.endsWith('.md') ? [path.join(dir, entry.name)] : []))).flat()
}
const pages = []
for (const file of await markdownFiles('docs')) {
  const source = await readFile(file, 'utf8')
  const count = [...source.matchAll(/^```mermaid\s*$/gm)].length
  if (!count) continue
  let route = path.relative('docs', file).split(path.sep).join('/').replace(/\.md$/, '')
  route = route.endsWith('/index') ? route.slice(0, -5) : route + '.html'
  pages.push({ route, count })
}
if (!pages.length) throw new Error('没有找到 Mermaid 图表，检查是否在仓库根目录执行。')

const response = await fetch(`${debug}/json/new?about:blank`, { method: 'PUT' })
if (!response.ok) throw new Error(`无法创建浏览器标签页：${response.status}`)
const tab = await response.json()
const socket = new WebSocket(tab.webSocketDebuggerUrl)
await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject })
let nextId = 0
const pending = new Map()
socket.onmessage = ({ data }) => {
  const message = JSON.parse(data)
  if (!message.id || !pending.has(message.id)) return
  const { resolve, reject } = pending.get(message.id)
  pending.delete(message.id)
  message.error ? reject(new Error(message.error.message)) : resolve(message.result)
}
function call(method, params = {}) {
  return new Promise((resolve, reject) => { const id = ++nextId; pending.set(id, { resolve, reject }); socket.send(JSON.stringify({ id, method, params })) })
}
const delay = ms => new Promise(resolve => setTimeout(resolve, ms))
async function evaluate(expression) {
  const result = await call('Runtime.evaluate', { returnByValue: true, expression })
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.text)
  return result.result?.value
}
const failures = []
let graphs = 0
try {
  await call('Runtime.enable')
  await call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
  for (const { route, count } of pages) {
    const url = new URL(route, site).href
    await call('Page.navigate', { url })
    let result
    for (let attempt = 0; attempt < 30; attempt++) {
      await delay(200)
      result = await evaluate(`(() => ({url:location.href,ready:document.readyState,containers:document.querySelectorAll('.next-article .mermaid-deferred').length,heavyLoaded:performance.getEntriesByType('resource').some(item=>/Mermaid\\.[^/]+\\.js/.test(item.name))}))()`)
      if (result?.url === url && result.ready === 'complete' && result.containers === count) break
    }

    if (result?.containers === count && route === '10-product-fde/learning-product.html') {
      const lazyState = await evaluate(`(() => {
        const first = document.querySelector('.next-article .mermaid-deferred')
        return {belowPrefetch:!!first && first.getBoundingClientRect().top > innerHeight + 280,
          rendered:!!first?.querySelector('.mermaid svg'),heavyLoaded:performance.getEntriesByType('resource').some(item=>/Mermaid\\.[^/]+\\.js/.test(item.name))}
      })()`)
      if (!lazyState.belowPrefetch || lazyState.rendered || lazyState.heavyLoaded) {
        failures.push({ route, expected: 'below-fold Mermaid deferred', result: lazyState })
      }
    }

    for (let index = 0; index < count && result?.containers === count; index++) {
      await evaluate(`document.querySelectorAll('.next-article .mermaid-deferred')[${index}]?.scrollIntoView({block:'center',behavior:'auto'})`)
      for (let attempt = 0; attempt < 60; attempt++) {
        await delay(200)
        const ready = await evaluate(`(() => {
          const host = document.querySelectorAll('.next-article .mermaid-deferred')[${index}]
          const chart = host?.querySelector('.mermaid')
          return !!chart?.querySelector('svg') && chart.hasAttribute('data-overflowing')
        })()`)
        if (ready) break
      }
    }

    result = await evaluate(`(() => {
      const diagrams=[...document.querySelectorAll('.next-article .mermaid')]
      return {url:location.href,ready:document.readyState,containers:document.querySelectorAll('.next-article .mermaid-deferred').length,
        svg:document.querySelectorAll('.next-article .mermaid svg').length,
        annotated:diagrams.filter(x=>x.hasAttribute('data-overflowing')).length,
        scrollErrors:diagrams.filter(x=>{const overflow=x.scrollWidth>x.clientWidth+1;return x.dataset.overflowing!==String(overflow)||(overflow&&(x.tabIndex!==0||x.getAttribute('role')!=='region'||!x.getAttribute('aria-label')))||(!overflow&&x.hasAttribute('tabindex'))}).length,
        errors:diagrams.filter(x=>/syntax error|error rendering|parse error/i.test(x.textContent)).length,
        overflow:document.documentElement.scrollWidth>innerWidth}
    })()`)
    const ok = result?.url === url && result.containers === count && result.svg === count && result.annotated === count && !result.scrollErrors && !result.errors && !result.overflow
    graphs += result?.svg || 0
    if (!ok) failures.push({ route, expected: count, result })
    console.log(`${ok ? '✓' : '✗'} ${route}：${result?.svg ?? 0}/${count}`)
  }
} finally {
  socket.close()
  await fetch(`${debug}/json/close/${tab.id}`).catch(() => {})
}
console.log(`检查 ${pages.length} 篇文章，渲染 ${graphs} 张图；${failures.length} 篇有问题。`)
if (failures.length) { console.error(JSON.stringify(failures, null, 2)); process.exitCode = 1 }
