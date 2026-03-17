import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ChatMessage, ChatRequest, ChatResponse } from '@/types'

export const useChatStore = defineStore('chat', () => {
  const messages = ref<ChatMessage[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function sendMessage(content: string) {
    messages.value.push({ id: crypto.randomUUID(), role: 'user', content })
    loading.value = true
    error.value = null

    try {
      const payload: ChatRequest = {
        messages: messages.value.map(m => ({ role: m.role, content: m.content })),
      }
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      const data: ChatResponse = await res.json()
      if (!res.ok) throw new Error(data.error ?? `HTTP ${res.status}`)
      messages.value.push({
        id: crypto.randomUUID(),
        role: 'assistant',
        content: data.message.content,
        table: data.table ?? undefined,
      })
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
    } finally {
      loading.value = false
    }
  }

  function clearChat() {
    messages.value = []
    error.value = null
  }

  return { messages, loading, error, sendMessage, clearChat }
})
