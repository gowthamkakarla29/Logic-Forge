"""
Configuration constants for the Boolean engine.

Kept in its own module (rather than hard-coded inline in parser.py /
truth_table.py) specifically so the variable limit is a single, easy-to-find
knob for Phase 2+ tuning, per the Phase 1 spec's "make the limit easy to
change later" requirement.
"""

# Maximum number of variables the engine will accept for any input mode.
# 6 variables -> 64 truth-table rows, which is already close to the upper
# bound of what's legible in a rendered circuit diagram (Phase 2+), and
# keeps truth-table generation (which is O(2^n)) fast and bounded.
MAX_VARIABLES = 6


def get_max_variables() -> int:
    """Return the currently configured maximum variable count."""
    return MAX_VARIABLES
