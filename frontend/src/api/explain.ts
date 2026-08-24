import type { AnalyzeResponse, ApiErrorBody, ExplainResponse } from '../types/api'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

export class ExplainApiError extends Error {
  code?: string
  details?: unknown

  constructor(message: string, code?: string, details?: unknown) {
    super(message)
    this.name = 'ExplainApiError'
    this.code = code
    this.details = details
  }
}

export async function explainAnalysis(analysis: AnalyzeResponse): Promise<ExplainResponse> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}/api/explain`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ analysis }),
    })
  } catch {
    throw new ExplainApiError('Could not reach the backend for the Gemini explanation.')
  }

  if (!response.ok) {
    let body: ApiErrorBody = {}
    try {
      body = await response.json()
    } catch {
      // Fall through to the generic error below.
    }
    const nested = typeof body.detail === 'object' && body.detail !== null ? body.detail as { code?: string; message?: string } : undefined
    const message = body.error?.message || nested?.message || `Gemini explanation failed with HTTP ${response.status}.`
    throw new ExplainApiError(message, body.error?.code || nested?.code, body.error?.details)
  }

  return response.json() as Promise<ExplainResponse>
}
