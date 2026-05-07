<template>
  <section class="relative pt-20 pb-16 sm:pt-28 sm:pb-24 transition-all duration-500" :class="{ 'pt-8 pb-8': compact }">
    <div class="absolute inset-0 bg-gradient-to-b from-blue-50/40 via-transparent to-transparent pointer-events-none" />
    <div class="relative max-w-3xl mx-auto px-4 sm:px-6 text-center">
      <transition name="fade">
        <div v-if="!compact" class="space-y-6">
          <div class="inline-flex">
            <span class="pill-badge">支持 1800+ 平台</span>
          </div>
          <h1 class="text-[42px] sm:text-[56px] font-semibold leading-[1.05] tracking-display">
            下载任何视频，<br />从未如此简单
          </h1>
          <p class="text-lg sm:text-xl text-vercel-gray-600 max-w-xl mx-auto leading-relaxed">
            粘贴链接，选择画质，一键下载。支持 YouTube、Bilibili、抖音、TikTok 等 1800+ 平台。
          </p>
        </div>
      </transition>

      <div class="mt-8" :class="{ 'mt-0': compact }">
        <div class="flex items-center gap-2 p-1.5 bg-white rounded-lg shadow-card-full">
          <input
            ref="inputRef"
            v-model="url"
            type="text"
            placeholder="粘贴视频链接，按 Enter 解析..."
            class="flex-1 bg-transparent text-[15px] px-3 py-2.5 outline-none placeholder:text-vercel-gray-400 text-vercel-black"
            :disabled="loading"
            @keydown.enter="handleSubmit"
          />
          <button
            @click="handleSubmit"
            :disabled="loading || !url.trim()"
            class="btn-primary text-sm px-5 py-2.5 rounded-md shrink-0 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span v-if="loading" class="flex items-center gap-2">
              <svg class="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="3" stroke-dasharray="32" stroke-linecap="round" class="opacity-30" />
                <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" stroke-width="3" stroke-linecap="round" />
              </svg>
              解析中
            </span>
            <span v-else>解析</span>
          </button>
        </div>
        <p v-if="error" class="mt-3 text-sm text-ship-red text-left pl-2">{{ error }}</p>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, nextTick } from 'vue'

const props = defineProps({
  loading: Boolean,
  compact: Boolean,
})

const emit = defineEmits(['parse'])

const url = ref('')
const error = ref('')
const inputRef = ref(null)

function handleSubmit() {
  error.value = ''
  let trimmed = url.value.trim()
  if (!trimmed) return

  if (!/^https?:\/\//i.test(trimmed)) {
    trimmed = 'https://' + trimmed
  }

  trimmed = trimmed.replace(/^(https?:\/\/)bilibili\.com/i, '$1www.bilibili.com')

  emit('parse', trimmed)
}

function setError(msg) {
  error.value = msg
}

function focus() {
  nextTick(() => inputRef.value?.focus())
}

defineExpose({ setError, focus })
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
