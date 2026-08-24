export type InputType = 'expression' | 'minterms' | 'maxterms' | 'truth_table' | 'kmap' | 'natural_language'

export type LogicValue = 0 | 1 | 'x'

export type ExpressionRequest = {
  type: 'expression'
  expression: string
  variables?: string[]
}

export type MintermRequest = {
  type: 'minterms'
  variables: string[]
  minterms: number[]
  dont_cares: number[]
}

export type MaxtermRequest = {
  type: 'maxterms'
  variables: string[]
  maxterms: number[]
  dont_cares: number[]
}

export type TruthTableRequest = {
  type: 'truth_table'
  variables: string[]
  rows: Array<{ inputs: number[]; output: LogicValue }>
}

export type KMapRequest = {
  type: 'kmap'
  variables: string[]
  cells: Array<{ index: number; value: LogicValue }>
}

export type AnalyzeRequest = ExpressionRequest | MintermRequest | MaxtermRequest | TruthTableRequest | KMapRequest

export type TruthTableRow = {
  inputs: Record<string, number>
  original: number
  simplified: number
}

export type CircuitNode = {
  id: string
  type: string
  label: string
  value?: number | null
}

export type CircuitEdge = {
  id: string
  source: string
  target: string
  target_port?: number | null
}

export type CircuitGraph = {
  nodes: CircuitNode[]
  edges: CircuitEdge[]
}

export type VerificationMismatch = {
  representation: string
  inputs: Record<string, number>
  expected: number
  actual: number
}

export type Verification = {
  original_vs_simplified: boolean
  original_vs_basic: boolean
  original_vs_nand: boolean
  original_vs_nor: boolean
  all_equivalent: boolean
  mismatches: VerificationMismatch[]
}


export type KMapCell = { row: number; col: number; index: number; value: LogicValue; bits: string }
export type KMapGroup = { id: string; term: string; cells: Array<{ index: number; row: number; col: number }>; size: number }
export type KMap = {
  supported: boolean
  variables: string[]
  row_variables: string[]
  column_variables: string[]
  row_codes: string[]
  column_codes: string[]
  cells: KMapCell[]
  groups: KMapGroup[]
  simplified_expression: string
  note: string
}

export type AnalyzeResponse = {
  input_type: InputType
  variables: string[]
  original_expression: string
  simplified_expression: string
  sop: string
  pos: string
  truth_table: TruthTableRow[]
  basic_circuit: CircuitGraph
  nand_circuit: CircuitGraph
  nor_circuit: CircuitGraph
  verification: Verification
  kmap?: KMap | null
}

export type ApiErrorBody = {
  error?: {
    code?: string
    message?: string
    details?: unknown
  }
  detail?: unknown
}

export type ExplainResponse = {
  explanation: string
  model: string
}
