from src.lexer.lexer import Lexer, Token


class ParserError(Exception):
    """Raised when invalid syntax is encountered."""
    pass


class RecursiveDescentParser:

    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.position = 0

        # Add an end-of-input token
        if self.tokens:
            last = self.tokens[-1]
            line = last.line
            column = last.column + len(last.value)
        else:
            line = 1
            column = 1

        self.tokens.append(Token("EOF", "", line, column))

    # ======================================
    # TOKEN NAVIGATION
    # ======================================

    def current_token(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current_token()

        if token.type != "EOF":
            self.position += 1

        return token

    def check(self, token_type, value=None):
        token = self.current_token()

        if token.type != token_type:
            return False

        if value is not None:
            return token.value == value

        return True

    def expect(self, token_type, value=None):
        if self.check(token_type, value):
            return self.advance()

        token = self.current_token()
        expected = value if value is not None else token_type
        found = token.value if token.type != "EOF" else "EOF"

        raise ParserError(
            f"Syntax error at line {token.line}, "
            f"column {token.column}: "
            f"Expected {expected}, found {found}"
        )

    # ======================================
    # EXPRESSION ENTRY POINT
    # ======================================

    def expression(self):
        return self.logical_or()

    # ======================================
    # LOGICAL EXPRESSIONS
    # ======================================

    def logical_or(self):
        left = self.logical_and()

        while self.check("LOGICAL_OPERATOR", "||"):
            operator = self.advance().value
            right = self.logical_and()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    def logical_and(self):
        left = self.equality()

        while self.check("LOGICAL_OPERATOR", "&&"):
            operator = self.advance().value
            right = self.equality()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    # ======================================
    # COMPARISON EXPRESSIONS
    # ======================================

    def equality(self):
        left = self.comparison()

        while (
            self.check("COMPARISON_OPERATOR", "==")
            or self.check("COMPARISON_OPERATOR", "!=")
        ):
            operator = self.advance().value
            right = self.comparison()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    def comparison(self):
        left = self.additive()

        while (
            self.check("COMPARISON_OPERATOR", ">")
            or self.check("COMPARISON_OPERATOR", "<")
            or self.check("COMPARISON_OPERATOR", ">=")
            or self.check("COMPARISON_OPERATOR", "<=")
        ):
            operator = self.advance().value
            right = self.additive()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    # ======================================
    # ARITHMETIC EXPRESSIONS
    # ======================================

    def additive(self):
        left = self.term()

        while (
            self.check("ARITHMETIC_OPERATOR", "+")
            or self.check("ARITHMETIC_OPERATOR", "-")
        ):
            operator = self.advance().value
            right = self.term()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    def term(self):
        left = self.unary()

        while (
            self.check("ARITHMETIC_OPERATOR", "*")
            or self.check("ARITHMETIC_OPERATOR", "/")
            or self.check("ARITHMETIC_OPERATOR", "%")
        ):
            operator = self.advance().value
            right = self.unary()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    # ======================================
    # UNARY EXPRESSIONS
    # ======================================

    def unary(self):
        if (
            self.check("ARITHMETIC_OPERATOR", "-")
            or self.check("LOGICAL_OPERATOR", "!")
        ):
            operator = self.advance().value

            return {
                "type": "UnaryExpression",
                "operator": operator,
                "operand": self.unary()
            }

        return self.primary()

    # ======================================
    # PRIMARY EXPRESSIONS
    # ======================================

    def primary(self):
        token = self.current_token()

        if token.type in (
            "INTEGER_LITERAL",
            "FLOAT_LITERAL",
            "STRING_LITERAL",
            "BOOLEAN_LITERAL",
            "NULL_LITERAL"
        ):
            self.advance()

            return {
                "type": "Literal",
                "data_type": token.type,
                "value": token.value
            }

        if self.check("IDENTIFIER"):
            self.advance()

            node = {
                "type": "Identifier",
                "name": token.value
            }

            return self.postfix(node)

        if self.check("LPAREN"):
            self.advance()
            node = self.expression()
            self.expect("RPAREN")
            return node

        if self.check("LBRACKET"):
            self.advance()
            elements = self.arguments("RBRACKET")
            self.expect("RBRACKET")

            return {
                "type": "ArrayLiteral",
                "elements": elements
            }

        if self.check("INPUT"):
            self.advance()
            arguments = []

            self.expect("LPAREN")
            arguments = self.arguments("RPAREN")
            self.expect("RPAREN")

            return {
                "type": "CallExpression",
                "callee": {
                    "type": "Identifier",
                    "name": "input"
                },
                "arguments": arguments
            }

        raise ParserError(
            f"Syntax error at line {token.line}, "
            f"column {token.column}: "
            f"Expected expression, found {token.value or 'EOF'}"
        )

    # ======================================
    # POSTFIX EXPRESSIONS
    # ======================================

    def postfix(self, node):
        while True:

            if self.check("LPAREN"):
                self.advance()
                arguments = self.arguments("RPAREN")
                self.expect("RPAREN")

                node = {
                    "type": "CallExpression",
                    "callee": node,
                    "arguments": arguments
                }

            elif self.check("LBRACKET"):
                self.advance()
                index = self.expression()
                self.expect("RBRACKET")

                node = {
                    "type": "IndexExpression",
                    "array": node,
                    "index": index
                }

            elif self.check("DOT"):
                self.advance()
                member = self.expect("IDENTIFIER")

                node = {
                    "type": "MemberAccess",
                    "object": node,
                    "member": member.value
                }

            else:
                break

        return node

    # ======================================
    # FUNCTION AND METHOD ARGUMENTS
    # ======================================

    def arguments(self, closing_token):
        arguments = []

        if self.check(closing_token):
            return arguments

        arguments.append(self.expression())

        while self.check("COMMA"):
            self.advance()
            arguments.append(self.expression())

        return arguments

    # ======================================
    # VARIABLE DECLARATIONS
    # ======================================

    def declaration(self):
        data_type = self.expect("DATA_TYPE").value
        name = self.expect("IDENTIFIER").value

        initializer = None

        if self.check("ASSIGNMENT_OPERATOR", "="):
            self.advance()
            initializer = self.expression()

        self.expect("SEMICOLON")

        return {
            "type": "VariableDeclaration",
            "data_type": data_type,
            "name": name,
            "initializer": initializer
        }

    # ======================================
    # IDENTIFIER STATEMENTS
    # ======================================

    def identifier_statement(self):
        token = self.expect("IDENTIFIER")

        node = {
            "type": "Identifier",
            "name": token.value
        }

        node = self.postfix(node)

        if self.check("ASSIGNMENT_OPERATOR", "="):
            self.validate_target(node)
            self.advance()
            value = self.expression()
            self.expect("SEMICOLON")

            return {
                "type": "Assignment",
                "target": node,
                "value": value
            }

        if self.check("INCREMENT_OPERATOR"):
            self.validate_target(node)
            operator = self.advance().value
            self.expect("SEMICOLON")

            return {
                "type": "UpdateStatement",
                "operator": operator,
                "target": node
            }

        self.expect("SEMICOLON")

        return {
            "type": "ExpressionStatement",
            "expression": node
        }

    def validate_target(self, node):
        if node["type"] not in (
            "Identifier",
            "IndexExpression",
            "MemberAccess"
        ):
            token = self.current_token()

            raise ParserError(
                f"Syntax error at line {token.line}, "
                f"column {token.column}: "
                "Invalid assignment or update target"
            )

    # ======================================
    # STATEMENT DISPATCH
    # ======================================

    def statement(self):
        if self.check("DATA_TYPE"):
            return self.declaration()

        if self.check("IDENTIFIER"):
            return self.identifier_statement()

        if self.check("IF"):
            return self.if_statement()

        if self.check("PRINT"):
            return self.print_statement()

        if self.check("FOR"):
            return self.for_statement()

        if self.check("DO"):
            return self.do_while_statement()

        if self.check("FUNCTION"):
            return self.function_declaration()

        if self.check("RETURN"):
            return self.return_statement()

        token = self.current_token()

        raise ParserError(
            f"Syntax error at line {token.line}, "
            f"column {token.column}: "
            f"Unexpected statement: {token.value or 'EOF'}"
        )

    # ======================================
    # CODE BLOCKS
    # ======================================

    def block(self):
        self.expect("LBRACE")

        statements = []

        while not self.check("RBRACE"):
            if self.check("EOF"):
                self.expect("RBRACE")

            statements.append(self.statement())

        self.expect("RBRACE")

        return {
            "type": "Block",
            "statements": statements
        }

    # ======================================
    # CONDITIONAL STATEMENTS
    # ======================================

    def if_statement(self):
        self.expect("IF")
        self.expect("LPAREN")

        condition = self.expression()

        self.expect("RPAREN")

        then_branch = self.block()
        else_branch = None

        if self.check("ELSE"):
            self.advance()
            else_branch = self.block()

        return {
            "type": "IfStatement",
            "condition": condition,
            "then_branch": then_branch,
            "else_branch": else_branch
        }

    # ======================================
    # PRINT STATEMENTS
    # ======================================

    def print_statement(self):
        self.expect("PRINT")
        self.expect("LPAREN")

        arguments = self.arguments("RPAREN")

        self.expect("RPAREN")
        self.expect("SEMICOLON")

        return {
            "type": "PrintStatement",
            "arguments": arguments
        }

    # ======================================
    # FOR LOOPS
    # ======================================

    def for_statement(self):
        self.expect("FOR")
        self.expect("LPAREN")

        initializer = None

        if self.check("DATA_TYPE"):
            initializer = self.declaration()

        elif self.check("IDENTIFIER"):
            name = self.advance().value
            self.expect("ASSIGNMENT_OPERATOR", "=")
            value = self.expression()
            self.expect("SEMICOLON")

            initializer = {
                "type": "Assignment",
                "target": {
                    "type": "Identifier",
                    "name": name
                },
                "value": value
            }

        else:
            self.expect("SEMICOLON")

        condition = self.expression()
        self.expect("SEMICOLON")

        update = self.for_update()

        self.expect("RPAREN")
        body = self.block()

        return {
            "type": "ForStatement",
            "initializer": initializer,
            "condition": condition,
            "update": update,
            "body": body
        }

    def for_update(self):
        if self.check("RPAREN"):
            return None

        name = self.expect("IDENTIFIER").value

        target = {
            "type": "Identifier",
            "name": name
        }

        if self.check("INCREMENT_OPERATOR"):
            operator = self.advance().value

            return {
                "type": "UpdateStatement",
                "operator": operator,
                "target": target
            }

        self.expect("ASSIGNMENT_OPERATOR", "=")
        value = self.expression()

        return {
            "type": "Assignment",
            "target": target,
            "value": value
        }

    # ======================================
    # DO-WHILE LOOPS
    # ======================================

    def do_while_statement(self):
        self.expect("DO")

        body = self.block()

        self.expect("WHILE")
        self.expect("LPAREN")

        condition = self.expression()

        self.expect("RPAREN")
        self.expect("SEMICOLON")

        return {
            "type": "DoWhileStatement",
            "body": body,
            "condition": condition
        }

    # ======================================
    # FUNCTION DECLARATIONS
    # ======================================

    def function_declaration(self):
        self.expect("FUNCTION")

        return_type = self.expect("DATA_TYPE").value
        name = self.expect("IDENTIFIER").value

        self.expect("LPAREN")
        parameters = self.parameters()
        self.expect("RPAREN")

        body = self.block()

        return {
            "type": "FunctionDeclaration",
            "return_type": return_type,
            "name": name,
            "parameters": parameters,
            "body": body
        }

    # ======================================
    # FUNCTION PARAMETERS
    # ======================================

    def parameters(self):
        parameters = []

        if self.check("RPAREN"):
            return parameters

        while True:
            data_type = self.expect("DATA_TYPE").value
            name = self.expect("IDENTIFIER").value

            parameters.append({
                "type": "Parameter",
                "data_type": data_type,
                "name": name
            })

            if not self.check("COMMA"):
                break

            self.advance()

        return parameters

    # ======================================
    # RETURN STATEMENTS
    # ======================================

    def return_statement(self):
        self.expect("RETURN")

        value = self.expression()

        self.expect("SEMICOLON")

        return {
            "type": "ReturnStatement",
            "value": value
        }

    # ======================================
    # COMPLETE PROGRAM PARSING
    # ======================================

    def parse(self):
        statements = []

        while not self.check("EOF"):
            statements.append(self.statement())

        self.expect("EOF")

        return {
            "type": "Program",
            "statements": statements
        }