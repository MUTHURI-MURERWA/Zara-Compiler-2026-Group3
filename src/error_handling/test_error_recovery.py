import os
import sys
import unittest

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from error_recovery import (
    tokenize_with_recovery,
    parse_with_recovery,
)


class TestLexerRecovery(unittest.TestCase):

    def test_valid_source_no_errors(self):
        source = "Integer x = 10;"

        tokens, errors = tokenize_with_recovery(source)

        self.assertEqual(errors, [])
        self.assertEqual(
            [t.value for t in tokens],
            ["Integer", "x", "=", "10", ";"]
        )

    def test_illegal_character_is_recorded_and_skipped(self):
        source = "Integer x = 10 @;"

        tokens, errors = tokenize_with_recovery(source)

        self.assertEqual(len(errors), 1)
        self.assertIn("Illegal character '@'", errors[0][0])
        self.assertEqual(errors[0][1], 1)
        self.assertEqual(errors[0][2], 16)

        values = [t.value for t in tokens]
        self.assertIn("Integer", values)
        self.assertIn("x", values)
        self.assertIn(";", values)

    def test_multiple_illegal_characters(self):
        source = "Integer x @ 10 #;"

        tokens, errors = tokenize_with_recovery(source)

        self.assertEqual(len(errors), 2)

    def test_recovery_preserves_tokens_after_error(self):
        source = "Integer x = @ 10;\nInteger y = 20;"

        tokens, errors = tokenize_with_recovery(source)

        self.assertEqual(len(errors), 1)

        values = [t.value for t in tokens]
        self.assertIn("y", values)
        self.assertIn("20", values)

    def test_newline_after_error_tracks_line(self):
        source = "Integer x = 10;\n@Integer y = 20;"

        tokens, errors = tokenize_with_recovery(source)

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][1], 2)


class TestParserRecovery(unittest.TestCase):

    def parse(self, source):
        tokens, lex_errors = tokenize_with_recovery(source)
        ast, parse_errors = parse_with_recovery(tokens)
        return ast, lex_errors + parse_errors

    def test_valid_program_no_errors(self):
        source = "Integer x = 10; Integer y = 20;"

        ast, errors = self.parse(source)

        self.assertEqual(errors, [])
        self.assertEqual(len(ast["statements"]), 2)

    def test_missing_semicolon_records_error(self):
        source = "Integer x = 10\nInteger y = 20;"

        ast, errors = self.parse(source)

        self.assertGreaterEqual(len(errors), 1)

    def test_multiple_syntax_errors_recovered(self):
        source = "Integer x = ; Integer y = ;"

        ast, errors = self.parse(source)

        self.assertGreaterEqual(len(errors), 1)

    def test_recovery_continues_after_error(self):
        source = "Integer x = ; Integer y = 20;"

        ast, errors = self.parse(source)

        self.assertGreaterEqual(len(errors), 1)
        self.assertIsInstance(ast["statements"], list)

    def test_error_includes_location(self):
        source = "Integer x = 10\nInteger y = 20;"

        ast, errors = self.parse(source)

        self.assertGreaterEqual(len(errors), 1)

        message, line, column = errors[0]

        self.assertIn("line", message.lower())
        self.assertIsInstance(line, int)
        self.assertIsInstance(column, int)

    def test_empty_program(self):
        ast, errors = self.parse("")

        self.assertEqual(errors, [])
        self.assertEqual(ast["type"], "Program")
        self.assertEqual(ast["statements"], [])


if __name__ == "__main__":
    unittest.main()