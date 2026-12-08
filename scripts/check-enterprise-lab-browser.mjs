// Run against two loopback teaching servers: one disabled, one with a fake provider.
if (typeof WebSocket === 'undefined') throw new Error('本检查需要 Node.js 22+。')
const offline = new URL(process.env.LAB_OFFLINE_URL || 'http://127.0.0.1:18941/')
const enabled = new URL(process.env.LAB_FAKE_MODEL_URL || 'http://127.0.0.1:18942/')
const debug = new URL(process.env.CHROME_DEBUG_URL || 'http://127.0.0.1:18938')
for (const url of [offline, enabled, debug]) {
  if (!['127.0.0.1', 'localhost', '[::1]', '::1'].includes(url.hostname)) throw new Error('检查端点必须位于本机。')
}
const response = await fetch(new URL('/json/new?about:blank', debug), { method: 'PUT' })
if (!response.ok) throw new Error(`无法创建浏览器标签页：${response.status}`)
const tab = await response.json()
const socket = new WebSocket(tab.webSocketDebuggerUrl)
await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject })
let id = 0
const pending = new Map()
socket.onmessage = ({ data }) => {
  const message = JSON.parse(data)
  if (!message.id || !pending.has(message.id)) return
  const item = pending.get(message.id); pending.delete(message.id)
  message.error ? item.reject(new Error(message.error.message)) : item.resolve(message.result)
}
function call(method, params = {}) {
  return new Promise((resolve, reject) => { const request = ++id; pending.set(request, { resolve, reject }); socket.send(JSON.stringify({ id: request, method, params })) })
}
async function evaluate(expression) {
  const result = await call('Runtime.evaluate', { expression, returnByValue: true })
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.text)
  return result.result?.value
}
const delay = ms => new Promise(resolve => setTimeout(resolve, ms))
async function waitFor(expression) {
  for (let i = 0; i < 50; i++) { if (await evaluate(expression)) return; await delay(100) }
  throw new Error(`条件未满足：${expression}`)
}
async function navigate(url) {
  await call('Page.navigate', { url: url.href })
  await waitFor(`location.href === ${JSON.stringify(url.href)} && document.readyState === 'complete' && !!document.querySelector('#ask-form')`)
}
try {
  await call('Runtime.enable')
  for (const width of [1280, 320]) {
    await call('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 })
    await navigate(offline)
    await delay(200)
    if (!await evaluate(`document.querySelector('#model-option').hidden && document.querySelector('[value="offline"]').checked`)) throw new Error('默认离线模式错误')
    await navigate(enabled)
    await waitFor(`!document.querySelector('#model-option').hidden`)
    if (!await evaluate(`document.querySelector('[value="offline"]').checked && document.querySelector('#model-warning').hidden`)) throw new Error('模型模式不应自动选择')
    await evaluate(`document.querySelector('#ask-form').requestSubmit()`)
    await waitFor(`document.querySelector('#answer').textContent.includes('"answered"') && !document.querySelector('#ask-button').disabled`)
    await evaluate(`document.querySelector('[value="model"]').click()`)
    await waitFor(`!document.querySelector('#model-warning').hidden`)
    await evaluate(`document.querySelector('#ask-form').requestSubmit()`)
    await waitFor(`document.querySelector('#answer').textContent.includes('"needs_review"') && !document.querySelector('#ask-button').disabled`)
    if (!await evaluate(`document.querySelector('#submit').disabled`)) throw new Error('查询后不能自动提交工单')
    await evaluate(`document.querySelector('#draft-form').requestSubmit()`)
    await waitFor(`!!document.querySelector('#draft-id').value`)
    if (!await evaluate(`document.querySelector('#submit').disabled`)) throw new Error('审核前不能提交工单')
    await evaluate(`document.querySelector('#review-form').requestSubmit()`)
    await waitFor(`!document.querySelector('#approve').disabled`)
    await evaluate(`(() => { const original = window.fetch; window.__calls = {approve:0, submit:0}; window.fetch = (url, options) => { const key = url === '/api/approve' ? 'approve' : url === '/api/submit' ? 'submit' : null; if (!key) return original(url, options); window.__calls[key]++; return new Promise((resolve, reject) => setTimeout(() => original(url, options).then(resolve, reject), 250)) }; document.querySelector('#approve').click(); document.querySelector('#approve').click() })()`)
    await waitFor(`!document.querySelector('#submit').disabled`)
    if (await evaluate(`window.__calls.approve !== 1 || !document.querySelector('#approve').disabled`)) throw new Error('重复批准未被阻止')
    await evaluate(`document.querySelector('#submit').click(); document.querySelector('#submit').click()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('"replayed": false')`)
    await waitFor(`!document.querySelector('#submit').disabled`)
    if (await evaluate(`window.__calls.submit !== 1`)) throw new Error('请求进行中重复提交未被阻止')
    const ticket = await evaluate(`JSON.parse(document.querySelector('#submit-result').textContent).ticket_id`)
    await evaluate(`document.querySelector('#submit').click()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('"replayed": true')`)
    if (await evaluate(`JSON.parse(document.querySelector('#submit-result').textContent).ticket_id`) !== ticket) throw new Error('重试未返回同一工单')
    await evaluate(`document.querySelector('#draft-form').requestSubmit()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('请先批准草稿')`)
    await evaluate(`document.querySelector('#review-form').requestSubmit()`)
    await waitFor(`!document.querySelector('#approve').disabled`)
    await evaluate(`document.querySelector('#approve').click()`)
    await waitFor(`!document.querySelector('#submit').disabled`)
    await evaluate(`(() => { const original = window.fetch; window.__lostIds = []; window.__lostCompleted = 0; window.fetch = async (url, options) => { if (url !== '/api/submit') return original(url, options); window.__lostIds.push(JSON.parse(options.body).operation_id); const response = await original(url, options); window.__lostCompleted++; if (window.__lostIds.length === 1) throw new Error('模拟响应丢失'); return response }; document.querySelector('#submit').click() })()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('模拟响应丢失') && !document.querySelector('#submit').disabled`)
    const lostId = await evaluate(`window.__lostIds[0]`)
    await navigate(enabled)
    await waitFor(`!document.querySelector('#restore-draft').hidden`)
    await evaluate(`document.querySelector('#restore-draft').click()`)
    await waitFor(`!document.querySelector('#submit').disabled && document.querySelector('#recovery-status').textContent.includes('已找回')`)
    await evaluate(`(() => { const original = window.fetch; window.__retryId = ''; window.fetch = (url, options) => { if (url === '/api/submit') window.__retryId = JSON.parse(options.body).operation_id; return original(url, options) } })()`)
    await evaluate(`document.querySelector('#submit').click()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('"replayed": true')`)
    if (await evaluate(`window.__retryId`) !== lostId) throw new Error('刷新恢复后未沿用操作 ID')
    await evaluate(`document.querySelector('#draft-form').requestSubmit()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('请先批准草稿')`)
    await evaluate(`document.querySelector('#review-form').requestSubmit()`)
    await waitFor(`!document.querySelector('#approve').disabled`)
    await evaluate(`document.querySelector('#approve').click()`)
    await waitFor(`!document.querySelector('#submit').disabled`)
    await evaluate(`(() => { const original = window.fetch; window.__lateDone = false; window.fetch = async (url, options) => { if (url !== '/api/submit') return original(url, options); await new Promise(resolve => setTimeout(resolve, 250)); const response = await original(url, options); window.__lateDone = true; return response }; document.querySelector('#submit').click(); const input = document.querySelector('#draft-id'); input.value = 'other-draft'; input.dispatchEvent(new Event('input', {bubbles:true})); document.querySelector('#submit-result').textContent = '已切换草稿' })()`)
    await waitFor(`window.__lateDone`)
    await delay(100)
    if (!await evaluate(`document.querySelector('#submit-result').textContent === '已切换草稿' && document.querySelector('#submit').disabled`)) throw new Error('旧草稿的延迟响应覆盖了当前界面')
    await navigate(enabled)
    await waitFor(`!document.querySelector('#restore-draft').hidden`)
    await evaluate(`(() => { const key = 'agent-lab-operation:' + sessionStorage.getItem('agent-lab-last-draft'); const saved = JSON.parse(sessionStorage.getItem(key)); saved.version = '0'.repeat(64); sessionStorage.setItem(key, JSON.stringify(saved)); document.querySelector('#restore-draft').click() })()`)
    await waitFor(`!document.querySelector('#approve').disabled`)
    if (!await evaluate(`document.querySelector('#submit').disabled && document.querySelector('#recovery-status').textContent.includes('不能自动恢复')`)) throw new Error('审核版本不一致时不应恢复提交')
    await evaluate(`document.querySelector('#draft-form').requestSubmit()`)
    await waitFor(`document.querySelector('#submit-result').textContent.includes('请先批准草稿')`)
    await evaluate(`document.querySelector('#review-form').requestSubmit()`)
    await waitFor(`!document.querySelector('#approve').disabled`)
    await evaluate(`(() => { window.__setItem = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('storage blocked') }; document.querySelector('#approve').click() })()`)
    try {
      await waitFor(`!document.querySelector('#submit').disabled`)
      if (!await evaluate(`document.querySelector('#recovery-status').textContent.includes('存储不可用')`)) throw new Error('存储失败没有提示')
    } finally {
      await evaluate(`Storage.prototype.setItem = window.__setItem; delete window.__setItem`)
    }
    await navigate(enabled)
    await waitFor(`!document.querySelector('#model-option').hidden`)
    if (!await evaluate(`document.querySelector('[value="offline"]').checked && document.querySelector('#model-warning').hidden`)) throw new Error('刷新后应恢复离线查询')
    if (await evaluate('document.documentElement.scrollWidth > innerWidth')) throw new Error('页面横向溢出')
    console.log(`${width}px：离线、模拟模型查询、审批提交重放与刷新恢复通过`)
  }
} finally {
  socket.close()
  await fetch(new URL(`/json/close/${tab.id}`, debug)).catch(() => {})
}
