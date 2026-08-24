import type { AnalyzeRequest, AnalyzeResponse, ApiErrorBody } from '../types/api'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

export class AnalyzeApiError extends Error {
  code?: string
  details?: unknown

  constructor(message: string, code?: string, details?: unknown) {
    super(message)
    this.name = 'AnalyzeApiError'
    this.code = code
    this.details = details
  }
}

export async function analyzeBooleanFunction(request: AnalyzeRequest): Promise<AnalyzeResponse> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
  } catch {
    throw new AnalyzeApiError('Could not reach the backend. Make sure the FastAPI server is running.')
  }

  if (!response.ok) {
    let body: ApiErrorBody = {}
    try {
      body = await response.json()
    } catch {
      // Ignore invalid/non-JSON server errors and use the fallback below.
    }
    const message = body.error?.message || `Analysis failed with HTTP ${response.status}.`
    throw new AnalyzeApiError(message, body.error?.code, body.error?.details ?? body.detail)
  }

  return response.json() as Promise<AnalyzeResponse>
}
