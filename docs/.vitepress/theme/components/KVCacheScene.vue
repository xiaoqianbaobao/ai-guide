<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps<{ length: number; cacheOn: boolean }>()
const host = ref<HTMLDivElement | null>(null)
const angle = ref(22)
const failed = ref(false)
const compact = ref(false)
const positions = computed(() => {
  const limit = compact.value ? 3 : 6
  return props.length <= limit ? Array.from({ length: props.length }, (_, i) => i + 1) : [...Array.from({ length: limit - 1 }, (_, i) => i + 1), props.length]
})
const omitted = computed(() => props.length - positions.value.length)
let disposed = false
let renderer: any, scene: any, camera: any, group: any, THREE: any, observer: ResizeObserver | undefined
let pointerX: number | null = null
function contextLost() { failed.value = true; observer?.disconnect() }

function disposeGroup() {
  if (!group) return
  group.traverse((item: any) => {
    item.geometry?.dispose()
    const materials = Array.isArray(item.material) ? item.material : [item.material]
    materials.forEach((material: any) => { material?.map?.dispose(); material?.dispose() })
  })
  scene.remove(group)
  group = undefined
}
function render() {
  if (!renderer || !host.value || !camera) return
  const width = host.value.clientWidth
  if (!width) return
  renderer.setSize(width, 260, false)
  camera.aspect = width / 260
  camera.updateProjectionMatrix()
  const radians = angle.value * Math.PI / 180
  const span = (positions.value.length - 1) * .9 + 1.2
  const distance = Math.max(6, span * .7 / (Math.tan(20 * Math.PI / 180) * camera.aspect))
  camera.position.set(distance * Math.sin(radians), distance * .5, distance * Math.cos(radians))
  camera.lookAt(0, 0.15, 0)
  renderer.render(scene, camera)
}
function label(text: string, color: string, size = .8) {
  const canvas = document.createElement('canvas')
  canvas.width = 128; canvas.height = 64
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = color; ctx.font = 'bold 52px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 64, 32)
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true, depthTest: false }))
  sprite.scale.set(size, size * .375, 1)
  return sprite
}
function redraw() {
  if (!scene || !THREE) return
  disposeGroup()
  group = new THREE.Group(); scene.add(group)
  const count = positions.value.length
  positions.value.forEach((position, index) => {
    const x = (index - (count - 1) / 2) * .9
    const current = position === props.length
    const color = current ? '#f5c568' : props.cacheOn ? '#63daba' : '#fa927c'
    ;['K', 'V'].forEach((name, row) => {
      const box = new THREE.Mesh(new THREE.BoxGeometry(.62, .62, .52), new THREE.MeshStandardMaterial({ color, roughness: .42 }))
      box.position.set(x, row === 0 ? .62 : -.18, 0); group.add(box)
      const text = label(name, '#152923', .65); text.position.set(x, box.position.y, .29); group.add(text)
    })
    const number = label(String(position), '#e5f6ef', .7); number.position.set(x, -.85, 0); group.add(number)
  })
  render()
}
function dragStart(event: PointerEvent) { pointerX = event.clientX; (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId) }
function dragMove(event: PointerEvent) { if (pointerX === null) return; angle.value = Math.max(-60, Math.min(60, angle.value + (event.clientX - pointerX) * .5)); pointerX = event.clientX }
function dragEnd() { pointerX = null }
watch(() => [props.length, props.cacheOn, compact.value], redraw)
watch(angle, render)
onMounted(async () => {
  try {
    THREE = await import('three')
    if (disposed || !host.value) return
    renderer = new THREE.WebGLRenderer({ antialias: true })
    renderer.domElement.addEventListener('webglcontextlost', contextLost)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.setClearColor('#142823')
    host.value.appendChild(renderer.domElement)
    scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(40, 1, .1, 100)
    scene.add(new THREE.HemisphereLight('#ffffff', '#365b4a', 2.2))
    const grid = new THREE.GridHelper(8, 16, '#447563', '#284b3f'); grid.position.y = -1.15; scene.add(grid)
    observer = new ResizeObserver(() => { compact.value = (host.value?.clientWidth ?? 0) < 300; render() }); observer.observe(host.value); redraw()
  } catch { failed.value = true }
})
onBeforeUnmount(() => { disposed = true; observer?.disconnect(); disposeGroup(); scene?.traverse((item: any) => { item.geometry?.dispose(); item.material?.dispose() }); renderer?.domElement.removeEventListener('webglcontextlost', contextLost); renderer?.dispose(); renderer?.domElement.remove() })
</script>

<template>
  <div class="cache-scene">
    <div class="caption"><strong>把 K/V 想成每个位置的两张卡片</strong><span>拖动场景或使用滑块旋转</span></div>
    <div v-if="!failed" ref="host" class="scene" aria-hidden="true" @pointerdown="dragStart" @pointermove="dragMove" @pointerup="dragEnd" @pointercancel="dragEnd"></div>
    <p v-else class="fallback">当前设备无法显示 3D 场景，请看下方位置状态和计算结果。</p>
    <label v-if="!failed" class="angle" for="cache-angle">观察角度 <input id="cache-angle" v-model.number="angle" type="range" min="-60" max="60" step="1"> {{ Math.round(angle) }}°</label>
    <p class="explain" aria-live="polite">金色：当前位置的 K/V；{{ cacheOn ? '绿色：读取并复用历史 K/V' : '橙色：历史 K/V 需要重新计算' }}。{{ omitted ? `画面省略了 ${omitted} 个中间位置；下方计数仍包含所有位置。` : '' }}</p>
    <p class="explain">切换上方“复用历史 K/V”，观察历史卡片如何变化。方块只表示状态，不代表真实张量大小或计算耗时。</p>
  </div>
</template>

<style scoped>
.cache-scene{margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:10px;background:var(--next-panel)}.caption{display:flex;justify-content:space-between;gap:.5rem;flex-wrap:wrap}.caption span,.explain{color:var(--next-muted);font-size:.875rem;line-height:1.6}.scene{height:260px;margin:.8rem 0;border-radius:8px;overflow:hidden;touch-action:pan-y;cursor:grab;background:#142823}.scene:active{cursor:grabbing}.scene :deep(canvas){display:block;width:100%;height:260px}.angle{display:flex;align-items:center;gap:.75rem;font-size:.875rem}.angle input{flex:1;min-width:0;accent-color:var(--next-accent)}.fallback{padding:1rem;background:var(--next-bg);border-radius:6px}
</style>
