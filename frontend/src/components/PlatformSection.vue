<template>
  <section id="platforms" class="py-20 sm:py-28 border-t shadow-border">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="text-center mb-16">
        <h2 class="section-title">支持 1800+ 视频平台</h2>
        <p class="mt-4 text-lg text-vercel-gray-600 max-w-xl mx-auto">
          基于 yt-dlp 引擎，覆盖全球主流视频网站
        </p>
      </div>
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
        <div v-for="p in platforms" :key="p.name" class="card p-4 flex flex-col items-center justify-center gap-2 hover:shadow-card-full transition-shadow duration-300 min-h-[80px]">
          <span class="text-2xl">{{ p.icon }}</span>
          <span class="text-xs font-medium text-vercel-gray-600">{{ p.name }}</span>
        </div>
      </div>
      <p class="text-center mt-8 text-sm text-vercel-gray-400">
        ...以及 1800+ 其他平台
      </p>
    </div>
  </section>
</template>

<script setup>
const platforms = [
  { name: 'YouTube', icon: '▶️' },
  { name: 'Bilibili', icon: '📺' },
  { name: '抖音', icon: '🎵' },
  { name: 'TikTok', icon: '🎶' },
  { name: 'Twitter/X', icon: '🐦' },
  { name: 'Instagram', icon: '📷' },
  { name: 'Facebook', icon: '👤' },
  { name: 'Vimeo', icon: '🎬' },
  { name: 'Dailymotion', icon: '📹' },
  { name: 'Twitch', icon: '🎮' },
  { name: 'Pinterest', icon: '📌' },
  { name: 'Reddit', icon: '🤖' },
]
</script>
