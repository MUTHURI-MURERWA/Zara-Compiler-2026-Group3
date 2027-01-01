import unittest

from error_reporter import (
    ErrorReporter,
    CompilerError,
    PHASE_LEXICAL,
    PHASE_SYNTAX,
    PHASE_SEMANTIC,
    PHASE_OOP,
)


class TestErrorReporter(unittest.TestCase):

    def setUp(self):
        self.reporter = ErrorReporter()

    def test_empty_reporter(self):
        self.assertFalse(self.reporter.has_errors())
        self.assertEqual(self.reporter.count(), 0)
        self.assertEqual(self.reporter.format(), "")
        self.assertIn("successful", self.reporter.summary())

    def test_add_lexical_error(self):
        self.reporter.add_lexical("Illegal character '@'", 3, 12)

        self.assertTrue(self.reporter.has_errors())
        self.assertEqual(self.reporter.count(), 1)
        self.assertIn(
            "[Lexical] line 3, column 12: Illegal character '@'",
            self.reporter.format()
        )

    def test_add_syntax_error(self):
        self.reporter.add_syntax("Expected ';'", 5, 8)

        self.assertIn(
            "[Syntax] line 5, column 8: Expected ';'",
            self.reporter.format()
        )

    def test_add_semantic_error(self):
        self.reporter.add_semantic("Variable 'x' is already declared.")

        self.assertIn(
            "[Semantic] Variable 'x' is already declared.",
            self.reporter.format()
        )

    def test_add_oop_error(self):
        self.reporter.add_oop("Class 'Dog' extends unknown class 'Animal'")

        self.assertIn(
            "[OOP] Class 'Dog' extends unknown class 'Animal'",
            self.reporter.format()
        )

    def test_count_by_phase(self):
        self.reporter.add_lexical("bad char", 1, 1)
        self.reporter.add_lexical("bad char 2", 1, 2)
        self.reporter.add_semantic("undeclared")
        self.reporter.add_oop("unknown parent")

        counts = self.reporter.count_by_phase()

        self.assertEqual(counts[PHASE_LEXICAL], 2)
        self.assertEqual(counts[PHASE_SEMANTIC], 1)
        self.assertEqual(counts[PHASE_OOP], 1)
        self.assertNotIn(PHASE_SYNTAX, counts)

    def test_multiple_errors_format(self):
        self.reporter.add_lexical("bad char", 1, 1)
        self.reporter.add_semantic("undeclared")

        lines = self.reporter.format().splitlines()

        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("[Lexical]"))
        self.assertTrue(lines[1].startswith("[Semantic]"))

    def test_summary_lists_counts(self):
        self.reporter.add_lexical("bad char", 1, 1)
        self.reporter.add_semantic("undeclared")

        summary = self.reporter.summary()

        self.assertIn("2 error(s)", summary)
        self.assertIn("Lexical: 1", summary)
        self.assertIn("Semantic: 1", summary)

    def test_clear_removes_errors(self):
        self.reporter.add_semantic("undeclared")
        self.reporter.clear()

        self.assertFalse(self.reporter.has_errors())
        self.assertEqual(self.reporter.count(), 0)

    def test_compiler_error_format_without_location(self):
        error = CompilerError(PHASE_SEMANTIC, "bad type")

        self.assertEqual(error.format(), "[Semantic] bad type")

    def test_compiler_error_format_with_line_only(self):
        error = CompilerError(PHASE_LEXICAL, "bad char", line=7)

        self.assertEqual(error.format(), "[Lexical] line 7: bad char")


if __name__ == "__main__":
    unittest.main()