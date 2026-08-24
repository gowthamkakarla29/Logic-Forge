import type { ChangeEvent } from 'react'

type Props = {
  value: string
  onChange: (value: string) => void
}

const examples = ["A'B + AC", 'A(B+C)', "AB + AB'", "(A+B')(C+D)"]

export function ExpressionInput({ value, onChange }: Props) {
  return (
    <div className="input-stack">
      <div className="field-label-row">
        <label className="field-label" htmlFor="expression">Boolean expression</label>
        <span className="field-hint">Single-letter variables A–F</span>
      </div>
      <div className="expression-field-wrap">
        <span className="expression-prefix">F =</span>
        <input
          id="expression"
          className="text-input expression-input"
          value={value}
          onChange={(event: ChangeEvent<HTMLInputElement>) => onChange(event.target.value)}
          placeholder="A'B + AC"
          autoComplete="off"
          spellCheck={false}
        />
      </div>
      <div className="example-row">
        <span>Try an example</span>
        {examples.map((example) => (
          <button key={example} type="button" onClick={() => onChange(example)}>{example}</button>
        ))}
      </div>
      <div className="syntax-box">
        <div><strong>NOT</strong><span>A' &nbsp; ~A &nbsp; !A &nbsp; NOT A</span></div>
        <div><strong>AND</strong><span>AB &nbsp; A&amp;B &nbsp; A AND B</span></div>
        <div><strong>OR</strong><span>A+B &nbsp; A|B &nbsp; A OR B</span></div>
        <div><strong>Grouping</strong><span>Parentheses, e.g. A(B+C)</span></div>
      </div>
    </div>
  )
}
