import { useMemo, useState } from 'react'
import type { AnalyzeResponse, CircuitGraph } from '../../types/api'
import { CircuitPreview } from './CircuitPreview'

type Props = { analysis: AnalyzeResponse }
type CircuitKey = 'basic' | 'nand' | 'nor'

type Option = {
  key: CircuitKey
  label: string
  title: string
  subtitle: string
  description: string
  graph: CircuitGraph
}

export function CircuitShowcase({ analysis }: Props) {
  const [active, setActive] = useState<CircuitKey>('basic')
  const options = useMemo<Option[]>(() => [
    {
      key: 'basic',
      label: 'Basic gates',
      title: 'AND / OR / NOT implementation',
      subtitle: 'Optimized conventional circuit',
      description: 'Generated from the simplified Boolean expression using conventional logic gates.',
      graph: analysis.basic_circuit,
    },
    {
      key: 'nand',
      label: 'NAND only',
      title: 'NAND-only implementation',
      subtitle: 'Universal-gate realization',
      description: 'An equivalent realization containing NAND gates only, generated from simplified SOP form.',
      graph: analysis.nand_circuit,
    },
    {
      key: 'nor',
      label: 'NOR only',
      title: 'NOR-only implementation',
      subtitle: 'Universal-gate realization',
      description: 'An equivalent realization containing NOR gates only, generated from simplified POS form.',
      graph: analysis.nor_circuit,
    },
  ], [analysis])

  const selected = options.find((option) => option.key === active) ?? options[0]

  return (
    <section className="circuit-showcase wide-card">
      <div className="showcase-heading">
        <div>
          <span className="eyebrow">Circuit implementations</span>
          <h2>See the same logic three different ways.</h2>
          <p>Each circuit below was evaluated across every input combination before being shown.</p>
        </div>
        <div className="circuit-segmented" role="tablist" aria-label="Circuit implementation">
          {options.map((option) => (
            <button
              key={option.key}
              type="button"
              className={active === option.key ? 'active' : ''}
              onClick={() => setActive(option.key)}
              role="tab"
              aria-selected={active === option.key}
            >
              {option.label}
              <small>{option.graph.nodes.filter((node) => !['INPUT', 'OUTPUT', 'CONST'].includes(node.type)).length} gates</small>
            </button>
          ))}
        </div>
      </div>
      <CircuitPreview
        key={selected.key}
        title={selected.title}
        subtitle={selected.subtitle}
        description={selected.description}
        graph={selected.graph}
        badge={selected.label}
        variant={selected.key}
      />
    </section>
  )
}
