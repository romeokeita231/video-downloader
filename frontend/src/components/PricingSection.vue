<template>
  <section id="pricing" class="py-20 sm:py-28 bg-vercel-gray-50">
    <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="text-center mb-16">
        <h2 class="section-title">选择适合你的方案</h2>
        <p class="mt-4 text-lg text-vercel-gray-600 max-w-xl mx-auto">
          免费开始，按需升级。解锁全部功能，提升下载体验。
        </p>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-3xl mx-auto">
        <div class="card p-8 flex flex-col group hover:shadow-card-full transition-shadow duration-300">
          <div class="mb-6">
            <h3 class="text-xl font-semibold mb-1">免费版</h3>
            <p class="text-sm text-vercel-gray-500">适合偶尔下载的个人用户</p>
          </div>

          <div class="mb-6">
            <span class="text-5xl font-semibold tracking-display">¥0</span>
            <span class="text-sm text-vercel-gray-400 ml-1">/月</span>
          </div>

          <ul class="space-y-3 mb-8 flex-1">
            <li v-for="item in freeFeatures" :key="item.text" class="flex items-start gap-3 text-sm text-vercel-gray-600">
              <span class="w-5 h-5 rounded-full bg-vercel-gray-100 flex items-center justify-center shrink-0 mt-px">
                <svg class="w-3 h-3 text-vercel-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" /></svg>
              </span>
              <span>
                <span class="font-medium text-vercel-black">{{ item.label }}</span>
                <span v-if="item.sublabel" class="text-vercel-gray-400 ml-1">{{ item.sublabel }}</span>
              </span>
            </li>
          </ul>

          <button class="btn-secondary w-full text-sm py-2.5">
            免费使用
          </button>
        </div>

        <div class="card-full p-8 flex flex-col relative border-vercel-black/10">
          <div class="absolute -top-3.5 left-1/2 -translate-x-1/2">
            <span class="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-vercel-black text-white shadow-lg">
              <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
              最受欢迎
            </span>
          </div>

          <div class="mb-6">
            <h3 class="text-xl font-semibold mb-1">高级版</h3>
            <p class="text-sm text-vercel-gray-500">适合重度用户和内容创作者</p>
          </div>

          <div class="mb-6">
            <span class="text-5xl font-semibold tracking-display">¥0.01</span>
            <span class="text-sm text-vercel-gray-400 ml-1">/月</span>
          </div>

          <ul class="space-y-3 mb-8 flex-1">
            <li v-for="item in proFeatures" :key="item.text" class="flex items-start gap-3 text-sm text-vercel-gray-600">
              <span class="w-5 h-5 rounded-full bg-develop-blue/10 flex items-center justify-center shrink-0 mt-px">
                <svg class="w-3 h-3 text-develop-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" /></svg>
              </span>
              <span>
                <span class="font-medium text-vercel-black">{{ item.label }}</span>
                <span v-if="item.sublabel" class="text-vercel-gray-400 ml-1">{{ item.sublabel }}</span>
              </span>
            </li>
          </ul>

          <button class="btn-primary w-full text-sm py-2.5">
            升级高级版
          </button>

          <p class="text-center text-xs text-vercel-gray-400 mt-3">
            30 天退款保证 · 随时取消
          </p>
        </div>
      </div>

      <div class="mt-12 text-center">
        <p class="text-xs text-vercel-gray-400">
          所有价格均为人民币（CNY）· 含增值税
        </p>
      </div>
    </div>
  </section>
</template>

<script setup>
const freeFeatures = [
  { label: '基础视频解析与下载', sublabel: '' },
  { label: '最高 1080p 画质', sublabel: '' },
  { label: '每月 10 次下载', sublabel: '' },
  { label: '直链下载模式', sublabel: '' },
  { label: '移动端访问', sublabel: '' },
]
const proFeatures = [
  { label: '无限次下载', sublabel: '无限制' },
  { label: '4K 超高清画质', sublabel: '含 HDR' },
  { label: '字幕文件下载', sublabel: 'SRT/VTT/TXT' },
  { label: 'AI 视频总结与问答', sublabel: 'DeepSeek' },
  { label: '批量下载', sublabel: '最多 10 个' },
  { label: '下载历史记录', sublabel: '' },
  { label: '优先下载队列', sublabel: '更快速度' },
  { label: '无广告体验', sublabel: '' },
]
</script>
