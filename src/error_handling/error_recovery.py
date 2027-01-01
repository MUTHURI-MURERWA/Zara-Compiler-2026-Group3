"""
ZARA PROGRAMMING LANGUAGE
WEEK 11 - ERROR RECOVERY HELPERS

Adds recovery-capable wrappers around the existing lexer and parser,
without modifying them. Existing tokenize() and parse() behaviour is
preserved; the *_with_recovery() methods collect errors and continue.

Lexical recovery:
    - Skip the illegal character, record an error, and continue.

Syntax recovery:
    - On a syntax error, synchronize to the next statement boundary
      (a semicolon or a closing brace) and continue parsing.
"""

from src.lexer.lexer import Lexer, LexicalError, Token
from src.parser.recursive_descent import (
    RecursiveDescentParser,
    ParserError,
)


# =========================
# LEXER RECOVERY
# =========================

def tokenize_with_recovery(source):
    """
    Tokenize source, collecting lexical errors and continuing past
    illegal characters.

    Returns (tokens, errors) where each error is a
    (message, line, column) tuple.
    """
    lexer = Lexer(source)
    errors = []
    tokens = []

    position = 0
    lexer.tokens = []
    lexer.line = 1
    lexer.column = 1

    while position < len(source):
        match = lexer.token_regex.match(source, position)

        if not match:
            character = source[position]

            errors.append((
                f"Illegal character '{character}'",
                lexer.line,
                lexer.column,
            ))

            # Skip the illegal character and continue.
            position += 1
            lexer.column += 1
            continue

        token_type = match.lastgroup
        value = match.group()
        start_line = lexer.line
        start_column = lexer.column

        if token_type == "NEWLINE":
            lexer.line += 1
            lexer.column = 1
        else:
            lexer.column += len(value)

            if token_type not in ("WHITESPACE", "COMMENT"):
                if token_type == "IDENTIFIER":
                    if value in lexer.DATA_TYPES:
                        token_type = "DATA_TYPE"
                    elif value in lexer.KEYWORDS:
                        token_type = lexer.KEYWORDS[value]

                tokens.append(
                    Token(token_type, value, start_line, start_column)
                )

        position = match.end()

    return tokens, errors


# =========================
# PARSER RECOVERY
# =========================

def parse_with_recovery(tokens):
    """
    Parse tokens, collecting syntax errors and continuing where
    possible by synchronizing to statement boundaries.

    Returns (ast, errors) where each error is a
    (message, line, column) tuple.

    The ast is always a Program node, possibly with partial statements.
    """
    parser = RecursiveDescentParser(tokens)
    errors = []
    statements = []

    while not parser.check("EOF"):
        try:
            statements.append(parser.statement())
        except ParserError as error:
            token = parser.current_token()

            errors.append((
                str(error),
                token.line,
                token.column,
            ))

            _synchronize(parser)

    return {"type": "Program", "statements": statements}, errors


def _synchronize(parser):
    """
    Advance the parser to the next plausible statement boundary:
    consume tokens until a SEMICOLON or RBRACE is passed, or EOF.
    """
    while not parser.check("EOF"):
        token = parser.current_token()

        parser.advance()

        if token.type == "SEMICOLON":
            return

        if token.type == "RBRACE":
            # Don't consume the closing brace; it may belong to the
            # enclosing block. Back up one token.
            parser.position = max(0, parser.position - 1)
            return