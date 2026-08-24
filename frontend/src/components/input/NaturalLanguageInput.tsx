import { useState } from 'react'
import { interpretNaturalLanguage, type NaturalLanguageInterpretation } from '../../api/ai'

export function NaturalLanguageInput({ onUseExpression }: { onUseExpression: (expression: string) => void }) {
  const [question, setQuestion] = useState('A student is eligible if the fee is paid and the hall ticket is available, unless a disciplinary restriction is active.')
  const [interpretation, setInterpretation] = useState<NaturalLanguageInterpretation | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function interpret() {
    setLoading(true); setError(null)
    try { setInterpretation(await interpretNaturalLanguage(question)) }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not interpret the question.') }
    finally { setLoading(false) }
  }

  return (
    <div className="natural-input">
      <label className="field-label" htmlFor="natural-question">Describe the logic in English</label>
      <textarea id="natural-question" value={question} onChange={(e) => setQuestion(e.target.value)} rows={6} placeholder="Example: Output is 1 when A and B are both high, or when C is low." />
      <div className="natural-actions">
        <button className="secondary-button" type="button" onClick={interpret} disabled={loading || question.trim().length < 3}>
          {loading ? 'Interpreting…' : '✦ Interpret with Gemini'}
        </button>
        <span>Gemini interprets the wording; the deterministic engine still computes and verifies the result.</span>
      </div>
      {error && <div className="inline-error">{error}</div>}
      {interpretation && (
        <div className="interpretation-card">
          <div className="interpretation-head"><span>AI interpretation</span><small>{interpretation.model}</small></div>
          <div className="interpreted-expression"><small>Interpreted Boolean function</small><code>F = {interpretation.expression}</code></div>
          <p>{interpretation.explanation}</p>
          {!!interpretation.assumptions.length && <div className="interpretation-notes"><strong>Assumptions</strong>{interpretation.assumptions.map((x) => <span key={x}>{x}</span>)}</div>}
          {!!interpretation.ambiguity_notes.length && <div className="interpretation-notes warning"><strong>Review these ambiguities</strong>{interpretation.ambiguity_notes.map((x) => <span key={x}>{x}</span>)}</div>}
          <button className="analyze-button compact" type="button" onClick={() => onUseExpression(interpretation.expression)}>Use this interpretation →</button>
        </div>
      )}
    </div>
  )
}
