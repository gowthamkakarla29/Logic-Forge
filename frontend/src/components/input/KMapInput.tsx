import type { ChangeEvent } from 'react'
import { variableNames } from './shared'
import type { LogicValue } from '../../types/api'

const GRAY: Record<number, string[]> = {
  0: [''],
  1: ['0', '1'],
  2: ['00', '01', '11', '10'],
  3: ['000', '001', '011', '010', '110', '111', '101', '100'],
}

function nextValue(value: LogicValue): LogicValue {
  return value === 0 ? 1 : value === 1 ? 'x' : 0
}

type Props = {
  variableCount: number
  onVariableCountChange: (count: number) => void
  values: LogicValue[]
  onValueChange: (index: number, value: LogicValue) => void
}

export function KMapInput({ variableCount, onVariableCountChange, values, onValueChange }: Props) {
  const variables = variableNames(variableCount)
  const rowVars = variables.slice(0, Math.floor(variableCount / 2))
  const colVars = variables.slice(Math.floor(variableCount / 2))
  const rowCodes = GRAY[rowVars.length]
  const colCodes = GRAY[colVars.length]

  return (
    <div className="input-stack">
      <div className="field-row">
        <div>
          <label className="field-label" htmlFor="kmap-vars">Number of variables</label>
          <select
            id="kmap-vars"
            className="select-input"
            value={variableCount}
            onChange={(event: ChangeEvent<HTMLSelectElement>) => onVariableCountChange(Number(event.target.value))}
          >
            {[2, 3, 4, 5, 6].map((count) => <option key={count} value={count}>{count}</option>)}
          </select>
        </div>
        <p className="help-text compact">Click each cell to cycle <strong>0 → 1 → X</strong>. X is a don't-care.</p>
      </div>

      <div className={`kmap-input-wrap cols-${colCodes.length}`}>
        <div className="kmap-input-axis top">{colVars.join('') || '—'}</div>
        <div className="kmap-input-axis left">{rowVars.join('') || '—'}</div>
        <div className="kmap-input-grid" style={{ gridTemplateColumns: `52px repeat(${colCodes.length}, minmax(${colCodes.length > 4 ? 54 : 74}px, 1fr))` }}>
          <div className="kmap-input-corner" />
          {colCodes.map((code) => <div className="kmap-code" key={`kc-${code}`}>{code || '–'}</div>)}
          {rowCodes.flatMap((rowCode, r) => {
            const items = [<div className="kmap-code" key={`kr-${rowCode}`}>{rowCode || '–'}</div>]
            colCodes.forEach((colCode, c) => {
              const bits = `${rowCode}${colCode}`
              const index = parseInt(bits || '0', 2)
              const value = values[index] ?? 0
              items.push(
                <button
                  type="button"
                  key={`cell-${index}`}
                  className={`kmap-input-cell value-${String(value).toLowerCase()}`}
                  onClick={() => onValueChange(index, nextValue(value))}
                  aria-label={`Minterm ${index}, value ${value}. Click to change.`}
                >
                  <span>m{index}</span><strong>{String(value).toUpperCase()}</strong>
                </button>,
              )
            })
            return items
          })}
        </div>
      </div>
    </div>
  )
}
