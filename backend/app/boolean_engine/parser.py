"""
Safe Boolean input parsing / normalization.

This module is the single entry point that converts any of the four
supported input modes into the internal expression tree defined in
`expression_tree.py`:

    1. Boolean expression string  -> parse_expression()
    2. Minterms                   -> from_minterms()
    3. Maxterms                   -> from_maxterms()
    4. Truth table                -> from_truth_table()

No mode ever calls eval() or exec() on user input. The expression-string
parser is a hand-written recursive-descent parser operating on a token
stream; minterms/maxterms/truth-table go through SymPy's SOPform/POSform,
which build expressions structurally rather than by executing text.

--------------------------------------------------------------------------
ACCEPTED EXPRESSION SYNTAX
--------------------------------------------------------------------------
Variables:
    A single uppercase letter, A-Z (e.g. A, B, C, D). Multi-letter
    identifiers are not supported in expression-string mode, because
    implicit multiplication ("AB" meaning A AND B) would otherwise be
    ambiguous with a variable literally named "AB". If you need this
    input mode to only reference a specific subset of letters, pass
    `variables=[...]` to parse_expression() and undeclared letters used
    in the string will be rejected.

NOT (highest precedence):
    A'      (postfix apostrophe)
    ~A      (prefix tilde)
    !A      (prefix bang)
    NOT A   (prefix keyword, case-sensitive uppercase)

AND (middle precedence):
    AB      (implicit — no operator needed)
    A B     (implicit, whitespace-separated)
    A&B     (explicit)
    A AND B (explicit keyword)

OR (lowest precedence):
    A+B
    A|B
    A OR B

Parentheses group sub-expressions and may themselves be juxtaposed to mean
AND, exactly like variables:
    (A+B)C        -> (A OR B) AND C
    A(B+C)        -> A AND (B OR C)
    (A+B)(C+D)    -> (A OR B) AND (C OR D)

AND/OR/NOT keywords are reserved words and cannot be used as variable
names. XOR is intentionally not supported in Phase 1.
--------------------------------------------------------------------------
"""

from __future__ import annotations

import re
from collections import namedtuple
from typing import Iterable, List, Optional, Sequence

import sympy
from sympy.logic.boolalg import POSform, SOPform

from .config import MAX_VARIABLES
from .exceptions import (
    InvalidExpression,
    InvalidInputValue,
    InvalidMaxterm,
    InvalidMinterm,
    InvalidTruthTable,
    InvalidVariable,
    TooManyVariables,
)
from .expression_tree import Const, Node, Not, Var, from_sympy, make_and, make_or

# ---------------------------------------------------------------------------
# Variable-name validation (shared by all four input modes)
# ---------------------------------------------------------------------------

_SINGLE_LETTER_RE = re.compile(r"^[A-Z]$")
_GENERAL_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_variables(variables: Sequence[str], strict_single_letter: bool = False) -> None:
    """Validate a variable-name list shared across all input modes.

    strict_single_letter=True is used for expression-string mode, where the
    tokenizer can only ever produce single-uppercase-letter VAR tokens, so a
    multi-letter declared variable could never actually be referenced.
    """
    if not variables:
        raise InvalidVariable("At least one variable is required")
    if len(variables) > MAX_VARIABLES:
        raise TooManyVariables(
            f"Maximum {MAX_VARIABLES} variables supported, got {len(variables)}"
        )
    seen = set()
    for name in variables:
        if not isinstance(name, str) or not name:
            raise InvalidVariable(f"Invalid variable name: {name!r}")
        pattern = _SINGLE_LETTER_RE if strict_single_letter else _GENERAL_IDENTIFIER_RE
        if not pattern.match(name):
            hint = "a single uppercase letter (A-Z)" if strict_single_letter else "a valid identifier"
            raise InvalidVariable(f"Variable '{name}' must be {hint}")
        if name in ("AND", "OR", "NOT"):
            raise InvalidVariable(f"'{name}' is a reserved keyword and cannot be a variable name")
        if name in seen:
            raise InvalidVariable(f"Duplicate variable name '{name}'")
        seen.add(name)


