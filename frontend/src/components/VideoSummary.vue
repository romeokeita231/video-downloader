<template>
  <div class="card overflow-hidden h-full flex flex-col">
    <div class="flex border-b border-vercel-gray-100">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        @click="activeTab = tab.key"
        :class="[
          'flex items-center gap-2 px-5 py-3.5 text-sm font-medium transition-all relative cursor-pointer',
          activeTab === tab.key
            ? 'text-vercel-black'
            : 'text-vercel-gray-500 hover:text-vercel-black'
        ]"
      >
        <span>{{ tab.icon }}</span>
        <span>{{ tab.label }}</span>
        <div
          v-if="activeTab === tab.key"
          class="absolute bottom-0 left-0 right-0 h-0.5 bg-vercel-black"
        ></div>
      </button>
    </div>

    <div class="p-5 sm:p-6 min-h-[400px] flex-1 overflow-y-auto">
      <div v-if="loading && !summaryText && activeTab === 'summary'" class="flex flex-col items-center justify-center py-16">
        <div class="w-12 h-12 border-4 border-vercel-gray-100 border-t-vercel-black rounded-full animate-spin mb-4"></div>
        <p class="text-vercel-gray-500 text-sm">{{ loadingMessage }}</p>
      </div>

      <div v-show="activeTab === 'summary'">
        <div
          v-if="summaryText"
          class="prose prose-sm max-w-none summary-prose"
          v-html="renderedSummary"
        ></div>
        <div v-if="loading && summaryText" class="mt-2 inline-flex items-center gap-1.5 text-xs text-vercel-gray-400">
          <span class="w-1.5 h-1.5 bg-vercel-black rounded-full animate-pulse"></span>
          AI 正在生成中...
        </div>
      </div>

      <div v-show="activeTab === 'subtitle'">
        <div v-if="subtitleData.segments && subtitleData.segments.length > 0">
          <div class="flex items-center justify-between mb-4">
            <div class="text-sm text-vercel-gray-500">
              共 {{ subtitleData.segments.length }} 条字幕
              <span v-if="subtitleData.language" class="ml-2 pill-badge">
                {{ subtitleData.subtitle_type === 'manual' ? '人工字幕' : '自动字幕' }} · {{ subtitleData.language }}
              </span>
            </div>
            <div class="flex items-center gap-3">
              <div class="relative" ref="subtitleDropdownRef">
                <button
                  @click="showSubtitleDropdown = !showSubtitleDropdown"
                  class="flex items-center gap-1.5 text-xs text-develop-blue hover:underline transition-colors cursor-pointer"
                >
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                  </svg>
                  下载字幕
                  <svg class="w-3 h-3 transition-transform" :class="showSubtitleDropdown ? 'rotate-180' : ''" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                  </svg>
                </button>
                <div
                  v-if="showSubtitleDropdown"
                  class="absolute right-0 top-full mt-1 bg-white rounded-lg shadow-card py-1 z-10 min-w-[120px]"
                >
                  <button
                    v-for="fmt in subtitleFormats"
                    :key="fmt.key"
                    @click="downloadSubtitle(fmt.key)"
                    class="w-full text-left px-3 py-2 text-xs text-vercel-black hover:bg-vercel-gray-50 transition-colors cursor-pointer flex items-center justify-between"
                  >
                    <span>{{ fmt.label }}</span>
                    <span class="text-vercel-gray-400">.{{ fmt.ext }}</span>
                  </button>
                </div>
              </div>
              <button
                @click="subtitleExpanded = !subtitleExpanded"
                class="text-xs text-develop-blue hover:underline transition-colors cursor-pointer"
              >
                {{ subtitleExpanded ? '收起' : '展开全部' }}
              </button>
            </div>
          </div>
          <div
            :class="['space-y-1 overflow-y-auto', subtitleExpanded ? 'max-h-none' : 'max-h-[500px]']"
          >
            <div
              v-for="(seg, idx) in subtitleData.segments"
              :key="idx"
              class="flex gap-3 py-2 px-3 rounded-lg hover:bg-vercel-gray-50 transition-colors group"
            >
              <span class="flex-shrink-0 text-xs text-develop-blue font-mono pt-0.5 min-w-[60px]">
                {{ formatTime(seg.start) }}
              </span>
              <span class="text-sm text-vercel-black leading-relaxed">{{ seg.text }}</span>
            </div>
          </div>
        </div>
        <div v-else-if="!loading" class="flex flex-col items-center justify-center py-16 text-vercel-gray-400">
          <svg class="w-12 h-12 mb-3 opacity-40" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <p class="text-sm">该视频暂无可用字幕</p>
        </div>
        <div v-else class="flex flex-col items-center justify-center py-16">
          <div class="w-10 h-10 border-4 border-vercel-gray-100 border-t-vercel-black rounded-full animate-spin mb-3"></div>
          <p class="text-vercel-gray-400 text-sm">正在提取字幕...</p>
        </div>
      </div>

      <div v-show="activeTab === 'mindmap'">
        <div v-if="mindmapMarkdown" class="relative">
          <div class="flex items-center justify-end gap-2 mb-3">
            <button
              @click="downloadMindmapPng"
              class="flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg text-develop-blue hover:bg-badge-blue-bg transition-colors cursor-pointer"
            >
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              PNG
            </button>
            <button
              @click="downloadMindmapSvg"
              class="flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg text-develop-blue hover:bg-badge-blue-bg transition-colors cursor-pointer"
            >
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              SVG
            </button>
            <button
              @click="toggleFullscreen"
              class="flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg text-develop-blue hover:bg-badge-blue-bg transition-colors cursor-pointer"
              :title="isFullscreen ? '退出全屏' : '全屏展示'"
            >
              <svg v-if="!isFullscreen" class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" />
              </svg>
              <svg v-else class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 9V4.5M9 9H4.5M9 9L3.75 3.75M9 15v4.5M9 15H4.5M9 15l-5.25 5.25M15 9h4.5M15 9V4.5M15 9l5.25-5.25M15 15h4.5M15 15v4.5m0-4.5l5.25 5.25" />
              </svg>
              {{ isFullscreen ? '退出全屏' : '全屏' }}
            </button>
          </div>
          <div
            ref="mindmapContainer"
            class="mindmap-wrapper w-full border border-vercel-gray-100 rounded-xl bg-white overflow-hidden"
            :class="isFullscreen ? 'mindmap-fullscreen' : 'min-h-[500px]'"
          >
            <svg ref="mindmapSvg" class="w-full h-full" :style="isFullscreen ? 'height: 100%' : 'min-height: 500px'"></svg>
            <button
              v-if="isFullscreen"
              @click="toggleFullscreen"
              class="fixed top-4 right-4 z-50 flex items-center gap-1.5 px-4 py-2 rounded-lg bg-white/90 backdrop-blur shadow-card text-sm text-vercel-black hover:bg-white transition-colors cursor-pointer"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
              退出全屏
            </button>
          </div>
        </div>
        <div v-else-if="loading" class="flex flex-col items-center justify-center py-16">
          <div class="w-10 h-10 border-4 border-vercel-gray-100 border-t-vercel-black rounded-full animate-spin mb-3"></div>
          <p class="text-vercel-gray-400 text-sm">正在生成思维导图...</p>
        </div>
        <div v-else class="flex flex-col items-center justify-center py-16 text-vercel-gray-400">
          <svg class="w-12 h-12 mb-3 opacity-40" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6z" />
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6z" />
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2z" />
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
          </svg>
          <p class="text-sm">请先生成总结以查看思维导图</p>
        </div>
      </div>

      <div v-show="activeTab === 'qa'">
        <div class="space-y-4">
          <div
            ref="chatContainer"
            class="space-y-4 max-h-[400px] overflow-y-auto pr-1"
          >
            <div v-if="chatMessages.length === 0" class="flex flex-col items-center justify-center py-12 text-vercel-gray-400">
              <svg class="w-12 h-12 mb-3 opacity-40" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
              </svg>
              <p class="text-sm mb-1">向 AI 提问关于这个视频的任何问题</p>
              <p class="text-xs">例如："这个视频的核心观点是什么？"</p>
            </div>
            <div
              v-for="(msg, idx) in chatMessages"
              :key="idx"
              :class="[
                'flex',
                msg.role === 'user' ? 'justify-end' : 'justify-start'
              ]"
            >
              <div
                :class="[
                  'max-w-[80%] px-4 py-2.5 rounded-2xl text-sm leading-relaxed',
                  msg.role === 'user'
                    ? 'bg-vercel-black text-white rounded-br-md'
                    : 'bg-vercel-gray-50 text-vercel-black rounded-bl-md shadow-border'
                ]"
              >
                <div v-if="msg.role === 'assistant'" class="chat-prose prose prose-sm max-w-none" v-html="renderMarkdown(msg.content)"></div>
                <span v-else>{{ msg.content }}</span>
                <span
                  v-if="msg.role === 'assistant' && msg.loading"
                  class="inline-block w-1.5 h-4 bg-vercel-gray-400 rounded-sm animate-pulse ml-0.5 align-text-bottom"
                ></span>
              </div>
            </div>
          </div>

          <div class="flex gap-2 pt-3 border-t border-vercel-gray-100">
            <input
              v-model="chatInput"
              @keydown.enter.prevent="sendQuestion"
              type="text"
              placeholder="输入你的问题..."
              class="flex-1 h-11 px-4 rounded-xl border border-vercel-gray-100 bg-white text-sm text-vercel-black placeholder:text-vercel-gray-400 focus:outline-none focus:ring-2 focus:ring-vercel-black/20 focus:border-vercel-black transition-all"
              :disabled="chatLoading"
            />
            <button
              @click="sendQuestion"
              :disabled="!chatInput.trim() || chatLoading"
              class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer flex items-center gap-1.5"
            >
              <svg v-if="chatLoading" class="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
              发送
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { marked } from 'marked'
import { Transformer } from 'markmap-lib'
import { Markmap } from 'markmap-view'
import { summarizeVideo, chatWithVideo } from '../api/summarize.js'

