# Zara Compiler Driver

## Overview

The compiler driver runs the complete Zara compiler pipeline and funnels errors from every phase into a single `ErrorReporter`.

## Pipeline
Lexer (with recovery)
-> Parser (with recovery)
-> SemanticAnalyzer
-> OOPAnalyzer
-> SyntaxDirectedTranslator
-> ZaraOptimizer
-> MachineCodeGenerator


## Design

- **Lexical and syntax errors** do not abort the pipeline: the driver uses `tokenize_with_recovery()` and `parse_with_recovery()`.
- **Semantic and OOP errors** are collected from their respective analyzers.
- **Translation, optimization, and machine-code generation** only run if the earlier phases produced no errors, because their inputs would be unreliable.
- All errors are recorded in a single `ErrorReporter` and formatted consistently.

## Usage

```python
from compiler_driver import CompilerDriver

driver = CompilerDriver()
result = driver.compile(source)

if result.success:
    print(result.assembly)
else:
    result.reporter.display()