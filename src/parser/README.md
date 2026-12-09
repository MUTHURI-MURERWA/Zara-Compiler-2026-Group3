# Zara Parser

## Recursive Descent Parser (Week 3)

The parser receives tokens from the lexer, checks their
syntax and generates an Abstract Syntax Tree (AST).

## Supported Syntax

- Variable declarations and assignments
- Arithmetic, comparison and logical expressions
- Arrays and array indexing
- If-else statements
- For and do-while loops
- Functions and method calls
- Increment and decrement operations
- Print and return statements

The grammar rules are defined in `grammar.md`.

## Files

- `grammar.md` - Zara grammar and production rules.
- `recursive_descent.py` - Parser implementation.
- `test_recursive_descent.py` - Automated parser tests.

## Running the Parser

From the project root:

```python
from src.lexer.lexer import Lexer
from src.parser.recursive_descent import RecursiveDescentParser

source = "Integer x = 10 - 2 * 3;"
tokens = Lexer(source).tokenize()
ast = RecursiveDescentParser(tokens).parse()

print(ast)
```

## Testing

Run from the project root:

```bash
python -m unittest src.parser.test_recursive_descent -v
```

Results:
- 20 tests passed.
- 0 tests failed.
- 14 invalid syntax subtests correctly rejected.

Sample programs:
- `tests/valid/parser_valid.zara`
- `tests/invalid/parser_invalid.zara`

## Error Handling

Syntax errors are reported with their line and column
numbers. For example:

```text
Syntax error at line 10, column 18: Expected expression, found ;
```

The parser currently stops at the first syntax error.
Error recovery will be added in Week 11.

