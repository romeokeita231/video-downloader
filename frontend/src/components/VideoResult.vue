<template>
  <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
    <div class="flex flex-col lg:flex-row gap-8">
      <div class="lg:w-[40%]">
        <div class="card p-6 space-y-6">
          <div class="aspect-[16/10] bg-vercel-gray-100 relative max-w-sm mx-auto overflow-hidden rounded-lg">
              <img
                v-if="video.thumbnail"
                :src="`/api/thumbnail?url=${encodeURIComponent(video.thumbnail)}`"
                :alt="video.title"
                class="w-full h-full object-cover"
                @error="thumbnailFailed = true"
              />
              <div v-if="!video.thumbnail || thumbnailFailed" class="absolute inset-0 flex items-center justify-center text-vercel-gray-400">
                <svg class="w-16 h-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </div>
              <div class="absolute bottom-2 right-2 bg-black/70 text-white text-xs px-2 py-0.5 rounded">
                {{ video.duration_string }}
              </div>
          </div>

          <div class="space-y-3">
            <h2 class="text-xl font-semibold leading-snug tracking-card">{{ video.title }}</h2>
            <div class="flex flex-wrap items-center gap-3 text-sm text-vercel-gray-600">
              <span class="pill-badge">{{ video.platform }}</span>
              <span v-if="video.uploader">{{ video.uploader }}</span>
              <span v-if="video.view_count">{{ formatCount(video.view_count) }} 次播放</span>
            </div>
          </div>

          <div class="space-y-3">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-semibold text-vercel-black">选择画质</h3>
              <span class="text-xs text-vercel-gray-500">{{ selectedLabel || '未选择' }}</span>
            </div>
            <div class="grid grid-cols-2 gap-2 max-h-48 overflow-y-auto custom-scrollbar">
              <button
                v-for="fmt in video.formats"
                :key="fmt.format_id"
                @click="selectedFormat = fmt"
                class="text-left px-3 py-2 rounded-md text-xs transition-all duration-150"
                :class="selectedFormat?.format_id === fmt.format_id
                  ? 'border border-vercel-black bg-vercel-gray-50 text-vercel-black font-medium'
                  : 'border border-black/10 hover:bg-vercel-gray-50 text-vercel-gray-600'"
              >
                <div class="font-medium">{{ fmt.height ? fmt.height + 'p' : '音频' }}</div>
                <div class="text-vercel-gray-400">{{ fmt.ext.toUpperCase() }}</div>
              </button>
            </div>
          </div>

          <div class="space-y-2">
            <h3 class="text-sm font-semibold text-vercel-black">下载模式</h3>
            <div class="flex gap-2">
              <button
                v-for="opt in video.modes"
                :key="opt.value"
                @click="downloadMode = opt.value"
                class="flex-1 px-3 py-2 rounded-md text-xs transition-all duration-150 border"
                :class="downloadMode === opt.value
                  ? 'border-vercel-black bg-vercel-gray-50 text-vercel-black font-medium'
                  : 'border-transparent shadow-border text-vercel-gray-600 hover:shadow-card'"
              >
                {{ opt.label }}
              </button>
            </div>
          </div>

          <div class="flex gap-3">
            <button
              @click="handleDownload"
              :disabled="!selectedFormat || downloading"
              class="btn-primary flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <span v-if="downloading" class="flex items-center gap-2">
                <svg class="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="3" stroke-dasharray="32" stroke-linecap="round" class="opacity-30" />
                  <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" stroke-width="3" stroke-linecap="round" />
                </svg>
                下载中
              </span>
              <span v-else class="flex items-center gap-2">
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                </svg>
                下载视频
              </span>
            </button>
          </div>

          <p v-if="downloadError" class="text-sm text-ship-red">{{ downloadError }}</p>
          <p v-if="downloadSuccess" class="text-sm text-develop-blue">下载已开始！如未自动开始，请检查浏览器弹窗设置。</p>
        </div>
      </div>

      <div class="lg:w-[60%]">
        <VideoSummary
          :video-url="videoUrl"
          :video-title="video.title"
        />
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, computed } from 'vue'
import { downloadViaProxy } from '../api/video.js'
import VideoSummary from './VideoSummary.vue'

const props = defineProps({
  video: Object,
  videoUrl: String,
})

const emit = defineEmits(['downloaded'])

const selectedFormat = ref(null)
const downloadMode = ref('video_audio')
const downloading = ref(false)
const downloadError = ref('')
const downloadSuccess = ref(false)
const thumbnailFailed = ref(false)

const selectedLabel = computed(() => {
  if (!selectedFormat.value) return ''
  return `${selectedFormat.value.height ? selectedFormat.value.height + 'p' : '音频'} ${selectedFormat.value.ext.toUpperCase()}`
})

function formatCount(n) {
  if (!n) return '0'
  if (n >= 10000) return (n / 10000).toFixed(1) + '万'
  return n.toLocaleString()
}

async function handleDownload() {
  if (!selectedFormat.value || downloading.value) return
  downloading.value = true
  downloadError.value = ''
  downloadSuccess.value = false

  try {
    const { blob, filename } = await downloadViaProxy(props.videoUrl, selectedFormat.value.format_id, downloadMode.value)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
    downloadSuccess.value = true
    emit('downloaded', selectedLabel.value)
  } catch (e) {
    downloadError.value = e.message || '下载失败'
  } finally {
    downloading.value = false
  }
}
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #ebebeb;
  border-radius: 2px;
}
</style>
