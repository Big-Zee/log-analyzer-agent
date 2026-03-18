<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import QueryResultTable from '@/components/QueryResultTable.vue'

const store = useChatStore()
const inputText = ref('')
const messagesEnd = ref<HTMLElement | null>(null)

const suggestions = [
  'Show me the last 10 errors',
  'Which components have the most warnings?',
  'Find CRITICAL events from last week',
  'How many unique users triggered errors?',
]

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

function useSuggestion(s: string) {
  inputText.value = s
}
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Messages area -->
    <div class="flex-1 overflow-y-auto px-6 py-8 space-y-6">

      <!-- Empty state -->
      <div v-if="store.messages.length === 0" class="flex flex-col items-center justify-center h-full gap-8 text-center">
        <div>
          <div
            class="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-5"
            style="background: rgba(59,130,246,0.07); border: 1px solid rgba(59,130,246,0.14);"
          >
            <svg class="w-8 h-8 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
              <path stroke-linecap="round" stroke-linejoin="round"
                d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 15.803m10.607 0A7.5 7.5 0 0 1 5.196 15.803" />
            </svg>
          </div>
          <h2 class="text-base font-semibold text-slate-200 mb-2">Query your logs with AI</h2>
          <p class="text-sm text-slate-500 max-w-xs mx-auto">Ask natural-language questions and the AI will query your live SOC data.</p>
        </div>

        <!-- Suggestion chips -->
        <div class="grid grid-cols-2 gap-2 w-full max-w-lg">
          <button
            v-for="s in suggestions"
            :key="s"
            @click="useSuggestion(s)"
            class="text-left text-xs px-4 py-3 rounded-xl transition-all duration-150 text-slate-400
                   hover:text-slate-200"
            style="background: rgba(12,21,37,0.8); border: 1px solid #1a2540;"
            @mouseenter="($event.currentTarget as HTMLElement).style.cssText += 'border-color: rgba(59,130,246,0.35); background: rgba(59,130,246,0.05);'"
            @mouseleave="($event.currentTarget as HTMLElement).style.cssText = 'background: rgba(12,21,37,0.8); border: 1px solid #1a2540;'"
          >
            {{ s }}
          </button>
        </div>
      </div>

      <!-- Messages -->
      <div
        v-for="msg in store.messages"
        :key="msg.id"
        class="flex flex-col"
        :class="msg.role === 'user' ? 'items-end' : 'items-start'"
      >
        <!-- Role label -->
        <span
          class="text-[10px] font-semibold uppercase tracking-widest mb-1.5 px-1"
          :class="msg.role === 'user' ? 'text-blue-400' : 'text-slate-600'"
        >
          {{ msg.role === 'user' ? 'You' : 'Analyst' }}
        </span>

        <!-- Bubble -->
        <div
          class="max-w-[85%] text-sm leading-relaxed whitespace-pre-wrap px-4 py-3"
          :style="msg.role === 'user'
            ? 'background: linear-gradient(135deg, #1d4ed8, #4338ca); color: #eff6ff; border-radius: 18px 18px 4px 18px; box-shadow: 0 4px 15px rgba(59,130,246,0.2);'
            : 'background: rgba(17,30,51,0.85); color: #cbd5e1; border: 1px solid #1a2540; border-radius: 4px 18px 18px 18px;'"
        >
          {{ msg.content }}
        </div>

        <QueryResultTable v-if="msg.table" :table="msg.table" />
      </div>

      <!-- Typing indicator -->
      <div v-if="store.loading" class="flex items-start">
        <div>
          <span class="text-[10px] font-semibold uppercase tracking-widest text-slate-600 block mb-1.5 px-1">Analyst</span>
          <div
            class="px-4 py-3.5"
            style="background: rgba(17,30,51,0.85); border: 1px solid #1a2540; border-radius: 4px 18px 18px 18px;"
          >
            <span class="inline-flex gap-1 items-center">
              <span class="w-1.5 h-1.5 rounded-full animate-bounce [animation-delay:-0.3s]" style="background:#3b82f6" />
              <span class="w-1.5 h-1.5 rounded-full animate-bounce [animation-delay:-0.15s]" style="background:#3b82f6" />
              <span class="w-1.5 h-1.5 rounded-full animate-bounce" style="background:#3b82f6" />
            </span>
          </div>
        </div>
      </div>

      <div ref="messagesEnd" />
    </div>

    <!-- Input bar -->
    <div
      class="flex-shrink-0 px-5 py-4"
      style="border-top: 1px solid #1a2540; background: rgba(5,10,20,0.97);"
    >
      <!-- Error banner -->
      <div
        v-if="store.error"
        class="mb-3 text-xs px-3 py-2 rounded-lg"
        style="color: #f87171; background: rgba(239,68,68,0.07); border: 1px solid rgba(239,68,68,0.18);"
      >
        {{ store.error }}
      </div>

      <form class="flex items-end gap-3" @submit.prevent="handleSend">
        <textarea
          v-model="inputText"
          rows="1"
          placeholder="Ask about your logs…"
          class="flex-1 resize-none text-sm focus:outline-none max-h-36 overflow-y-auto
                 px-4 py-3 rounded-2xl transition-all duration-200
                 placeholder:text-slate-600 text-slate-200
                 focus:ring-2 focus:ring-blue-500/10 focus:border-blue-500/40"
          style="background: rgba(17,30,51,0.9); border: 1px solid #1a2540;"
          @keydown.enter.exact.prevent="handleSend"
        />
        <button
          type="submit"
          :disabled="!inputText.trim() || store.loading"
          class="rounded-full p-2.5 flex-shrink-0 transition-all duration-150
                 disabled:opacity-30 disabled:cursor-not-allowed
                 hover:scale-105 active:scale-95"
          style="background: linear-gradient(135deg, #2563eb, #4338ca); box-shadow: 0 0 16px rgba(59,130,246,0.25);"
          aria-label="Send"
        >
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="white" class="w-5 h-5">
            <path fill-rule="evenodd"
              d="M10 17a.75.75 0 0 1-.75-.75V5.612L5.29 9.77a.75.75 0 0 1-1.08-1.04l5.25-5.5a.75.75 0 0 1 1.08 0l5.25 5.5a.75.75 0 1 1-1.08 1.04L10.75 5.612V16.25A.75.75 0 0 1 10 17Z"
              clip-rule="evenodd" />
          </svg>
        </button>
      </form>
    </div>
  </div>
</template>
