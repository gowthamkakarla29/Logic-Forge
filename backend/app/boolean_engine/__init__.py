"""
Boolean Engine — Phase 1 core.

A pure-Python (+ SymPy) Boolean logic engine, with zero dependency on
FastAPI, HTTP, React, or Gemini. Every public symbol needed to parse,
simplify, evaluate, and tabulate a Boolean function is re-exported here so
callers only ever need:

    from app.boolean_engine import parse_expression, simplify_expression, ...
"""

from .config import MAX_VARIABLES, get_max_variables
from .evaluator import evaluate
from .exceptions import (
    BooleanEngineError,
    InvalidExpression,
    InvalidInputValue,
    InvalidMaxterm,
    InvalidMinterm,
    InvalidTruthTable,
    InvalidVariable,
    MissingVariable,
    TooManyVariables,
)
from .expression_tree import (
    And,
    Const,
    Node,
    Not,
    Or,
    Var,
    collect_variables,
    from_sympy,
    make_and,
    make_or,
    to_string,
    to_sympy,
)
from .parser import (
    from_maxterms,
    from_minterms,
    from_truth_table,
    parse_expression,
    validate_variables,
)
from .simplify import simplify_expression
from .truth_table import generate_truth_table

__all__ = [
    # config
    "MAX_VARIABLES",
    "get_max_variables",
    # exceptions
    "BooleanEngineError",
    "InvalidExpression",
    "InvalidInputValue",
    "InvalidMaxterm",
    "InvalidMinterm",
    "InvalidTruthTable",
    "InvalidVariable",
    "MissingVariable",
    "TooManyVariables",
    # AST
    "And",
    "Const",
    "Node",
    "Not",
    "Or",
    "Var",
    "collect_variables",
    "from_sympy",
    "make_and",
    "make_or",
    "to_string",
    "to_sympy",
    # parsing / input normalization
    "from_maxterms",
    "from_minterms",
    "from_truth_table",
    "parse_expression",
    "validate_variables",
    # simplification
    "simplify_expression",
    # truth table
    "generate_truth_table",
    # evaluation
    "evaluate",
]
