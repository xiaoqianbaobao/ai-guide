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
  const q = new THREE.Mesh(new THREE.SphereGeometry(.24, 24, 16), new THREE.MeshStandardMaterial({ color: '#ed9d71', roughness: .35, emissive: '#5b302e' }))
  q.position.copy(query); group.add(q)
  const qLabel = label(`Q · ${'ABC'[props.current]}`, '#ffd0ad'); qLabel.position.set(0, 2.15, 0); group.add(qLabel)
  props.weights.forEach((weight, i) => {
    // Tokens sit on a shallow three-dimensional path, so rotating the scene reveals
    // their order and depth instead of merely tilting a flat diagram.
    const point = new THREE.Vector3((i - 1) * 1.3, -.55, (i - 1) * .55)
    const color = props.blocked[i] ? '#d98274' : '#e7d8c9'
    const node = new THREE.Mesh(new THREE.SphereGeometry(.22, 24, 16), new THREE.MeshStandardMaterial({ color, roughness: .35, emissive: props.blocked[i] ? '#512b32' : '#2b2937' }))
    node.position.copy(point); group.add(node)
    const labelText = `${'ABC'[i]} · ${(weight * 100).toFixed(0)}%`
    const nodeLabel = label(labelText, props.blocked[i] ? '#ffb6a7' : '#f5e9dc'); nodeLabel.position.set(point.x, -.95, point.z); group.add(nodeLabel)
    if (!props.blocked[i]) {
      const diff = point.clone().sub(query)
      const line = new THREE.Mesh(new THREE.CylinderGeometry(.025 + weight * .14, .025 + weight * .14, diff.length(), 12), new THREE.MeshStandardMaterial({ color: '#ed9d71', transparent: true, opacity: .38 + weight * .58, emissive: '#542c32' }))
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
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.setClearColor('#252438')
    host.value.appendChild(renderer.domElement)
    scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(40, 1, .1, 100)
    scene.add(new THREE.HemisphereLight('#fff3e8', '#514355', 2.2))
    const grid = new THREE.GridHelper(7, 14, '#756275', '#403b4d'); grid.position.y = -1.3; scene.add(grid)
    observer = new ResizeObserver(render); observer.observe(host.value); redraw()
  } catch { failed.value = true }
})
onBeforeUnmount(() => { disposed = true; observer?.disconnect(); disposeGroup(); scene?.traverse((item: any) => { item.geometry?.dispose(); item.material?.dispose() }); renderer?.domElement.removeEventListener('webglcontextlost', contextLost); renderer?.dispose(); renderer?.domElement.remove() })
</script>

<template>
  <div class="scene-shell">
    <div class="scene-caption"><div><strong>在空间里看一次注意力</strong><small>查询 Q → 候选位置 → 加权输出</small></div><span>拖动旋转；拖动下方滑块也可改变视角</span></div>
    <div v-if="!failed" ref="host" class="scene" aria-hidden="true" @pointerdown="dragStart" @pointermove="dragMove" @pointerup="dragEnd" @pointercancel="dragEnd"></div>
    <p v-else class="fallback">当前设备无法显示 3D 场景，可继续使用下方的权重列表与计算表格。</p>
    <label v-if="!failed" class="angle" for="attention-angle">观察角度 <input id="attention-angle" v-model.number="angle" type="range" min="-70" max="70" step="1"> {{ Math.round(angle) }}°</label>
    <ol class="scene-reading-guide" aria-label="如何阅读三维注意力图">
      <li><b>01</b><span><i class="swatch query"></i><strong>上方 Q</strong><small>当前发起查询的位置</small></span></li>
      <li><b>02</b><span><i class="swatch visible"></i><strong>下方 A / B / C</strong><small>候选位置与对应权重</small></span></li>
      <li><b>03</b><span><i class="swatch blocked"></i><strong>线宽与颜色</strong><small>越粗权重越大；红色表示被遮罩</small></span></li>
    </ol>
    <p class="explain">本图把 token 位置排在有深度的路径上，方便从不同角度观察查询与候选之间的连接。空间坐标只是关系示意，不是模型向量的真实坐标；旋转视角只改变观察方向，不会改变 Q、K、V 或计算结果。</p>
    <div class="weights" aria-live="polite"><span v-for="(weight, i) in weights" :key="i">{{ 'ABC'[i] }}：{{ blocked[i] ? '已遮罩' : `${(weight * 100).toFixed(1)}%` }}</span></div>
  </div>
</template>

<style scoped>
.scene-shell{margin:1rem 0;padding:1rem;border:1px solid var(--next-border);border-radius:10px;background:var(--next-panel);box-shadow:0 12px 30px #2924380a}.scene-caption{display:flex;justify-content:space-between;align-items:flex-end;gap:.75rem;flex-wrap:wrap}.scene-caption>div{display:grid;gap:.2rem}.scene-caption strong{font-size:.98rem}.scene-caption small,.scene-caption>span,.explain{color:var(--next-muted);font-size:.8rem;line-height:1.55}.scene{height:300px;margin:.8rem 0;border:1px solid #494253;border-radius:7px;overflow:hidden;touch-action:pan-y;cursor:grab;background:#252438}.scene:active{cursor:grabbing}.scene :deep(canvas){display:block;width:100%;height:300px}.angle{display:flex;align-items:center;gap:.75rem;font-size:.83rem}.angle input{flex:1;min-width:0;accent-color:var(--next-accent)}.scene-reading-guide{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.5rem;margin:.8rem 0;padding:0;list-style:none}.scene-reading-guide li{display:flex;align-items:flex-start;gap:.55rem;min-width:0;padding:.65rem .7rem;border:1px solid var(--next-border);background:var(--next-bg)}.scene-reading-guide li>b{color:var(--next-accent);font:700 .68rem/1.5 ui-monospace,monospace}.scene-reading-guide li>span{display:grid;grid-template-columns:9px minmax(0,1fr);column-gap:.45rem;row-gap:.12rem;min-width:0}.scene-reading-guide strong{font-size:.76rem;line-height:1.4}.scene-reading-guide small{grid-column:2;color:var(--next-muted);font-size:.68rem;line-height:1.5}.swatch{width:8px;height:8px;margin-top:.24rem;border-radius:50%;background:#ed9d71}.swatch.visible{background:#d7c7b7}.swatch.blocked{background:#d98274}.weights{display:flex;gap:.5rem;flex-wrap:wrap}.weights span{padding:.35rem .55rem;border-radius:5px;background:var(--next-bg);font-size:.875rem}.fallback{padding:1rem;background:var(--next-bg);border-radius:6px}@media(max-width:650px){.scene-reading-guide{grid-template-columns:1fr}.scene-reading-guide li{padding:.55rem .65rem}.scene-reading-guide small{font-size:.72rem}}@media(max-width:500px){.scene-shell{padding:.6rem}.scene{height:270px}.scene :deep(canvas){height:270px}}
</style>
