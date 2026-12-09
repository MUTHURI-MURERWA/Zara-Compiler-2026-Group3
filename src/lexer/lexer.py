
import re
from dataclasses import dataclass


# ==========================================
# TOKEN STRUCTURE
# ==========================================

@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int


# ==========================================
# LEXICAL ERROR
# ==========================================

class LexicalError(Exception):
    """Raised when an illegal character is found."""
    pass


# ==========================================
# ZARA LEXER
# ==========================================

class Lexer:

    # Reserved keywords
    KEYWORDS = {
        "if": "IF",
        "else": "ELSE",
        "do": "DO",
        "while": "WHILE",
        "for": "FOR",
        "break": "BREAK",
        "continue": "CONTINUE",
        "return": "RETURN",
        "function": "FUNCTION",
        "print": "PRINT",
        "input": "INPUT",
        "true": "BOOLEAN_LITERAL",
        "false": "BOOLEAN_LITERAL",
        "null": "NULL_LITERAL"
    }

    # Supported data types
    DATA_TYPES = {
        "Integer",
        "Float",
        "String",
        "Array",
        "Stack"
    }

    # Operators, ordered so longer operators are checked first
    TOKEN_SPECIFICATION = [
        ("COMMENT", r"//[^\n]*"),
        ("WHITESPACE", r"[ \t\r]+"),
        ("NEWLINE", r"\n"),
        ("FLOAT_LITERAL", r"\d+\.\d+"),
        ("INTEGER_LITERAL", r"\d+"),
        ("STRING_LITERAL", r'"(?:\\.|[^"\\])*"'),
        ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),

        ("INCREMENT_OPERATOR", r"\+\+|--"),
        ("COMPARISON_OPERATOR", r"==|!=|<=|>=|>|<"),
        ("ASSIGNMENT_OPERATOR", r"\+=|-=|\*=|/=|="),
        ("LOGICAL_OPERATOR", r"&&|\|\||!"),
        ("ARITHMETIC_OPERATOR", r"[+\-*/%]"),

        ("LPAREN", r"\("),
        ("RPAREN", r"\)"),
        ("LBRACE", r"\{"),
        ("RBRACE", r"\}"),
        ("LBRACKET", r"\["),
        ("RBRACKET", r"\]"),
        ("SEMICOLON", r";"),
        ("COMMA", r","),
        ("DOT", r"\.")
    ]

    def __init__(self, source_code):
        self.source_code = source_code
        self.tokens = []
        self.line = 1
        self.column = 1

        pattern = "|".join(
            f"(?P<{name}>{regex})"
            for name, regex in self.TOKEN_SPECIFICATION
        )

        self.token_regex = re.compile(pattern)

    # ======================================
    # TOKENIZE SOURCE CODE
    # ======================================

    def tokenize(self):

        position = 0
        self.tokens = []
        self.line = 1
        self.column = 1

        while position < len(self.source_code):

            match = self.token_regex.match(
                self.source_code, position
            )

            if not match:
                character = self.source_code[position]

                raise LexicalError(
                    f"Illegal character '{character}' "
                    f"at line {self.line}, column {self.column}"
                )

            token_type = match.lastgroup
            value = match.group()
            start_line = self.line
            start_column = self.column

            # Update position information
            if token_type == "NEWLINE":
                self.line += 1
                self.column = 1

            else:
                self.column += len(value)

                # Ignore comments and whitespace
                if token_type not in ("WHITESPACE", "COMMENT"):

                    # Check whether an identifier is a keyword or data type
                    if token_type == "IDENTIFIER":

                        if value in self.DATA_TYPES:
                            token_type = "DATA_TYPE"

                        elif value in self.KEYWORDS:
                            token_type = self.KEYWORDS[value]

                    token = Token(
                        token_type,
                        value,
                        start_line,
                        start_column
                    )

                    self.tokens.append(token)

            position = match.end()

        return self.tokens

    # ======================================
    # DISPLAY TOKENS
    # ======================================

    def display_tokens(self):

        for token in self.tokens:
            print(
                f"Type: {token.type:<25} "
                f"Value: {token.value:<15} "
                f"Line: {token.line:<5} "
                f"Column: {token.column}"
            )
