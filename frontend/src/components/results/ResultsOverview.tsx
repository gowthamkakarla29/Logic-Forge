import type { AnalyzeResponse } from '../../types/api'
import { Icon } from '../ui/Icon'

type Props = { analysis: AnalyzeResponse }

function gateCount(graph: AnalyzeResponse['basic_circuit']) {
  return graph.nodes.filter((node) => !['INPUT', 'OUTPUT', 'CONST'].includes(node.type)).length
}

export function ResultsOverview({ analysis }: Props) {
  const totalGateOptions = [gateCount(analysis.basic_circuit), gateCount(analysis.nand_circuit), gateCount(analysis.nor_circuit)]
  const smallest = Math.min(...totalGateOptions)

  return (
    <section className="results-overview">
      <div className={`overview-status ${analysis.verification.all_equivalent ? 'success' : 'danger'}`}>
        <div className="overview-status-icon"><Icon name={analysis.verification.all_equivalent ? 'shield' : 'reset'} /></div>
        <div>
          <span className="overview-label">Verification status</span>
          <strong>{analysis.verification.all_equivalent ? '100% equivalent' : 'Mismatch detected'}</strong>
        </div>
      </div>
      <div className="overview-metric"><span>Variables</span><strong>{analysis.variables.length}</strong><small>{analysis.variables.join(' · ')}</small></div>
      <div className="overview-metric"><span>Truth-table rows</span><strong>{analysis.truth_table.length}</strong><small>Exhaustively checked</small></div>
      <div className="overview-metric"><span>Smallest circuit</span><strong>{smallest}</strong><small>logic gates</small></div>
    </section>
  )
}
