import { Fragment, useState } from 'react'
import { explainAnalysis, ExplainApiError } from '../../api/explain'
import { askTutor } from '../../api/ai'
import type { AnalyzeResponse } from '../../types/api'
import { Icon } from '../ui/Icon'

type Props = {
  analysis: AnalyzeResponse
}

function cleanGeminiText(value: string) {
  return value
    .replace(/\$\$/g, '')
    .replace(/\$/g, '')
    .replace(/\\\(/g, '')
    .replace(/\\\)/g, '')
    .replace(/\\\[/g, '')
    .replace(/\\\]/g, '')
    .replace(/\\cdot/g, '·')
    .replace(/\\land/g, ' AND ')
    .replace(/\\lor/g, ' OR ')
    .replace(/\\neg/g, 'NOT ')
    .replace(/\\text\{([^}]*)\}/g, '$1')
}

function InlineText({ text }: { text: string }) {
  const cleaned = cleanGeminiText(text)
  const parts = cleaned.split(/(\*\*[^*]+\*\*|`[^`]+`)/g)

  async function ask(question: string) {
    if (!question.trim()) return
    setTutorLoading(true)
    setTutorAnswer(null)
    try {
      const result = await askTutor(analysis, question)
      setTutorAnswer(result.answer)
    } catch (caught) {
      setTutorAnswer(caught instanceof Error ? caught.message : 'Tutor response unavailable.')
    } finally {
      setTutorLoading(false)
    }
  }

  return (
    <>
      {parts.map((part, index) => {
        if (part.startsWith('**') && part.endsWith('**')) return <strong key={index}>{part.slice(2, -2)}</strong>
        if (part.startsWith('`') && part.endsWith('`')) return <code key={index}>{part.slice(1, -1)}</code>
        return <Fragment key={index}>{part}</Fragment>
      })}
    </>
  )
}

function FormattedExplanation({ text }: { text: string }) {
  const lines = cleanGeminiText(text).split(/\r?\n/)
  const blocks: JSX.Element[] = []
  let bullets: string[] = []
  let ordered: string[] = []

  const flushBullets = () => {
    if (!bullets.length) return
    const items = bullets
    bullets = []
    blocks.push(<ul key={`ul-${blocks.length}`}>{items.map((item, i) => <li key={i}><InlineText text={item} /></li>)}</ul>)
  }
  const flushOrdered = () => {
    if (!ordered.length) return
    const items = ordered
    ordered = []
    blocks.push(<ol key={`ol-${blocks.length}`}>{items.map((item, i) => <li key={i}><InlineText text={item} /></li>)}</ol>)
  }
  const flushLists = () => { flushBullets(); flushOrdered() }

  lines.forEach((rawLine) => {
    const line = rawLine.trim()
    if (!line) { flushLists(); return }
    const bullet = line.match(/^[-*]\s+(.+)/)
    if (bullet) { flushOrdered(); bullets.push(bullet[1]); return }
    const numbered = line.match(/^\d+[.)]\s+(.+)/)
    if (numbered) { flushBullets(); ordered.push(numbered[1]); return }

    flushLists()
    if (/^###\s+/.test(line)) blocks.push(<h5 key={`h5-${blocks.length}`}><InlineText text={line.replace(/^###\s+/, '')} /></h5>)
    else if (/^##\s+/.test(line)) blocks.push(<h4 key={`h4-${blocks.length}`}><InlineText text={line.replace(/^##\s+/, '')} /></h4>)
    else if (/^#\s+/.test(line)) blocks.push(<h4 key={`h4-${blocks.length}`}><InlineText text={line.replace(/^#\s+/, '')} /></h4>)
    else blocks.push(<p key={`p-${blocks.length}`}><InlineText text={line} /></p>)
  })
  flushLists()

  return <div className="gemini-rich-text">{blocks}</div>
}

export function GeminiExplanation({ analysis }: Props) {
  const [explanation, setExplanation] = useState<string | null>(null)
  const [model, setModel] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [tutorQuestion, setTutorQuestion] = useState('')
  const [tutorAnswer, setTutorAnswer] = useState<string | null>(null)
  const [tutorLoading, setTutorLoading] = useState(false)

  async function requestExplanation() {
    setLoading(true)
    setError(null)
    try {
      const result = await explainAnalysis(analysis)
      setExplanation(result.explanation)
      setModel(result.model)
    } catch (caught) {
      setError(caught instanceof ExplainApiError || caught instanceof Error ? caught.message : 'Gemini explanation is unavailable.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="gemini-card" aria-labelledby="gemini-title">
      <div className="gemini-orb" aria-hidden="true"><span>✦</span></div>
      <div className="gemini-card-content">
        <div className="gemini-heading-row">
          <div>
            <span className="section-eyebrow">Optional AI explanation</span>
            <h3 id="gemini-title">Understand the result with Gemini</h3>
            <p>The Boolean engine already computed and verified the answer. Gemini only explains those verified results in student-friendly language.</p>
          </div>
          <span className="verified-source"><Icon name="shield" /> Verified data only</span>
        </div>

        {!explanation && (
          <div className="gemini-action-row">
            <div className="gemini-facts">
              <span>Uses your verified expression</span>
              <span>Explains NAND & NOR conversion</span>
              <span>Never changes the mathematical result</span>
            </div>
            <button className="gemini-button" type="button" onClick={requestExplanation} disabled={loading}>
              {loading ? <><span className="spinner" /> Asking Gemini…</> : <>✦ Explain with Gemini</>}
            </button>
          </div>
        )}

        {error && (
          <div className="gemini-error">
            <strong>Gemini is unavailable</strong>
            <span>{error}</span>
            <button type="button" onClick={requestExplanation}>Try again</button>
          </div>
        )}

        {explanation && (
          <div className="gemini-response">
            <div className="gemini-response-head">
              <span><i /> Gemini explanation</span>
              {model && <small>{model}</small>}
            </div>
            <FormattedExplanation text={explanation} />
            <button className="secondary-button" type="button" onClick={requestExplanation} disabled={loading}>Regenerate explanation</button>
          </div>
        )}

        <div className="tutor-panel">
          <span className="section-eyebrow">Interactive tutor</span>
          <h4>Ask about the result, not just the question.</h4>
          <div className="tutor-chips">
            {['Why can these K-map cells be grouped?', 'Explain the NAND conversion step by step', 'What changes if I flip one input?', 'Quiz me on this function'].map((q) => (
              <button type="button" key={q} onClick={() => void ask(q)} disabled={tutorLoading}>{q}</button>
            ))}
          </div>
          <div className="tutor-compose">
            <input value={tutorQuestion} onChange={(e) => setTutorQuestion(e.target.value)} placeholder="Ask a specific logic question…" onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); void ask(tutorQuestion) } }} />
            <button className="secondary-button" type="button" onClick={() => void ask(tutorQuestion)} disabled={tutorLoading || !tutorQuestion.trim()}>{tutorLoading ? 'Thinking…' : 'Ask tutor'}</button>
          </div>
          {tutorAnswer && <div className="tutor-answer"><FormattedExplanation text={tutorAnswer} /></div>}
        </div>
      </div>
    </section>
  )
}
