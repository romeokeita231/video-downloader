<template>
  <div class="min-h-screen bg-white">
    <AppHeader />
    <HeroSection
      ref="heroRef"
      :loading="parsing"
      :compact="!!videoData"
      @parse="handleParse"
    />
    <VideoResult
      v-if="videoData"
      :video="videoData"
      :video-url="currentUrl"
      @downloaded="handleDownloaded"
    />
    <FeatureSection />
    <PricingSection />
    <PlatformSection />
    <HistorySection
      @reparse="handleParse"
    />
    <AppFooter />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import AppHeader from './components/AppHeader.vue'
import HeroSection from './components/HeroSection.vue'
import VideoResult from './components/VideoResult.vue'
import FeatureSection from './components/FeatureSection.vue'
import PricingSection from './components/PricingSection.vue'
import PlatformSection from './components/PlatformSection.vue'
import HistorySection from './components/HistorySection.vue'
import AppFooter from './components/AppFooter.vue'
import { parseVideo } from './api/video.js'
import { addToHistory } from './api/history.js'

const heroRef = ref(null)
const parsing = ref(false)
const videoData = ref(null)
const currentUrl = ref('')

async function handleParse(url) {
  parsing.value = true
  videoData.value = null
  currentUrl.value = url

  try {
    const res = await parseVideo(url)
    if (res.success) {
      videoData.value = res.data
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  } catch (e) {
    heroRef.value?.setError(e.message || '解析失败，请检查链接是否正确')
  } finally {
    parsing.value = false
  }
}

function handleDownloaded(formatLabel) {
  if (!videoData.value) return
  addToHistory({
    id: videoData.value.id,
    title: videoData.value.title,
    thumbnail: videoData.value.thumbnail,
    platform: videoData.value.platform,
    format: formatLabel,
    url: currentUrl.value,
  })
}
</script>