const props = defineProps({
  videoUrl: { type: String, required: true },
  videoTitle: { type: String, default: '' },
})
const emit = defineEmits(['loading-change'])

const tabs = [
  { key: 'summary', label: '总结摘要', icon: '📝' },
  { key: 'subtitle', label: '字幕文本', icon: '📄' },
  { key: 'mindmap', label: '思维导图', icon: '🧠' },
  { key: 'qa', label: 'AI 问答', icon: '💬' },
]

const activeTab = ref('summary')
const loading = ref(false)
const loadingMessage = ref('正在提取视频字幕...')

const summaryText = ref('')
const subtitleData = ref({ segments: [], has_subtitle: false })
const subtitleExpanded = ref(false)
const mindmapMarkdown = ref('')
const mindmapSvg = ref(null)
const mindmapContainer = ref(null)
let markmapInstance = null

const chatMessages = ref([])
const chatInput = ref('')
const chatLoading = ref(false)
const chatContainer = ref(null)

const renderedSummary = ref('')

const isFullscreen = ref(false)

const showSubtitleDropdown = ref(false)
const subtitleDropdownRef = ref(null)
const subtitleFormats = [
  { key: 'srt', label: 'SRT 字幕', ext: 'srt' },
  { key: 'vtt', label: 'VTT 字幕', ext: 'vtt' },
  { key: 'txt', label: '纯文本', ext: 'txt' },
]

