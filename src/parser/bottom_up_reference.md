# Zara Bottom-Up Parser

## Overview

The Zara bottom-up parser uses the SLR(1) parsing technique to perform syntax analysis and generate an Abstract Syntax Tree (AST).

It receives tokens from the lexer and uses shift and reduce operations to recognize valid Zara programs.

## Implementation Files

| File | Purpose |
|---|---|
| bottom_up_grammar.py | Defines grammar productions |
| grammar_utils.py | Computes FIRST and FOLLOW sets |
| lr0.py | Implements CLOSURE and GOTO |
| lr0_states.py | Generates LR(0) states and transitions |
| slr_table.py | Generates ACTION and GOTO tables |
| bottom_up_parser.py | Implements shift-reduce parsing |
| ast_builder.py | Constructs AST nodes during reductions |

## Supported Features

- Variable declarations and assignments
- Arithmetic, comparison and logical expressions
- Operator precedence and associativity
- If-else statements
- For and do-while loops
- Increment and decrement operations
- Function declarations and calls
- Return statements
- Arrays and indexing
- Member access and method calls
- Input and print statements
- Syntax error reporting
- AST generation

## Grammar Statistics

| Property | Count |
|---|---:|
| Productions | 83 |
| LR(0) states | 159 |
| Transitions | 738 |
| ACTION entries | 1258 |
| GOTO entries | 282 |
| Parsing conflicts | 0 |

The grammar is SLR(1).

## Usage

```python
from src.lexer.lexer import Lexer
from src.parser.bottom_up_parser import BottomUpParser

source = "Integer x = 10 + 2 * 3;"
tokens = Lexer(source).tokenize()

parser = BottomUpParser(tokens)
ast = parser.parse()

print(ast)
```

The parser returns an AST dictionary using the same structure as the recursive descent parser.

The parsing trace can be displayed using:

```python
parser.display_trace()
```

## Testing

The bottom-up parser was tested against the recursive descent parser.

- Valid programs with matching ASTs: 38/38
- Invalid programs correctly rejected: 11/11
- Parsing table conflicts: 0

Run the automated tests from the repository root:

```bash
python -m unittest discover -s tests -p "test_bottom_up_parser.py" -v
```

## Limitations

The parser performs syntax analysis and AST construction. Type checking, scope validation and other semantic checks are handled separately.