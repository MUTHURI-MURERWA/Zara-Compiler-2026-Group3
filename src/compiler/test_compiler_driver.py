import os
import sys
import unittest

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from compiler_driver import CompilerDriver


class TestCompilerDriver(unittest.TestCase):

    def setUp(self):
        self.driver = CompilerDriver()

    # --------------------------------------------------
    # VALID PROGRAMS
    # --------------------------------------------------

    def test_valid_arithmetic_program(self):
        source = """
        Integer x = 10 + 5;
        print(x);
        """

        result = self.driver.compile(source)

        self.assertTrue(result.success)
        self.assertEqual(result.reporter.count(), 0)
        self.assertIsNotNone(result.ast)
        self.assertIsNotNone(result.tac)
        self.assertIsNotNone(result.optimized_tac)
        self.assertIsNotNone(result.assembly)
        self.assertIn(".text", result.assembly)

    def test_valid_loop_program(self):
        source = """
        for (Integer i = 0; i < 3; i++) {
            print(i);
        }
        """

        result = self.driver.compile(source)

        self.assertTrue(result.success)
        self.assertIn("L1:", result.assembly)

    def test_valid_function_program(self):
        source = """
        function Integer multiply(Integer a, Integer b) {
            return a * b;
        }

        Integer answer = multiply(4, 5);
        print(answer);
        """

        result = self.driver.compile(source)

        self.assertTrue(result.success)
        self.assertIn("multiply:", result.assembly)

    def test_empty_program(self):
        result = self.driver.compile("")

        self.assertTrue(result.success)
        self.assertEqual(result.ast["statements"], [])

    # --------------------------------------------------
    # LEXICAL ERRORS
    # --------------------------------------------------

    def test_lexical_error_is_reported(self):
        source = "Integer x = 10 @;"

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertIn("[Lexical]", result.reporter.format())
        self.assertIn("Illegal character", result.reporter.format())

    def test_multiple_lexical_errors(self):
        source = "Integer x @ 10 #;"

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertGreaterEqual(result.reporter.count(), 2)

    # --------------------------------------------------
    # SYNTAX ERRORS
    # --------------------------------------------------

    def test_syntax_error_is_reported(self):
        source = "Integer x = ;"

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertIn("[Syntax]", result.reporter.format())

    def test_recovery_continues_after_syntax_error(self):
        source = "Integer x = ; Integer y = 20;"

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertIn("[Syntax]", result.reporter.format())

    # --------------------------------------------------
    # SEMANTIC ERRORS
    # --------------------------------------------------

    def test_semantic_error_is_reported(self):
        source = """
        Integer x = 10;
        Integer x = 20;
        """

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertIn("[Semantic]", result.reporter.format())
        self.assertIn("already declared", result.reporter.format())

    def test_undeclared_variable_error(self):
        source = """
        print(unknown_variable);
        """

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertIn("[Semantic]", result.reporter.format())

    # --------------------------------------------------
    # PHASE SHORT-CIRCUIT
    # --------------------------------------------------

    def test_no_code_generation_after_semantic_error(self):
        source = """
        Integer x = 10;
        Integer x = 20;
        """

        result = self.driver.compile(source)

        self.assertFalse(result.success)
        self.assertIsNone(result.assembly)

    # --------------------------------------------------
    # REPORTER SUMMARY
    # --------------------------------------------------

    def test_reporter_summary_on_success(self):
        source = "Integer x = 10;"
        result = self.driver.compile(source)

        self.assertIn("successful", result.reporter.summary())

    def test_reporter_summary_on_error(self):
        source = "Integer x = ;"
        result = self.driver.compile(source)

        self.assertIn("error(s)", result.reporter.summary())


if __name__ == "__main__":
    unittest.main()