# ---------------------------------------------------------------------------
# 1. Expression-string parsing
# ---------------------------------------------------------------------------

Token = namedtuple("Token", ["type", "value", "pos"])

_TOKEN_SPEC = [
    ("NOT", r"NOT\b"),
    ("AND", r"AND\b"),
    ("OR", r"OR\b"),
    ("VAR", r"[A-Z]"),
    ("APOS", r"'"),
    ("TILDE", r"~"),
    ("BANG", r"!"),
    ("AMP", r"&"),
    ("PIPE", r"\|"),
    ("PLUS", r"\+"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("SKIP", r"\s+"),
]
_MASTER_RE = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in _TOKEN_SPEC))

_OR_TOKENS = {"OR", "PIPE", "PLUS"}
_AND_TOKENS = {"AND", "AMP"}
_FACTOR_START_TOKENS = {"VAR", "LPAREN", "NOT", "TILDE", "BANG"}
_NOT_PREFIX_TOKENS = {"NOT", "TILDE", "BANG"}


def _tokenize(text: str) -> List[Token]:
    tokens: List[Token] = []
    pos = 0
    length = len(text)
    while pos < length:
        match = _MASTER_RE.match(text, pos)
        if not match:
            raise InvalidExpression(
                f"Invalid character '{text[pos]}' at position {pos} in expression"
            )
        ttype = match.lastgroup
        value = match.group()
        if ttype != "SKIP":
            tokens.append(Token(ttype, value, pos))
        pos = match.end()
    return tokens


class _RecursiveDescentParser:
    """Grammar (precedence: parens > NOT > AND (incl. implicit) > OR):

        expr    := term (('OR'|'|'|'+') term)*
        term    := factor (('AND'|'&')? factor)*     # missing op = implicit AND
        factor  := ('NOT'|'~'|'!') factor
                 | '(' expr ')'
                 | VAR
        factor  := factor "'" *                       # postfix NOT, any count
    """

    def __init__(self, tokens: List[Token], allowed_vars: Optional[set]):
        self._tokens = tokens
        self._pos = 0
        self._allowed_vars = allowed_vars

    def _peek(self) -> Optional[Token]:
        return self._tokens[self._pos] if self._pos < len(self._tokens) else None

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def _expect(self, ttype: str) -> Token:
        tok = self._peek()
        if tok is None or tok.type != ttype:
            where = f"position {tok.pos}" if tok else "end of expression"
            raise InvalidExpression(f"Expected '{ttype}' at {where}")
        return self._advance()

    def parse(self) -> Node:
        node = self._parse_or()
        trailing = self._peek()
        if trailing is not None:
            raise InvalidExpression(
                f"Unexpected token '{trailing.value}' at position {trailing.pos}"
            )
        return node

    def _parse_or(self) -> Node:
        left = self._parse_and()
        while self._peek() is not None and self._peek().type in _OR_TOKENS:
            self._advance()
            right = self._parse_and()
            left = make_or(left, right)
        return left

    def _parse_and(self) -> Node:
        left = self._parse_factor()
        while True:
            tok = self._peek()
            if tok is None:
                break
            if tok.type in _AND_TOKENS:
                self._advance()
                right = self._parse_factor()
                left = make_and(left, right)
            elif tok.type in _FACTOR_START_TOKENS:
                # implicit AND: two factors back-to-back with no operator
                right = self._parse_factor()
                left = make_and(left, right)
            else:
                break
        return left

    def _parse_factor(self) -> Node:
        tok = self._peek()
        if tok is None:
            raise InvalidExpression("Unexpected end of expression")

        if tok.type in _NOT_PREFIX_TOKENS:
            self._advance()
            operand = self._parse_factor()
            node: Node = Not(operand)
        elif tok.type == "LPAREN":
            self._advance()
            node = self._parse_or()
            self._expect("RPAREN")
        elif tok.type == "VAR":
            self._advance()
            name = tok.value
            if self._allowed_vars is not None and name not in self._allowed_vars:
                raise InvalidVariable(
                    f"Variable '{name}' used in expression but not declared "
                    f"in the variable list"
                )
            node = Var(name)
        else:
            raise InvalidExpression(
                f"Unexpected token '{tok.value}' at position {tok.pos}"
            )

        # postfix NOT: one or more trailing apostrophes
        while self._peek() is not None and self._peek().type == "APOS":
            self._advance()
            node = Not(node)
        return node


