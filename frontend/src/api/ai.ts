import type { AnalyzeResponse, ApiErrorBody } from '../types/api'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

async function postJson<T>(path: string, body: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
  } catch {
    throw new Error('Could not reach the backend AI service.')
  }
  if (!response.ok) {
    let payload: ApiErrorBody = {}
    try { payload = await response.json() } catch { /* ignore */ }
    const nested = typeof payload.detail === 'object' && payload.detail !== null ? payload.detail as { message?: string } : undefined
    throw new Error(payload.error?.message || nested?.message || `AI request failed with HTTP ${response.status}.`)
  }
  return response.json() as Promise<T>
}

export type NaturalLanguageInterpretation = {
  variables: string[]
  expression: string
  explanation: string
  ambiguity_notes: string[]
  assumptions: string[]
  model: string
}

export function interpretNaturalLanguage(question: string) {
  return postJson<NaturalLanguageInterpretation>('/api/interpret', { question })
}

export function askTutor(analysis: AnalyzeResponse, question: string) {
  return postJson<{ answer: string; model: string }>('/api/tutor', { analysis, question })
}
