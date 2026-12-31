
# Running and Testing the Zara Compiler

This document explains how to set up, run, and test the Zara compiler.

## 1. Requirements

- **Python 3.10+** (the compiler uses `dataclasses` and type hints)
- **Git** (for cloning the repository)
- No third-party packages are required — the compiler uses only the Python standard library.

Verify Python:

```powershell
python --version
```

## 2. Getting the Code

```powershell
git clone https://github.com/MUTHURI-MURERWA/Zara-Compiler-2026-Group3.git
cd Zara-Compiler-2026-Group3
```

## 3. Repository Layout

```text
Zara-Compiler-2026-Group3/
├── src/
│   ├── lexer/                      # Week 2 - Lexical analysis
│   ├── parser/                     # Weeks 3-4 - Top-down and bottom-up parsing
│   ├── symbol-table/               # Week 1 - Symbol table
│   ├── semantic-analysis/          # Week 5 - Semantic analysis
│   ├── syntax-directed-translation/# Week 6 - Syntax-directed translation
│   ├── intermediate-code/          # Week 7 - Three-Address Code
│   ├── optimization/               # Week 8 - Code optimization
│   ├── object-oriented/            # Week 9 - OOP semantic analysis
│   ├── machine-code/               # Week 10 - Machine code generation
│   ├── error-handling/             # Week 11 - Error reporting and recovery
│   └── compiler/                   # Week 11 - Compiler driver
├── examples/
│   ├── valid/                      # Sample valid Zara programs
│   └── errors/                     # Sample programs with lexical, syntax, semantic errors
├── tests/                          # Integration tests and sample programs
├── docs/
│   └── weekly-reports/             # Week-by-week progress reports
├── README.md
└── RUN.md                          # This file
```

> **Note on directory names:** module directories under `src/` use hyphens
> (e.g. `semantic-analysis`, `machine-code`). Python cannot import hyphenated
> names as packages, so each module is loaded via `sys.path.insert` or
> `importlib`. The tests in each directory handle this automatically.

## 4. Running the Full Compiler

The `CompilerDriver` runs the complete pipeline:

```
Lexer -> Parser -> Semantic -> OOP -> Translator (TAC) -> Optimizer -> MachineCode
```

### 4.1 Compile a source string

```python
from src.compiler.compiler_driver import CompilerDriver

source = """
Integer x = 10 + 5;
print(x);
"""

driver = CompilerDriver()
result = driver.compile(source)

if result.success:
    print("=== ASSEMBLY ===")
    print(result.assembly)
else:
    result.reporter.display()
```

### 4.2 Compile a `.zara` file

```python
from src.compiler.compiler_driver import CompilerDriver

with open("examples/valid/arithmetic.zara") as f:
    source = f.read()

result = CompilerDriver().compile(source)

if result.success:
    print(result.assembly)
else:
    result.reporter.display()
```

### 4.3 Run the driver on an error sample

```python
from src.compiler.compiler_driver import CompilerDriver

with open("examples/errors/lexical_errors.zara") as f:
    source = f.read()

result = CompilerDriver().compile(source)

result.reporter.display()
```

Expected output:

```text
Compilation finished with N error(s):
  [Lexical] line 2, column 16: Illegal character '@'
  [Lexical] line 3, column 16: Illegal character '#'
  ...
```

## 5. Running Individual Phases

Each phase can be exercised on its own.

### 5.1 Lexer

```python
from src.lexer.lexer import Lexer

tokens = Lexer('Integer x = 10;').tokenize()
Lexer('Integer x = 10;').display_tokens()
```

### 5.2 Recursive descent parser

```python
from src.lexer.lexer import Lexer
from src.parser.recursive_descent import RecursiveDescentParser

tokens = Lexer('Integer x = 10 + 2 * 3;').tokenize()
ast = RecursiveDescentParser(tokens).parse()
print(ast)
```

### 5.3 Bottom-up (SLR) parser