def parse_expression(text: str, variables: Optional[Sequence[str]] = None) -> Node:
    """Parse a Boolean expression string into the internal AST.

    If `variables` is given, every variable referenced in `text` must be a
    member of it (else InvalidVariable), and it is validated with
    strict_single_letter=True. If omitted, variables are inferred from the
    letters actually used.
    """
    if not isinstance(text, str) or not text.strip():
        raise InvalidExpression("Expression must be a non-empty string")

    allowed_set: Optional[set] = None
    if variables is not None:
        validate_variables(variables, strict_single_letter=True)
        allowed_set = set(variables)

    tokens = _tokenize(text)
    if not tokens:
        raise InvalidExpression("Expression contains no recognizable tokens")

    tree = _RecursiveDescentParser(tokens, allowed_set).parse()

    used_vars = _collect_used_vars(tree)
    if variables is None and len(used_vars) > MAX_VARIABLES:
        raise TooManyVariables(
            f"Maximum {MAX_VARIABLES} variables supported, expression uses {len(used_vars)}"
        )
    return tree


def _collect_used_vars(node: Node) -> set:
    from .expression_tree import collect_variables

    return collect_variables(node)


# ---------------------------------------------------------------------------
# Shared minterm/maxterm range validation
# ---------------------------------------------------------------------------

def _validate_term_list(
    terms: Iterable[int],
    dont_cares: Iterable[int],
    n: int,
    term_error: type,
) -> tuple[list[int], list[int]]:
    max_index = (1 << n) - 1
    terms = list(terms)
    dont_cares = list(dont_cares)

    seen_terms: set = set()
    for t in terms:
        if not isinstance(t, int) or isinstance(t, bool):
            raise term_error(f"Term {t!r} must be an integer")
        if not (0 <= t <= max_index):
            raise term_error(
                f"Term {t} is out of range for {n} variables (valid range 0-{max_index})"
            )
        if t in seen_terms:
            raise term_error(f"Duplicate term {t}")
        seen_terms.add(t)

    seen_dc: set = set()
    for d in dont_cares:
        if not isinstance(d, int) or isinstance(d, bool):
            raise term_error(f"Don't-care {d!r} must be an integer")
        if not (0 <= d <= max_index):
            raise term_error(
                f"Don't-care {d} is out of range for {n} variables (valid range 0-{max_index})"
            )
        if d in seen_terms:
            raise term_error(f"Don't-care {d} conflicts with a term of the same index")
        if d in seen_dc:
            raise term_error(f"Duplicate don't-care {d}")
        seen_dc.add(d)

    return terms, dont_cares


# ---------------------------------------------------------------------------
# 2. Minterms
# ---------------------------------------------------------------------------

def from_minterms(
    variables: Sequence[str],
    minterms: Iterable[int],
    dont_cares: Optional[Iterable[int]] = None,
) -> Node:
    """Build the internal tree for F = Σm(minterms) [+ d(dont_cares)]."""
    validate_variables(variables)
    n = len(variables)
    minterms, dont_cares = _validate_term_list(
        minterms, dont_cares or [], n, InvalidMinterm
    )

    total = 1 << n
    if not minterms and not dont_cares:
        return Const(0)
    if len(minterms) == total:
        return Const(1)

    syms = [sympy.Symbol(v) for v in variables]
    sym_expr = SOPform(syms, minterms, dont_cares)
    return from_sympy(sym_expr)


# ---------------------------------------------------------------------------
# 3. Maxterms
# ---------------------------------------------------------------------------

