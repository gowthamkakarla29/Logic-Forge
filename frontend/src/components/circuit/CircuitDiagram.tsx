import { useId, useMemo, useRef, useState } from 'react'
import type { CircuitEdge, CircuitGraph, CircuitNode } from '../../types/api'
import { Icon } from '../ui/Icon'

type Props = {
  graph: CircuitGraph
  title: string
  variant?: 'basic' | 'nand' | 'nor'
}

type PositionedNode = CircuitNode & { x: number; y: number; width: number; height: number }

const NODE_W = 108
const NODE_H = 62
const LAYER_GAP = 205
const ROW_GAP = 106
const PADDING_X = 72
const PADDING_Y = 56

function nodeSize(type: string) {
  if (type === 'INPUT' || type === 'OUTPUT' || type === 'CONST') return { width: 70, height: 40 }
  if (type === 'NOT') return { width: 90, height: 54 }
  return { width: NODE_W, height: NODE_H }
}

function computeDepths(graph: CircuitGraph) {
  const incoming = new Map<string, CircuitEdge[]>()
  for (const node of graph.nodes) incoming.set(node.id, [])
  for (const edge of graph.edges) incoming.get(edge.target)?.push(edge)

  const memo = new Map<string, number>()
  const visit = (id: string, stack = new Set<string>()): number => {
    if (memo.has(id)) return memo.get(id)!
    if (stack.has(id)) return 0
    const nextStack = new Set(stack)
    nextStack.add(id)
    const ins = incoming.get(id) ?? []
    const depth = ins.length === 0 ? 0 : Math.max(...ins.map((edge) => visit(edge.source, nextStack))) + 1
    memo.set(id, depth)
    return depth
  }

  graph.nodes.forEach((node) => visit(node.id))
  return memo
}

/**
 * Layered layout with predecessor barycentres. This is intentionally small and
 * deterministic, but avoids the alphabetical ordering that caused many wire
 * crossings in larger Boolean expressions.
 */
function layoutGraph(graph: CircuitGraph) {
  const depths = computeDepths(graph)
  const incoming = new Map<string, CircuitEdge[]>()
  graph.nodes.forEach((node) => incoming.set(node.id, []))
  graph.edges.forEach((edge) => incoming.get(edge.target)?.push(edge))

  const layers = new Map<number, CircuitNode[]>()
  let maxDepth = 0
  for (const node of graph.nodes) {
    const depth = depths.get(node.id) ?? 0
    maxDepth = Math.max(maxDepth, depth)
    const list = layers.get(depth) ?? []
    list.push(node)
    layers.set(depth, list)
  }

  const order = new Map<string, number>()
  for (let depth = 0; depth <= maxDepth; depth += 1) {
    const nodes = [...(layers.get(depth) ?? [])]
    nodes.sort((a, b) => {
      const aIns = incoming.get(a.id) ?? []
      const bIns = incoming.get(b.id) ?? []
      const bary = (edges: CircuitEdge[]) => {
        if (!edges.length) return Number.POSITIVE_INFINITY
        return edges.reduce((sum, edge) => sum + (order.get(edge.source) ?? 0), 0) / edges.length
      }
      const aBary = bary(aIns)
      const bBary = bary(bIns)
      if (Number.isFinite(aBary) || Number.isFinite(bBary)) {
        if (aBary !== bBary) return aBary - bBary
      }
      const priority = (n: CircuitNode) => n.type === 'INPUT' || n.type === 'CONST' ? 0 : n.type === 'OUTPUT' ? 2 : 1
      return priority(a) - priority(b) || a.label.localeCompare(b.label) || a.id.localeCompare(b.id)
    })
    layers.set(depth, nodes)
    nodes.forEach((node, index) => order.set(node.id, index))
  }

  const maxRows = Math.max(1, ...[...layers.values()].map((nodes) => nodes.length))
  const positioned = new Map<string, PositionedNode>()

  for (const [depth, nodes] of layers) {
    const totalHeight = Math.max(0, (nodes.length - 1) * ROW_GAP)
    const canvasHeight = Math.max(0, (maxRows - 1) * ROW_GAP)
    const startY = PADDING_Y + (canvasHeight - totalHeight) / 2

    nodes.forEach((node, index) => {
      const { width, height } = nodeSize(node.type)
      positioned.set(node.id, {
        ...node,
        x: PADDING_X + depth * LAYER_GAP,
        y: startY + index * ROW_GAP,
        width,
        height,
      })
    })
  }

  return {
    positioned,
    width: PADDING_X * 2 + maxDepth * LAYER_GAP + NODE_W + 52,
    height: PADDING_Y * 2 + Math.max(0, (maxRows - 1) * ROW_GAP) + NODE_H + 34,
  }
}

