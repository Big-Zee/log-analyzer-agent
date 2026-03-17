<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import QueryResultTable from '@/components/QueryResultTable.vue'

const store = useChatStore()
const inputText = ref('')
const messagesEnd = ref<HTMLElement | null>(null)

watch(
  () => store.messages.length,
  async () => {
    await nextTick()
    messagesEnd.value?.scrollIntoView({ behavior: 'smooth' })
  }
)

async function handleSend() {
  const text = inputText.value.trim()
  if (!text || store.loading) return
  inputText.value = ''
  await store.sendMessage(text)
}
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Messages area -->
    <div class="flex-1 overflow-y-auto px-4 py-6 space-y-4">
      <!-- Empty state -->
      <div v-if="store.messages.length === 0" class="flex items-center justify-center h-full text-gray-400 text-sm">
        Send a message to start analyzing logs
      </div>

      <!-- Messages -->
      <div
        v-for="msg in store.messages"
        :key="msg.id"
        class="flex flex-col"
        :class="msg.role === 'user' ? 'items-end' : 'items-start'"
      >
        <div
          class="rounded-2xl px-4 py-2 max-w-[80%] whitespace-pre-wrap text-sm leading-relaxed"
          :class="msg.role === 'user'
            ? 'bg-blue-600 text-white'
            : 'bg-white text-gray-900 shadow-sm border border-gray-100'"
        >
          {{ msg.content }}
        </div>
        <QueryResultTable v-if="msg.table" :table="msg.table" />
      </div>

      <!-- Typing indicator -->
      <div v-if="store.loading" class="flex justify-start">
        <div class="bg-white rounded-2xl px-4 py-3 shadow-sm border border-gray-100">
          <span class="inline-flex gap-1">
            <span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce [animation-delay:-0.3s]" />
            <span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce [animation-delay:-0.15s]" />
            <span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" />
          </span>
        </div>
      </div>

      <div ref="messagesEnd" />
    </div>

    <!-- Input bar -->
    <div class="flex-shrink-0 border-t border-gray-200 bg-white px-4 py-3">
      <div v-if="store.error" class="mb-2 text-xs text-red-600">
        Error: {{ store.error }}
      </div>
      <form class="flex items-end gap-2" @submit.prevent="handleSend">
        <textarea
          v-model="inputText"
          rows="1"
          placeholder="Ask about your logs…"
          class="flex-1 resize-none rounded-xl border border-gray-300 px-4 py-2 text-sm
                 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent
                 max-h-40 overflow-y-auto"
          @keydown.enter.exact.prevent="handleSend"
        />
        <button
          type="submit"
          :disabled="!inputText.trim() || store.loading"
          class="rounded-full bg-blue-600 text-white p-2 flex-shrink-0
                 hover:bg-blue-700 transition-colors
                 disabled:opacity-40 disabled:cursor-not-allowed"
          aria-label="Send"
        >
          <!-- Arrow-up icon -->
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="w-5 h-5">
            <path fill-rule="evenodd"
              d="M10 17a.75.75 0 0 1-.75-.75V5.612L5.29 9.77a.75.75 0 0 1-1.08-1.04l5.25-5.5a.75.75 0 0 1 1.08 0l5.25 5.5a.75.75 0 1 1-1.08 1.04L10.75 5.612V16.25A.75.75 0 0 1 10 17Z"
              clip-rule="evenodd" />
          </svg>
        </button>
      </form>
    </div>
  </div>
</template>
