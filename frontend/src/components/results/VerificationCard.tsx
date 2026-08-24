import type { Verification } from '../../types/api'
import { Icon } from '../ui/Icon'

type Props = { verification: Verification }

export function VerificationCard({ verification }: Props) {
  const checks = [
    ['Simplified expression', verification.original_vs_simplified],
    ['Basic-gate circuit', verification.original_vs_basic],
    ['NAND-only circuit', verification.original_vs_nand],
    ['NOR-only circuit', verification.original_vs_nor],
  ] as const
  const passedCount = checks.filter(([, passed]) => passed).length

  return (
    <section className={`result-card verification-card ${verification.all_equivalent ? 'verified' : 'failed'}`}>
      <div className="verification-title">
        <span className="status-icon"><Icon name={verification.all_equivalent ? 'shield' : 'reset'} /></span>
        <div>
          <span className="eyebrow">Exhaustive verification</span>
          <h2>{verification.all_equivalent ? 'Every implementation agrees' : 'A mismatch was detected'}</h2>
          <p>{verification.all_equivalent
            ? 'All four derived representations match the original function on every truth-table row.'
            : 'At least one generated representation differs from the original function.'}</p>
        </div>
      </div>

      <div className="verification-score">
        <div className="score-ring" aria-label={`${passedCount} of ${checks.length} checks passed`}>
          <strong>{passedCount}/{checks.length}</strong>
          <span>checks</span>
        </div>
        <div className="check-list">
          {checks.map(([label, passed]) => (
            <div className={`check-row ${passed ? 'passed' : 'failed-row'}`} key={label}>
              <span className="check-dot"><Icon name={passed ? 'check' : 'reset'} /></span>
              <span>{label}</span>
              <strong>{passed ? 'Equivalent' : 'Failed'}</strong>
            </div>
          ))}
        </div>
      </div>

      {verification.mismatches.length > 0 && (
        <div className="mismatch-box">
          <strong>First detected mismatches</strong>
          {verification.mismatches.slice(0, 8).map((item, index) => (
            <p key={index}><code>{item.representation}</code> · inputs {JSON.stringify(item.inputs)} · expected {item.expected}, got {item.actual}</p>
          ))}
        </div>
      )}
    </section>
  )
}
