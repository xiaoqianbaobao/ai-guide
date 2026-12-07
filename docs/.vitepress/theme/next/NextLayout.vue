<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { Content, useData, useRoute, withBase } from 'vitepress'
import WechatRail from '../components/WechatRail.vue'
import type { LessonLink, LessonSidebar } from '../navigation'
import type { SearchDocument } from './search.data'
import { saveBookmark } from '../utils/readingBookmark'

const { page, frontmatter, theme, isDark } = useData()
const route = useRoute()
// SSR cannot know a visitor's saved appearance. Update the label after hydration.
const appearanceReady = ref(false)
const menuOpen = ref(false)
const sidebarOpen = ref(false)
const mobileOutline = ref<HTMLDetailsElement | null>(null)
const readingSettings = ref<HTMLDetailsElement | null>(null)
const readingSizes = [16, 18, 20] as const
const readingSize = ref<number>(16)
const readingSizeKey = 'zaoyujian-reading-size'
const bookmarkMessage = ref('')
function bookmarkPage() {
  const path = '/' + page.value.relativePath.replace(/(?:\/index)?\.md$/, '')
  const saved = saveBookmark({ path, title: page.value.title })
  bookmarkMessage.value = saved ? '已保存，可从首页继续阅读' : '保存失败，请检查浏览器存储设置'
}
function setReadingSize(value: number) {
  if (!readingSizes.includes(value as typeof readingSizes[number])) return
  readingSize.value = value
  try { localStorage.setItem(readingSizeKey, String(value)) } catch { /* Browser storage can be disabled. */ }
}
const openDropdown = ref<string | null>(null)
const searchOpen = ref(false)
const query = ref('')
const searchInput = ref<HTMLInputElement | null>(null)
const searchButton = ref<HTMLButtonElement | null>(null)
const documents = ref<SearchDocument[]>([])
const searchLoading = ref(false)
const searchError = ref(false)
async function toggleSearch() {
  searchOpen.value = !searchOpen.value
  if (!searchOpen.value) { searchButton.value?.focus(); return }
  menuOpen.value = false
  sidebarOpen.value = false
  openDropdown.value = null
  await nextTick()
  searchInput.value?.focus()
  if (documents.value.length || searchLoading.value) return
  searchLoading.value = true
  searchError.value = false
  try { documents.value = (await import('./search.data')).data }
  catch { searchError.value = true }
  finally { searchLoading.value = false }
}
function handleShortcut(event: KeyboardEvent) {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    if (!searchOpen.value) void toggleSearch()
    else searchInput.value?.focus()
  }
}
function closePanels() {
  if (searchOpen.value) { searchOpen.value = false; searchButton.value?.focus() }
  menuOpen.value = false
  sidebarOpen.value = false
  openDropdown.value = null
  if (mobileOutline.value) mobileOutline.value.open = false
  if (readingSettings.value) readingSettings.value.open = false
}
function handleOutsideClick(event: PointerEvent) {
  if (!(event.target as Element | null)?.closest('.next-dropdown')) openDropdown.value = null
}
const copyTimers = new WeakMap<HTMLButtonElement, number>()
async function copyCode(event: MouseEvent) {
  const button = (event.target as Element | null)?.closest<HTMLButtonElement>('button.copy')
  if (!button) return
  // VitePress also listens on window; handle each click exactly once.
  event.stopPropagation()
  const code = button.parentElement?.querySelector('pre code')?.textContent
  if (code == null) return
  try {
    let copied = false
    if (navigator.clipboard && window.isSecureContext) {
      try { await navigator.clipboard.writeText(code); copied = true } catch { /* Try the browser's legacy copy support. */ }
    }
    if (!copied) {
      const input = document.createElement('textarea')
      input.value = code
      input.style.cssText = 'position:fixed;opacity:0;pointer-events:none'
      input.setAttribute('readonly', '')
      const previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null
      document.body.appendChild(input)
      try {
        input.select()
        if (!document.execCommand('copy')) throw new Error('copy failed')
      } finally {
        input.remove()
        previousFocus?.focus()
      }
    }
    button.dataset.copyState = 'success'
    button.setAttribute('aria-label', '已复制代码')
  } catch {
    button.dataset.copyState = 'error'
    button.setAttribute('aria-label', '复制失败，请手动复制代码')
  }
  window.clearTimeout(copyTimers.get(button))
  copyTimers.set(button, window.setTimeout(() => {
    delete button.dataset.copyState
    button.setAttribute('aria-label', '复制代码')
    copyTimers.delete(button)
  }, 2000))
}
function scrollContentWithKeyboard(event: KeyboardEvent) {
  const target = event.target instanceof HTMLElement ? event.target : null
  if (!target?.matches('div[class*="language-"] > pre[tabindex="0"], table[tabindex="0"], .table-container[tabindex="0"], .mermaid[tabindex="0"]')) return
  if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return
  target.scrollLeft += event.key === 'ArrowRight' ? 48 : -48
  event.preventDefault()
}
const focus = ref(false)
const headings = ref<{ id: string; title: string; level: number }[]>([])
const activeHeading = ref('')
let headingElements: HTMLElement[] = []
let headingFrame = 0
function updateActiveHeading() {
  headingFrame = 0
  if (!headingElements.length) { activeHeading.value = ''; return }
  const header = document.querySelector<HTMLElement>('.next-header')
  const threshold = (header?.getBoundingClientRect().bottom ?? 64) + 24
  let current = ''
  for (const heading of headingElements) {
    if (heading.getBoundingClientRect().top <= threshold) current = heading.id
    else break
  }
  // A short last section may never reach the sticky header before the page ends.
  if (window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) {
    current = headingElements[headingElements.length - 1].id
  }
  activeHeading.value = current
}
function scheduleActiveHeading() {
  if (!headingFrame) headingFrame = window.requestAnimationFrame(updateActiveHeading)
}
let diagramObserver: MutationObserver | undefined
let codeResizeObserver: ResizeObserver | undefined
function updateCodeScrollability() {
  document.querySelectorAll<HTMLElement>('.next-article div[class*="language-"] > pre').forEach(pre => {
    const overflowing = pre.scrollWidth > pre.clientWidth + 1
    if (pre.parentElement) pre.parentElement.dataset.overflowing = String(overflowing)
    if (overflowing) {
      pre.tabIndex = 0
      pre.setAttribute('aria-label', '代码块，可使用方向键水平滚动')
    } else {
      pre.removeAttribute('tabindex')
      pre.removeAttribute('aria-label')
    }
  })
  document.querySelectorAll<HTMLElement>('.next-article table').forEach(table => {
    const container = table.parentElement?.classList.contains('table-container') ? table.parentElement : null
    const containerOverflow = !!container && container.scrollWidth > container.clientWidth + 1
    const target = containerOverflow ? container : table
    const other = containerOverflow ? table : container
    const overflowing = containerOverflow || table.scrollWidth > table.clientWidth + 1
    if (container) container.dataset.overflowing = String(overflowing)
    if (other?.dataset.scrollLabel) {
      other.removeAttribute('tabindex')
      other.removeAttribute('aria-label')
      other.removeAttribute('role')
      delete other.dataset.scrollLabel
    }
    if (overflowing) {
      target.tabIndex = 0
      if (!target.hasAttribute('aria-label')) {
        target.setAttribute('aria-label', '表格，可使用方向键水平滚动')
        if (target === container) target.setAttribute('role', 'region')
        target.dataset.scrollLabel = 'true'
      }
    } else {
      target.removeAttribute('tabindex')
      if (target.dataset.scrollLabel) {
        target.removeAttribute('aria-label')
        target.removeAttribute('role')
        delete target.dataset.scrollLabel
      }
    }
  })
}
function updateDiagramWidths() {
  document.querySelectorAll<SVGSVGElement>('.next-article .mermaid svg').forEach(svg => {
    const width = svg.viewBox.baseVal.width
    if (width > 0) svg.style.setProperty('--diagram-width', `${Math.ceil(width)}px`)
    const container = svg.closest<HTMLElement>('.mermaid')
    if (container) {
      const overflowing = container.scrollWidth > container.clientWidth + 1
      container.dataset.overflowing = String(overflowing)
      if (overflowing) {
        container.tabIndex = 0
        container.setAttribute('role', 'region')
        container.setAttribute('aria-label', '图表，可使用方向键水平滚动')
      } else {
        container.removeAttribute('tabindex')
        container.removeAttribute('role')
        container.removeAttribute('aria-label')
      }
    }
  })
}
function updateReadingLayout() {
  updateCodeScrollability()
  updateDiagramWidths()
}
async function updateHeadings() {
  await nextTick()
  diagramObserver?.disconnect()
  codeResizeObserver?.disconnect()
  const article = document.querySelector('.next-article')
  if (article) {
    diagramObserver = new MutationObserver(updateDiagramWidths)
    diagramObserver.observe(article, { childList: true, subtree: true })
    updateDiagramWidths()
    if (typeof ResizeObserver !== 'undefined') {
      codeResizeObserver = new ResizeObserver(updateReadingLayout)
      codeResizeObserver.observe(article)
    }
    updateCodeScrollability()
  }
  document.querySelectorAll<HTMLButtonElement>('.next-article button.copy').forEach(button => {
    button.type = 'button'
    button.title = '复制代码'
    button.setAttribute('aria-label', '复制代码')
  })
  headingElements = Array.from(document.querySelectorAll<HTMLElement>('.next-article h2[id], .next-article h3[id]'))
  headings.value = headingElements
    .map(heading => ({ id: heading.id, title: heading.textContent?.replace(/^#\s*/, '').trim() || '', level: Number(heading.tagName.slice(1)) }))
    .filter(heading => heading.title)
  scheduleActiveHeading()
}
onMounted(() => { appearanceReady.value = true; try { const saved = Number(localStorage.getItem(readingSizeKey)); if (readingSizes.includes(saved as typeof readingSizes[number])) readingSize.value = saved } catch { /* Use the default when storage is unavailable. */ } void updateHeadings(); window.addEventListener('keydown', handleShortcut); window.addEventListener('resize', updateReadingLayout); window.addEventListener('resize', scheduleActiveHeading); window.addEventListener('scroll', scheduleActiveHeading, { passive: true }); document.addEventListener('pointerdown', handleOutsideClick) })
onBeforeUnmount(() => { diagramObserver?.disconnect(); codeResizeObserver?.disconnect(); if (headingFrame) window.cancelAnimationFrame(headingFrame); window.removeEventListener('keydown', handleShortcut); window.removeEventListener('resize', updateReadingLayout); window.removeEventListener('resize', scheduleActiveHeading); window.removeEventListener('scroll', scheduleActiveHeading); document.removeEventListener('pointerdown', handleOutsideClick) })
const home = computed(() => frontmatter.value.layout === 'home')
const sidebar = computed(() => (theme.value.sidebar ?? {}) as LessonSidebar)
const group = computed(() => {
  const pagePath = '/' + page.value.relativePath
  const key = Object.keys(sidebar.value).sort((a, b) => b.length - a.length).find(key => pagePath.startsWith(key))
  return key ? sidebar.value[key] : []
})
const links = computed(() => group.value.flatMap(item => item.items ?? []))
const searchTerms = computed(() => query.value.trim().toLowerCase().split(/\s+/).filter(Boolean))
const searchResults = computed(() => {
  const terms = searchTerms.value
  if (!terms.length) return []
  const phrase = terms.join(' ')
  return documents.value.map((item, index) => {
    const title = item.title.toLowerCase()
    const text = item.text.toLowerCase()
    if (!terms.every(term => title.includes(term) || text.includes(term))) return null
    // Prefer exact title phrases, then title matches; keep source order for ties.
    const score = (title.includes(phrase) ? 100 : 0) +
      terms.filter(term => title.includes(term)).length * 10 + (text.includes(phrase) ? 1 : 0)
    return { item, index, score }
  }).filter((match): match is { item: SearchDocument; index: number; score: number } => match !== null)
    .sort((a, b) => b.score - a.score || a.index - b.index)
    .slice(0, 20).map(match => match.item)
})
function excerpt(item: SearchDocument) {
  const text = item.text.toLowerCase()
  const positions = searchTerms.value.map(term => text.indexOf(term)).filter(index => index >= 0)
  const i = positions.length ? Math.min(...positions) : -1
  return i < 0 ? item.text.slice(0, 100) : item.text.slice(Math.max(0, i - 30), i + 90)
}
function href(path: string) { return withBase(path) }
function active(path: string) {
  const normalized = (s: string) => s.replace(/(?:\/index)?\.md$/, '').replace(/\/$/, '')
  return normalized('/' + page.value.relativePath) === normalized(path)
}
const lessonPosition = computed(() => {
  const index = links.value.findIndex(item => active(item.link))
  return index < 0 ? null : { index: index + 1, total: links.value.length }
})
const prev = computed(() => frontmatter.value.prev as LessonLink | false)
const next = computed(() => frontmatter.value.next as LessonLink | false)
watch(() => route.path, () => { menuOpen.value = false; sidebarOpen.value = false; openDropdown.value = null; searchOpen.value = false; bookmarkMessage.value = ''; if (mobileOutline.value) mobileOutline.value.open = false; if (readingSettings.value) readingSettings.value.open = false; void updateHeadings() }, { flush: 'post' })
</script>

<template>
  <div class="next-app" @keyup.esc="closePanels">
    <a class="next-skip" href="#main">跳到正文</a>
    <header class="next-header">
      <a class="next-brand" :href="href('/')"><img :src="href('/logo.svg')" width="30" height="30" alt=""> <strong>造与见</strong></a>
      <nav id="site-navigation" class="next-topnav" :class="{ 'is-open': menuOpen }" aria-label="主导航">
        <template v-for="item in theme.nav" :key="item.text">
          <a v-if="item.link" :href="href(item.link)">{{ item.text }}</a>
          <div v-else class="next-dropdown"><button type="button" class="next-dropdown-trigger" :aria-expanded="openDropdown === item.text" @click="openDropdown = openDropdown === item.text ? null : item.text">{{ item.text }} <span aria-hidden="true">⌄</span></button><div v-if="openDropdown === item.text" class="next-dropdown-panel"><a v-for="child in item.items" :key="child.link" :href="href(child.link)">{{ child.text }}</a></div></div>
        </template>
        <WechatRail v-if="!home" />
      </nav>
      <div class="next-header-actions"><button ref="searchButton" type="button" @click="toggleSearch" :aria-expanded="searchOpen" aria-keyshortcuts="Control+K Meta+K">搜索</button><button type="button" @click="isDark = !isDark" :aria-label="appearanceReady && isDark ? '切换浅色模式' : '切换深色模式'">{{ appearanceReady && isDark ? '☼' : '☾' }}</button><button class="next-mobile-menu" type="button" :aria-expanded="menuOpen" aria-controls="site-navigation" @click="menuOpen = !menuOpen; sidebarOpen = false; openDropdown = null; searchOpen = false">导航</button><button v-if="!home && group.length" class="next-mobile-lessons" type="button" :aria-expanded="sidebarOpen" aria-controls="lesson-navigation" @click="sidebarOpen = !sidebarOpen; focus = false; menuOpen = false; openDropdown = null; searchOpen = false">课程</button></div>
    </header>
    <div v-if="searchOpen" class="next-search" role="search"><label for="next-search-input">搜索文章全文</label><input id="next-search-input" ref="searchInput" v-model="query" type="search" placeholder="输入关键词，用空格分隔"><p v-if="!query.trim()">输入关键词查找文章</p><p v-else-if="searchLoading">正在加载搜索索引…</p><p v-else-if="searchError">搜索索引加载失败，请关闭后重试。</p><p v-else-if="!searchResults.length">没有找到匹配的文章</p><a v-for="item in searchResults" :key="item.url" :href="href(item.url)"><strong>{{ item.title }}</strong><small>{{ excerpt(item) }}</small></a></div>
    <main v-if="home" id="main" class="next-home"><Content /></main>
    <div v-else class="next-layout" :class="{ 'is-focus': focus, 'is-menu-open': sidebarOpen }">
      <aside id="lesson-navigation" class="next-sidebar" aria-label="课程目录"><section v-for="part in group" :key="part.text"><h2>{{ part.text }}</h2><a v-for="item in part.items" :key="item.link" :href="href(item.link)" :aria-current="active(item.link) ? 'page' : undefined">{{ item.text }}</a></section></aside>
      <main id="main" class="next-main"><article class="next-article vp-doc" :style="{ '--reading-size': readingSize + 'px' }" @click="copyCode" @keydown="scrollContentWithKeyboard"><div class="next-reading-tools"><div class="next-reading-actions"><button type="button" class="next-focus" :aria-pressed="focus" @click="focus = !focus">{{ focus ? '退出专注' : '专注阅读' }}</button><details ref="readingSettings" class="next-reading-settings"><summary>阅读设置</summary><div class="next-reading-settings__panel"><span>正文字号</span><div class="next-reading-sizes" role="group" aria-label="正文字号"><button v-for="size in readingSizes" :key="size" type="button" :aria-pressed="readingSize === size" @click="setReadingSize(size)">{{ size }}<span class="sr-only"> 像素</span></button></div><button type="button" class="next-bookmark" @click="bookmarkPage">保存此页，稍后继续</button><small aria-live="polite">{{ bookmarkMessage || '保存在此浏览器' }}</small></div></details></div><span v-if="lessonPosition" class="next-position" :data-lesson-index="lessonPosition.index" :data-lesson-total="lessonPosition.total">本专题第 {{ lessonPosition.index }} / {{ lessonPosition.total }} 篇</span></div><details v-if="headings.length" ref="mobileOutline" class="next-mobile-outline"><summary>本文目录</summary><nav aria-label="本文目录"><a v-for="heading in headings" :key="heading.id" :class="{ sub: heading.level > 2 }" :aria-current="heading.id === activeHeading ? 'location' : undefined" :href="'#' + encodeURIComponent(heading.id)" @click="mobileOutline && (mobileOutline.open = false)">{{ heading.title }}</a></nav></details><Content /><nav v-if="prev || next" class="prev-next" aria-label="课程分页"><a v-if="prev" class="pager-link prev" :href="href(prev.link)"><small>本专题上一篇</small><strong>{{ prev.text }}</strong></a><a v-if="next" class="pager-link next" :href="href(next.link)"><small>本专题下一篇</small><strong>{{ next.text }}</strong></a></nav></article></main>
      <aside v-if="headings.length" class="next-outline" aria-label="本文目录"><strong>本文目录</strong><a v-for="heading in headings" :key="heading.id" :class="{ sub: heading.level > 2 }" :aria-current="heading.id === activeHeading ? 'location' : undefined" :href="'#' + encodeURIComponent(heading.id)">{{ heading.title }}</a></aside>
    </div>
    <footer class="next-footer">造与见 · 从想法到第一个真实客户</footer>
  </div>
</template>
