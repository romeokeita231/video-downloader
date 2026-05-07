<template>
  <section v-if="history.length > 0" id="history" class="py-20 sm:py-28 border-t shadow-border">
    <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between mb-12">
        <div>
          <h2 class="section-title">下载历史</h2>
          <p class="mt-2 text-sm text-vercel-gray-500">最近下载的视频记录</p>
        </div>
        <button @click="handleClear" class="btn-ghost text-sm text-ship-red hover:text-ship-red/80">
          清空记录
        </button>
      </div>

      <div class="space-y-3">
        <div
          v-for="item in history"
          :key="item.id"
          class="card p-4 flex items-center gap-4 hover:shadow-card-full transition-shadow duration-200"
        >
          <div class="w-20 h-12 rounded bg-vercel-gray-100 overflow-hidden shrink-0">
            <img
              v-if="item.thumbnail"
              :src="`/api/thumbnail?url=${encodeURIComponent(item.thumbnail)}`"
              class="w-full h-full object-cover"
              @error="$event.target.style.display='none'"
            />
          </div>

          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-vercel-black truncate">{{ item.title }}</p>
            <div class="flex items-center gap-2 mt-1">
              <span class="text-xs text-vercel-gray-400">{{ item.platform }}</span>
              <span class="text-xs text-vercel-gray-300">·</span>
              <span class="text-xs text-vercel-gray-400">{{ item.format }}</span>
              <span class="text-xs text-vercel-gray-300">·</span>
              <span class="text-xs text-vercel-gray-400">{{ formatTime(item.downloadedAt) }}</span>
            </div>
          </div>

          <div class="flex items-center gap-2 shrink-0">
            <button
              @click="$emit('reparse', item.url)"
              class="btn-ghost text-xs"
              title="重新解析"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            </button>
            <button
              @click="handleRemove(item.id)"
              class="btn-ghost text-xs text-vercel-gray-400 hover:text-ship-red"
              title="删除"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getHistory, removeFromHistory, clearHistory } from '../api/history.js'

const emit = defineEmits(['reparse'])

const history = ref([])

onMounted(() => {
  history.value = getHistory()
})

function handleRemove(id) {
  history.value = removeFromHistory(id)
}

function handleClear() {
  history.value = clearHistory()
}

function formatTime(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  const now = new Date()
  const diff = now - d
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  return d.toLocaleDateString('zh-CN')
}
</script>
