import unittest
from pathlib import Path

from src.lexer.lexer import Lexer
from src.parser.recursive_descent import RecursiveDescentParser
from src.parser.bottom_up_parser import (
    BottomUpParser,
    BottomUpParserError
)
from src.parser.slr_table import build_slr_table


class TestBottomUpParser(unittest.TestCase):

    def test_slr_table(self):
        _, _, conflicts = build_slr_table()
        self.assertEqual(conflicts, [])

    def test_matching_asts(self):
        programs = [
            "",
            "Integer x;",
            "Integer x = 10;",
            "Integer x = 10 + 2 * 3;",
            "Integer x = (10 + 2) * 3;",
            "Integer x = 10 - 5 - 2;",
            "Integer x = -10;",
            'String name = "Zara";',
            "Float salary = 45000.50;",
            "x = 20;",
            "x++;",
            "x--;",
            "print(true && !false);",
            "print(null);",
            "print(10, 20, 30);",
            "print();",
            "print(x > 10 || x == 5);",
            "Array numbers = [10, 20, 30];",
            "Array numbers = [];",
            "print(numbers[0]);",
            "numbers[0] = 50;",
            "numbers[0]++;",
            "Stack items;",
            "items.push(10);",
            "print(student.name);",
            "print(items.get(0).name);",
            "String name = input();",
            'String name = input("Enter name");',
            "if (x > 5) { print(x); }",
            "if (x > 5) { print(x); } else { print(0); }",
            "for (Integer i = 0; i < 3; i++) { print(i); }",
            "for (; x > 0;) { x--; }",
            "for (i = 0; i < 3; i = i + 1) {}",
            "do { x--; } while (x > 0);",
            "function Integer getNumber() { return 10; }",
            "function Integer multiply(Integer a, Integer b) { return a * b; }",
            "Integer result = multiply(10, 20);"
        ]

        programs.append(
            Path("tests/valid/parser_valid.zara").read_text()
        )

        for source in programs:
            with self.subTest(source=source):
                expected = RecursiveDescentParser(
                    Lexer(source).tokenize()
                ).parse()

                actual = BottomUpParser(
                    Lexer(source).tokenize()
                ).parse()

                self.assertEqual(actual, expected)

    def test_invalid_programs(self):
        programs = [
            "Integer x = ;",
            "Integer x = 10",
            "print(10 + );",
            "if () {}",
            "multiply(10,);",
            "numbers[] = 10;",
            "multiply(2) = 10;",
            "multiply(2)++;",
            "items.pop()--;",
            "function Integer test(Integer) {}",
            Path("tests/invalid/parser_invalid.zara").read_text()
        ]

        for source in programs:
            with self.subTest(source=source):
                with self.assertRaises(BottomUpParserError):
                    BottomUpParser(
                        Lexer(source).tokenize()
                    ).parse()


if __name__ == "__main__":
    unittest.main()