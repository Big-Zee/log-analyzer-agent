export interface ApiResponse<T = unknown> { data: T; error?: string }
export interface HealthCheckResponse { status: 'ok' | 'error'; timestamp: string }

export interface QueryTable {
  columns: string[]
  rows: (string | number | null)[][]
  row_count: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  table?: QueryTable
}

export interface ChatRequest {
  messages: Array<{ role: 'user' | 'assistant'; content: string }>
}

export interface ChatResponse {
  message: { role: 'assistant'; content: string }
  table?: QueryTable
  error?: string
}
