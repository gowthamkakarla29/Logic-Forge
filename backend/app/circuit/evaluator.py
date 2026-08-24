from __future__ import annotations

from app.boolean_engine.exceptions import InvalidInputValue, MissingVariable
from .model import CircuitGraph


def evaluate_circuit(graph: CircuitGraph, assignment: dict[str, int]) -> int:
    """Evaluate a CircuitGraph independently via topological propagation."""
    nodes = {n.id: n for n in graph.nodes}
    if not nodes:
        raise ValueError("Circuit graph is empty")

    input_names = {n.label for n in graph.nodes if n.type == "INPUT"}
    missing = input_names - set(assignment)
    if missing:
        raise MissingVariable(f"Assignment missing circuit input(s): {sorted(missing)}")
    for name in input_names:
        value = assignment[name]
        if type(value) is not int or value not in (0, 1):
            raise InvalidInputValue(f"Circuit input '{name}' must be integer 0 or 1")

    incoming: dict[str, list] = {nid: [] for nid in nodes}
    outgoing: dict[str, list] = {nid: [] for nid in nodes}
    indegree = {nid: 0 for nid in nodes}
    for e in graph.edges:
        if e.source not in nodes or e.target not in nodes:
            raise ValueError("Circuit edge references unknown node")
        incoming[e.target].append(e)
        outgoing[e.source].append(e)
        indegree[e.target] += 1

    queue = [nid for nid, deg in indegree.items() if deg == 0]
    values: dict[str, int] = {}
    processed = 0

    def compute(nid: str) -> int:
        node = nodes[nid]
        ins = sorted(incoming[nid], key=lambda e: e.target_port if e.target_port is not None else 0)
        vals = [values[e.source] for e in ins]
        t = node.type
        if t == "INPUT":
            return assignment[node.label]
        if t == "CONST":
            if node.value not in (0, 1):
                raise ValueError("Invalid CONST node")
            return int(node.value)
        if t == "NOT":
            if len(vals) != 1: raise ValueError("NOT requires one input")
            return 1 - vals[0]
        if t == "AND":
            if len(vals) < 2: raise ValueError("AND requires at least two inputs")
            return int(all(vals))
        if t == "OR":
            if len(vals) < 2: raise ValueError("OR requires at least two inputs")
            return int(any(vals))
        if t == "NAND":
            if len(vals) < 2: raise ValueError("NAND requires at least two inputs")
            return 1 - int(all(vals))
        if t == "NOR":
            if len(vals) < 2: raise ValueError("NOR requires at least two inputs")
            return 1 - int(any(vals))
        if t == "OUTPUT":
            if len(vals) != 1: raise ValueError("OUTPUT requires one input")
            return vals[0]
        raise ValueError(f"Unsupported circuit node type: {t}")

    while queue:
        nid = queue.pop(0)
        values[nid] = compute(nid)
        processed += 1
        for e in outgoing[nid]:
            indegree[e.target] -= 1
            if indegree[e.target] == 0:
                queue.append(e.target)

    if processed != len(nodes):
        raise ValueError("Circuit graph contains a cycle")
    outputs = [n.id for n in graph.nodes if n.type == "OUTPUT"]
    if len(outputs) != 1:
        raise ValueError("Circuit must have exactly one OUTPUT node")
    return values[outputs[0]]
