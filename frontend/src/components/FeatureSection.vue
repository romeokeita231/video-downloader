<template>
  <section id="features" class="py-20 sm:py-28 border-t shadow-border">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="text-center mb-16">
        <h2 class="section-title">强大功能，极简体验</h2>
        <p class="mt-4 text-lg text-vercel-gray-600 max-w-xl mx-auto">
          专为视频爱好者打造的全能下载工具
        </p>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div v-for="f in features" :key="f.title" class="card p-6 hover:shadow-card-full transition-shadow duration-300">
          <div class="w-10 h-10 rounded-lg bg-vercel-gray-50 flex items-center justify-center mb-4">
            <component :is="f.icon" class="w-5 h-5 text-vercel-black" />
          </div>
          <h3 class="card-title mb-2">{{ f.title }}</h3>
          <p class="text-sm text-vercel-gray-600 leading-relaxed">{{ f.desc }}</p>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { h } from 'vue'

const IconGlobe = {
  render() {
    return h('svg', { fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.5', d: 'M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9' })
    ])
  }
}

const IconZap = {
  render() {
    return h('svg', { fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.5', d: 'M13 10V3L4 14h7v7l9-11h-7z' })
    ])
  }
}

const IconHd = {
  render() {
    return h('svg', { fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.5', d: 'M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z' })
    ])
  }
}

const IconDownload = {
  render() {
    return h('svg', { fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.5', d: 'M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4' })
    ])
  }
}

const IconMobile = {
  render() {
    return h('svg', { fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.5', d: 'M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z' })
    ])
  }
}

const IconAi = {
  render() {
    return h('svg', { fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.5', d: 'M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z' })
    ])
  }
}

const features = [
  { icon: IconGlobe, title: '1800+ 平台支持', desc: '覆盖 YouTube、Bilibili、抖音、TikTok、Twitter/X、Instagram 等主流视频平台，一个工具全搞定。' },
  { icon: IconZap, title: '极速解析', desc: '基于 yt-dlp 引擎，智能缓存机制，视频信息秒级解析，无需漫长等待。' },
  { icon: IconHd, title: '高清画质', desc: '支持 4K / 1080p / 720p 等多种清晰度选择，自动列出所有可用格式和文件大小。' },
  { icon: IconDownload, title: '双模下载', desc: '直链模式不占服务器带宽，代理模式兼容防盗链平台，自动选择最优策略。' },
  { icon: IconMobile, title: '移动端适配', desc: '响应式设计，手机浏览器也能流畅使用，随时随地下载你想要的视频。' },
  { icon: IconAi, title: 'AI 视频总结', desc: '接入 DeepSeek 大模型，自动生成视频摘要、思维导图，支持 AI 智能问答。' },
]
</script>
