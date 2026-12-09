import unittest

from src.lexer.lexer import Lexer
from src.parser.recursive_descent import (
    RecursiveDescentParser,
    ParserError
)


class TestRecursiveDescentParser(unittest.TestCase):

    def parse(self, source):
        tokens = Lexer(source).tokenize()
        return RecursiveDescentParser(tokens).parse()

    # Arithmetic and operator precedence

    def test_arithmetic(self):
        ast = self.parse("Integer x = 10 - 2 * 3;")
        expression = ast["statements"][0]["initializer"]

        self.assertEqual(expression["operator"], "-")
        self.assertEqual(expression["right"]["operator"], "*")

    def test_parentheses(self):
        ast = self.parse("Integer x = (10 - 2) * 3;")
        expression = ast["statements"][0]["initializer"]

        self.assertEqual(expression["operator"], "*")
        self.assertEqual(expression["left"]["operator"], "-")

    def test_associativity(self):
        ast = self.parse("Integer x = 10 - 5 - 2;")
        expression = ast["statements"][0]["initializer"]

        self.assertEqual(expression["operator"], "-")
        self.assertEqual(expression["left"]["operator"], "-")

    def test_logical_expression(self):
        ast = self.parse("if (x > 5 && y > 10) {}")
        condition = ast["statements"][0]["condition"]

        self.assertEqual(condition["operator"], "&&")
        self.assertEqual(condition["left"]["operator"], ">")
        self.assertEqual(condition["right"]["operator"], ">")

    # Variable declarations and assignments

    def test_declarations(self):
        source = '''
        Integer age = 20;
        Float salary = 45000.50;
        String name = "Zara";
        Array numbers = [1, 2, 3];
        Stack items;
        '''

        ast = self.parse(source)
        self.assertEqual(len(ast["statements"]), 5)

        for statement in ast["statements"]:
            self.assertEqual(
                statement["type"], "VariableDeclaration"
            )

    def test_assignment(self):
        ast = self.parse("x = 20;")
        statement = ast["statements"][0]

        self.assertEqual(statement["type"], "Assignment")
        self.assertEqual(statement["target"]["name"], "x")

    def test_increment(self):
        ast = self.parse("i++;")
        statement = ast["statements"][0]

        self.assertEqual(statement["type"], "UpdateStatement")
        self.assertEqual(statement["operator"], "++")

    # Arrays and method calls

    def test_array_literal(self):
        ast = self.parse("Array numbers = [1, 2, 3];")
        expression = ast["statements"][0]["initializer"]

        self.assertEqual(expression["type"], "ArrayLiteral")
        self.assertEqual(len(expression["elements"]), 3)

    def test_array_index(self):
        ast = self.parse("Integer x = numbers[0];")
        expression = ast["statements"][0]["initializer"]

        self.assertEqual(expression["type"], "IndexExpression")

    def test_method_call(self):
        ast = self.parse("items.push(10);")
        expression = ast["statements"][0]["expression"]

        self.assertEqual(expression["type"], "CallExpression")
        self.assertEqual(expression["callee"]["type"], "MemberAccess")
        self.assertEqual(expression["callee"]["member"], "push")

    # Conditional statements

    def test_if_else(self):
        ast = self.parse(
            "if (x > 5) { print(x); } else { print(0); }"
        )

        statement = ast["statements"][0]

        self.assertEqual(statement["type"], "IfStatement")
        self.assertIsNotNone(statement["else_branch"])

    def test_nested_if(self):
        ast = self.parse(
            "if (x > 5) { if (x > 10) { print(x); } }"
        )

        outer = ast["statements"][0]
        inner = outer["then_branch"]["statements"][0]

        self.assertEqual(inner["type"], "IfStatement")

    # Loops

    def test_for_loop(self):
        ast = self.parse(
            "for (Integer i = 0; i < 10; i++) { print(i); }"
        )

        statement = ast["statements"][0]

        self.assertEqual(statement["type"], "ForStatement")
        self.assertEqual(
            statement["initializer"]["type"],
            "VariableDeclaration"
        )
        self.assertEqual(statement["condition"]["operator"], "<")
        self.assertEqual(statement["update"]["operator"], "++")

    def test_do_while(self):
        ast = self.parse(
            "do { x--; } while (x > 0);"
        )

        statement = ast["statements"][0]

        self.assertEqual(statement["type"], "DoWhileStatement")
        self.assertEqual(statement["condition"]["operator"], ">")

    # Functions

    def test_function_declaration(self):
        ast = self.parse(
            "function Integer multiply(Integer a, Integer b) "
            "{ return a * b; }"
        )

        function = ast["statements"][0]

        self.assertEqual(function["type"], "FunctionDeclaration")
        self.assertEqual(function["name"], "multiply")
        self.assertEqual(len(function["parameters"]), 2)

        self.assertEqual(
            function["body"]["statements"][0]["type"],
            "ReturnStatement"
        )

    def test_function_call(self):
        ast = self.parse("Integer x = multiply(4, 5);")
        expression = ast["statements"][0]["initializer"]

        self.assertEqual(expression["type"], "CallExpression")
        self.assertEqual(len(expression["arguments"]), 2)

    # Complete programs

    def test_complete_program(self):
        source = """
        function Integer multiply(Integer a, Integer b) {
            return a * b;
        }

        Integer x = multiply(4, 5);

        if (x > 10) {
            print(x);
        }

        for (Integer i = 0; i < 3; i++) {
            print(i);
        }

        do {
            x--;
        } while (x > 0);
        """

        ast = self.parse(source)

        self.assertEqual(ast["type"], "Program")
        self.assertEqual(len(ast["statements"]), 5)

    def test_empty_program(self):
        ast = self.parse("")
        self.assertEqual(ast["statements"], [])

    # Invalid syntax

    def test_invalid_programs(self):
        invalid_programs = [
            "Integer = 10;",
            "Integer x = ;",
            "Integer x = 10",
            "Integer x = 10 * / 3;",
            "multiply(4, 5) = 20;",
            "if () { print(x); }",
            "if (x > 5 { print(x); }",
            "if (x > 5) { print(x);",
            "for (i = 0; ; i++) {}",
            "do { x--; } while (x > 0)",
            "function Integer test(Integer) { return 10; }",
            "function Integer test() { return ; }",
            "Integer x = numbers[];",
            "Integer x = multiply(4,);"
        ]

        for source in invalid_programs:
            with self.subTest(source=source):
                with self.assertRaises(ParserError):
                    self.parse(source)

    def test_error_location(self):
        source = "Integer x = 10;\nInteger y = ;"

        with self.assertRaises(ParserError) as context:
            self.parse(source)

        self.assertIn(
            "line 2, column 13",
            str(context.exception)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)