function incomingPort(node: PositionedNode, edge: CircuitEdge, incoming: CircuitEdge[]) {
  if (node.type === 'NOT' || node.type === 'OUTPUT') return { x: node.x, y: node.y + node.height / 2 }
  const sorted = [...incoming].sort((a, b) => (a.target_port ?? 0) - (b.target_port ?? 0) || a.id.localeCompare(b.id))
  const index = Math.max(0, sorted.findIndex((candidate) => candidate.id === edge.id))
  const count = Math.max(1, sorted.length)
  return { x: node.x, y: node.y + ((index + 1) * node.height) / (count + 1) }
}

function outgoingPort(node: PositionedNode) {
  return { x: node.x + node.width, y: node.y + node.height / 2 }
}

function GateShape({ node }: { node: PositionedNode }) {
  const { x, y, width: w, height: h, type, label } = node
  const midY = y + h / 2
  const className = `gate-shape gate-${type.toLowerCase()}`

  if (type === 'INPUT' || type === 'OUTPUT' || type === 'CONST') {
    return (
      <g className={className}>
        <rect x={x} y={y} width={w} height={h} rx={11} className="gate-body terminal-body" />
        <text x={x + w / 2} y={midY + 4.5} textAnchor="middle" className="gate-text terminal-text">
          {type === 'CONST' ? String(node.value ?? label) : label}
        </text>
      </g>
    )
  }

  if (type === 'NOT') {
    const bubbleR = 5.2
    const tipX = x + w - 13
    return (
      <g className={className}>
        <path d={`M ${x + 8} ${y + 5} L ${tipX - 5} ${midY} L ${x + 8} ${y + h - 5} Z`} className="gate-body" />
        <circle cx={tipX + bubbleR} cy={midY} r={bubbleR} className="gate-bubble" />
        <text x={x + 34} y={midY + 4.5} textAnchor="middle" className="gate-text">NOT</text>
      </g>
    )
  }

  const isAnd = type === 'AND' || type === 'NAND'
  const isOr = type === 'OR' || type === 'NOR'
  const bubble = type === 'NAND' || type === 'NOR'
  const bubbleR = 5.2
  const gateRight = x + w - (bubble ? 12 : 4)

  if (isAnd) {
    const flatX = x + 8
    const radius = h / 2 - 5
    const curveStart = flatX + w * 0.38
    const path = `M ${flatX} ${y + 5} L ${curveStart} ${y + 5} A ${radius} ${radius} 0 0 1 ${curveStart} ${y + h - 5} L ${flatX} ${y + h - 5} Z`
    return (
      <g className={className}>
        <path d={path} className="gate-body" />
        {bubble && <circle cx={gateRight + 5.5} cy={midY} r={bubbleR} className="gate-bubble" />}
        <text x={x + w * 0.45} y={midY + 4.5} textAnchor="middle" className="gate-text">{type}</text>
      </g>
    )
  }

  if (isOr) {
    const left = x + 7
    const top = y + 5
    const bottom = y + h - 5
    const right = gateRight
    const path = `M ${left} ${top} Q ${x + w * 0.34} ${midY} ${left} ${bottom} Q ${x + w * 0.58} ${bottom} ${right} ${midY} Q ${x + w * 0.58} ${top} ${left} ${top} Z`
    return (
      <g className={className}>
        <path d={path} className="gate-body" />
        {bubble && <circle cx={right + 5.5} cy={midY} r={bubbleR} className="gate-bubble" />}
        <text x={x + w * 0.49} y={midY + 4.5} textAnchor="middle" className="gate-text">{type}</text>
      </g>
    )
  }

  return (
    <g className={className}>
      <rect x={x} y={y} width={w} height={h} rx={11} className="gate-body" />
      <text x={x + w / 2} y={midY + 4.5} textAnchor="middle" className="gate-text">{label || type}</text>
    </g>
  )
}

function orthogonalWire(from: { x: number; y: number }, to: { x: number; y: number }, edgeIndex: number) {
  const distance = Math.max(28, to.x - from.x)
  const laneOffset = ((edgeIndex % 5) - 2) * 5
  const midX = from.x + distance * 0.5 + laneOffset
  const radius = 8
  if (Math.abs(to.y - from.y) < 2) return `M ${from.x} ${from.y} H ${to.x}`
  const direction = to.y > from.y ? 1 : -1
  return [
    `M ${from.x} ${from.y}`,
    `H ${midX - radius}`,
    `Q ${midX} ${from.y} ${midX} ${from.y + radius * direction}`,
    `V ${to.y - radius * direction}`,
    `Q ${midX} ${to.y} ${midX + radius} ${to.y}`,
    `H ${to.x}`,
  ].join(' ')
}

