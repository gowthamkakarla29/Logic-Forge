import type { ChangeEvent } from 'react'
import { variableNames } from './shared'
import type { LogicValue } from '../../types/api'

type Props = {
  variableCount: number
  onVariableCountChange: (count: number) => void
  outputs: LogicValue[]
  onOutputChange: (rowIndex: number, output: LogicValue) => void
}

function bitsFor(index: number, count: number): number[] {
  return Array.from({ length: count }, (_, bit) => (index >> (count - bit - 1)) & 1)
}

export function TruthTableInput({ variableCount, onVariableCountChange, outputs, onOutputChange }: Props) {
  const vars = variableNames(variableCount)

  return (
    <div className="input-stack">
      <div className="field-row">
        <div>
          <label className="field-label" htmlFor="truth-vars">Number of variables</label>
          <select
            id="truth-vars"
            className="select-input"
            value={variableCount}
            onChange={(event: ChangeEvent<HTMLSelectElement>) => onVariableCountChange(Number(event.target.value))}
          >
            {[2, 3, 4, 5, 6].map((count) => <option key={count} value={count}>{count}</option>)}
          </select>
        </div>
        <p className="help-text compact">Set F to 0, 1, or X for every input combination. X means don't-care.</p>
      </div>

      <div className="table-shell truth-input-table-shell">
        <table className="truth-table input-truth-table">
          <thead>
            <tr>{vars.map((variable) => <th key={variable}>{variable}</th>)}<th>F</th></tr>
          </thead>
          <tbody>
            {outputs.map((output, index) => {
              const bits = bitsFor(index, variableCount)
              return (
                <tr key={`${variableCount}-${index}`}>
                  {bits.map((bit, bitIndex) => <td key={bitIndex}>{bit}</td>)}
                  <td>
                    <button
                      className={`binary-toggle ${output === 1 ? 'is-one' : output === 'x' ? 'is-x' : ''}`}
                      type="button"
                      onClick={() => onOutputChange(index, output === 0 ? 1 : output === 1 ? 'x' : 0)}
                      aria-label={`Row ${index + 1} output ${String(output).toUpperCase()}. Click to cycle 0, 1, X`}
                    >
                      {String(output).toUpperCase()}
                    </button>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
