# Zara Object-Oriented Semantic Analysis

## Overview

The object-oriented module implements Week 9 semantic validation for Zara classes, inheritance, objects, and methods.

It operates on the Zara AST (dict nodes with a `"type"` field, per `src/parser/ast_reference.md`) and validates object-oriented constructs against the existing symbol table and semantic analyzer conventions.

## Implementation

The main implementation is in `oop_analyzer.py`, which contains the `OOPAnalyzer` class.

The analyzer runs in five passes:

1. **Class collection** – registers every `ClassDeclaration` into a class registry, including fields and methods.
2. **Inheritance validation** – checks that parent classes exist, disallows self-inheritance, and detects circular inheritance chains.
3. **Inherited member resolution** – merges parent fields and methods into each child class (single inheritance).
4. **Class body validation** – validates method overrides (return type, parameter count, parameter types) and analyzes method bodies with parameters in scope.
5. **Statement / expression analysis** – validates class-typed declarations, assignments, object creation (`new`), method calls, and field access.

## Supported AST Nodes

The analyzer consumes the following AST node shapes. The lexer and parser do not yet emit the object-oriented nodes; this module is analysis-only (Week 9 Option C) and is ready to plug into the pipeline once those nodes are produced.

| Node type | Fields |
|---|---|
| `ClassDeclaration` | `name`, `parent` (or `None`), `members` |
| `FieldDeclaration` | `name`, `data_type` |
| `MethodDeclaration` | `name`, `return_type`, `parameters`, `body` |
| `NewExpression` | `class_name`, `arguments` |
| `CallExpression` | `callee` (a `MemberAccess` for method calls), `arguments` |
| `MemberAccess` | `object`, `member` |
| `Identifier` | `name` |
| `Literal` | `data_type`, `value` |
| `VariableDeclaration` | `data_type`, `name`, `initializer` |
| `Assignment` | `target`, `value` |

## Checks Performed

- Duplicate class, field, or method declarations.
- Unsupported field / method / parameter types.
- Inheritance from an unknown parent class.
- Self-inheritance and circular inheritance.
- Method override consistency (return type, parameter count, parameter types).
- Object creation of an undeclared class.
- Constructor argument count and type checking (`init` or method named after the class).
- Method calls on undeclared methods, non-object types, and with wrong argument counts or types.
- Field access on undeclared fields and non-object types.
- Derived-to-base assignment compatibility (derived objects may be assigned to base-typed variables; the reverse is rejected).
- Undeclared identifiers in method bodies and object-creation arguments.

## Variable Type Tracking

The analyzer tracks class-typed variables in its own `variable_types` map, populated from `VariableDeclaration` nodes. This avoids modifying the Week 1 `SymbolTable`, which only supports `Integer`, `Float`, `String`, `Array`, and `Stack`. `SymbolTable` is still consulted as a fallback via `_lookup_variable_type`.

## Error Reporting

Errors are collected in `analyzer.errors` and returned by `analyze(ast)`. The analyzer does not raise on semantic errors; it accumulates them for the caller to display.

## Usage

```python
from src.object_oriented.oop_analyzer import OOPAnalyzer
from src.symbol_table.symbol_table import SymbolTable

symbol_table = SymbolTable()
analyzer = OOPAnalyzer(symbol_table)

errors = analyzer.analyze(ast)

for error in errors:
    print(f"[OOP Error] {error}")
