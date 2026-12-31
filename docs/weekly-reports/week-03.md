# Week 3 - Top-Down Parsing

## Work Completed

- Defined the Zara grammar.
- Implemented a recursive descent parser.
- Added support for expressions, declarations, assignments,
  conditionals, loops and functions.
- Implemented AST generation and syntax error detection.
- Created automated tests and sample Zara programs.
- Documented the parser and AST structure.

## Challenges

- The lexer did not recognize the do keyword. This was
  fixed and the lexer tests were updated.
- Left recursion was avoided in the grammar.
- Operator precedence was handled using separate
  expression parsing methods.

## Testing

- Lexer: 17 tests passed.
- Recursive descent parser: 20 tests passed.
- Invalid syntax subtests: 14 correctly rejected.
- Valid sample program: 126 tokens and 12 statements.
