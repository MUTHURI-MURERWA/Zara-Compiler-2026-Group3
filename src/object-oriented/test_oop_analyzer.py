import importlib.util
import sys
import unittest
from pathlib import Path


CURRENT_DIR = Path(__file__).resolve().parent
SRC_DIR = CURRENT_DIR.parent
SYMBOL_TABLE_PATH = SRC_DIR / "symbol-table" / "symbol_table.py"
ANALYZER_PATH = CURRENT_DIR / "oop_analyzer.py"


def load_module(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


symbol_module = load_module("symbol_table", SYMBOL_TABLE_PATH)
analyzer_module = load_module("oop_analyzer", ANALYZER_PATH)

SymbolTable = symbol_module.SymbolTable
OOPAnalyzer = analyzer_module.OOPAnalyzer


class TestOOPAnalyzer(unittest.TestCase):

    def setUp(self):
        self.symbol_table = SymbolTable()
        self.analyzer = OOPAnalyzer(self.symbol_table)

    # --------------------------------------------------
    # AST HELPERS
    # --------------------------------------------------

    def field(self, name, data_type):
        return {
            "type": "FieldDeclaration",
            "name": name,
            "data_type": data_type,
        }

    def method(self, name, return_type, parameters=None, body=None):
        return {
            "type": "MethodDeclaration",
            "name": name,
            "return_type": return_type,
            "parameters": parameters or [],
            "body": body or {"type": "Block", "statements": []},
        }

    def parameter(self, name, data_type):
        return {
            "type": "Parameter",
            "name": name,
            "data_type": data_type,
        }

    def class_decl(self, name, parent=None, members=None):
        return {
            "type": "ClassDeclaration",
            "name": name,
            "parent": parent,
            "members": members or [],
        }

    def identifier(self, name):
        return {"type": "Identifier", "name": name}

    def literal(self, data_type, value):
        return {"type": "Literal", "data_type": data_type, "value": value}

    def new_expr(self, class_name, arguments=None):
        return {
            "type": "NewExpression",
            "class_name": class_name,
            "arguments": arguments or [],
        }

    def member_access(self, obj, member):
        return {
            "type": "MemberAccess",
            "object": obj,
            "member": member,
        }

    def method_call(self, obj, method, arguments=None):
        return {
            "type": "CallExpression",
            "callee": self.member_access(obj, method),
            "arguments": arguments or [],
        }

    def declaration(self, data_type, name, initializer=None):
        return {
            "type": "VariableDeclaration",
            "data_type": data_type,
            "name": name,
            "initializer": initializer,
        }

    def assignment(self, target, value):
        return {
            "type": "Assignment",
            "target": target,
            "value": value,
        }

    def program(self, statements):
        return {"type": "Program", "statements": statements}

    def analyze(self, *statements):
        return self.analyzer.analyze(self.program(list(statements)))

    # --------------------------------------------------
    # CLASS COLLECTION
    # --------------------------------------------------

    def test_valid_class_declaration(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
                self.method("speak", "Null"),
            ])
        )

        self.assertEqual(errors, [])
        self.assertIn("Animal", self.analyzer.classes)
        self.assertIn("name", self.analyzer.classes["Animal"].fields)
        self.assertIn("speak", self.analyzer.classes["Animal"].methods)

    def test_duplicate_class_declaration(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.class_decl("Animal"),
        )

        self.assertTrue(any("Duplicate class" in e for e in errors))

    def test_duplicate_field_in_class(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
                self.field("name", "String"),
            ])
        )

        self.assertTrue(any("Duplicate field" in e for e in errors))

    def test_duplicate_method_in_class(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
                self.method("speak", "Null"),
            ])
        )

        self.assertTrue(any("Duplicate method" in e for e in errors))

    def test_unsupported_field_type(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "InvalidType"),
            ])
        )

        self.assertTrue(any("unsupported type" in e for e in errors))

    # --------------------------------------------------
    # INHERITANCE
    # --------------------------------------------------

    def test_valid_single_inheritance(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
                self.method("speak", "Null"),
            ]),
            self.class_decl("Dog", parent="Animal", members=[
                self.method("bark", "Null"),
            ]),
        )

        self.assertEqual(errors, [])

    def test_unknown_parent_class(self):
        errors = self.analyze(
            self.class_decl("Dog", parent="Missing"),
        )

        self.assertTrue(any("unknown class" in e for e in errors))

    def test_self_inheritance(self):
        errors = self.analyze(
            self.class_decl("Animal", parent="Animal"),
        )

        self.assertTrue(any("cannot extend itself" in e for e in errors))

    def test_circular_inheritance(self):
        errors = self.analyze(
            self.class_decl("A", parent="B"),
            self.class_decl("B", parent="A"),
        )

        self.assertTrue(any("Circular" in e for e in errors))

    def test_inherited_fields_are_available(self):
        self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
            ]),
            self.class_decl("Dog", parent="Animal"),
        )

        self.assertIn("name", self.analyzer.classes["Dog"].fields)

    def test_inherited_methods_are_available(self):
        self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.class_decl("Dog", parent="Animal"),
        )

        self.assertIn("speak", self.analyzer.classes["Dog"].methods)

    def test_multi_level_inheritance(self):
        self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.class_decl("Dog", parent="Animal"),
            self.class_decl("Puppy", parent="Dog"),
        )

        self.assertIn("speak", self.analyzer.classes["Puppy"].methods)

    # --------------------------------------------------
    # METHOD OVERRIDES
    # --------------------------------------------------

    def test_valid_method_override(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.class_decl("Dog", parent="Animal", members=[
                self.method("speak", "Null"),
            ]),
        )

        self.assertEqual(errors, [])

    def test_override_with_different_return_type(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.class_decl("Dog", parent="Animal", members=[
                self.method("speak", "Integer"),
            ]),
        )

        self.assertTrue(any("different return type" in e for e in errors))

    def test_override_with_different_parameter_count(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null", [self.parameter("x", "Integer")]),
            ]),
            self.class_decl("Dog", parent="Animal", members=[
                self.method("speak", "Null"),
            ]),
        )

        self.assertTrue(any("different parameter count" in e for e in errors))

    def test_override_with_different_parameter_type(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null", [self.parameter("x", "Integer")]),
            ]),
            self.class_decl("Dog", parent="Animal", members=[
                self.method("speak", "Null", [self.parameter("x", "String")]),
            ]),
        )

        self.assertTrue(any("different parameter type" in e for e in errors))

    # --------------------------------------------------
    # OBJECT CREATION
    # --------------------------------------------------

    def test_new_object_valid(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.declaration("Animal", "a", self.new_expr("Animal")),
        )

        self.assertEqual(errors, [])

    def test_new_object_unknown_class(self):
        errors = self.analyze(
            self.declaration("Animal", "a", self.new_expr("Missing")),
        )

        self.assertTrue(any("undeclared class" in e for e in errors))

    def test_new_object_with_arguments_no_constructor(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.declaration(
                "Animal", "a",
                self.new_expr("Animal", [self.literal("INTEGER_LITERAL", "1")])
            ),
        )

        self.assertTrue(any("no constructor" in e for e in errors))

    def test_new_object_constructor_argument_count(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("init", "Null", [self.parameter("age", "Integer")]),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal", [])),
        )

        self.assertTrue(any("expects 1 argument" in e for e in errors))

    def test_new_object_constructor_argument_type(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("init", "Null", [self.parameter("age", "Integer")]),
            ]),
            self.declaration(
                "Animal", "a",
                self.new_expr(
                    "Animal",
                    [self.literal("STRING_LITERAL", '"wrong"')]
                )
            ),
        )

        self.assertTrue(any("expects 'Integer'" in e for e in errors))

    def test_new_object_constructor_named_after_class(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("Animal", "Null", [self.parameter("age", "Integer")]),
            ]),
            self.declaration(
                "Animal", "a",
                self.new_expr("Animal", [self.literal("INTEGER_LITERAL", "5")])
            ),
        )

        self.assertEqual(errors, [])

    # --------------------------------------------------
    # METHOD CALLS
    # --------------------------------------------------

    def test_valid_method_call(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(self.identifier("a"), "speak"),
            },
        )

        self.assertEqual(errors, [])

    def test_unknown_method_call(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(self.identifier("a"), "fly"),
            },
        )

        self.assertTrue(any("not defined on class" in e for e in errors))

    def test_method_call_wrong_argument_count(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null", [self.parameter("volume", "Integer")]),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(self.identifier("a"), "speak"),
            },
        )

        self.assertTrue(any("expects 1 argument" in e for e in errors))

    def test_method_call_wrong_argument_type(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null", [self.parameter("volume", "Integer")]),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(
                    self.identifier("a"), "speak",
                    [self.literal("STRING_LITERAL", '"loud"')]
                ),
            },
        )

        self.assertTrue(any("expects 'Integer'" in e for e in errors))

    def test_method_call_on_non_object(self):
        errors = self.analyze(
            self.declaration("Integer", "x", self.literal("INTEGER_LITERAL", "5")),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(self.identifier("x"), "speak"),
            },
        )

        self.assertTrue(any("non-object type" in e for e in errors))

    def test_inherited_method_call(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            self.class_decl("Dog", parent="Animal"),
            self.declaration("Dog", "d", self.new_expr("Dog")),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(self.identifier("d"), "speak"),
            },
        )

        self.assertEqual(errors, [])

    # --------------------------------------------------
    # FIELD ACCESS
    # --------------------------------------------------

    def test_valid_field_access(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            {
                "type": "ExpressionStatement",
                "expression": self.member_access(self.identifier("a"), "name"),
            },
        )

        self.assertEqual(errors, [])

    def test_unknown_field_access(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            {
                "type": "ExpressionStatement",
                "expression": self.member_access(self.identifier("a"), "age"),
            },
        )

        self.assertTrue(any("not defined on class" in e for e in errors))

    def test_inherited_field_access(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
            ]),
            self.class_decl("Dog", parent="Animal"),
            self.declaration("Dog", "d", self.new_expr("Dog")),
            {
                "type": "ExpressionStatement",
                "expression": self.member_access(self.identifier("d"), "name"),
            },
        )

        self.assertEqual(errors, [])

    def test_field_access_on_non_object(self):
        errors = self.analyze(
            self.declaration("Integer", "x", self.literal("INTEGER_LITERAL", "5")),
            {
                "type": "ExpressionStatement",
                "expression": self.member_access(self.identifier("x"), "name"),
            },
        )

        self.assertTrue(any("non-object type" in e for e in errors))

    def test_field_assignment_wrong_type(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.field("name", "String"),
            ]),
            self.declaration("Animal", "a", self.new_expr("Animal")),
            self.assignment(
                self.member_access(self.identifier("a"), "name"),
                self.literal("INTEGER_LITERAL", "5")
            ),
        )

        self.assertTrue(any("Cannot assign" in e for e in errors))

    # --------------------------------------------------
    # INHERITANCE COMPATIBILITY
    # --------------------------------------------------

    def test_derived_assigned_to_base_variable(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.class_decl("Dog", parent="Animal"),
            self.declaration("Animal", "a", self.new_expr("Dog")),
        )

        self.assertEqual(errors, [])

    def test_base_assigned_to_derived_variable(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.class_decl("Dog", parent="Animal"),
            self.declaration("Dog", "d", self.new_expr("Animal")),
        )

        self.assertTrue(any("Cannot assign" in e for e in errors))

    def test_unrelated_class_assignment(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.class_decl("Vehicle"),
            self.declaration("Animal", "a", self.new_expr("Vehicle")),
        )

        self.assertTrue(any("Cannot assign" in e for e in errors))

    def test_null_assigned_to_object_variable(self):
        errors = self.analyze(
            self.class_decl("Animal"),
            self.declaration(
                "Animal", "a",
                self.literal("NULL_LITERAL", "null")
            ),
        )

        self.assertEqual(errors, [])

    # --------------------------------------------------
    # METHOD BODY VALIDATION
    # --------------------------------------------------

    def test_method_body_valid_parameter_usage(self):
        method = self.method(
            "setAge", "Null",
            [self.parameter("age", "Integer")],
            {
                "type": "Block",
                "statements": [
                    {
                        "type": "ExpressionStatement",
                        "expression": self.identifier("age"),
                    }
                ],
            },
        )

        errors = self.analyze(
            self.class_decl("Animal", members=[method])
        )

        self.assertEqual(errors, [])

    def test_method_body_undeclared_identifier(self):
        method = self.method(
            "speak", "Null", [],
            {
                "type": "Block",
                "statements": [
                    {
                        "type": "ExpressionStatement",
                        "expression": self.identifier("missing"),
                    }
                ],
            },
        )

        errors = self.analyze(
            self.class_decl("Animal", members=[method])
        )

        self.assertTrue(any("Undeclared variable" in e for e in errors))

    # --------------------------------------------------
    # UNDECLARED / ERROR CASES
    # --------------------------------------------------

    def test_undeclared_object_variable_in_method_call(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("speak", "Null"),
            ]),
            {
                "type": "ExpressionStatement",
                "expression": self.method_call(self.identifier("unknown"), "speak"),
            },
        )

        self.assertTrue(any("Undeclared variable" in e for e in errors))

    def test_new_object_with_undeclared_argument(self):
        errors = self.analyze(
            self.class_decl("Animal", members=[
                self.method("init", "Null", [self.parameter("age", "Integer")]),
            ]),
            self.declaration(
                "Animal", "a",
                self.new_expr("Animal", [self.identifier("missing")])
            ),
        )

        self.assertTrue(any("Undeclared variable" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
