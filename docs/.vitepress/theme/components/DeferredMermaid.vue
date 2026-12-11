<script setup lang="ts">
import { defineAsyncComponent, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps<{ id: string; graph: string }>()
const target = ref<HTMLElement | null>(null)
const shouldRender = ref(false)
let observer: IntersectionObserver | null = null

const Mermaid = defineAsyncComponent(() => import('vitepress-plugin-mermaid/Mermaid.vue'))

function loadDiagram() {
  if (shouldRender.value) return
  shouldRender.value = true
  observer?.disconnect()
  observer = null
}

onMounted(() => {
  if (!('IntersectionObserver' in window) || !target.value) {
    loadDiagram()
    return
  }

  observer = new IntersectionObserver((entries) => {
    if (entries.some((entry) => entry.isIntersecting)) loadDiagram()
  }, { rootMargin: '280px 0px' })
  observer.observe(target.value)
})

onBeforeUnmount(() => observer?.disconnect())
</script>

<template>
  <div ref="target" class="mermaid-deferred">
    <Suspense v-if="shouldRender">
      <Mermaid :id="props.id" :graph="props.graph" class="mermaid" />
      <template #fallback>
        <div class="mermaid-deferred__loading" role="status">正在绘制图表…</div>
      </template>
    </Suspense>
    <button v-else class="mermaid-deferred__trigger" type="button" @click="loadDiagram">
      <span class="mermaid-deferred__icon" aria-hidden="true">↗</span>
      <span class="mermaid-deferred__copy">
        <strong>交互图表</strong>
        <small>接近阅读位置时自动加载，也可以现在打开</small>
      </span>
      <span class="mermaid-deferred__action">加载图表</span>
    </button>
  </div>
</template>

<style scoped>
.mermaid-deferred {
  margin: 1.25rem 0;
}

.mermaid-deferred__trigger,
.mermaid-deferred__loading {
  display: flex;
  width: 100%;
  min-height: 76px;
  align-items: center;
  gap: 0.85rem;
  padding: 0.85rem 1rem;
  border: 1px dashed var(--next-border);
  border-left: 3px solid var(--next-accent);
  border-radius: 8px;
  background: linear-gradient(105deg, color-mix(in srgb, var(--next-accent) 7%, var(--next-panel)), var(--next-panel) 58%);
  color: var(--next-text);
  text-align: left;
}

.mermaid-deferred__trigger {
  cursor: pointer;
  font: inherit;
  transition: border-color 0.16s ease, transform 0.16s ease, box-shadow 0.16s ease;
}

.mermaid-deferred__trigger:hover {
  border-color: var(--next-accent);
  box-shadow: 0 6px 18px color-mix(in srgb, var(--next-accent) 10%, transparent);
  transform: translateY(-1px);
}

.mermaid-deferred__trigger:focus-visible {
  outline: 3px solid var(--next-accent);
  outline-offset: 3px;
}

.mermaid-deferred__icon {
  display: grid;
  width: 2rem;
  height: 2rem;
  flex: none;
  place-items: center;
  border: 1px solid var(--next-border);
  border-radius: 50%;
  color: var(--next-accent);
  font-size: 1.1rem;
}

.mermaid-deferred__copy {
  display: grid;
  min-width: 0;
  gap: 0.2rem;
}

.mermaid-deferred__copy strong {
  font-size: 0.88rem;
}

.mermaid-deferred__copy small {
  color: var(--next-muted);
  font-size: 0.75rem;
  line-height: 1.4;
}

.mermaid-deferred__action {
  flex: none;
  margin-left: auto;
  color: var(--next-accent);
  font-size: 0.78rem;
  font-weight: 700;
}

.mermaid-deferred__loading {
  color: var(--next-muted);
  font-size: 0.82rem;
}

@media (max-width: 500px) {
  .mermaid-deferred__trigger,
  .mermaid-deferred__loading {
    min-height: 68px;
    gap: 0.6rem;
    padding: 0.7rem;
  }

  .mermaid-deferred__copy small {
    font-size: 0.68rem;
  }

  .mermaid-deferred__action {
    font-size: 0.7rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .mermaid-deferred__trigger {
    transition: none;
  }

  .mermaid-deferred__trigger:hover {
    transform: none;
  }
}
</style>
