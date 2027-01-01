"""
ZARA PROGRAMMING LANGUAGE
WEEK 11 - COMPILER DRIVER

Runs the full Zara compiler pipeline and funnels errors from every phase
into a single ErrorReporter.

Pipeline:
    Lexer (recovery)
        -> Parser (recovery)
        -> SemanticAnalyzer
        -> OOPAnalyzer
        -> SyntaxDirectedTranslator
        -> ZaraOptimizer
        -> MachineCodeGenerator

Design:
    - Uses tokenize_with_recovery() and parse_with_recovery() so lexical
      and syntax errors do not abort the pipeline.
    - Semantic and OOP analyzers accumulate errors; each is recorded.
    - Translation, optimization and machine-code generation only run if
      the earlier phases produced no errors, because their inputs would
      be unreliable.
    - All errors are recorded in a single ErrorReporter.
"""

import os
import sys

# Ensure the project root is importable
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Phase module directories (hyphenated names require explicit paths)
ERROR_HANDLING_DIR = os.path.join(PROJECT_ROOT, "src", "error_handling")
SYMBOL_TABLE_DIR = os.path.join(PROJECT_ROOT, "src", "symbol-table")
SEMANTIC_DIR = os.path.join(PROJECT_ROOT, "src", "semantic-analysis")
OOP_DIR = os.path.join(PROJECT_ROOT, "src", "object-oriented")
TRANSLATOR_DIR = os.path.join(PROJECT_ROOT, "src", "syntax-directed-translation")
OPTIMIZER_DIR = os.path.join(PROJECT_ROOT, "src", "optimization")
MACHINE_CODE_DIR = os.path.join(PROJECT_ROOT, "src", "machine-code")

for directory in (
    ERROR_HANDLING_DIR,
    SYMBOL_TABLE_DIR,
    SEMANTIC_DIR,
    OOP_DIR,
    TRANSLATOR_DIR,
    OPTIMIZER_DIR,
    MACHINE_CODE_DIR,
):
    if directory not in sys.path:
        sys.path.insert(0, directory)

from error_reporter import ErrorReporter
from error_recovery import tokenize_with_recovery, parse_with_recovery

from symbol_table import SymbolTable
from semantic_analyzer import SemanticAnalyzer
from oop_analyzer import OOPAnalyzer
from translator import SyntaxDirectedTranslator
from optimizer import ZaraOptimizer
from code_generator import MachineCodeGenerator


class CompilationResult:
    """Container for the output of a compilation run."""

    def __init__(self):
        self.source = ""
        self.tokens = []
        self.ast = None
        self.tac = None
        self.optimized_tac = None
        self.assembly = None
        self.reporter = ErrorReporter()

    @property
    def success(self):
        return not self.reporter.has_errors()


class CompilerDriver:

    def __init__(self):
        self.reporter = ErrorReporter()

    def compile(self, source):
        """Compile Zara source through all phases. Returns a CompilationResult."""
        self.reporter = ErrorReporter()
        result = CompilationResult()
        result.source = source
        result.reporter = self.reporter

        # --------------------------------------------------
        # Phase 1: Lexical analysis (with recovery)
        # --------------------------------------------------
        tokens, lex_errors = tokenize_with_recovery(source)
        result.tokens = tokens

        for message, line, column in lex_errors:
            self.reporter.add_lexical(message, line, column)

        # --------------------------------------------------
        # Phase 2: Syntax analysis (with recovery)
        # --------------------------------------------------
        ast, parse_errors = parse_with_recovery(tokens)
        result.ast = ast

        for message, line, column in parse_errors:
            self.reporter.add_syntax(message, line, column)

        # --------------------------------------------------
        # Phase 3: Semantic analysis
        # --------------------------------------------------
        symbol_table = SymbolTable()
        semantic_analyzer = SemanticAnalyzer(symbol_table)

        try:
            semantic_errors = semantic_analyzer.analyze(ast)

            for error in semantic_errors:
                self.reporter.add_semantic(error)

        except Exception as error:
            self.reporter.add_semantic(str(error))

        # --------------------------------------------------
        # Phase 4: Object-oriented analysis
        # --------------------------------------------------
        try:
            oop_analyzer = OOPAnalyzer(symbol_table)
            oop_errors = oop_analyzer.analyze(ast)

            for error in oop_errors:
                self.reporter.add_oop(error)

        except Exception as error:
            self.reporter.add_oop(str(error))

        # If earlier phases produced errors, stop before code generation.
        if self.reporter.has_errors():
            return result

        # --------------------------------------------------
        # Phase 5: Syntax-directed translation (TAC)
        # --------------------------------------------------
        try:
            result.tac = SyntaxDirectedTranslator().translate(ast)
        except Exception as error:
            self.reporter.add_translation(str(error))
            return result

        # --------------------------------------------------
        # Phase 6: Optimization
        # --------------------------------------------------
        try:
            result.optimized_tac = ZaraOptimizer().optimize(result.tac)
        except Exception as error:
            self.reporter.add_optimization(str(error))
            return result

        # --------------------------------------------------
        # Phase 7: Machine code generation
        # --------------------------------------------------
        try:
            result.assembly = MachineCodeGenerator().generate(
                result.optimized_tac
            )
        except Exception as error:
            self.reporter.add_machine_code(str(error))
            return result

        return result