def from_maxterms(
    variables: Sequence[str],
    maxterms: Iterable[int],
    dont_cares: Optional[Iterable[int]] = None,
) -> Node:
    """Build the internal tree for F = ΠM(maxterms) [+ d(dont_cares)]."""
    validate_variables(variables)
    n = len(variables)
    maxterms, dont_cares = _validate_term_list(
        maxterms, dont_cares or [], n, InvalidMaxterm
    )

    total = 1 << n
    if not maxterms and not dont_cares:
        # No zero-rows declared at all -> function is always 1.
        return Const(1)
    if len(maxterms) == total:
        return Const(0)

    # IMPORTANT: SymPy's SOPform/POSform both take the ON-set (the indices
    # where the function is 1) — they differ only in which canonical form
    # (sum-of-products vs product-of-sums) they render the result in, NOT
    # in how the input list is interpreted. Maxterms are, by definition,
    # the rows where F=0, so we must first invert to the ON-set before
    # calling POSform.
    maxterm_set = set(maxterms)
    dont_care_set = set(dont_cares)
    on_set = [i for i in range(total) if i not in maxterm_set and i not in dont_care_set]

    syms = [sympy.Symbol(v) for v in variables]
    sym_expr = POSform(syms, on_set, dont_cares)
    return from_sympy(sym_expr)


# ---------------------------------------------------------------------------
# 4. Truth table
# ---------------------------------------------------------------------------

_DONT_CARE_MARKERS = {None, "d", "D", "-", "x", "X"}


def from_truth_table(variables: Sequence[str], rows: Sequence[dict]) -> Node:
    """Build the internal tree from a full truth table.

    Each row must be a dict: {"inputs": [0/1, ...], "output": 0 | 1 | don't-care}
    Don't-care outputs may be spelled as None, "d", "D", "-", "x", or "X".
    The table must contain exactly one row per input combination (2**n
    rows total), with no duplicates and no gaps.
    """
    validate_variables(variables)
    n = len(variables)
    expected_rows = 1 << n

    if not isinstance(rows, (list, tuple)):
        raise InvalidTruthTable("Truth table rows must be a list")
    if len(rows) != expected_rows:
        raise InvalidTruthTable(
            f"Expected exactly {expected_rows} rows for {n} variables, got {len(rows)}"
        )

    minterms: list[int] = []
    dont_cares: list[int] = []
    seen_indices: set = set()

    for i, row in enumerate(rows):
        if not isinstance(row, dict) or "inputs" not in row or "output" not in row:
            raise InvalidTruthTable(
                f"Row {i} must be a dict with 'inputs' and 'output' keys"
            )
        inputs = row["inputs"]
        if not isinstance(inputs, (list, tuple)) or len(inputs) != n:
            raise InvalidTruthTable(
                f"Row {i} has {len(inputs) if isinstance(inputs, (list, tuple)) else 'invalid'} "
                f"input values, expected {n}"
            )

        index = 0
        for bit in inputs:
            if bit not in (0, 1):
                raise InvalidInputValue(
                    f"Row {i} contains invalid input value {bit!r}; only 0 or 1 allowed"
                )
            index = (index << 1) | bit

        if index in seen_indices:
            raise InvalidTruthTable(
                f"Duplicate row for input combination {inputs} (index {index})"
            )
        seen_indices.add(index)

        output = row["output"]
        if output == 1:
            minterms.append(index)
        elif output == 0:
            pass
        elif output in _DONT_CARE_MARKERS:
            dont_cares.append(index)
        else:
            raise InvalidInputValue(
                f"Row {i} has invalid output value {output!r}; expected 0, 1, or a don't-care marker"
            )

    missing = expected_rows - len(seen_indices)
    if missing:
        raise InvalidTruthTable(
            f"Truth table is missing {missing} input combination(s) "
            f"(rows must cover all {expected_rows} combinations exactly once)"
        )

    return from_minterms(variables, minterms, dont_cares)
