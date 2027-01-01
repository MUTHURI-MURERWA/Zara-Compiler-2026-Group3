# Week 11 - Error Handling and Recovery

## Work Completed

- Implemented unified error reporting (`src/error-handling/error_reporter.py`).
- Implemented lexical error recovery (`tokenize_with_recovery()`).
- Implemented syntax error recovery (`parse_with_recovery()`).
- Implemented the compiler driver (`src/compiler/compiler_driver.py`) that runs the full pipeline and funnels all errors into one `ErrorReporter`.
- Added error sample programs under `examples/errors/`.
- Added automated tests for the error reporter, recovery helpers, and compiler driver.

## Error Format

All errors follow a consistent format:

```text
[Lexical]    line 3, column 12: Illegal character '@'
[Syntax]     line 5, column 8: Expected ';', found '}'
[Semantic]   Variable 'x' is already declared.
[OOP]        Class 'Dog' extends unknown class 'Animal'
