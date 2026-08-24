import type { CircuitGraph } from '../../types/api'
import { CircuitDiagram } from '../circuit/CircuitDiagram'

type Props = {
  title: string
  subtitle: string
  description?: string
  graph: CircuitGraph
  badge: string
  variant?: 'basic' | 'nand' | 'nor'
}

export function CircuitPreview({ title, subtitle, description, graph, badge, variant = 'basic' }: Props) {
  const gateCount = graph.nodes.filter((node) => !['INPUT', 'OUTPUT', 'CONST'].includes(node.type)).length
  const inputCount = graph.nodes.filter((node) => node.type === 'INPUT').length

  return (
    <section className={`result-card circuit-preview-card circuit-${variant}`}>
      <div className="section-heading circuit-card-heading">
        <div>
          <span className="eyebrow">{subtitle}</span>
          <h2>{title}</h2>
          {description && <p className="section-description">{description}</p>}
        </div>
        <span className={`pill circuit-pill ${variant}`}>{badge}</span>
      </div>
      <div className="circuit-stats">
        <span><strong>{gateCount}</strong> gates</span>
        <span><strong>{graph.edges.length}</strong> wires</span>
        <span><strong>{inputCount}</strong> inputs</span>
      </div>
      <CircuitDiagram graph={graph} title={title} variant={variant} />
      <p className="help-text circuit-help">Signal flow is left → right. Zoom, reset, or export the diagram as SVG.</p>
    </section>
  )
}
