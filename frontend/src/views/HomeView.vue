<script setup lang="ts">
import ChatWindow from '@/components/ChatWindow.vue'
</script>

<template>
  <div class="flex flex-col h-screen bg-gray-50">
    <!-- Branding header -->
    <header class="flex-shrink-0 border-b border-gray-200 bg-white px-6 py-3">
      <h1 class="text-lg font-semibold text-gray-900">log-analyzer-agent</h1>
      <p class="text-xs text-gray-500">AI-powered log analysis platform</p>
    </header>

    <!-- Chat fills remaining height, centered, max width -->
    <div class="flex-1 overflow-hidden w-full max-w-3xl mx-auto">
      <ChatWindow />
    </div>
  </div>
</template>
