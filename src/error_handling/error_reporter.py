"""
ZARA PROGRAMMING LANGUAGE
WEEK 11 - UNIFIED ERROR REPORTING

Collects errors from every compiler phase and formats them consistently.

Error format:
    [Lexical]    line 3, column 12: Illegal character '@'
    [Syntax]     line 5, column 8: Expected ';', found '}'
    [Semantic]   Variable 'x' is already declared.
    [OOP]        Class 'Dog' extends unknown class 'Animal'
    [Translation] Unsupported operator: ~
"""

from dataclasses import dataclass, field
from typing import List


# =========================
# PHASE CONSTANTS
# =========================

PHASE_LEXICAL = "Lexical"
PHASE_SYNTAX = "Syntax"
PHASE_SEMANTIC = "Semantic"
PHASE_OOP = "OOP"
PHASE_TRANSLATION = "Translation"
PHASE_OPTIMIZATION = "Optimization"
PHASE_MACHINE_CODE = "MachineCode"


# =========================
# ERROR RECORD
# =========================

@dataclass
class CompilerError:
    phase: str
    message: str
    line: int = None
    column: int = None

    def format(self):
        location = ""

        if self.line is not None:
            location = f"line {self.line}"

            if self.column is not None:
                location += f", column {self.column}"

            location += ": "

        return f"[{self.phase}] {location}{self.message}"


# =========================
# ERROR REPORTER
# =========================

class ErrorReporter:

    def __init__(self):
        self.errors: List[CompilerError] = []

    # --------------------------------------------------
    # ADD ERRORS
    # --------------------------------------------------

    def add(self, phase, message, line=None, column=None):
        self.errors.append(
            CompilerError(
                phase=phase,
                message=str(message),
                line=line,
                column=column,
            )
        )

    def add_lexical(self, message, line=None, column=None):
        self.add(PHASE_LEXICAL, message, line, column)

    def add_syntax(self, message, line=None, column=None):
        self.add(PHASE_SYNTAX, message, line, column)

    def add_semantic(self, message):
        self.add(PHASE_SEMANTIC, message)

    def add_oop(self, message):
        self.add(PHASE_OOP, message)

    def add_translation(self, message):
        self.add(PHASE_TRANSLATION, message)

    def add_optimization(self, message):
        self.add(PHASE_OPTIMIZATION, message)

    def add_machine_code(self, message):
        self.add(PHASE_MACHINE_CODE, message)

    # --------------------------------------------------
    # QUERY
    # --------------------------------------------------

    def has_errors(self):
        return bool(self.errors)

    def count(self):
        return len(self.errors)

    def count_by_phase(self):
        counts = {}

        for error in self.errors:
            counts[error.phase] = counts.get(error.phase, 0) + 1

        return counts

    def clear(self):
        self.errors.clear()

    # --------------------------------------------------
    # FORMAT
    # --------------------------------------------------

    def format(self):
        """Return a newline-separated string of all formatted errors."""
        return "\n".join(error.format() for error in self.errors)

    def display(self, stream=None):
        """Print all errors to the given stream (defaults to stdout)."""
        if stream is None:
            import sys
            stream = sys.stdout

        if not self.errors:
            print("No errors.", file=stream)
            return

        print(f"Compilation finished with {len(self.errors)} error(s):",
              file=stream)

        for error in self.errors:
            print(f"  {error.format()}", file=stream)

    def summary(self):
        """Return a human-readable summary line."""
        if not self.errors:
            return "Compilation successful: no errors."

        counts = self.count_by_phase()
        parts = [
            f"{phase}: {count}"
            for phase, count in sorted(counts.items())
        ]

        return (
            f"Compilation finished with {len(self.errors)} error(s) "
            f"({', '.join(parts)})."
        )
