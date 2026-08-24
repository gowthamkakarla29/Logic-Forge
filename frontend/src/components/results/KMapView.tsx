import type { AnalyzeResponse } from '../../types/api'

const GROUP_CLASSES = ['kg-a','kg-b','kg-c','kg-d','kg-e','kg-f','kg-g','kg-h']

export function KMapView({ analysis }: { analysis: AnalyzeResponse }) {
  const map = analysis.kmap
  if (!map) {
    return <section className="result-card kmap-card"><div className="section-heading"><span className="step-number">KM</span><div><h2>Karnaugh map</h2><p>K-map visualization is available for 1–6 variables.</p></div></div></section>
  }

  const groupByCell = new Map<number, number[]>()
  map.groups.forEach((group, gi) => group.cells.forEach((cell) => groupByCell.set(cell.index, [...(groupByCell.get(cell.index) || []), gi])))

  return (
    <section className="result-card kmap-card">
      <div className="section-heading"><span className="step-number">KM</span><div><h2>Karnaugh map simplification</h2><p>Gray-code layout. Ones are mapped visually, X cells are don't-cares, and colored outlines show the implicant groups used for minimization.</p></div></div>
      <div className="kmap-layout">
        <div className={`kmap-panel cols-${map.column_codes.length}`}>
          <div className="kmap-axis top-axis">{map.column_variables.join('') || '—'}</div>
          <div className="kmap-axis left-axis">{map.row_variables.join('') || '—'}</div>
          <div className="kmap-grid" style={{ gridTemplateColumns: `52px repeat(${map.column_codes.length}, minmax(${map.column_codes.length > 4 ? 52 : 72}px, 1fr))` }}>
            <div className="kmap-corner" />
            {map.column_codes.map((code) => <div className="kmap-code col-code" key={`c-${code}`}>{code || '–'}</div>)}
            {map.row_codes.flatMap((rowCode, r) => {
              const cells = [<div className="kmap-code row-code" key={`r-${rowCode}`}>{rowCode || '–'}</div>]
              map.column_codes.forEach((_, c) => {
                const cell = map.cells.find((x) => x.row === r && x.col === c)!
                const groups = groupByCell.get(cell.index) || []
                const printable = String(cell.value).toUpperCase()
                cells.push(
                  <div className={`kmap-cell value-${String(cell.value).toLowerCase()} ${groups.length ? 'is-grouped' : ''}`} key={cell.index}>
                    <span className="minterm-index">m{cell.index}</span>
                    <strong>{printable}</strong>
                    {cell.value === 1 && <span className="mapped-one">mapped 1</span>}
                    <div className="group-rings">{groups.map((g) => <i key={g} className={GROUP_CLASSES[g % GROUP_CLASSES.length]} />)}</div>
                  </div>,
                )
              })
              return cells
            })}
          </div>
        </div>
        <div className="kmap-derivation">
          <span className="section-eyebrow">Groups → terms</span>
          {map.groups.length ? map.groups.map((group, gi) => (
            <div className="kmap-group-row" key={group.id}><i className={GROUP_CLASSES[gi % GROUP_CLASSES.length]} /><span><strong>{group.term}</strong><small>{group.size}-cell group · {group.cells.map((c) => `m${c.index}`).join(', ')}</small></span></div>
          )) : <p>No 1-cells to group.</p>}
          <div className="kmap-final"><small>K-map simplified expression</small><code>F = {map.simplified_expression}</code></div>
        </div>
      </div>
    </section>
  )
}