```python
from src.lexer.lexer import Lexer
from src.parser.bottom_up_parser import BottomUpParser

tokens = Lexer('Integer x = 10 + 2 * 3;').tokenize()
ast = BottomUpParser(tokens).parse()
print(ast)
```

### 5.4 Symbol table

```python
from src.symbol_table.symbol_table import SymbolTable

table = SymbolTable()
table.add("age", "Integer", 20)
print(table.retrieve("age"))
```

> The symbol-table directory is hyphenated on disk (`src/symbol-table/`).
> Adjust the import path if your test loader sets `sys.path` differently.

### 5.5 Semantic analysis

```python
from src.lexer.lexer import Lexer
from src.parser.recursive_descent import RecursiveDescentParser
from src.symbol_table.symbol_table import SymbolTable
from src.semantic_analysis.semantic_analyzer import SemanticAnalyzer

source = "Integer x = 10; Integer x = 20;"
ast = RecursiveDescentParser(Lexer(source).tokenize()).parse()

table = SymbolTable()
errors = SemanticAnalyzer(table).analyze(ast)
print(errors)
```

### 5.6 Syntax-directed translation (TAC)

```python
from src.lexer.lexer import Lexer
from src.parser.recursive_descent import RecursiveDescentParser
from src.syntax_directed_translation.translator import SyntaxDirectedTranslator

source = "Integer x = 10 + 5; print(x);"
ast = RecursiveDescentParser(Lexer(source).tokenize()).parse()
tac = SyntaxDirectedTranslator().translate(ast)
print(tac)
```

### 5.7 Optimization

```python
from src.optimization.optimizer import ZaraOptimizer

tac = [
    {"op": "ADD", "arg1": "2", "arg2": "3", "result": "t1"},
    {"op": "PRINT", "arg1": "t1", "arg2": None, "result": None},
]

optimized = ZaraOptimizer().optimize(tac)
print(optimized)
```

### 5.8 Machine code generation

```python
from src.machine_code.code_generator import MachineCodeGenerator

tac = [
    {"op": "ASSIGN", "arg1": "10", "arg2": None, "result": "x"},
    {"op": "ADD", "arg1": "x", "arg2": "5", "result": "t1"},
    {"op": "PRINT", "arg1": "t1", "arg2": None, "result": None},
]

print(MachineCodeGenerator().generate(tac))
```

### 5.9 Object-oriented analysis

```python
from src.object_oriented.oop_analyzer import OOPAnalyzer

ast = {
    "type": "Program",
    "statements": [
        {
            "type": "ClassDeclaration",
            "name": "Animal",
            "parent": None,
            "members": [
                {"type": "FieldDeclaration", "name": "name", "data_type": "String"},
                {"type": "MethodDeclaration", "name": "speak", "return_type": "Null",
                 "parameters": [], "body": {"type": "Block", "statements": []}},
            ],
        }
    ],
}

errors = OOPAnalyzer().analyze(ast)
print(errors)
```

## 6. Running the Test Suites

All tests use Python's built-in `unittest`. Run them from the repository root.

### 6.1 Run everything phase by phase

```powershell
python -m unittest discover -s src/lexer -p "test_*.py" -v
python -m unittest discover -s src/parser -p "test_*.py" -v
python -m unittest discover -s src/semantic-analysis -p "test_*.py" -v
python -m unittest discover -s src/syntax-directed-translation -p "test_*.py" -v
python -m unittest discover -s src/intermediate-code -p "test_*.py" -v
python -m unittest discover -s src/optimization -p "test_*.py" -v
python -m unittest discover -s src/object-oriented -p "test_*.py" -v
python -m unittest discover -s src/machine-code -p "test_*.py" -v
python -m unittest discover -s src/error-handling -p "test_*.py" -v
python -m unittest discover -s src/compiler -p "test_*.py" -v
```

### 6.2 Run the bottom-up parser tests

```powershell
python -m unittest discover -s tests -p "test_bottom_up_parser.py" -v
```

### 6.3 Run the lexer's script-style test

```powershell
python src/lexer/test_lexer.py
```

