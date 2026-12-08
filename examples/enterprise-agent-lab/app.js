const $ = (selector) => document.querySelector(selector)
const state = { reviewed: null, operationId: null, draftId: null }
let generation = 0
const operationPrefix = 'agent-lab-operation:'
const lastDraftKey = 'agent-lab-last-draft'
const validDraft = (value) => typeof value === 'string' && /^[a-f0-9]{32}$/.test(value)
function readSaved(draftId) {
  if (!validDraft(draftId)) return null
  try {
    const saved = JSON.parse(sessionStorage.getItem(operationPrefix + draftId) || 'null')
    if (saved && saved.draftId === draftId && /^[a-f0-9]{64}$/.test(saved.version) &&
        typeof saved.operationId === 'string' && /^[a-f0-9-]{36}$/.test(saved.operationId)) return saved
  } catch { /* unavailable or invalid storage */ }
  return null
}
function saveOperation(reviewed, operationId) {
  try {
    sessionStorage.setItem(operationPrefix + reviewed.id, JSON.stringify({ draftId: reviewed.id, version: reviewed.version, operationId }))
    sessionStorage.setItem(lastDraftKey, reviewed.id)
    $('#restore-draft').hidden = false
    show('#recovery-status', '操作 ID 已保存在本标签页，刷新后可读取上次草稿。')
  } catch { show('#recovery-status', '浏览器存储不可用；刷新后无法找回操作 ID。') }
}
try {
  const last = sessionStorage.getItem(lastDraftKey)
  if (readSaved(last)) $('#restore-draft').hidden = false
} catch { /* The current session can still run without browser storage. */ }
$('#restore-draft').addEventListener('click', () => {
  try {
    const last = sessionStorage.getItem(lastDraftKey)
    if (!readSaved(last)) { $('#restore-draft').hidden = true; show('#recovery-status', '没有可读取的本地记录。'); return }
    $('#draft-id').value = last
    $('#review-form').requestSubmit()
  } catch { show('#recovery-status', '浏览器存储不可用，无法读取记录。') }
})
async function request(path, token, payload) {
  const options = { headers: { 'X-Demo-Token': token } }
  if (payload !== undefined) {
    options.method = 'POST'
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(payload)
  }
  const response = await fetch(path, options)
  const data = await response.json()
  if (!response.ok) throw new Error(`${response.status}: ${data.error || '请求失败'}`)
  return data
}
function show(selector, value) { $(selector).textContent = typeof value === 'string' ? value : JSON.stringify(value, null, 2) }
function resetReview() { generation++; state.reviewed = null; state.operationId = null; state.draftId = null; $('#approve').disabled = true; $('#revoke').disabled = true; $('#submit').disabled = true; $('#edit-text').disabled = true; $('#update-draft').disabled = true }

// Merely discovering capabilities never calls a model. Offline remains selected.
request('/api/capabilities', 'demo-support').then((capabilities) => {
  if (capabilities.model_enabled === true) $('#model-option').hidden = false
}).catch(() => { /* Offline mode remains available. */ })
document.querySelectorAll('input[name="query-mode"]').forEach((input) => input.addEventListener('change', () => {
  $('#model-warning').hidden = $('input[name="query-mode"]:checked').value !== 'model'
}))
$('#ask-form').addEventListener('submit', async (event) => {
  event.preventDefault()
  const model = $('input[name="query-mode"]:checked').value === 'model'
  $('#ask-button').disabled = true
  show('#answer', model ? '正在请求模型；请等待结果。' : '正在查询。')
  try { show('#answer', await request(model ? '/api/model-ask' : '/api/ask', 'demo-support', { question: $('#question').value })) }
  catch (error) { show('#answer', error.message) }
  finally { $('#ask-button').disabled = false }
})
$('#draft-form').addEventListener('submit', async (event) => {
  event.preventDefault(); resetReview()
  try {
    const draft = await request('/api/drafts', 'demo-support', { text: $('#draft-text').value })
    $('#draft-id').value = draft.draft_id
    show('#draft-result', draft); show('#review-result', '草稿已创建，请先读取。'); show('#submit-result', '请先批准草稿。')
  } catch (error) { show('#draft-result', error.message) }
})
$('#draft-id').addEventListener('input', resetReview)
$('#review-form').addEventListener('submit', async (event) => {
  event.preventDefault(); resetReview()
  const requestGeneration = generation
  try {
    const reviewed = await request('/api/drafts/' + encodeURIComponent($('#draft-id').value.trim()), 'demo-support-reviewer')
    if (generation !== requestGeneration) return
    state.reviewed = reviewed
    show('#review-result', state.reviewed); $('#approve').disabled = false
    $('#edit-text').value = state.reviewed.text; $('#edit-text').disabled = false; $('#update-draft').disabled = false
    const saved = readSaved(reviewed.id)
    if (saved && saved.version === reviewed.version && reviewed.approved_by) {
      state.draftId = reviewed.id; state.operationId = saved.operationId
      $('#approve').disabled = true; $('#submit').disabled = false
      show('#recovery-status', '已找回同一操作 ID；请核对草稿后重试，实际结果以服务端为准。')
    } else if (saved) {
      show('#recovery-status', '草稿版本或批准状态已变化，不能自动恢复旧操作；请核对服务端状态。')
    }
  } catch (error) { if (generation === requestGeneration) show('#review-result', error.message) }
})
$('#edit-form').addEventListener('submit', async (event) => {
  event.preventDefault()
  if (!state.reviewed) return
  const payload = { draft_id: state.reviewed.id, expected_version: state.reviewed.version, text: $('#edit-text').value }
  resetReview()
  const requestGeneration = generation
  try {
    const result = await request('/api/draft-update', 'demo-support', payload)
    if (generation !== requestGeneration) return
    show('#review-result', result); show('#submit-result', '草稿已修改，请重新读取并批准。')
  } catch (error) { if (generation === requestGeneration) show('#review-result', error.message + '；请重新读取草稿。') }
})
$('#approve').addEventListener('click', async () => {
  if (!state.reviewed || $('#approve').disabled) return
  const requestGeneration = generation
  const reviewed = state.reviewed
  $('#approve').disabled = true
  try {
    const result = await request('/api/approve', 'demo-support-reviewer', { draft_id: reviewed.id, reviewed_version: reviewed.version })
    if (generation !== requestGeneration) return
    state.draftId = reviewed.id; state.operationId = crypto.randomUUID(); saveOperation(reviewed, state.operationId); $('#submit').disabled = false; $('#revoke').disabled = false
    show('#review-result', result)
  } catch (error) { if (generation === requestGeneration) { resetReview(); show('#review-result', error.message + '；请重新读取草稿。') } }
})
$('#revoke').addEventListener('click', async () => {
  try {
    const result = await request('/api/revoke', 'demo-support-reviewer', { draft_id: state.draftId })
    resetReview(); show('#review-result', result); show('#submit-result', '批准已撤销，请重新读取并批准。')
  } catch (error) { show('#review-result', error.message) }
})
$('#submit').addEventListener('click', async () => {
  if (!state.draftId || !state.operationId || $('#submit').disabled) return
  const requestGeneration = generation
  const payload = { draft_id: state.draftId, operation_id: state.operationId }
  $('#submit').disabled = true
  try {
    const result = await request('/api/submit', 'demo-support', payload)
    if (generation !== requestGeneration) return
    $('#revoke').disabled = true; show('#submit-result', result)
  } catch (error) {
    if (generation === requestGeneration) show('#submit-result', error.message)
  } finally {
    if (generation === requestGeneration) $('#submit').disabled = false
  }
})
