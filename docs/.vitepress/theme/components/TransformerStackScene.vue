<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps<{ layer: number; pulseVersion: number }>()
const emit = defineEmits<{ 'update:layer': [value: number] }>()
const host = ref<HTMLDivElement | null>(null)
const unavailable = ref(false)
let disposed = false
let THREE: any, renderer: any, scene: any, camera: any, stack: any, token: any, raycaster: any
let observer: ResizeObserver | undefined
let frame = 0
let reducedMotion = false
let pointer = { x: 0, y: 0, sx: 0, sy: 0, moved: false }
const parts = ['注意力', '残差', '前馈网络', '残差']

function makeLabel(text: string, color = '#fff8ef') {
  const canvas = document.createElement('canvas')
  canvas.width = 512; canvas.height = 128
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas text is unavailable')
  ctx.fillStyle = '#252633'; ctx.beginPath(); ctx.roundRect(8, 8, 496, 112, 18); ctx.fill()
  ctx.strokeStyle = '#ffffff44'; ctx.lineWidth = 3; ctx.stroke()
  ctx.fillStyle = color; ctx.font = '600 42px system-ui, sans-serif'
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 256, 64, 470)
  const texture = new THREE.CanvasTexture(canvas)
  texture.colorSpace = THREE.SRGBColorSpace
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true, depthTest: false }))
  sprite.scale.set(1.2, .3, 1)
  return sprite
}

function clearStack() {
  if (!stack) return
  stack.traverse((item: any) => {
    item.geometry?.dispose()
    const materials = Array.isArray(item.material) ? item.material : [item.material]
    materials.forEach((material: any) => { material?.map?.dispose(); material?.dispose() })
  })
  scene?.remove(stack); stack = undefined
}

function draw() {
  if (!renderer || !host.value || !camera) return
  const width = host.value.clientWidth, height = host.value.clientHeight
  if (!width || !height) return
  renderer.setSize(width, height, false)
  camera.aspect = width / height
  camera.position.set(width < 600 ? 3.4 : 4.4, 1.1, width < 600 ? 14 : 11)
  camera.lookAt(0, 0, 0); camera.updateProjectionMatrix()
  renderer.render(scene, camera)
}

function buildStack() {
  if (!THREE || !scene) return
  clearStack()
  stack = new THREE.Group()
  const targets: any[] = []
  for (let index = 0; index < 6; index++) {
    const layerNumber = index + 1, y = 2.5 - index, selected = layerNumber === props.layer
    const core = new THREE.Mesh(
      new THREE.BoxGeometry(4.1, .76, .64),
      new THREE.MeshStandardMaterial({ color: selected ? '#d88958' : '#516078', roughness: .42, transparent: true, opacity: selected ? 1 : .74 })
    )
    core.position.set(0, y, 0); core.userData.layer = layerNumber; stack.add(core); targets.push(core)
    const plate = new THREE.Mesh(new THREE.BoxGeometry(4.3, .055, .82), new THREE.MeshStandardMaterial({ color: selected ? '#ffc096' : '#b8aab5', transparent: true, opacity: selected ? .95 : .48 }))
    plate.position.set(0, y - .42, 0); stack.add(plate)
    parts.forEach((part, partIndex) => {
      const label = makeLabel(part, selected ? '#fff8ef' : '#ece7e3')
      label.position.set(-1.42 + partIndex * .95, y, .36); label.scale.set(.83, .21, 1); stack.add(label)
    })
    const number = makeLabel(`第 ${layerNumber} 层`, selected ? '#ffd0aa' : '#d7d0d7')
    number.position.set(2.7, y, .12); number.scale.set(.85, .21, 1); stack.add(number)
  }
  const guide = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-2.45, -3.2, -.2), new THREE.Vector3(-2.45, 3.2, -.2)]),
    new THREE.LineDashedMaterial({ color: '#d8aa85', dashSize: .12, gapSize: .09, transparent: true, opacity: .7 })
  )
  guide.computeLineDistances(); stack.add(guide)
  const input = makeLabel('输入表示 x', '#e9d9ce'); input.position.set(-2.45, -3.55, 0); stack.add(input)
  const output = makeLabel('输出表示', '#e9d9ce'); output.position.set(-2.45, 3.55, 0); stack.add(output)
  stack.userData.pickTargets = targets; scene.add(stack); draw()
}

