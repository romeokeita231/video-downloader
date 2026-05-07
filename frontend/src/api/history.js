const STORAGE_KEY = 'videodown_history'
const MAX_ITEMS = 50

export function getHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? JSON.parse(raw) : []
  } catch {
    return []
  }
}

export function addToHistory(item) {
  const history = getHistory()
  const existing = history.findIndex(h => h.id === item.id)
  if (existing >= 0) {
    history.splice(existing, 1)
  }
  history.unshift({
    ...item,
    downloadedAt: new Date().toISOString(),
  })
  if (history.length > MAX_ITEMS) {
    history.length = MAX_ITEMS
  }
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history))
  return history
}

export function removeFromHistory(id) {
  const history = getHistory().filter(h => h.id !== id)
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history))
  return history
}

export function clearHistory() {
  localStorage.removeItem(STORAGE_KEY)
  return []
}
