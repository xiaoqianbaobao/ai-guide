// Exercise selected interactive labs against a built site and local Chrome.
if (typeof WebSocket === 'undefined') throw new Error('本检查需要 Node.js 22+。')
const site = new URL(process.env.LABS_SITE_URL || 'http://127.0.0.1:18937/ai-guide/')
const debug = new URL(process.env.CHROME_DEBUG_URL || 'http://127.0.0.1:18938')
if (!site.pathname.endsWith('/')) throw new Error('LABS_SITE_URL 必须以 / 结尾。')
if (!['127.0.0.1', 'localhost', '[::1]', '::1'].includes(debug.hostname)) throw new Error('调试端点必须位于本机。')
const response = await fetch(new URL('/json/new?about:blank', debug), { method: 'PUT' })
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
  const result = await call('Runtime.evaluate', { expression, returnByValue: true })
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.text)
  return result.result?.value
}
async function navigate(route, selector) {
  const url = new URL(route, site).href
  await call('Page.navigate', { url })
  for (let attempt = 0; attempt < 50; attempt++) {
    await delay(100)
    if (await evaluate(`location.href === ${JSON.stringify(url)} && document.readyState === 'complete' && !!document.querySelector(${JSON.stringify(selector)}) && !!document.querySelector('#app')?.__vue_app__`)) return
  }
  throw new Error(`页面未完成加载和挂载：${route}`)
}
async function click(selector) {
  if (!await evaluate(`(() => { const item = document.querySelector(${JSON.stringify(selector)}); if (!item) return false; item.click(); return true })()`)) throw new Error(`找不到控件：${selector}`)
  await delay(150)
}
async function contains(selector, value) {
  const text = await evaluate(`document.querySelector(${JSON.stringify(selector)})?.innerText || ''`)
  if (!text.includes(value)) throw new Error(`${selector} 未显示 ${value}：${text}`)
}
async function noOverflow() {
  if (await evaluate('document.documentElement.scrollWidth > innerWidth')) throw new Error('页面横向溢出')
}
async function checkContextLoss(container, fallback, readableSelector, expected) {
  let state = ''
  for (let attempt = 0; attempt < 60; attempt++) {
    state = await evaluate(`document.querySelector(${JSON.stringify(container + ' canvas')}) ? 'canvas' : document.querySelector(${JSON.stringify(fallback)}) ? 'fallback' : ''`)
    if (state) break
    await delay(100)
  }
  if (!state) throw new Error(`${container} 未初始化也没有回退提示`)
  if (state === 'canvas') {
    await evaluate(`document.querySelector(${JSON.stringify(container + ' canvas')}).dispatchEvent(new Event('webglcontextlost', {cancelable:true}))`)
    await delay(150)
    if (!await evaluate(`!!document.querySelector(${JSON.stringify(fallback)})`)) throw new Error(`${container} 图形上下文丢失后没有回退`)
  }
  console.log(`${container}：${state === 'canvas' ? '已模拟运行中上下文丢失' : '设备不支持 WebGL，已检查初始回退'}`)
  await contains(readableSelector, expected)
}