function down(event: PointerEvent) {
  pointer = { x: event.clientX, y: event.clientY, sx: event.clientX, sy: event.clientY, moved: false }
  host.value?.setPointerCapture(event.pointerId)
}
function move(event: PointerEvent) {
  if (!stack) return
  const dx = event.clientX - pointer.x, dy = event.clientY - pointer.y
  pointer.x = event.clientX; pointer.y = event.clientY
  if (Math.hypot(event.clientX - pointer.sx, event.clientY - pointer.sy) > 5) pointer.moved = true
  if (pointer.moved) { stack.rotation.y += dx * .008; stack.rotation.x = Math.max(-.28, Math.min(.28, stack.rotation.x + dy * .003)); draw() }
}
function up(event: PointerEvent) {
  if (!pointer.moved && host.value && raycaster && camera && stack) {
    const box = host.value.getBoundingClientRect()
    raycaster.setFromCamera(new THREE.Vector2(((event.clientX - box.left) / box.width) * 2 - 1, -((event.clientY - box.top) / box.height) * 2 + 1), camera)
    const hit = raycaster.intersectObjects(stack.userData.pickTargets ?? [], false)[0]?.object
    if (hit?.userData.layer) emit('update:layer', hit.userData.layer)
  }
  pointer.moved = false
}
function showToken() {
  if (!token || !stack) return
  window.cancelAnimationFrame(frame)
  if (reducedMotion) { token.position.y = 2.5 - (props.layer - 1); token.visible = true; draw(); return }
  const start = performance.now(); token.visible = true
  const tick = (now: number) => {
    const p = Math.min(1, (now - start) / 1300), eased = 1 - (1 - p) ** 3
    token.position.y = -3.15 + eased * 6.3; draw()
    if (p < 1) frame = requestAnimationFrame(tick)
  }
  frame = requestAnimationFrame(tick)
}
function contextLost(event: Event) { event.preventDefault(); unavailable.value = true; observer?.disconnect() }

watch(() => props.layer, buildStack)
watch(() => props.pulseVersion, (value, previous) => { if (value !== previous && value > 0) showToken() })
onMounted(async () => {
  try {
    reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    THREE = await import('three')
    if (disposed || !host.value) return
    renderer = new THREE.WebGLRenderer({ antialias: true })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.7)); renderer.setClearColor('#252633')
    renderer.domElement.setAttribute('aria-hidden', 'true'); renderer.domElement.addEventListener('webglcontextlost', contextLost)
    host.value.appendChild(renderer.domElement)
    scene = new THREE.Scene(); scene.background = new THREE.Color('#252633')
    camera = new THREE.PerspectiveCamera(38, 1, .1, 100); raycaster = new THREE.Raycaster()
    scene.add(new THREE.HemisphereLight('#fff8ef', '#555064', 2.1))
    const key = new THREE.DirectionalLight('#ffd3af', 2.1); key.position.set(4, 7, 8); scene.add(key)
    const grid = new THREE.GridHelper(12, 24, '#4d4b5a', '#393946'); grid.position.y = -3.8; scene.add(grid)
    token = new THREE.Mesh(new THREE.SphereGeometry(.12, 18, 14), new THREE.MeshBasicMaterial({ color: '#ffe08b' }))
    token.position.set(-2.45, -3.15, .45); token.visible = false; scene.add(token)
    observer = new ResizeObserver(draw); observer.observe(host.value); buildStack(); draw()
  } catch { unavailable.value = true }
})
onBeforeUnmount(() => {
  disposed = true; cancelAnimationFrame(frame); observer?.disconnect(); clearStack()
  scene?.traverse((item: any) => {
    item.geometry?.dispose()
    const materials = Array.isArray(item.material) ? item.material : [item.material]
    materials.forEach((material: any) => { material?.map?.dispose(); material?.dispose() })
  })
  renderer?.domElement.removeEventListener('webglcontextlost', contextLost); renderer?.dispose(); renderer?.domElement.remove()
})
</script>

