
import importlib.util
import sys
import unittest
from pathlib import Path


# Locate the existing symbol table.
SRC_DIR = Path(__file__).resolve().parents[1]
SYMBOL_TABLE_PATH = SRC_DIR / "symbol-table" / "symbol_table.py"
ANALYZER_PATH = Path(__file__).parent / "semantic_analyzer.py"


def load_module(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


symbol_module = load_module("symbol_table", SYMBOL_TABLE_PATH)
analyzer_module = load_module("semantic_analyzer", ANALYZER_PATH)

SymbolTable = symbol_module.SymbolTable
SemanticAnalyzer = analyzer_module.SemanticAnalyzer


class TestSemanticAnalyzer(unittest.TestCase):

    def setUp(self):
        self.symbol_table = SymbolTable()
        self.analyzer = SemanticAnalyzer(self.symbol_table)

    def test_valid_integer_declaration(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "VariableDeclaration",
                    "data_type": "Integer",
                    "name": "age",
                    "initializer": {
                        "type": "Literal",
                        "data_type": "INTEGER_LITERAL",
                        "value": "19"
                    }
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertEqual(errors, [])
        self.assertEqual(self.symbol_table.search("age").value, 19)

    def test_incompatible_assignment(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "VariableDeclaration",
                    "data_type": "Integer",
                    "name": "age",
                    "initializer": None
                },
                {
                    "type": "Assignment",
                    "target": {
                        "type": "Identifier",
                        "name": "age"
                    },
                    "value": {
                        "type": "Literal",
                        "data_type": "STRING_LITERAL",
                        "value": "\"Hello\""
                    }
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertTrue(any("Cannot assign" in error for error in errors))

    def test_undeclared_variable(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "Assignment",
                    "target": {
                        "type": "Identifier",
                        "name": "unknown"
                    },
                    "value": {
                        "type": "Literal",
                        "data_type": "INTEGER_LITERAL",
                        "value": "10"
                    }
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertTrue(any("unknown" in error for error in errors))

    def test_arithmetic_expression(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "VariableDeclaration",
                    "data_type": "Integer",
                    "name": "total",
                    "initializer": {
                        "type": "BinaryExpression",
                        "operator": "+",
                        "left": {
                            "type": "Literal",
                            "data_type": "INTEGER_LITERAL",
                            "value": "10"
                        },
                        "right": {
                            "type": "Literal",
                            "data_type": "INTEGER_LITERAL",
                            "value": "5"
                        }
                    }
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertEqual(errors, [])
        self.assertEqual(self.symbol_table.search("total").value, 15)


    def test_block_variable_not_accessible_outside(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "Block",
                    "statements": [
                        {
                            "type": "VariableDeclaration",
                            "data_type": "Integer",
                            "name": "score",
                            "initializer": None
                        }
                    ]
                },
                {
                    "type": "PrintStatement",
                    "arguments": [
                        {
                            "type": "Identifier",
                            "name": "score"
                        }
                    ]
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertTrue(any("score" in error for error in errors))

    def test_outer_variable_accessible_inside_block(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "VariableDeclaration",
                    "data_type": "Integer",
                    "name": "age",
                    "initializer": None
                },
                {
                    "type": "Block",
                    "statements": [
                        {
                            "type": "Assignment",
                            "target": {
                                "type": "Identifier",
                                "name": "age"
                            },
                            "value": {
                                "type": "Literal",
                                "data_type": "INTEGER_LITERAL",
                                "value": "20"
                            }
                        }
                    ]
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertEqual(errors, [])
        self.assertEqual(self.symbol_table.search("age").value, 20)

    def test_valid_if_condition(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "IfStatement",
                    "condition": {
                        "type": "Literal",
                        "data_type": "BOOLEAN_LITERAL",
                        "value": "true"
                    },
                    "then_branch": {
                        "type": "Block",
                        "statements": []
                    },
                    "else_branch": None
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertEqual(errors, [])

    def test_invalid_if_condition(self):
        ast = {
            "type": "Program",
            "statements": [
                {
                    "type": "IfStatement",
                    "condition": {
                        "type": "Literal",
                        "data_type": "INTEGER_LITERAL",
                        "value": "10"
                    },
                    "then_branch": {
                        "type": "Block",
                        "statements": []
                    },
                    "else_branch": None
                }
            ]
        }

        errors = self.analyzer.analyze(ast)

        self.assertTrue(
            any("If condition must evaluate to Boolean" in error
                for error in errors)
        )

if __name__ == "__main__":
    unittest.main()