marked.use({
  breaks: true,
  gfm: true,
})

watch(loading, (val) => {
  emit('loading-change', val)
})

watch(summaryText, (val) => {
  renderedSummary.value = renderMarkdown(val)
})

watch(mindmapMarkdown, async (val) => {
  if (val) {
    await nextTick()
    renderMindmap(val)
  }
})

function renderMarkdown(text) {
  if (!text) return ''
  return marked.parse(text)
}

function renderMindmap(md) {
  if (!mindmapSvg.value) return
  try {
    mindmapSvg.value.innerHTML = ''
    const transformer = new Transformer()
    const { root } = transformer.transform(md)
    markmapInstance = Markmap.create(mindmapSvg.value, { autoFit: true }, root)
  } catch (e) {
    console.warn('思维导图渲染失败:', e)
  }
}

function formatTime(seconds) {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  return `${m}:${String(s).padStart(2, '0')}`
}

function toggleFullscreen() {
  if (!mindmapContainer.value) return

  if (!isFullscreen.value) {
    if (mindmapContainer.value.requestFullscreen) {
      mindmapContainer.value.requestFullscreen()
    } else if (mindmapContainer.value.webkitRequestFullscreen) {
      mindmapContainer.value.webkitRequestFullscreen()
    }
  } else {
    if (document.exitFullscreen) {
      document.exitFullscreen()
    } else if (document.webkitExitFullscreen) {
      document.webkitExitFullscreen()
    }
  }
}