### 6.4 Run the symbol table's script-style test

```powershell
python src/symbol-table/test_symbol_table.py
```

### 6.5 Expected results

| Suite | Approx. tests | Expected |
|---|---|---|
| Lexer | 17 | All pass |
| Recursive descent parser | 20 | All pass |
| Bottom-up parser | 38 + 11 invalid | All pass |
| Symbol table | 26 | All pass |
| Semantic analysis | all | All pass |
| Syntax-directed translation | all | All pass |
| Intermediate code | all | All pass |
| Optimization | all | All pass |
| Object-oriented analysis | 41 | All pass |
| Machine code | 30 | All pass |
| Error handling | 22 | All pass |
| Compiler driver | 13 | All pass |

## 7. Running the Demonstrations

The repository includes demonstration scripts for Weeks 7–8.

### 7.1 Optimization demonstration

```powershell
python src/optimization/demo_optimization.py
```

### 7.2 Integrated pipeline demonstration

```powershell
python src/optimization/demo_pipeline.py
```

Both print the TAC before and after each optimization pass and verify pipeline consistency.

## 8. Troubleshooting

### `ModuleNotFoundError: No module named 'src'`

Run commands **from the repository root**. The tests and driver assume the
project root is on `sys.path`.

### `ModuleNotFoundError` for a hyphenated module

Hyphenated directories (`src/semantic-analysis/`, `src/machine-code/`, etc.)
cannot be imported as normal Python packages. Use the `sys.path.insert` pattern
shown in each test file, or `importlib.util.spec_from_file_location`.

### Semantic analyzer prints `Variable 'x' added successfully.`

The Week 1 symbol table prints a message on every `add()` call. This is
expected diagnostic output, not an error.

### Tests fail with `FileNotFoundError` for `tests/valid/parser_valid.zara`

The bottom-up parser test loads sample `.zara` files. Ensure `tests/valid/`
and `tests/invalid/` exist relative to the project root.

### Unicode or encoding issues on Windows

The lexer uses ASCII patterns; if you paste Zara source with non-ASCII
characters, they will be reported as lexical errors. Use UTF-8 source files
and ASCII identifiers.

## 9. Quick End-to-End Check

A single command sequence that exercises the full compiler and all tests:

```powershell
# Full compiler on a valid program
python -c "from src.compiler.compiler_driver import CompilerDriver; r = CompilerDriver().compile('Integer x = 10 + 5; print(x);'); print(r.assembly if r.success else r.reporter.format())"

# All test suites
python -m unittest discover -s src/lexer -p "test_*.py"
python -m unittest discover -s src/parser -p "test_*.py"
python -m unittest discover -s src/semantic-analysis -p "test_*.py"
python -m unittest discover -s src/syntax-directed-translation -p "test_*.py"
python -m unittest discover -s src/intermediate-code -p "test_*.py"
python -m unittest discover -s src/optimization -p "test_*.py"
python -m unittest discover -s src/object-oriented -p "test_*.py"
python -m unittest discover -s src/machine-code -p "test_*.py"
python -m unittest discover -s src/error-handling -p "test_*.py"
python -m unittest discover -s src/compiler -p "test_*.py"
```

If every suite reports `OK` and the driver prints assembly, the compiler is
working end to end.

## 10. Supported Zara Features (Summary)

- **Data types:** `Integer`, `Float`, `String`, `Array`, `Stack`
- **Operators:** `=`, `*`, `/`, `-`, `+`, `%`, `>`, `<`, `>=`, `<=`, `==`, `!=`, `&&`, `||`, `!`, `++`, `--`
- **Control structures:** `if-else`, `for`, `do-while`
- **Subprograms:** functions with parameters and return values
- **Collections:** typed arrays and stacks (`push`, `pop`, `peek`)
- **Object-oriented (analysis-ready):** classes, inheritance, objects, methods
- **I/O:** `print(...)`, `input()`
- **Error handling:** lexical recovery, syntax recovery, semantic/OOP error reporting, unified `ErrorReporter`
```

