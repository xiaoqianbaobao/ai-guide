<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps<{ current: number; weights: number[]; blocked: boolean[] }>()
const host = ref<HTMLDivElement | null>(null)
const angle = ref(25)
const failed = ref(false)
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
}
function render() {
  if (!renderer || !host.value || !THREE) return
  const width = host.value.clientWidth
  if (!width) return
  renderer.setSize(width, 300, false)
  camera.aspect = width / 300
  camera.updateProjectionMatrix()
  const radians = angle.value * Math.PI / 180
  // Keep all three positions within the horizontal field of view on narrow screens.
  const distance = 5.8 * Math.max(1, .85 / camera.aspect)
  camera.position.set(distance * Math.sin(radians), distance * .6, distance * Math.cos(radians))
  camera.lookAt(0, 0.6, 0)
  renderer.render(scene, camera)
}
function label(text: string, color: string) {
  const canvas = document.createElement('canvas')
  canvas.width = 128; canvas.height = 64
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = color; ctx.font = 'bold 52px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'
  ctx.fillText(text, 64, 32)
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true, depthTest: false }))
  sprite.scale.set(1.1, .42, 1)
  return sprite
}
function redraw() {
  if (!scene || !THREE) return
  disposeGroup()
  group = new THREE.Group(); scene.add(group)
  const query = new THREE.Vector3(0, 1.65, 0)
  const q = new THREE.Mesh(new THREE.SphereGeometry(.24, 24, 16), new THREE.MeshStandardMaterial({ color: '#f5c568', roughness: .35 }))
  q.position.copy(query); group.add(q)
  const qLabel = label(`Q${'ABC'[props.current]}`, '#ffe6aa'); qLabel.position.set(0, 2.15, 0); group.add(qLabel)
  props.weights.forEach((weight, i) => {
    const point = new THREE.Vector3((i - 1) * 1.45, -.55, 0)
    const color = props.blocked[i] ? '#fa927c' : '#63daba'
    const node = new THREE.Mesh(new THREE.SphereGeometry(.22, 24, 16), new THREE.MeshStandardMaterial({ color, roughness: .35 }))
    node.position.copy(point); group.add(node)
    const nodeLabel = label('ABC'[i], props.blocked[i] ? '#ffb6a7' : '#b2f6e2'); nodeLabel.position.set(point.x, -.95, 0); group.add(nodeLabel)
    if (!props.blocked[i]) {
      const diff = point.clone().sub(query)
      const line = new THREE.Mesh(new THREE.CylinderGeometry(.025 + weight * .11, .025 + weight * .11, diff.length(), 12), new THREE.MeshStandardMaterial({ color: '#63daba', transparent: true, opacity: .8 }))
      line.position.copy(query.clone().add(point).multiplyScalar(.5)); line.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), diff.normalize()); group.add(line)
    }
  })
  render()
}
function dragStart(event: PointerEvent) { pointerX = event.clientX; (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId) }
function dragMove(event: PointerEvent) { if (pointerX === null) return; angle.value = Math.max(-70, Math.min(70, angle.value + (event.clientX - pointerX) * .5)); pointerX = event.clientX }
function dragEnd() { pointerX = null }
watch(() => [props.current, ...props.weights, ...props.blocked], redraw)
watch(angle, render)
onMounted(async () => {
  try {
    THREE = await import('three')
    if (disposed || !host.value) return
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false })
    renderer.domElement.addEventListener('webglcontextlost', contextLost)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.setClearColor('#142823')
    host.value.appendChild(renderer.domElement)
    scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(40, 1, .1, 100)
    scene.add(new THREE.HemisphereLight('#ffffff', '#365b4a', 2.2))
    const grid = new THREE.GridHelper(6, 12, '#447563', '#284b3f'); grid.position.y = -1.3; scene.add(grid)
    observer = new ResizeObserver(render); observer.observe(host.value); redraw()
  } catch { failed.value = true }
})
onBeforeUnmount(() => { disposed = true; observer?.disconnect(); disposeGroup(); scene?.traverse((item: any) => { item.geometry?.dispose(); item.material?.dispose() }); renderer?.domElement.removeEventListener('webglcontextlost', contextLost); renderer?.dispose(); renderer?.domElement.remove() })
</script>

<template>
  <div class="scene-shell">
    <div class="scene-caption"><strong>三维注意力关系</strong><span>拖动场景或使用滑块旋转</span></div>
    <div v-if="!failed" ref="host" class="scene" aria-hidden="true" @pointerdown="dragStart" @pointermove="dragMove" @pointerup="dragEnd" @pointercancel="dragEnd"></div>
    <p v-else class="fallback">当前设备无法显示 3D 场景，可继续使用下方的权重列表与计算表格。</p>
    <label v-if="!failed" class="angle" for="attention-angle">观察角度 <input id="attention-angle" v-model.number="angle" type="range" min="-70" max="70" step="1"> {{ Math.round(angle) }}°</label>
    <p class="explain">金色是当前查询 Q；绿色是可读取的位置，连线越粗表示权重越大；红色是被遮罩的位置。</p>
    <div class="weights" aria-live="polite"><span v-for="(weight, i) in weights" :key="i">{{ 'ABC'[i] }}：{{ blocked[i] ? '已遮罩' : `${(weight * 100).toFixed(1)}%` }}</span></div>
  </div>
</template>

<style scoped>
.scene-shell{margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:10px;background:var(--next-panel)}.scene-caption{display:flex;justify-content:space-between;gap:.5rem;flex-wrap:wrap}.scene-caption span,.explain{color:var(--next-muted);font-size:.875rem}.scene{height:300px;margin:.8rem 0;border-radius:8px;overflow:hidden;touch-action:pan-y;cursor:grab;background:#142823}.scene:active{cursor:grabbing}.scene :deep(canvas){display:block;width:100%;height:300px}.angle{display:flex;align-items:center;gap:.75rem;font-size:.875rem}.angle input{flex:1;min-width:0;accent-color:var(--next-accent)}.weights{display:flex;gap:.5rem;flex-wrap:wrap}.weights span{padding:.35rem .55rem;border-radius:5px;background:var(--next-bg);font-size:.875rem}.fallback{padding:1rem;background:var(--next-bg);border-radius:6px}@media(max-width:500px){.scene-shell{padding:.6rem}}
</style>
