
---

## `docs/weekly-reports/week-09.md`

```markdown
# Week 9 - Object-Oriented Code

## Work Completed

- Implemented the object-oriented semantic analyzer (`src/object-oriented/oop_analyzer.py`).
- Added support for validating:
  - Class declarations, fields, and methods.
  - Single inheritance (parent existence, self-inheritance, circular inheritance).
  - Inherited field and method resolution.
  - Method overrides (return type, parameter count, parameter types).
  - Object creation (`new ClassName(...)`), including constructor argument checks.
  - Method calls on objects (`obj.method(...)`).
  - Field access (`obj.field`).
  - Derived-to-base assignment compatibility.
  - Undeclared identifiers in method bodies and object-creation arguments.
- Added automated tests (`src/object-oriented/test_oop_analyzer.py`).
- Documented the module (`src/object-oriented/README.md`).

## Scope Decision

Week 9 was implemented as an **analysis-only** extension (Option C). The lexer and parser do not yet emit object-oriented AST nodes (`ClassDeclaration`, `FieldDeclaration`, `MethodDeclaration`, `NewExpression`). The analyzer follows the existing dict-based AST conventions documented in `src/parser/ast_reference.md` and is ready to plug into the pipeline once those phases are extended.

## Design Notes

- The analyzer tracks class-typed variables in its own `variable_types` map rather than modifying the Week 1 `SymbolTable`, which only supports `Integer`, `Float`, `String`, `Array`, and `Stack`.
- `SymbolTable` is still consulted as a fallback for variable lookups.
- The analyzer runs in five passes: class collection, inheritance validation, inherited member resolution, class body validation, and statement/expression analysis.
- Errors are accumulated in `analyzer.errors` and returned by `analyze(ast)` rather than raised.

## AST Conventions Assumed

| Node type | Fields |
|---|---|
| `ClassDeclaration` | `name`, `parent`, `members` |
| `FieldDeclaration` | `name`, `data_type` |
| `MethodDeclaration` | `name`, `return_type`, `parameters`, `body` |
| `NewExpression` | `class_name`, `arguments` |

## Testing

Run from the project root:

```powershell
python -m unittest discover -s src/object-oriented -p "test_oop_analyzer.py" -v