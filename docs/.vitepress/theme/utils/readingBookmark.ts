/** A single explicitly chosen page, stored only in the current browser. */
export interface ReadingBookmark { path: string; title: string }
const key = 'zaoyujian-reading-bookmark'

function valid(value: unknown): value is ReadingBookmark {
  if (!value || typeof value !== 'object') return false
  const item = value as Record<string, unknown>
  return typeof item.path === 'string' && /^\/(?!\/)[a-zA-Z0-9_/-]+$/.test(item.path) &&
    typeof item.title === 'string' && item.title.trim().length > 0 && item.title.length <= 200
}

export function readBookmark(): ReadingBookmark | null {
  try {
    const raw = localStorage.getItem(key)
    if (!raw) return null
    const item: unknown = JSON.parse(raw)
    return valid(item) ? item : null
  } catch { return null }
}

export function saveBookmark(item: ReadingBookmark): boolean {
  if (!valid(item)) return false
  try { localStorage.setItem(key, JSON.stringify(item)); return true } catch { return false }
}

export function clearBookmark(): boolean {
  try { localStorage.removeItem(key); return true } catch { return false }
}