function onFullscreenChange() {
  isFullscreen.value = !!document.fullscreenElement
  nextTick(() => {
    if (markmapInstance) {
      markmapInstance.fit()
    }
  })
}

function buildExportableSvg() {
  if (!mindmapSvg.value) return null

  const cloned = mindmapSvg.value.cloneNode(true)

  cloned.querySelectorAll('[transform]').forEach(el => {
    const t = el.getAttribute('transform')
    if (t && t.includes('NaN')) {
      el.setAttribute('transform', 'translate(0,0) scale(1)')
    }
  })

  cloned.querySelectorAll('foreignObject').forEach(fo => {
    const textContent = fo.textContent?.trim() || ''
    if (!textContent) { fo.remove(); return }

    const x = parseFloat(fo.getAttribute('x')) || 0
    const y = parseFloat(fo.getAttribute('y')) || 0
    const h = parseFloat(fo.getAttribute('height')) || 20

    const textEl = document.createElementNS('http://www.w3.org/2000/svg', 'text')
    textEl.setAttribute('x', String(x + 4))
    textEl.setAttribute('y', String(y + h / 2 + 5))
    textEl.setAttribute('font-size', '14')
    textEl.setAttribute('font-family', 'Geist, Arial, sans-serif')
    textEl.setAttribute('fill', '#171717')
    textEl.textContent = textContent
    fo.replaceWith(textEl)
  })

  const tmpDiv = document.createElement('div')
  tmpDiv.style.position = 'absolute'
  tmpDiv.style.left = '-9999px'
  tmpDiv.style.visibility = 'hidden'
  document.body.appendChild(tmpDiv)
  tmpDiv.appendChild(cloned)

  let bbox
  try { bbox = cloned.getBBox() } catch { bbox = { x: 0, y: 0, width: 800, height: 600 } }
  document.body.removeChild(tmpDiv)

  const pad = 40
  const x = Math.floor(bbox.x) - pad
  const y = Math.floor(bbox.y) - pad
  const w = Math.ceil(bbox.width + bbox.x - x) + pad * 2
  const h = Math.ceil(bbox.height + bbox.y - y) + pad * 2

  cloned.removeAttribute('style')
  cloned.setAttribute('viewBox', `${x} ${y} ${w} ${h}`)
  const scale = Math.max(4, Math.ceil(3840 / Math.max(w, h)))
  cloned.setAttribute('width', String(w * scale))
  cloned.setAttribute('height', String(h * scale))

  return cloned
}

