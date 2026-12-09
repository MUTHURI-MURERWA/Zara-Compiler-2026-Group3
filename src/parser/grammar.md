# Zara Programming Language Grammar

## 1. Introduction

This document defines the proposed syntax of the Zara programming language. The grammar guides the implementation of the recursive descent and bottom-up parsers.

## 2. Basic Syntax Rules

- Zara is case-sensitive.
- Data types include Integer, Float, String, Array and Stack.
- Simple statements end with a semicolon.
- Code blocks are enclosed in curly braces.
- Parentheses are used in expressions, conditions and function calls.
- Single-line comments begin with //.

## 3. Grammar Notation

- Non-terminals are represented by descriptive names.
- Terminals represent tokens produced by the lexer.
- Quoted symbols represent specific token values.
- ε represents an empty production.
- | separates alternative productions.

## 4. Production Rules

### Program

```
Program → StatementList

StatementList → Statement StatementList | ε
```

### Statements

```
Statement → Declaration
          | IdentifierStatement
          | IfStatement
          | ForStatement
          | DoWhileStatement
          | FunctionDeclaration
          | PrintStatement
          | ReturnStatement
```

### Variable Declarations

```
Declaration → DATA_TYPE IDENTIFIER Initializer ";"

Initializer → "=" Expression | ε
```

### Identifier Statements

```
IdentifierStatement → IDENTIFIER Postfix StatementEnd

StatementEnd → "=" Expression ";"
             | "++" ";"
             | "--" ";"
             | ";"
```

### Expressions

```
Expression → LogicalOr

LogicalOr → LogicalAnd OrTail

OrTail → "||" LogicalAnd OrTail | ε

LogicalAnd → Equality AndTail

AndTail → "&&" Equality AndTail | ε

Equality → Comparison EqualityTail

EqualityTail → "==" Comparison EqualityTail
             | "!=" Comparison EqualityTail
             | ε

Comparison → Additive ComparisonTail

ComparisonTail → ">" Additive ComparisonTail
               | "<" Additive ComparisonTail
               | ">=" Additive ComparisonTail
               | "<=" Additive ComparisonTail
               | ε

Additive → Term AdditiveTail

AdditiveTail → "+" Term AdditiveTail
             | "-" Term AdditiveTail
             | ε

Term → Unary TermTail

TermTail → "*" Unary TermTail
         | "/" Unary TermTail
         | "%" Unary TermTail
         | ε

Unary → "!" Unary
      | "-" Unary
      | Primary

Primary → INTEGER_LITERAL
        | FLOAT_LITERAL
        | STRING_LITERAL
        | BOOLEAN_LITERAL
        | NULL_LITERAL
        | IDENTIFIER Postfix
        | "(" Expression ")"
        | "[" Arguments "]"
        | "input" "(" Arguments ")"

Postfix → "(" Arguments ")" Postfix
        | "[" Expression "]" Postfix
        | "." IDENTIFIER Postfix
        | ε
```

### Code Blocks

```
Block → "{" StatementList "}"
```

### Conditional Statements

```
IfStatement → "if" "(" Expression ")" Block ElsePart

ElsePart → "else" Block | ε
```

### For Loops

```
ForStatement → "for" "(" ForInit ";" Expression ";" ForUpdate ")" Block

ForInit → DATA_TYPE IDENTIFIER Initializer
        | IDENTIFIER "=" Expression
        | ε

ForUpdate → IDENTIFIER UpdateTail | ε

UpdateTail → "=" Expression
           | "++"
           | "--"
```

### Do-While Loops

```
DoWhileStatement → "do" Block "while" "(" Expression ")" ";"
```

### Function Declarations

```
FunctionDeclaration → "function" DATA_TYPE IDENTIFIER "(" Parameters ")" Block

Parameters → Parameter ParameterTail | ε

Parameter → DATA_TYPE IDENTIFIER

ParameterTail → "," Parameter ParameterTail | ε
```

### Function and Method Arguments

```
Arguments → Expression ArgumentTail | ε

ArgumentTail → "," Expression ArgumentTail | ε
```

### Print Statements

```
PrintStatement → "print" "(" Arguments ")" ";"
```

### Return Statements

```
ReturnStatement → "return" Expression ";"
```

## 5. Operator Precedence

Operators are listed from highest to lowest precedence.

| Priority | Operators | Category |
|---|---|---|
| 1 | `()`, `[]`, `.` | Grouping and postfix operations |
| 2 | `!`, unary `-` | Unary |
| 3 | `*`, `/`, `%` | Multiplicative |
| 4 | `+`, `-` | Additive |
| 5 | `>`, `<`, `>=`, `<=` | Relational |
| 6 | `==`, `!=` | Equality |
| 7 | `&&` | Logical AND |
| 8 | `\|\|` | Logical OR |

Binary operators are left-associative. Unary operators are right-associative.

## 6. Sample Zara Program

```java
Integer x = 10;
Float salary = 45000.50;
String name = "Zara";

Array numbers = [10, 20, 30];
Stack items;

items.push(10);

Integer first = numbers[0];

if (x > 5) {
    print(x);
} else {
    print(0);
}

for (Integer i = 0; i < 10; i++) {
    print(i);
}

do {
    x = x - 1;
} while (x > 0);

function Integer multiply(Integer a, Integer b) {
    return a * b;
}

Integer result = multiply(4, 5);

print(result);
```

## 7. Grammar Design Decisions

- Left recursion is avoided to support recursive descent parsing.
- Left factoring is used for identifier-based statements.
- Operator precedence is enforced through separate expression productions.
- Curly braces are required for conditional and loop bodies.
- Function calls, array indexing and method calls are supported through postfix productions.
- Assignment and increment targets must be valid assignable expressions.
- Type checking and scope validation are handled during semantic analysis.
- Class declarations, object creation and inheritance will be introduced during the object-oriented extension.

## 8. Current Scope

This grammar covers the initial syntax analysis requirements for Weeks 3 and 4.

Additional syntax supported by the lexer, such as standalone while loops, break, continue and compound assignment operators, may be introduced later.

The proposed syntax conventions and additional operators are subject to agreement by the group.