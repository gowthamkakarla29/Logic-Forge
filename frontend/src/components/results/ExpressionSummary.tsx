import { useState } from 'react'
import type { AnalyzeResponse } from '../../types/api'
import { Icon } from '../ui/Icon'

type Props = { analysis: AnalyzeResponse }

function CopyButton({ value }: { value: string }) {
  const [copied, setCopied] = useState(false)

  async function copy() {
    try {
      await navigator.clipboard?.writeText(value)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1400)
    } catch {
      setCopied(false)
    }
  }

  return (
    <button className={`copy-button ${copied ? 'copied' : ''}`} type="button" onClick={copy}>
      <Icon name={copied ? 'check' : 'copy'} />
      {copied ? 'Copied' : 'Copy'}
    </button>
  )
}

export function ExpressionSummary({ analysis }: Props) {
  const rows = [
    ['Original', analysis.original_expression, 'The function exactly as interpreted by the parser.'],
    ['Simplified', analysis.simplified_expression, 'Optimized equivalent expression used for the basic circuit.'],
    ['SOP', analysis.sop, 'Simplified sum-of-products form.'],
    ['POS', analysis.pos, 'Simplified product-of-sums form.'],
  ] as const

  return (
    <section className="result-card wide-card expression-card">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Boolean algebra</span>
          <h2>Expression results</h2>
          <p className="section-description">The engine normalizes the input, minimizes it, and derives both standard forms.</p>
        </div>
        <span className="pill success-pill"><Icon name="check" /> Verified</span>
      </div>
      <div className="expression-grid">
        {rows.map(([label, value, detail], index) => (
          <div className={`expression-row ${index === 1 ? 'featured' : ''}`} key={label}>
            <div className="expression-meta">
              <span className="expression-label">{label}</span>
              <small>{detail}</small>
            </div>
            <code>{value}</code>
            <CopyButton value={value} />
          </div>
        ))}
      </div>
    </section>
  )
}
