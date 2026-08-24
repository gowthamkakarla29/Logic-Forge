import { useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { analyzeBooleanFunction, AnalyzeApiError } from './api/analyze'
import { ExpressionInput } from './components/input/ExpressionInput'
import { TermInput } from './components/input/TermInput'
import { TruthTableInput } from './components/input/TruthTableInput'
import { NaturalLanguageInput } from './components/input/NaturalLanguageInput'
import { KMapInput } from './components/input/KMapInput'
import { parseIndexList, variableNames } from './components/input/shared'
import { CircuitShowcase } from './components/results/CircuitShowcase'
import { ExpressionSummary } from './components/results/ExpressionSummary'
import { ResultsOverview } from './components/results/ResultsOverview'
import { TruthTableView } from './components/results/TruthTableView'
import { VerificationCard } from './components/results/VerificationCard'
import { KMapView } from './components/results/KMapView'
import { ReferenceCircuits } from './components/results/ReferenceCircuits'
import { Icon, type IconName } from './components/ui/Icon'
import { AmbientBackground } from './components/ui/AmbientBackground'
import type { AnalyzeRequest, AnalyzeResponse, InputType, LogicValue } from './types/api'
import './styles.css'

const tabs: Array<{ id: InputType; label: string; short: string; icon: IconName }> = [
  { id: 'expression', label: 'Boolean Expression', short: 'Type an equation', icon: 'expression' },
  { id: 'minterms', label: 'Minterms', short: 'Enter Σm indices', icon: 'minterms' },
  { id: 'maxterms', label: 'Maxterms', short: 'Enter ΠM indices', icon: 'maxterms' },
  { id: 'truth_table', label: 'Truth Table', short: 'Set 0, 1 or X', icon: 'table' },
  { id: 'kmap', label: 'K-Map', short: 'Fill the map directly', icon: 'kmap' },
  { id: 'natural_language', label: 'English Question', short: 'Describe the logic', icon: 'sparkles' },
]

function makeOutputs(count: number): LogicValue[] {
  return Array.from({ length: 2 ** count }, () => 0)
}

function App() {
  const [activeTab, setActiveTab] = useState<InputType>('expression')
  const [expression, setExpression] = useState("A'B + AC")
  const [variableCount, setVariableCount] = useState(3)
  const [termsText, setTermsText] = useState('1, 3, 5, 7')
  const [dontCaresText, setDontCaresText] = useState('')
  const [truthOutputs, setTruthOutputs] = useState<LogicValue[]>(makeOutputs(3))
  const [kmapValues, setKmapValues] = useState<LogicValue[]>(makeOutputs(3))
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [darkMode, setDarkMode] = useState(() => localStorage.getItem('bla-theme') === 'dark')

  const vars = useMemo(() => variableNames(variableCount), [variableCount])
  const activeMeta = tabs.find((tab) => tab.id === activeTab) ?? tabs[0]

  useEffect(() => {
    document.documentElement.dataset.theme = darkMode ? 'dark' : 'light'
    localStorage.setItem('bla-theme', darkMode ? 'dark' : 'light')
  }, [darkMode])

  function updateVariableCount(nextCount: number) {
    setVariableCount(nextCount)
    setTruthOutputs(makeOutputs(nextCount))
    setKmapValues(makeOutputs(nextCount))
  }

  function reset() {
    setActiveTab('expression')
    setExpression("A'B + AC")
    setVariableCount(3)
    setTermsText('1, 3, 5, 7')
    setDontCaresText('')
    setTruthOutputs(makeOutputs(3))
    setKmapValues(makeOutputs(3))
    setAnalysis(null)
    setError(null)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function buildRequest(): AnalyzeRequest {
    if (activeTab === 'expression') {
      if (!expression.trim()) throw new Error('Enter a Boolean expression.')
      return { type: 'expression', expression: expression.trim() }
    }
    if (activeTab === 'minterms') {
      return { type: 'minterms', variables: vars, minterms: parseIndexList(termsText), dont_cares: parseIndexList(dontCaresText) }
    }
    if (activeTab === 'maxterms') {
      return { type: 'maxterms', variables: vars, maxterms: parseIndexList(termsText), dont_cares: parseIndexList(dontCaresText) }
    }
    if (activeTab === 'kmap') {
      return {
        type: 'kmap',
        variables: vars,
        cells: kmapValues.map((value, index) => ({ index, value })),
      }
    }
    if (activeTab === 'natural_language') throw new Error('Interpret the English question first, then analyze the interpreted function.')
    return {
      type: 'truth_table',
      variables: vars,
      rows: truthOutputs.map((output, index) => ({
        inputs: Array.from({ length: variableCount }, (_, bit) => (index >> (variableCount - bit - 1)) & 1),
        output,
      })),
    }
  }

  async function runAnalysis(request: AnalyzeRequest) {
    setError(null)
    setLoading(true)
    try {
      const result = await analyzeBooleanFunction(request)
      setAnalysis(result)
      requestAnimationFrame(() => document.getElementById('results')?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
    } catch (caught) {
      setError(caught instanceof AnalyzeApiError || caught instanceof Error ? caught.message : 'Unexpected error.')
    } finally {
      setLoading(false)
    }
  }

  async function submit(event: FormEvent) {
    event.preventDefault()
    await runAnalysis(buildRequest())
  }

  return (
    <div className="app-shell">
      <AmbientBackground />
      <header className="site-header">
        <a className="brand" href="#top" aria-label="Boolean Logic Analyzer home">
          <span className="brand-mark"><span>01</span></span>
          <span className="brand-copy"><strong>Boolean Logic Analyzer</strong><small>Digital logic workspace</small></span>
        </a>
        <div className="header-actions">
          <span className="engine-status"><i /> Engine ready</span>
          <button className="icon-button" type="button" onClick={() => setDarkMode((value) => !value)} aria-label="Toggle theme" title="Toggle theme">
            <Icon name={darkMode ? 'sun' : 'moon'} />
          </button>
          <button className="secondary-button header-reset" type="button" onClick={reset}><Icon name="reset" /> Reset</button>
        </div>
      </header>

      <main id="top">
        <section className="hero">
          <div className="hero-copy">
            <span className="hero-kicker"><Icon name="sparkles" /> Boolean logic, without the guesswork</span>
            <h1>From Boolean function to <span>verified circuit.</span></h1>
            <p>Enter your logic once. Get a minimized expression, complete truth table, basic-gate circuit, NAND-only circuit, NOR-only circuit, and exhaustive equivalence proof.</p>
            <div className="hero-actions">
              <a className="primary-link" href="#analyzer">Start analyzing <Icon name="arrow" /></a>
              <span className="hero-proof"><Icon name="shield" /> Deterministic · not AI-guessed</span>
            </div>
          </div>

          <div className="hero-visual" aria-hidden="true">
            <div className="visual-glow" />
            <div className="logic-window">
              <div className="window-bar"><span /><span /><span /><small>logic.pipeline</small></div>
              <div className="logic-flow">
                <div className="flow-inputs"><span>A</span><span>B</span><span>C</span></div>
                <div className="flow-lines lines-left" />
                <div className="flow-gate">AND</div>
                <div className="flow-gate secondary">NOT</div>
                <div className="flow-lines lines-right" />
                <div className="flow-output">F</div>
              </div>
              <div className="visual-equation"><code>F = AC + BA'</code><span><Icon name="check" /> verified</span></div>
            </div>
            <div className="floating-chip chip-a">SOP → NAND</div>
            <div className="floating-chip chip-b">POS → NOR</div>
          </div>
        </section>

        <section className="analyzer-card" id="analyzer">
          <div className="analyzer-head">
            <div><span className="step-number">01</span><span><strong>Choose your input</strong><small>All paths produce the same complete analysis.</small></span></div>
            <span className="current-mode"><Icon name={activeMeta.icon} /> {activeMeta.label}</span>
          </div>

          <div className="tabs" role="tablist">
            {tabs.map((tab) => (
              <button
                type="button"
                key={tab.id}
                className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
                onClick={() => { setActiveTab(tab.id); setError(null) }}
                role="tab"
                aria-selected={activeTab === tab.id}
              >
                <span className="tab-icon"><Icon name={tab.icon} /></span>
                <span><strong>{tab.label}</strong><small>{tab.short}</small></span>
              </button>
            ))}
          </div>

          <form className="analyzer-form" onSubmit={submit}>
            <div className="form-stage">
              <div className="stage-label"><span className="step-number muted-step">02</span><span><strong>Define the function</strong><small>The backend validates the logic before analysis.</small></span></div>
              {activeTab === 'expression' && <ExpressionInput value={expression} onChange={setExpression} />}
              {activeTab === 'minterms' && <TermInput mode="minterms" variableCount={variableCount} onVariableCountChange={updateVariableCount} termsText={termsText} onTermsChange={setTermsText} dontCaresText={dontCaresText} onDontCaresChange={setDontCaresText} />}
              {activeTab === 'maxterms' && <TermInput mode="maxterms" variableCount={variableCount} onVariableCountChange={updateVariableCount} termsText={termsText} onTermsChange={setTermsText} dontCaresText={dontCaresText} onDontCaresChange={setDontCaresText} />}
              {activeTab === 'truth_table' && (
                <TruthTableInput
                  variableCount={variableCount}
                  onVariableCountChange={updateVariableCount}
                  outputs={truthOutputs}
                  onOutputChange={(rowIndex, output) => setTruthOutputs((current) => current.map((value, index) => index === rowIndex ? output : value))}
                />
              )}
              {activeTab === 'kmap' && (
                <KMapInput
                  variableCount={variableCount}
                  onVariableCountChange={updateVariableCount}
                  values={kmapValues}
                  onValueChange={(index, value) => setKmapValues((current) => current.map((item, i) => i === index ? value : item))}
                />
              )}
              {activeTab === 'natural_language' && (
                <NaturalLanguageInput onUseExpression={(interpreted) => {
                  setExpression(interpreted)
                  setActiveTab('expression')
                  void runAnalysis({ type: 'expression', expression: interpreted })
                }} />
              )}
            </div>

            {error && <div className="error-banner"><span className="error-icon">!</span><span><strong>Could not analyze this input</strong><small>{error}</small></span></div>}

            <div className="submit-row">
              <span className="privacy-note"><Icon name="shield" /> Boolean math is computed deterministically by the backend.</span>
              {activeTab !== 'natural_language' && <button className="analyze-button" type="submit" disabled={loading}>
                {loading ? <><span className="spinner" /> Running exhaustive analysis…</> : <>Analyze Boolean Function <Icon name="arrow" /></>}
              </button>}
            </div>
          </form>
        </section>

        {analysis && (
          <section className="results-section" id="results">
            <div className="results-title">
              <div><span className="hero-kicker"><Icon name="check" /> Analysis complete</span><h2>Your logic, minimized and proven.</h2><p>All generated representations below come from the same verified backend result.</p></div>
              <span className="analysis-id">{analysis.input_type.replace('_', ' ')} input</span>
            </div>
            <ResultsOverview analysis={analysis} />
            <ExpressionSummary analysis={analysis} />
            <VerificationCard verification={analysis.verification} />
            <TruthTableView analysis={analysis} />
            <KMapView analysis={analysis} />
            <CircuitShowcase analysis={analysis} />
          </section>
        )}

        <ReferenceCircuits />
      </main>

      <footer>
        <div className="footer-mark">01</div>
        <span><strong>Boolean Logic Analyzer</strong><small>Deterministic simplification · exhaustive verification · circuit visualization</small></span>
      </footer>
    </div>
  )
}

export default App
