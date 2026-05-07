<template>
  <header class="sticky top-0 z-50 bg-white/80 backdrop-blur-md shadow-border">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-14">
        <div class="flex items-center gap-2">
          <svg class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="#171717" stroke-width="1.5">
            <path d="M21 7.5L12 2.25L3 7.5M21 7.5L12 12.75M21 7.5V16.5L12 21.75M3 7.5L12 12.75M3 7.5V16.5L12 21.75M12 12.75V21.75" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span class="text-base font-semibold tracking-tight">VideoDown</span>
        </div>
        <nav class="hidden md:flex items-center gap-6">
          <a href="#features" class="text-sm font-medium text-vercel-gray-600 hover:text-vercel-black transition-colors">功能</a>
          <a href="#pricing" class="text-sm font-medium text-vercel-gray-600 hover:text-vercel-black transition-colors">套餐</a>
          <a href="#platforms" class="text-sm font-medium text-vercel-gray-600 hover:text-vercel-black transition-colors">支持平台</a>
        </nav>
        <div class="flex items-center gap-3">
          <button class="btn-ghost text-sm hidden sm:inline-flex">登录</button>
          <button class="btn-primary text-sm">免费使用</button>
        </div>
      </div>
    </div>
  </header>
</template>
