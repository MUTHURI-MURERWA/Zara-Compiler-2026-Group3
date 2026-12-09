\# Zara Programming Language – Lexer



\## 1. Introduction



The Lexer is the first stage of the Zara Programming Language Compiler. Its main purpose is to read source code and break it down into smaller units called tokens.



These tokens are later used by the parser during syntax analysis.



\## 2. Objectives



The Lexer is designed to:



\- Read Zara source code character by character.

\- Identify keywords, identifiers, data types and literals.

\- Recognize arithmetic, assignment, comparison and logical operators.

\- Identify separators and punctuation symbols.

\- Ignore whitespace and comments.

\- Track line and column positions of tokens.

\- Detect illegal characters and report lexical errors.



\## 3. Supported Tokens



| Category | Examples |

|---|---|

| Keywords | `if`, `else`, `do`, `while`, `for`, `break`, `continue`, `return`, `function`, `print`, `input` |

| Data types | `Integer`, `Float`, `String`, `Array`, `Stack` |

| Boolean literals | `true`, `false` |

| Null literal | `null` |

| Identifiers | `age`, `studentName`, `total\_marks` |

| Integer literals | `10`, `25`, `100` |

| Float literals | `10.5`, `25.75` |

| String literals | `"Hello"`, `"Zara"` |

| Arithmetic operators | `+`, `-`, `\*`, `/`, `%` |

| Assignment operators | `=`, `+=`, `-=`, `\*=`, `/=` |

| Comparison operators | `==`, `!=`, `>`, `<`, `>=`, `<=` |

| Logical operators | `\&\&`, `||`, `!` |

| Increment/decrement | `++`, `--` |

| Separators | `(`, `)`, `{`, `}`, `\[`, `]`, `;`, `,`, `.` |



\## 4. Implementation



The Lexer is implemented in Python using the built-in `re` module for regular-expression pattern matching.



The implementation uses:



\- `Token` – stores the token type, value, line number and column number.

\- `Lexer` – processes the source code and identifies tokens.

\- `LexicalError` – reports illegal characters encountered during tokenization.



\## 5. File Structure



```text

lexer/

│

├── lexer.py

├── test\_lexer.py

└── README.md

```



\## 6. How to Run



Open Command Prompt in the project root directory.



Run the Lexer tests using:



```cmd

python src\\lexer\\test\_lexer.py

```



\## 7. Testing



The Lexer was tested using 17 test cases covering:



1\. Data types

2\. Keywords

3\. Identifiers

4\. Literals

5\. Arithmetic operators

6\. Assignment operators

7\. Comparison operators

8\. Logical operators

9\. Increment and decrement operators

10\. Separators

11\. Comments

12\. Whitespace

13\. Line and column tracking

14\. Token structure

15\. Illegal characters

16\. Illegal characters on new lines

17\. Complete Zara program



\*\*Test Results:\*\*



\- Tests passed: 17

\- Tests failed: 0

\- Total tests: 17



All Lexer tests passed successfully.



\## 8. Error Handling



The Lexer raises a `LexicalError` when it encounters a character that does not match any supported token pattern.



The error message includes the line and column position to help identify the problem in the source code.



\## 9. Conclusion



The Lexer successfully identifies and classifies the supported Zara programming language tokens. It also tracks token positions and detects illegal characters.



The component is ready for integration with the parser, subject to agreement on the token interface and naming conventions across the compiler.

