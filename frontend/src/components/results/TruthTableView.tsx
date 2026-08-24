import type { AnalyzeResponse } from '../../types/api'
import { Icon } from '../ui/Icon'

type Props = { analysis: AnalyzeResponse }

export function TruthTableView({ analysis }: Props) {
  const allRowsMatch = analysis.truth_table.every((row) => row.original === row.simplified)

  return (
    <section className="result-card wide-card truth-card">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Every input combination</span>
          <h2>Truth table</h2>
          <p className="section-description">Original and simplified outputs are shown side by side for every possible assignment.</p>
        </div>
        <div className="heading-actions">
          {allRowsMatch && <span className="pill success-pill"><Icon name="check" /> All rows match</span>}
          <span className="pill">{analysis.truth_table.length} rows</span>
        </div>
      </div>
      <div className="table-shell result-table-shell">
        <table className="truth-table">
          <thead>
            <tr>
              {analysis.variables.map((variable) => <th key={variable}>{variable}</th>)}
              <th>Original F</th>
              <th>Simplified F</th>
            </tr>
          </thead>
          <tbody>
            {analysis.truth_table.map((row, rowIndex) => {
              const matches = row.original === row.simplified
              return (
                <tr key={rowIndex} className={matches ? '' : 'mismatch-row'}>
                  {analysis.variables.map((variable) => <td key={variable}><span className="bit-cell">{row.inputs[variable]}</span></td>)}
                  <td><span className={`output-bit ${row.original ? 'one' : 'zero'}`}>{row.original}</span></td>
                  <td><span className={`output-bit ${row.simplified ? 'one' : 'zero'} ${matches ? 'matched' : 'different'}`}>{row.simplified}</span></td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </section>
  )
}