export function CircuitDiagram({ graph, title, variant = 'basic' }: Props) {
  const [zoom, setZoom] = useState(1)
  const svgRef = useRef<SVGSVGElement>(null)
  const markerId = `wire-arrow-${useId().replace(/:/g, '')}`
  const layout = useMemo(() => layoutGraph(graph), [graph])
  const incoming = useMemo(() => {
    const map = new Map<string, CircuitEdge[]>()
    graph.nodes.forEach((node) => map.set(node.id, []))
    graph.edges.forEach((edge) => map.get(edge.target)?.push(edge))
    return map
  }, [graph])

  function downloadSvg() {
    if (!svgRef.current) return
    const clone = svgRef.current.cloneNode(true) as SVGSVGElement
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg')
    clone.setAttribute('width', String(layout.width))
    clone.setAttribute('height', String(layout.height))

    const rootStyle = getComputedStyle(document.documentElement)
    const color = (name: string, fallback: string) => rootStyle.getPropertyValue(name).trim() || fallback
    const embeddedStyle = document.createElementNS('http://www.w3.org/2000/svg', 'style')
    embeddedStyle.textContent = `
      .circuit-wire{fill:none;stroke:${color('--text-muted', '#8790a3')};stroke-width:2.1;stroke-linecap:round;stroke-linejoin:round}
      .wire-arrow{fill:${color('--text-muted', '#8790a3')}}
      .gate-body{fill:${color('--surface-solid', '#ffffff')};stroke:${variant === 'nand' ? color('--cyan', '#0f8aa8') : variant === 'nor' ? color('--orange', '#b46617') : color('--primary', '#5b4ee6')};stroke-width:2}
      .gate-bubble{fill:${color('--surface-solid', '#ffffff')};stroke:${variant === 'nand' ? color('--cyan', '#0f8aa8') : variant === 'nor' ? color('--orange', '#b46617') : color('--primary', '#5b4ee6')};stroke-width:2}
      .gate-text{fill:${color('--text', '#171b28')};font:800 11px Arial,sans-serif}
      .terminal-body{fill:${color('--surface-solid', '#ffffff')};stroke:${color('--border-strong', '#d7dce8')}}
      .terminal-text{font:800 12px monospace}
      .gate-nand .gate-body{fill:${color('--cyan-soft', '#e9f9fd')}}
      .gate-nor .gate-body{fill:${color('--orange-soft', '#fff4e8')}}
      .gate-and .gate-body,.gate-or .gate-body,.gate-not .gate-body{fill:${color('--primary-soft', '#efedff')}}
    `
    clone.insertBefore(embeddedStyle, clone.firstChild)
    const source = new XMLSerializer().serializeToString(clone)
    const blob = new Blob([source], { type: 'image/svg+xml;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${title.toLowerCase().replace(/[^a-z0-9]+/g, '-')}.svg`
    link.click()
    URL.revokeObjectURL(url)
  }

  if (graph.nodes.length === 0) return <div className="circuit-empty">No circuit nodes were generated.</div>

  return (
    <div className={`circuit-diagram-shell diagram-${variant}`}>
      <div className="circuit-toolbar" aria-label={`${title} controls`}>
        <div className="toolbar-meta"><span className="live-dot" /><span>Interactive circuit canvas</span></div>
        <div className="diagram-actions">
          <button className="toolbar-button" type="button" onClick={downloadSvg} title="Download SVG"><Icon name="download" /><span>SVG</span></button>
          <div className="zoom-controls">
            <button type="button" onClick={() => setZoom((z) => Math.max(0.55, +(z - 0.15).toFixed(2)))} aria-label="Zoom out"><Icon name="zoomOut" /></button>
            <button className="zoom-value" type="button" onClick={() => setZoom(1)} aria-label="Reset zoom">{Math.round(zoom * 100)}%</button>
            <button type="button" onClick={() => setZoom((z) => Math.min(1.9, +(z + 0.15).toFixed(2)))} aria-label="Zoom in"><Icon name="zoomIn" /></button>
          </div>
        </div>
      </div>
      <div className="circuit-scroll" role="img" aria-label={`${title} logic-gate diagram`}>
        <svg
          ref={svgRef}
          className="circuit-svg"
          width={layout.width * zoom}
          height={layout.height * zoom}
          viewBox={`0 0 ${layout.width} ${layout.height}`}
          preserveAspectRatio="xMinYMin meet"
        >
          <defs>
            <marker id={markerId} markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
              <path d="M0,0 L7,3.5 L0,7 z" className="wire-arrow" />
            </marker>
          </defs>
          {graph.edges.map((edge, edgeIndex) => {
            const source = layout.positioned.get(edge.source)
            const target = layout.positioned.get(edge.target)
            if (!source || !target) return null
            const from = outgoingPort(source)
            const to = incomingPort(target, edge, incoming.get(edge.target) ?? [])
            return <path key={edge.id} d={orthogonalWire(from, to, edgeIndex)} className="circuit-wire" markerEnd={`url(#${markerId})`} />
          })}
          {[...layout.positioned.values()].map((node) => <GateShape key={node.id} node={node} />)}
        </svg>
      </div>
    </div>
  )
}