async function downloadMindmapPng() {
  const svg = buildExportableSvg()
  if (!svg) return

  const svgData = new XMLSerializer().serializeToString(svg)
  const blob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' })

  const w = parseInt(svg.getAttribute('width'))
  const h = parseInt(svg.getAttribute('height'))

  try {
    const bitmap = await createImageBitmap(blob, { resizeWidth: w, resizeHeight: h, resizeQuality: 'high' })
    const canvas = document.createElement('canvas')
    canvas.width = bitmap.width
    canvas.height = bitmap.height
    const ctx = canvas.getContext('2d')
    ctx.fillStyle = '#ffffff'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.drawImage(bitmap, 0, 0)
    bitmap.close()
    canvas.toBlob((pngBlob) => {
      const a = document.createElement('a')
      a.href = URL.createObjectURL(pngBlob)
      a.download = `${props.videoTitle || 'mindmap'}.png`
      a.click()
    }, 'image/png')
  } catch {
    const img = new Image()
    img.onload = () => {
      const canvas = document.createElement('canvas')
      canvas.width = img.naturalWidth
      canvas.height = img.naturalHeight
      const ctx = canvas.getContext('2d')
      ctx.fillStyle = '#ffffff'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.drawImage(img, 0, 0)
      canvas.toBlob((pngBlob) => {
        const a = document.createElement('a')
        a.href = URL.createObjectURL(pngBlob)
        a.download = `${props.videoTitle || 'mindmap'}.png`
        a.click()
      }, 'image/png')
    }
    img.src = URL.createObjectURL(blob)
  }
}

function downloadMindmapSvg() {
  const svg = buildExportableSvg()
  if (!svg) return

  const svgData = new XMLSerializer().serializeToString(svg)
  const blob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${props.videoTitle || 'mindmap'}.svg`
  a.click()
}

function downloadSubtitle(format) {
  const segments = subtitleData.value.segments || []
  if (!segments.length) return

  let content = ''
  if (format === 'srt') {
    content = segments.map((seg, i) => {
      const start = _secondsToSrt(seg.start)
      const end = _secondsToSrt(seg.end)
      return `${i + 1}\n${start} --> ${end}\n${seg.text}\n`
    }).join('\n')
  } else if (format === 'vtt') {
    content = 'WEBVTT\n\n' + segments.map((seg) => {
      const start = _secondsToVtt(seg.start)
      const end = _secondsToVtt(seg.end)
      return `${start} --> ${end}\n${seg.text}\n`
    }).join('\n')
  } else {
    content = segments.map((seg) => seg.text).join('\n')
  }

  const ext = format === 'txt' ? 'txt' : format
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${props.videoTitle || 'subtitle'}.${ext}`
  a.click()
  showSubtitleDropdown.value = false
}

function _secondsToSrt(sec) {
  const h = Math.floor(sec / 3600)
  const m = Math.floor((sec % 3600) / 60)
  const s = Math.floor(sec % 60)
  const ms = Math.floor((sec % 1) * 1000)
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(ms).padStart(3, '0')}`
}

function _secondsToVtt(sec) {
  const h = Math.floor(sec / 3600)
  const m = Math.floor((sec % 3600) / 60)
  const s = Math.floor(sec % 60)
  const ms = Math.floor((sec % 1) * 1000)
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}.${String(ms).padStart(3, '0')}`
}

async function sendQuestion() {
  if (!chatInput.value.trim() || chatLoading.value) return

  const question = chatInput.value.trim()
  chatInput.value = ''
  chatLoading.value = true

  chatMessages.value.push({ role: 'user', content: question })
  chatMessages.value.push({ role: 'assistant', content: '', loading: true })

  try {
    await chatWithVideo(
      props.videoUrl,
      question,
      subtitleData.value.full_text || '',
      {
        answer: (data) => {
          const last = chatMessages.value[chatMessages.value.length - 1]
          try {
            last.content += JSON.parse(data)
          } catch {
            last.content += data
          }
        },
        done: () => {
          const last = chatMessages.value[chatMessages.value.length - 1]
          last.loading = false
          chatLoading.value = false
        },
        error: (data) => {
          const last = chatMessages.value[chatMessages.value.length - 1]
          try {
            const err = JSON.parse(data)
            last.content = err.message || '回答失败'
          } catch {
            last.content = '回答失败'
          }
          last.loading = false
          chatLoading.value = false
        },
      }
    )
  } catch (e) {
    const last = chatMessages.value[chatMessages.value.length - 1]
    last.content = e.message || '请求失败'
    last.loading = false
    chatLoading.value = false
  }
}

