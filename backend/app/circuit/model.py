from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class CircuitNode:
    id: str
    type: str
    label: str = ""
    value: int | None = None


@dataclass(frozen=True)
class CircuitEdge:
    id: str
    source: str
    target: str
    target_port: int | None = None


@dataclass
class CircuitGraph:
    nodes: list[CircuitNode] = field(default_factory=list)
    edges: list[CircuitEdge] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
        }


class GraphBuilder:
    def __init__(self) -> None:
        self.graph = CircuitGraph()
        self._node_counter = 0
        self._edge_counter = 0
        self._inputs: dict[str, str] = {}

    def node(self, node_type: str, label: str = "", value: int | None = None) -> str:
        self._node_counter += 1
        node_id = f"n{self._node_counter}"
        self.graph.nodes.append(CircuitNode(node_id, node_type, label, value))
        return node_id

    def input(self, name: str) -> str:
        if name not in self._inputs:
            self._inputs[name] = self.node("INPUT", name)
        return self._inputs[name]

    def edge(self, source: str, target: str, target_port: int | None = None) -> str:
        self._edge_counter += 1
        edge_id = f"e{self._edge_counter}"
        self.graph.edges.append(CircuitEdge(edge_id, source, target, target_port))
        return edge_id

    def gate(self, gate_type: str, sources: list[str], label: str | None = None) -> str:
        gate_id = self.node(gate_type, label or gate_type)
        for i, source in enumerate(sources):
            self.edge(source, gate_id, i)
        return gate_id

    def output(self, source: str, label: str = "F") -> str:
        out = self.node("OUTPUT", label)
        self.edge(source, out, 0)
        return out