try {
  await call('Runtime.enable')
  for (const width of [1280, 320]) {
    await call('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 })
    await navigate('', '.workbench-tabs')
    await contains('.workbench-content', '构建、测试')
    await click('.workbench-tabs button:nth-child(2)')
    await contains('.workbench-content', '倾听、验证')
    if (!await evaluate(`document.querySelector('.workbench-tabs button:nth-child(2)')?.getAttribute('aria-pressed') === 'true'`)) throw new Error('学习视角的选中状态不正确')
    await click('.workbench-tabs button:nth-child(1)')
    await contains('.workbench-content', '构建、测试')
    await click('.stage-grid button:nth-child(3)')
    await contains('.stage-detail', '先运行一个本地闭环')
    if (!await evaluate(`document.querySelector('.stage-grid button:nth-child(3)')?.getAttribute('aria-pressed') === 'true' && document.querySelector('.stage-detail a')?.getAttribute('href').includes('enterprise-agent-local-lab')`)) throw new Error('学习阶段的选中状态或入口不正确')
    if (width < 500 && !await evaluate(`(() => { const grid = document.querySelector('.stage-grid'), hint = document.querySelector('.stage-hint'); return grid.scrollWidth > grid.clientWidth && getComputedStyle(hint).display !== 'none' })()`)) throw new Error('手机学习路线应可横向浏览并提供提示')
    await noOverflow()
    await navigate('09-data-governance/knowledge-access-lifecycle.html', '.memory-lab')
    if (width < 500) {
      await click('.next-mobile-outline summary')
      if (!await evaluate("document.querySelector('.next-mobile-outline')?.open")) throw new Error('手机目录未展开')
      const target = await evaluate("document.querySelector('.next-mobile-outline a')?.hash")
      await click('.next-mobile-outline a')
      if (!target || await evaluate('location.hash') !== target) throw new Error('手机目录未跳转到对应章节')
      if (await evaluate("document.querySelector('.next-mobile-outline')?.open")) throw new Error('手机目录跳转后未收起')
    } else if (await evaluate("getComputedStyle(document.querySelector('.next-mobile-outline')).display !== 'none'")) {
      throw new Error('桌面端不应显示移动目录')
    }
    await contains('.memory-lab .decision', '允许读取摘要')
    await click('.memory-lab .controls input:nth-of-type(1)')
    await contains('.memory-lab .decision', '无权读取来源 B')
    await click('.memory-lab button')
    await click('.memory-lab input[value="b"]')
    await contains('.memory-lab .decision', '无权读取来源 A')
    await click('.memory-lab button')
    await click('.memory-lab .controls label:nth-child(2) input')
    await contains('.memory-lab .decision', '来源 B 已更新')
    await click('.memory-lab button')
    await click('.memory-lab .controls label:nth-child(3) input')
    await contains('.memory-lab .decision', '完整来源未知')
    await noOverflow()

    await navigate('agent/cases/agent-latency-observability.html', '.timeline-lab')
    await contains('.timeline-lab .metrics', '覆盖：800 ms')
    for (const [value, expected] of [[0, 700], [500, 900]]) {
      await evaluate(`(() => { const input = document.querySelector('#timeline-b'); input.value = ${value}; input.dispatchEvent(new Event('input', { bubbles: true })) })()`)
      await delay(150)
      await contains('.timeline-lab .metrics', `覆盖：${expected} ms`)
    }
    await noOverflow()

    await navigate('01-llm-foundations/chapter-03-self-attention-qkv.html', '.attention-lab')
    await click('.attention-lab input[value="alternate"]')
    await contains('.attention-lab .contribution-total', '[1.000, -0.340]')
    await noOverflow()

    await navigate('guide/transformer-lab.html', '.chapters')
    await click('.chapters button:nth-child(2)')
    await contains('.attention-lab .visibility', 'C 在当前位置之后')
    await click('.attention-lab input[value="alternate"]')
    await contains('.attention-lab .contribution-total', '[1.000, -0.340]')
    await contains('.attention-lab .lab-table-wrap', '0.670')
    await click('.attention-lab .toggle input')
    await contains('.attention-lab .visibility', '没有被遮罩的位置')
    await checkContextLoss('.attention-lab .scene-shell', '.attention-lab .fallback', '.attention-lab .contribution-total', '[0.599, 0.599]')
    await click('.attention-lab .toggle input')
    await contains('.attention-lab .contribution-total', '[1.000, -0.340]')
    await click('.chapters button:nth-child(4)')
    await checkContextLoss('.cache-scene', '.cache-scene .fallback', '.cache-visual', '本步投影 1 个位置')
    await click('.panel .control input[type="checkbox"]')
    await contains('.cache-visual', '本步投影 8 个位置')
    await click('.chapters button:nth-child(2)')
    if (!await evaluate(`document.activeElement?.matches('.workshop .panel h2')`)) throw new Error('切换章节后焦点未到达新章节标题')
    if (!await evaluate(`document.querySelector('.attention-lab input[value="alternate"]')?.checked && document.querySelector('.attention-lab .toggle input')?.checked`)) throw new Error('返回注意力实验时设置丢失')
    await contains('.attention-lab .contribution-total', '[1.000, -0.340]')
    await click('.next-article .quiz input[value="values"]')
    await click('.next-article .quiz .quiz-action')
    await contains('.next-article .quiz [role="status"]', '判断正确')
    await click('.chapter-progress button:nth-of-type(1)')
    await contains('.chapter-progress [aria-live]', '已保存第 2 节')
    await navigate('guide/learning-resources.html', '.next-article')
    await navigate('guide/transformer-lab.html', '.chapters')
    await contains('.chapter-progress', '继续第 2 节')
    if (!await evaluate(`document.querySelector('.chapters button[aria-current="step"]')?.textContent.includes('位置与向量')`)) throw new Error('重开后不应自动跳转')
    await click('.chapter-progress button:nth-of-type(2)')
    await contains('.workshop .panel h2', '当前位置可以读取谁')
    if (!await evaluate(`document.querySelector('.attention-lab input[value="basis"]')?.checked`)) throw new Error('实验参数不应作为章节进度保存')
    await click('.chapter-progress button:nth-of-type(3)')
    if (await evaluate(`localStorage.getItem('zaoyujian-transformer-chapter') !== null`)) throw new Error('未清除保存的章节')
    await noOverflow()
    await navigate('10-product-fde/human-ai-reliance.html', '.quiz')
    await contains('[data-metric="adoption"]', '60.0%')
    await contains('[data-metric="wrong"]', '37.5%')
    await evaluate(`(() => { const input = document.querySelector('#reliance-correct-accept'); input.value = '3'; input.dispatchEvent(new Event('input', { bubbles: true })) })()`)
    await contains('[data-metric="adoption"]', '42.9%')
    await contains('[data-metric="wrong"]', '37.5%')
    await evaluate(`['wrong-accept', 'wrong-reject'].forEach(id => { const input = document.querySelector('#reliance-' + id); input.value = '0'; input.dispatchEvent(new Event('input', { bubbles: true })) })`)
    await contains('[data-metric="wrong"]', '—')
    await click('.reliance-lab button')
    await contains('[data-metric="adoption"]', '60.0%')
    await click('.quiz input[value="check"]')
    await click('.quiz .quiz-action')
    await contains('.quiz [role="status"]', '判断正确')
    await noOverflow()
    await navigate('10-product-fde/pricing-first-offer.html', '.quote-lab')
    await contains('[data-quote="cost"]', '6,200')
    await contains('[data-quote="difference"]', '1,300')
    await evaluate(`(() => { const input = document.querySelector('#quote-hours'); input.value = '45'; input.dispatchEvent(new Event('input', { bubbles: true })) })()`)
    await contains('[data-quote="cost"]', '8,600')
    await contains('[data-quote="difference"]', '-1,100')
    await evaluate(`(() => { const input = document.querySelector('#quote-hours'); input.value = ''; input.dispatchEvent(new Event('input', { bubbles: true })) })()`)
    await contains('#quote-help', '请在每一项输入')
    if (await evaluate(`!!document.querySelector('[data-quote="cost"]')`)) throw new Error('无效输入不应显示旧结果')
    await click('.quote-lab button')
    await contains('[data-quote="cost"]', '6,200')
    await noOverflow()
    console.log(`${width}px：3 个互动实验通过`)
  }
  await evaluate(`localStorage.setItem('zaoyujian-transformer-chapter', '99')`)
  await navigate('guide/transformer-lab.html', '.chapter-progress')
  if (await evaluate(`document.querySelectorAll('.chapter-progress button').length !== 1`)) throw new Error('无效章节记录不应显示继续入口')
  await evaluate(`localStorage.removeItem('zaoyujian-transformer-chapter'); window.__originalSetItem = Storage.prototype.setItem; Storage.prototype.setItem = function(){ throw new Error('storage blocked') }`)
  try {
    await click('.chapter-progress button')
    await contains('.chapter-progress [aria-live]', '保存失败')
  } finally {
    await evaluate(`Storage.prototype.setItem = window.__originalSetItem; delete window.__originalSetItem`)
  }
  console.log('无效记录与存储禁用：降级通过')
  // Increasing the viewport across a desktop breakpoint should not abruptly
  // shrink the reading column. Check the same hydrated article in both sizes.
  const readingWidths = []
  for (const width of [1450, 1451]) {
    await call('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false })
    await delay(150)
    readingWidths.push(await evaluate(`(() => { const article = document.querySelector('.next-article'); const style = getComputedStyle(article); return article.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight) })()`))
    await noOverflow()
  }
  if (readingWidths[1] < readingWidths[0] - 2) throw new Error(`桌面断点导致正文变窄：${readingWidths.join(' → ')} px`)
  console.log(`1450 → 1451px：正文宽度 ${readingWidths.join(' → ')} px`)
  // The interactive route should remain navigable when scripts are disabled.
  await call('Emulation.setScriptExecutionDisabled', { value: true })
  try {
    await call('Page.navigate', { url: site.href })
    await delay(1000)
    const fallback = await evaluate(`(() => { const el = document.querySelector('.stage-fallback'); return { visible: !!el && getComputedStyle(el).display !== 'none', links: el?.querySelectorAll('a[href]').length || 0 } })()`)
    if (!fallback.visible || fallback.links !== 5) throw new Error('禁用脚本时五个学习阶段入口不可用')
    await noOverflow()
    console.log('禁用脚本：五个学习阶段入口可见')
  } finally {
    await call('Emulation.setScriptExecutionDisabled', { value: false })
  }
} finally {
  socket.close()
  await fetch(new URL(`/json/close/${tab.id}`, debug)).catch(() => {})
}
