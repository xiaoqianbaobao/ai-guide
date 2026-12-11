// Check rendered reading surfaces with a running local Chrome and static site.
import { readdir } from 'node:fs/promises'
import path from 'node:path'

if (typeof WebSocket === 'undefined') throw new Error('本检查需要 Node.js 22+ 的 WebSocket 支持。')
const site = new URL(process.env.READING_SITE_URL || 'http://127.0.0.1:18937/ai-guide/')
const debug = (process.env.CHROME_DEBUG_URL || 'http://127.0.0.1:18938').replace(/\/$/, '')
if (!site.pathname.endsWith('/')) throw new Error('READING_SITE_URL 必须以 / 结尾。')
if (!['127.0.0.1', 'localhost', '[::1]', '::1'].includes(new URL(debug).hostname)) throw new Error('调试端点必须位于本机。')
async function htmlFiles(dir) {
  const entries = await readdir(dir, { withFileTypes: true })
  return (await Promise.all(entries.map(entry => entry.isDirectory() ? htmlFiles(path.join(dir, entry.name)) : entry.name.endsWith('.html') ? [path.join(dir, entry.name)] : []))).flat()
}
const files = (await htmlFiles('dist')).filter(file => file !== path.join('dist', 'index.html') && file !== path.join('dist', '404.html'))
if (!files.length) throw new Error('没有找到内容页，请先构建站点并在仓库根目录运行。')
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
const failures = []
let blocks = 0, tables = 0
try {
  await call('Network.enable')
  await call('Network.setCacheDisabled', { cacheDisabled: true })
  await call('Runtime.enable')
  await call('Emulation.setDeviceMetricsOverride', { width: 320, height: 800, deviceScaleFactor: 1, mobile: true })
  for (const file of files) {
    const route = path.relative('dist', file).split(path.sep).join('/').replace(/index\.html$/, '')
    const url = new URL(route, site).href
    await call('Page.navigate', { url })
    let result
    for (let attempt = 0; attempt < 20; attempt++) {
      await delay(200)
      const evaluation = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => ({url:location.href,ready:document.readyState,article:!!document.querySelector('.next-article'),innerWidth,pageOverflow:document.documentElement.scrollWidth>innerWidth,wechat:(()=>{const rail=document.querySelector('.next-app > .wechat-rail'),trigger=rail?.querySelector('.wechat-rail__trigger'),r=trigger?.getBoundingClientRect(),h=document.querySelector('.next-header')?.getBoundingClientRect(),position=rail&&getComputedStyle(rail).position;return {exists:!!rail,outsideHeader:!!rail&&!rail.closest('.next-header'),position,overlapHeader:!!r&&!!h&&r.top<h.bottom&&r.bottom>h.top,outsideViewport:position==='fixed'&&!!r&&(r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight)}})(),blocks:[...document.querySelectorAll('.next-article div[class*="language-"]')].map(b=>{const p=b.querySelector(':scope > pre'),n=b.querySelector('.line-numbers-wrapper'),line=p?.querySelector('.line');return {lang:[...b.classList].find(c=>c.startsWith('language-')),pre:!!p,copy:!!b.querySelector(':scope > button.copy'),copyLabel:b.querySelector(':scope > button.copy')?.getAttribute('aria-label'),overflow:p?.scrollWidth>p?.clientWidth+1,tab:p?.getAttribute('tabindex'),numberOffset:n&&line&&n.getBoundingClientRect().height?Math.abs(n.getBoundingClientRect().top-line.getBoundingClientRect().top):null}}),tables:[...document.querySelectorAll('.next-article table')].map(t=>{const wrap=t.parentElement?.classList.contains('table-container')?t.parentElement:null;const hint=wrap?.querySelector('.table-scroll-hint');const outer=!!wrap&&wrap.scrollWidth>wrap.clientWidth+1;const target=outer?wrap:t;return {overflow:outer||t.scrollWidth>t.clientWidth+1,tab:target.getAttribute('tabindex'),wrapped:!!wrap,hintVisible:!!hint&&getComputedStyle(hint).display!=='none'}})}))()` })
      result = evaluation.result?.value
      // Copy labels are installed on mount and indicate that hydration has run.
      if (result?.url === url && result.ready === 'complete' && result.article && (!result.blocks.length || result.blocks.every(block => block.copyLabel))) break
    }
    const issues = []
    if (result?.url !== url || !result?.article) issues.push('页面未加载')
    if (result?.pageOverflow) issues.push('页面横向溢出')
    if (result?.wechat?.exists && (!result.wechat.outsideHeader || result.wechat.overlapHeader || result.wechat.outsideViewport || (result.innerWidth <= 1100 && result.wechat.position !== 'static'))) issues.push('公众号入口遮挡导航或正文')
    for (const block of result?.blocks || []) {
      if (!block.pre || !block.copy) issues.push('代码块缺少正文或复制按钮')
      if (block.overflow && block.tab !== '0') issues.push('代码块无法键盘聚焦')
      if (block.numberOffset !== null && block.numberOffset > 4 && block.lang !== 'language-text') issues.push('行号未对齐')
    }
    for (const table of result?.tables || []) {
      if (table.overflow && table.tab !== '0') issues.push('表格无法键盘聚焦')
      if (table.wrapped && table.overflow !== table.hintVisible) issues.push('表格滚动提示与溢出状态不一致')
    }
    blocks += result?.blocks.length || 0; tables += result?.tables.length || 0
    if (issues.length) { failures.push({ route, issues: [...new Set(issues)] }); console.log(`✗ ${route}：${[...new Set(issues)].join('、')}`) }
  }
  // Exercise the live outline on a long page at desktop size, not just its static markup.
  await call('Emulation.setDeviceMetricsOverride', { width: 1440, height: 800, deviceScaleFactor: 1, mobile: false })
  const outlineUrl = new URL('guide/enterprise-agent-project-brief.html', site).href
  await call('Page.navigate', { url: outlineUrl })
  let ready = false
  for (let attempt = 0; attempt < 30; attempt++) {
    await delay(200)
    const state = await call('Runtime.evaluate', { returnByValue: true, expression: `location.href === ${JSON.stringify(outlineUrl)} && document.readyState === 'complete' && document.querySelectorAll('.next-outline a').length > 2` })
    if (state.result?.value) { ready = true; break }
  }
  if (!ready) failures.push({ route: outlineUrl, issues: ['目录未加载'] })
  else {
    const scrolled = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const h = document.querySelector('.next-article h2[id]'); if (!h) return ''; const top = h.getBoundingClientRect().top + scrollY; const header = document.querySelector('.next-header').getBoundingClientRect().bottom; scrollTo(0, top - header - 20); return h.id })()` })
    let currentHeading = ''
    for (let attempt = 0; attempt < 15; attempt++) {
      await delay(80)
      const current = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const a = document.querySelector('.next-outline a[aria-current="location"]'); return a ? decodeURIComponent(a.hash.slice(1)) : '' })()` })
      currentHeading = current.result?.value || ''
      if (currentHeading === scrolled.result?.value) break
    }
    if (!scrolled.result?.value || currentHeading !== scrolled.result.value) failures.push({ route: outlineUrl, issues: ['滚动后目录未标记当前章节'] })
    // On laptop-sized desktops, keep a two-column reading layout and move the TOC inside the article.
    await call('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false })
    const laptopLayout = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      const layout=document.querySelector('.next-layout:not(.is-focus)');
      const article=document.querySelector('.next-article');
      const outline=document.querySelector('.next-outline');
      const inline=document.querySelector('.next-mobile-outline');
      return {
        pageOverflow:document.documentElement.scrollWidth>innerWidth,
        columns:getComputedStyle(layout).gridTemplateColumns.trim().split(/\\s+/).length,
        articleWidth:article.getBoundingClientRect().width,
        rightOutline:getComputedStyle(outline).display,
        inlineOutline:getComputedStyle(inline).display,
        inlineLinks:inline.querySelectorAll('a').length
      };
    })()` })
    const laptop = laptopLayout.result?.value
    if (!laptop || laptop.pageOverflow || laptop.columns !== 2 || laptop.articleWidth < 800 || laptop.rightOutline !== 'none' || laptop.inlineOutline === 'none' || laptop.inlineLinks < 2) {
      failures.push({ route: outlineUrl, issues: ['笔记本宽度下版心或内嵌目录布局不正确'] })
    } else {
      const tocClick = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => {
        const inline=document.querySelector('.next-mobile-outline');
        inline.open=true;
        const target=inline.querySelector('a')?.hash;
        inline.querySelector('a')?.click();
        return {target,hash:location.hash,closed:!inline.open};
      })()` })
      if (tocClick.result?.value?.target !== tocClick.result?.value?.hash || !tocClick.result?.value?.closed) {
        failures.push({ route: outlineUrl, issues: ['笔记本宽度下内嵌目录跳转或收起失败'] })
      }
    }
    await call('Emulation.setDeviceMetricsOverride', { width: 390, height: 800, deviceScaleFactor: 1, mobile: true })
    const mobileReadingPosition = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => {
      const label = document.querySelector('.next-reading-compass__label')
      const topic = document.querySelector('.next-position')
      return {
        label: label?.textContent.trim(),
        labelVisible: !!label && getComputedStyle(label).display !== 'none',
        topicPosition: topic?.textContent.trim(),
        overflow: document.documentElement.scrollWidth > innerWidth
      }
    })()` })
    const mobilePosition = mobileReadingPosition.result?.value
    if (!mobilePosition || mobilePosition.label !== '本页章节' || !mobilePosition.labelVisible || !mobilePosition.topicPosition?.includes('本专题第') || mobilePosition.overflow) {
      failures.push({ route: outlineUrl, issues: ['手机阅读进度未区分课程篇目与文章章节'] })
    }
    await call('Runtime.evaluate', { expression: `(() => { const h = document.querySelector('.next-article h2[id]'); const top = h.getBoundingClientRect().top + scrollY; const header = document.querySelector('.next-header').getBoundingClientRect().bottom; scrollTo(0, top - header - 20) })()` })
    let mobileHeading = ''
    for (let attempt = 0; attempt < 15; attempt++) {
      await delay(80)
      const mobile = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const a = document.querySelector('.next-mobile-outline a[aria-current="location"]'); return a ? decodeURIComponent(a.hash.slice(1)) : '' })()` })
      mobileHeading = mobile.result?.value || ''
      if (mobileHeading === scrolled.result?.value) break
    }
    if (mobileHeading !== scrolled.result?.value) failures.push({ route: outlineUrl, issues: ['手机目录未标记当前章节'] })
    const tableReady = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const w=document.querySelector('.table-container[data-overflowing="true"]'); if(!w)return false; w.scrollLeft=0; w.focus(); return document.activeElement===w && getComputedStyle(w.querySelector('.table-scroll-hint')).display!=='none' })()` })
    await call('Input.dispatchKeyEvent', { type: 'keyDown', key: 'ArrowRight', code: 'ArrowRight', windowsVirtualKeyCode: 39 })
    await call('Input.dispatchKeyEvent', { type: 'keyUp', key: 'ArrowRight', code: 'ArrowRight', windowsVirtualKeyCode: 39 })
    const tableMoved = await call('Runtime.evaluate', { returnByValue: true, expression: `document.querySelector('.table-container[data-overflowing="true"]')?.scrollLeft > 0` })
    if (!tableReady.result?.value || !tableMoved.result?.value) failures.push({ route: outlineUrl, issues: ['手机表格提示或键盘滚动不可用'] })
    const menu = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const button=document.querySelector('.next-mobile-menu'); if(!button)return false; button.click(); return true })()` })
    await delay(100)
    const menuState = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const nav=document.querySelector('.next-topnav'),rail=document.querySelector('.next-app > .wechat-rail'); return !!nav?.classList.contains('is-open') && !!rail && !rail.closest('.next-topnav') && getComputedStyle(rail).position==='static' })()` })
    const wechat = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const button=document.querySelector('.next-app > .wechat-rail .wechat-rail__trigger'); if(!button)return false; button.click(); return true })()` })
    await delay(100)
    const panel = await call('Runtime.evaluate', { returnByValue: true, expression: `!!document.querySelector('.next-app > .wechat-rail .wechat-rail__panel img')` })
    if (!menu.result?.value || !menuState.result?.value || !wechat.result?.value || !panel.result?.value) failures.push({ route: outlineUrl, issues: ['手机导航中的公众号入口不可用'] })
    const quizReady = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const q = document.querySelector('.quiz'); const input = q?.querySelector('input[type="radio"]'); if (!q || !input || !q.querySelector('.quiz-action')?.disabled) return false; input.focus(); return document.activeElement === input })()` })
    await call('Input.dispatchKeyEvent', { type: 'keyDown', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
    await call('Input.dispatchKeyEvent', { type: 'keyUp', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
    await delay(100)
    const selected = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const q=document.querySelector('.quiz'); if (!q.querySelector('input').checked || q.querySelector('.quiz-action').disabled) return false; q.querySelector('.quiz-action').click(); return true })()` })
    await delay(100)
    const feedback = await call('Runtime.evaluate', { returnByValue: true, expression: `(() => { const q=document.querySelector('.quiz'); const ok=q.querySelector('[role="status"]')?.textContent.includes('再想一想'); q.querySelector('.quiz-action').click(); return !!ok })()` })
    await delay(100)
    const reset = await call('Runtime.evaluate', { returnByValue: true, expression: `document.querySelector('.quiz .quiz-action')?.disabled && !document.querySelector('.quiz input:checked')` })
    await call('Runtime.evaluate', { expression: `document.querySelector('.quiz input[value="review"]').click()` })
    await delay(100)
    await call('Runtime.evaluate', { expression: `document.querySelector('.quiz .quiz-action').click()` })
    await delay(100)
    const correct = await call('Runtime.evaluate', { returnByValue: true, expression: `document.querySelector('.quiz [role="status"]')?.textContent.includes('判断正确')` })
    if (!quizReady.result?.value || !selected.result?.value || !feedback.result?.value || !reset.result?.value || !correct.result?.value) failures.push({ route: outlineUrl, issues: ['自测键盘选择、反馈或重置失败'] })
    const originalSize = await call('Runtime.evaluate', { returnByValue: true, expression: `localStorage.getItem('zaoyujian-reading-size')` })
    try {
      await call('Runtime.evaluate', { expression: `(() => { document.querySelector('.next-reading-settings').open = true; [...document.querySelectorAll('.next-reading-sizes button')].find(b => b.textContent.trim().startsWith('20'))?.click() })()` })
      await delay(200)
      const size = await call('Runtime.evaluate', { returnByValue: true, expression: `({article:getComputedStyle(document.querySelector('.next-article')).fontSize, code:getComputedStyle(document.querySelector('.next-article pre')).fontSize, saved:localStorage.getItem('zaoyujian-reading-size')})` })
      if (size.result?.value?.article !== '20px' || size.result?.value?.code !== '14px' || size.result?.value?.saved !== '20') failures.push({ route: outlineUrl, issues: ['字号设置未正确应用或影响代码'] })
      await call('Page.reload')
      let restored = false
      for (let attempt = 0; attempt < 20; attempt++) {
        await delay(200)
        const state = await call('Runtime.evaluate', { returnByValue: true, expression: `document.querySelector('.next-article') && getComputedStyle(document.querySelector('.next-article')).fontSize === '20px'` })
        if (state.result?.value) { restored = true; break }
      }
      if (!restored) failures.push({ route: outlineUrl, issues: ['刷新后字号未恢复'] })
    } finally {
      const old = originalSize.result?.value
      await call('Runtime.evaluate', { expression: old === null ? `localStorage.removeItem('zaoyujian-reading-size')` : `localStorage.setItem('zaoyujian-reading-size', ${JSON.stringify(old)})` })
    }
    const originalBookmark = await call('Runtime.evaluate', { returnByValue: true, expression: `localStorage.getItem('zaoyujian-reading-bookmark')` })
    try {
      await call('Runtime.evaluate', { expression: `document.querySelector('.next-bookmark').click()` })
      await delay(100)
      const saved = await call('Runtime.evaluate', { returnByValue: true, expression: `JSON.parse(localStorage.getItem('zaoyujian-reading-bookmark') || 'null')` })
      if (saved.result?.value?.path !== '/guide/enterprise-agent-project-brief') failures.push({ route: outlineUrl, issues: ['保存的文章路径错误'] })
      await call('Page.navigate', { url: site.href })
      let shown = false
      for (let attempt = 0; attempt < 20; attempt++) {
        await delay(200)
        const state = await call('Runtime.evaluate', { returnByValue: true, expression: `document.querySelector('.resume-reading a')?.getAttribute('href')` })
        if (state.result?.value === new URL('guide/enterprise-agent-project-brief', site).pathname) { shown = true; break }
      }
      if (!shown) failures.push({ route: site.href, issues: ['首页未显示已保存文章'] })
      await call('Runtime.evaluate', { expression: `document.querySelector('.resume-reading button')?.click()` })
      await delay(100)
      const cleared = await call('Runtime.evaluate', { returnByValue: true, expression: `!document.querySelector('.resume-reading') && !localStorage.getItem('zaoyujian-reading-bookmark')` })
      if (!cleared.result?.value) failures.push({ route: site.href, issues: ['无法清除已保存文章'] })
      await call('Runtime.evaluate', { expression: `localStorage.setItem('zaoyujian-reading-bookmark', JSON.stringify({path:'//evil.example',title:'invalid'}))` })
      await call('Page.reload')
      await delay(500)
      const invalid = await call('Runtime.evaluate', { returnByValue: true, expression: `!document.querySelector('.resume-reading')` })
      if (!invalid.result?.value) failures.push({ route: site.href, issues: ['非法文章路径被接受'] })
    } finally {
      const old = originalBookmark.result?.value
      await call('Runtime.evaluate', { expression: old === null ? `localStorage.removeItem('zaoyujian-reading-bookmark')` : `localStorage.setItem('zaoyujian-reading-bookmark', ${JSON.stringify(old)})` })
    }
  }
} finally {
  socket.close()
  await fetch(`${debug}/json/close/${tab.id}`).catch(() => {})
}
console.log(`检查 ${files.length} 个内容页、${blocks} 个代码块、${tables} 个表格；${failures.length} 个页面有问题。`)
for (const failure of failures) console.log(`✗ ${failure.route}：${failure.issues.join('、')}`)
if (failures.length) process.exitCode = 1
