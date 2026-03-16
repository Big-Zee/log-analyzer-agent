export interface ApiResponse<T = unknown> { data: T; error?: string }
export interface HealthCheckResponse { status: 'ok' | 'error'; timestamp: string }
