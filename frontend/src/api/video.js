const API_BASE = '/api'

export async function parseVideo(url) {
  const res = await fetch(`${API_BASE}/parse`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: '解析失败' }))
    throw new Error(err.detail || '解析失败')
  }
  return res.json()
}

export async function getDirectUrl(url, formatId) {
  const res = await fetch(`${API_BASE}/direct-url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, format_id: formatId }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: '获取直链失败' }))
    throw new Error(err.detail || '获取直链失败')
  }
  return res.json()
}

export function getDownloadUrl(url, formatId) {
  return `${API_BASE}/download`
}

export async function downloadViaProxy(url, formatId, mode = 'video_audio') {
  const res = await fetch(`${API_BASE}/download`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, format_id: formatId, mode }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: '下载失败' }))
    throw new Error(err.detail || '下载失败')
  }
  const disposition = res.headers.get('Content-Disposition') || ''
  const match = disposition.match(/filename="?(.+?)"?$/)
  const filename = match ? match[1] : 'video.mp4'
  const blob = await res.blob()
  return { blob, filename }
}
