# Zara AST Reference

The recursive descent parser returns an AST made up of
Python dictionaries. Each node has a `type` field.

## Statement Nodes

| Node type | Fields besides type |
|---|---|
| Program | statements |
| Block | statements |
| VariableDeclaration | data_type, name, initializer |
| Assignment | target, value |
| UpdateStatement | operator, target |
| ExpressionStatement | expression |
| IfStatement | condition, then_branch, else_branch |
| ForStatement | initializer, condition, update, body |
| DoWhileStatement | body, condition |
| FunctionDeclaration | return_type, name, parameters, body |
| Parameter | data_type, name |
| PrintStatement | arguments |
| ReturnStatement | value |

## Expression Nodes

| Node type | Fields besides type |
|---|---|
| Literal | data_type, value |
| Identifier | name |
| BinaryExpression | operator, left, right |
| UnaryExpression | operator, operand |
| ArrayLiteral | elements |
| IndexExpression | array, index |
| MemberAccess | object, member |
| CallExpression | callee, arguments |

## Example

Zara source:

```java
Integer x = 10;
```

Generated AST:

```json
{
    "type": "Program",
    "statements": [
        {
            "type": "VariableDeclaration",
            "data_type": "Integer",
            "name": "x",
            "initializer": {
                "type": "Literal",
                "data_type": "INTEGER_LITERAL",
                "value": "10"
            }
        }
    ]
}
```

## Notes for Semantic Analysis

- Literal values are stored as strings.
- Literal data types use lexer token names.
- Declaration data types use Zara type names.
- Uninitialized variables have an initializer of None.
- Function parameters and arguments are stored in lists.
- Code blocks contain a list of statements.
- The parser does not perform type checking or scope validation.
- AST nodes currently do not include source positions.
- If statements without an else block have else_branch set to None.
- Optional for loop initializer and update fields are set to None when omitted.

## Usage

```python
from src.lexer.lexer import Lexer
from src.parser.recursive_descent import RecursiveDescentParser

tokens = Lexer("Integer x = 10;").tokenize()
ast = RecursiveDescentParser(tokens).parse()
```