<template>
  <section class="transformer-stack" aria-label="可交互的 Transformer 层结构">
    <header class="transformer-stack__head"><div><span>3D / LAYER VIEW</span><strong>沿着一个 token 看它如何逐层更新</strong></div><small>拖动旋转 · 点击层选择 · 黄色光点表示信息传递</small></header>
    <div v-if="!unavailable" ref="host" class="transformer-stack__canvas" @pointerdown="down" @pointermove="move" @pointerup="up" @pointercancel="up"></div>
    <div v-else class="transformer-stack__fallback" role="img" :aria-label="`Transformer 由 6 层重复结构组成，当前查看第 ${layer} 层；每层包含注意力、残差连接、前馈网络和残差连接`">
      <span>输入表示</span><i v-for="index in 6" :key="index" :class="{ selected: index === layer }">第 {{ index }} 层 · 注意力 → 残差 → 前馈 → 残差</i><span>输出表示</span>
    </div>
    <p class="transformer-stack__caption" aria-live="polite">当前选中第 {{ layer }} 层。每层重复相同的主要结构；真实模型还包含归一化、多头结构及具体架构差异。</p>
    <div class="transformer-stack__layers" role="group" aria-label="选择 Transformer 层"><button v-for="index in 6" :key="index" type="button" :aria-pressed="layer === index" @click="emit('update:layer', index)">L{{ index }}</button></div>
  </section>
</template>

<style scoped>
.transformer-stack{margin:1rem 0;padding:1rem;border:1px solid var(--next-border);background:#252633;color:#fff8ef}.transformer-stack__head{display:flex;align-items:flex-end;justify-content:space-between;gap:1rem;padding:.2rem .2rem .8rem;border-bottom:1px solid #ffffff25}.transformer-stack__head>div{display:grid;gap:.32rem}.transformer-stack__head span{color:#ffc096;font-size:.62rem;font-weight:800;letter-spacing:.15em}.transformer-stack__head strong{font-size:.9rem}.transformer-stack__head small,.transformer-stack__caption{color:#d0c8cc;font-size:.72rem;line-height:1.6}.transformer-stack__canvas{height:330px;margin:.65rem 0;overflow:hidden;touch-action:pan-y;cursor:grab}.transformer-stack__canvas:active{cursor:grabbing}.transformer-stack__canvas :deep(canvas){display:block;width:100%;height:100%}.transformer-stack__caption{margin:.25rem 0 .55rem}.transformer-stack__layers{display:flex;gap:.35rem}.transformer-stack__layers button{min-width:2.45rem;padding:.4rem .65rem;border:1px solid #746978;background:#302f3c;color:#f4e7df;font:700 .7rem ui-monospace,monospace;cursor:pointer}.transformer-stack__layers button[aria-pressed=true]{border-color:#ffc096;background:#d88958;color:#261f25}.transformer-stack__layers button:focus-visible{outline:3px solid #ffc096;outline-offset:2px}.transformer-stack__fallback{display:grid;gap:.3rem;margin:.75rem 0;padding:.8rem;border-left:2px solid #ffc096;background:#302f3c}.transformer-stack__fallback span{color:#ffc096;font-size:.72rem}.transformer-stack__fallback i{padding:.4rem .55rem;border:1px solid #544d5a;color:#eee8e5;font-size:.72rem;font-style:normal}.transformer-stack__fallback i.selected{border-color:#ffc096;background:#493b3d}@media(max-width:650px){.transformer-stack__head{align-items:flex-start;flex-direction:column}.transformer-stack__canvas{height:260px}.transformer-stack__layers{justify-content:space-between}.transformer-stack__layers button{flex:1;min-height:40px}}
</style>
