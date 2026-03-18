<script setup lang="ts">
import ChatWindow from '@/components/ChatWindow.vue'
</script>

<template>
  <div class="flex flex-col h-screen bg-[#050a14]">
    <!-- Header -->
    <header
      class="flex-shrink-0 flex items-center gap-3 px-6 py-3.5"
      style="background: rgba(12,21,37,0.9); border-bottom: 1px solid #1a2540; backdrop-filter: blur(12px);"
    >
      <!-- Shield icon -->
      <div
        class="flex items-center justify-center w-9 h-9 rounded-xl"
        style="background: rgba(59,130,246,0.1); border: 1px solid rgba(59,130,246,0.18);"
      >
        <svg class="w-5 h-5 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
          <path stroke-linecap="round" stroke-linejoin="round"
            d="M9 12.75 11.25 15 15 9.75m-3-7.036A11.959 11.959 0 0 1 3.598 6 11.99 11.99 0 0 0 3 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285Z" />
        </svg>
      </div>

      <!-- Branding -->
      <div>
        <h1 class="text-sm font-semibold text-slate-100 tracking-wide">SOC Log Analyzer</h1>
        <p class="text-[11px] text-slate-500">AI-powered threat intelligence · Azure SQL</p>
      </div>

      <!-- Live status pill -->
      <div
        class="ml-auto flex items-center gap-2 text-[11px] font-medium px-3 py-1.5 rounded-full"
        style="color: #34d399; background: rgba(52,211,153,0.07); border: 1px solid rgba(52,211,153,0.15);"
      >
        <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
        Live
      </div>
    </header>

    <!-- Chat fills remaining height, centered with max width -->
    <div class="flex-1 overflow-hidden w-full max-w-4xl mx-auto">
      <ChatWindow />
    </div>
  </div>
</template>
