export const DEFAULT_VARIABLE_NAMES = ['A', 'B', 'C', 'D', 'E', 'F']

export function variableNames(count: number): string[] {
  return DEFAULT_VARIABLE_NAMES.slice(0, count)
}

export function parseIndexList(text: string): number[] {
  const trimmed = text.trim()
  if (!trimmed) return []
  const pieces = trimmed.split(',').map((piece) => piece.trim())
  if (pieces.some((piece) => !/^\d+$/.test(piece))) {
    throw new Error('Use comma-separated non-negative integers, for example: 1, 3, 5, 7')
  }
  return pieces.map(Number)
}
