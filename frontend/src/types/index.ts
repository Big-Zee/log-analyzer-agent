export interface ApiResponse<T = unknown> { data: T; error?: string }
export interface HealthCheckResponse { status: 'ok' | 'error'; timestamp: string }

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
}

export interface ChatRequest {
  messages: Array<{ role: 'user' | 'assistant'; content: string }>
}

export interface ChatResponse {
  message: { role: 'assistant'; content: string }
  error?: string
}