function startSummarize() {
  loading.value = true
  loadingMessage.value = '正在提取视频字幕...'
  summaryText.value = ''
  subtitleData.value = { segments: [], has_subtitle: false }
  mindmapMarkdown.value = ''

  summarizeVideo(props.videoUrl, 'zh', {
    subtitle: (data) => {
      try {
        subtitleData.value = JSON.parse(data)
        loadingMessage.value = '正在 AI 生成总结...'
      } catch (e) {
        console.warn('解析字幕数据失败:', e)
      }
    },
    summary: (data) => {
      try {
        summaryText.value += JSON.parse(data)
      } catch {
        summaryText.value += data
      }
    },
    mindmap: (data) => {
      try {
        const parsed = JSON.parse(data)
        mindmapMarkdown.value = parsed.markdown || ''
      } catch (e) {
        console.warn('解析思维导图数据失败:', e)
      }
    },
    done: () => {
      loading.value = false
    },
    error: (data) => {
      loading.value = false
      try {
        const err = JSON.parse(data)
        summaryText.value = `> ${err.message || '总结失败，请稍后重试'}`
      } catch {
        summaryText.value = '> 总结失败，请稍后重试'
      }
    },
  }).catch((e) => {
    loading.value = false
    summaryText.value = `> ${e.message || '请求失败'}`
  })
}

function handleClickOutside(e) {
  if (subtitleDropdownRef.value && !subtitleDropdownRef.value.contains(e.target)) {
    showSubtitleDropdown.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  document.addEventListener('fullscreenchange', onFullscreenChange)
  document.addEventListener('webkitfullscreenchange', onFullscreenChange)
  startSummarize()
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
  document.removeEventListener('fullscreenchange', onFullscreenChange)
  document.removeEventListener('webkitfullscreenchange', onFullscreenChange)
})
</script>

<style scoped>
.summary-prose :deep(h2) {
  font-size: 1.125rem;
  font-weight: 600;
  margin-top: 1.5rem;
  margin-bottom: 0.5rem;
  color: #171717;
  letter-spacing: -0.02em;
}
.summary-prose :deep(h3) {
  font-size: 1rem;
  font-weight: 600;
  margin-top: 1rem;
  margin-bottom: 0.25rem;
  color: #171717;
}
.summary-prose :deep(p) {
  color: #4d4d4d;
  line-height: 1.7;
  margin-bottom: 0.5rem;
}
.summary-prose :deep(ul), .summary-prose :deep(ol) {
  padding-left: 1.25rem;
  margin-bottom: 0.5rem;
}
.summary-prose :deep(li) {
  color: #4d4d4d;
  line-height: 1.7;
}
.summary-prose :deep(strong) {
  color: #171717;
}
.summary-prose :deep(hr) {
  margin: 1rem 0;
  border-color: #ebebeb;
}

.chat-prose :deep(p) {
  margin: 0;
}
.chat-prose :deep(ul), .chat-prose :deep(ol) {
  padding-left: 1.25rem;
  margin: 0.25rem 0;
}
.chat-prose :deep(code) {
  font-size: 0.8em;
  background: rgba(0,0,0,0.06);
  padding: 0.1em 0.3em;
  border-radius: 3px;
}

.mindmap-fullscreen {
  position: fixed;
  inset: 0;
  z-index: 40;
  background: white;
  border-radius: 0;
  border: none;
}
</style>
