// Exercise the copy handlers in Chrome without reading or changing the system clipboard.
import { readFile } from 'node:fs/promises'
if (typeof WebSocket === 'undefined') throw new Error('本检查需要 Node.js 22+ 的 WebSocket 支持。')
const site = new URL(process.env.READING_SITE_URL || 'http://127.0.0.1:18937/ai-guide/')
const debug = (process.env.CHROME_DEBUG_URL || 'http://127.0.0.1:18938').replace(/\/$/, '')
if (!site.pathname.endsWith('/')) throw new Error('READING_SITE_URL 必须以 / 结尾。')
if (!['127.0.0.1', 'localhost', '[::1]', '::1'].includes(new URL(debug).hostname)) throw new Error('调试端点必须位于本机。')
const examples = [
  ['05-tools-frameworks/spring-ai-chatclient-advisors-practice', 'java'],
  ['agent/cases/enterprise-agent-local-lab', 'bash'],
  ['05-tools-frameworks/performance-factory-stateful-workflows', 'python'],
  ['agent/cases/cross-service-write-recovery', 'text'],
]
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
async function evaluate(expression) {
  const result = await call('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, userGesture: true })
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.text)
  return result.result?.value
}
const delay = ms => new Promise(resolve => setTimeout(resolve, ms))
const failures = []
try {
  await call('Runtime.enable')
  for (const [route, language] of examples) {
    const source = (await readFile(`docs/${route}.md`, 'utf8')).replace(/\r\n/g, '\n')
    const pattern = new RegExp('^```' + language + '(?: [^\\n]*)?\\n([\\s\\S]*?)^```', 'm')
    const block = source.match(pattern)?.[1]
    if (block === undefined) throw new Error(`找不到样例代码：${route} ${language}`)
    // VitePress removes the newline immediately before the closing fence.
    const expected = block.endsWith('\n') ? block.slice(0, -1) : block
    const url = new URL(`${route}.html`, site).href
    await call('Page.navigate', { url })
    let ready = false
    for (let i = 0; i < 30; i++) {
      await delay(200)
      ready = await evaluate(`location.href === ${JSON.stringify(url)} && !!document.querySelector('.next-article .language-${language} button.copy[aria-label]')`)
      if (ready) break
    }
    if (!ready) throw new Error(`页面或复制按钮未就绪：${url}`)
    const result = await evaluate(`(async()=>{let captured; const b=document.querySelector('.next-article .language-${language} button.copy'); Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{captured=text}}}); b.click(); await new Promise(r=>setTimeout(r,100)); return {text:captured,state:b.dataset.copyState,label:b.getAttribute('aria-label')};})()`)
    const ok = result?.text === expected && result.state === 'success' && result.label === '已复制代码'
    if (!ok) failures.push(`${route} ${language} 复制内容或状态错误`)
    console.log(`${ok ? '✓' : '✗'} ${route} (${language})`)
  }
  // The last page is still open. Simulate an insecure context and intercept execCommand.
  const fallback = await evaluate(`(async()=>{let captured;const b=document.querySelector('.next-article .language-text button.copy');const expected=b.parentElement.querySelector('pre code').textContent;Object.defineProperty(window,'isSecureContext',{configurable:true,value:false});document.execCommand=command=>{captured=document.activeElement?.value;return command==='copy'};b.focus();b.click();await new Promise(r=>setTimeout(r,100));return {ok:captured===expected&&b.dataset.copyState==='success'&&document.activeElement===b&&document.querySelectorAll('textarea').length===0}})()`)
  if (!fallback?.ok) failures.push('复制降级或焦点恢复失败')
  const rejected = await evaluate(`(async()=>{let captured;const b=document.querySelector('.next-article .language-text button.copy');const expected=b.parentElement.querySelector('pre code').textContent;Object.defineProperty(window,'isSecureContext',{configurable:true,value:true});Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw new Error('denied')}}});document.execCommand=command=>{captured=document.activeElement?.value;return command==='copy'};b.focus();b.click();await new Promise(r=>setTimeout(r,100));return {ok:captured===expected&&b.dataset.copyState==='success'&&document.activeElement===b&&document.querySelectorAll('textarea').length===0}})()`)
  if (!rejected?.ok) failures.push('剪贴板接口拒绝后的降级失败')
  const failure = await evaluate(`(async()=>{const b=document.querySelector('.next-article .language-text button.copy');document.execCommand=()=>false;b.click();await new Promise(r=>setTimeout(r,100));return {ok:b.dataset.copyState==='error'&&b.getAttribute('aria-label')==='复制失败，请手动复制代码'&&document.querySelectorAll('textarea').length===0}})()`)
  if (!failure?.ok) failures.push('复制失败提示或清理失败')
  console.log(`${fallback?.ok ? '✓' : '✗'} 模拟降级复制和焦点恢复`)
  console.log(`${rejected?.ok ? '✓' : '✗'} 模拟剪贴板接口拒绝后的降级`)
  console.log(`${failure?.ok ? '✓' : '✗'} 模拟复制失败提示`)
} finally {
  socket.close()
  await fetch(`${debug}/json/close/${tab.id}`).catch(() => {})
}
console.log(`检查 ${examples.length} 个代码块及三个降级场景；${failures.length} 项有问题。`)
if (failures.length) { console.error(failures.join('\n')); process.exitCode = 1 }
