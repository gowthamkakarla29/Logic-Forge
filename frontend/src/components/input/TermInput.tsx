import type { ChangeEvent } from 'react'
import { variableNames } from './shared'

type Props = {
  mode: 'minterms' | 'maxterms'
  variableCount: number
  onVariableCountChange: (count: number) => void
  termsText: string
  onTermsChange: (value: string) => void
  dontCaresText: string
  onDontCaresChange: (value: string) => void
}

export function TermInput({ mode, variableCount, onVariableCountChange, termsText, onTermsChange, dontCaresText, onDontCaresChange }: Props) {
  const isMinterm = mode === 'minterms'
  const symbol = isMinterm ? 'Σm' : 'ΠM'
  const names = variableNames(variableCount)
  const max = 2 ** variableCount - 1

  return (
    <div className="input-stack">
      <div className="field-row compact-field-row">
        <div>
          <label className="field-label" htmlFor={`${mode}-vars`}>Number of variables</label>
          <select id={`${mode}-vars`} className="select-input" value={variableCount} onChange={(event: ChangeEvent<HTMLSelectElement>) => onVariableCountChange(Number(event.target.value))}>
            {[2, 3, 4, 5, 6].map((count) => <option key={count} value={count}>{count} variables</option>)}
          </select>
        </div>
        <div className="variables-preview">
          <span>Active variables</span>
          <strong>{names.join(' · ')}</strong>
        </div>
      </div>

      <div className="field-label-row">
        <label className="field-label" htmlFor={`${mode}-terms`}>{isMinterm ? 'Minterm' : 'Maxterm'} indices</label>
        <span className="field-hint">Range 0–{max}</span>
      </div>
      <div className="term-entry">
        <span className="term-symbol">{symbol}(</span>
        <input id={`${mode}-terms`} className="text-input" value={termsText} onChange={(event: ChangeEvent<HTMLInputElement>) => onTermsChange(event.target.value)} placeholder={isMinterm ? '1, 3, 5, 7' : '0, 2, 4, 6'} autoComplete="off" />
        <span className="term-symbol">)</span>
      </div>

      <div className="field-label-row">
        <label className="field-label" htmlFor={`${mode}-dc`}>Don't-care indices</label>
        <span className="field-hint">Optional</span>
      </div>
      <input id={`${mode}-dc`} className="text-input" value={dontCaresText} onChange={(event: ChangeEvent<HTMLInputElement>) => onDontCaresChange(event.target.value)} placeholder="Example: 2, 6" autoComplete="off" />
      <p className="help-text">Separate indices with commas. The backend validates duplicates, overlap, and range.</p>
    </div>
  )
}
