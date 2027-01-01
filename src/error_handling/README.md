# Zara Error Handling and Recovery

## Overview

The error-handling module implements Week 11 error reporting and recovery for the Zara compiler.

It provides:

1. **Unified error reporting** – `ErrorReporter` collects errors from every compiler phase and formats them consistently.
2. **Lexical error recovery** – `tokenize_with_recovery()` skips illegal characters and continues tokenizing.
3. **Syntax error recovery** – `parse_with_recovery()` synchronizes to statement boundaries and continues parsing.

## Implementation

| File | Purpose |
|---|---|
| `error_reporter.py` | `ErrorReporter` class and `CompilerError` dataclass |
| `error_recovery.py` | `tokenize_with_recovery()` and `parse_with_recovery()` |

## Error Format

All errors follow a consistent format:

```text
[Lexical]    line 3, column 12: Illegal character '@'
[Syntax]     line 5, column 8: Expected ';', found '}'
[Semantic]   Variable 'x' is already declared.
[OOP]        Class 'Dog' extends unknown class 'Animal'