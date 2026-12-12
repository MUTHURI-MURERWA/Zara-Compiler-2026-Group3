
"""
ZARA PROGRAMMING LANGUAGE
SEMANTIC ANALYSER

Responsibilities:
1. Type checking
2. Scope management
3. Variable declaration and usage validation
4. Assignment validation
5. Expression type checking
"""

from dataclasses import dataclass
from typing import Any

# Import the existing symbol table.
# The folder name contains a hyphen, so we will handle
# loading this module when setting up the tests.


class SemanticError(Exception):
    """Base exception for semantic analysis errors."""


class SemanticTypeError(SemanticError):
    """Raised when an expression or assignment has an invalid type."""


class SemanticScopeError(SemanticError):
    """Raised when a variable is declared or accessed incorrectly."""


class SemanticFunctionError(SemanticError):
    """Raised when a function is used incorrectly."""


@dataclass
class ExpressionInfo:
    """Stores the type and value information of an expression."""
    data_type: str
    value: Any = None


class SemanticAnalyzer:
    def __init__(self, symbol_table):
        self.symbol_table = symbol_table
        self.errors = []

    def error(self, message):
        """Record a semantic error."""
        self.errors.append(message)

    def analyze(self, ast):
        """Start semantic analysis from the Program AST node."""
        self.errors.clear()

        if ast is None:
            raise SemanticError("Cannot analyse an empty AST.")

        if ast.get("type") != "Program":
            raise SemanticError("Expected a Program AST node.")

        for statement in ast.get("statements", []):
            self.analyze_statement(statement)

        return self.errors

    def analyze_statement(self, statement):
        """Analyse individual AST statements."""
        if not isinstance(statement, dict):
            self.error("Invalid statement in AST.")
            return

        statement_type = statement.get("type")

        if statement_type == "VariableDeclaration":
            self.analyze_declaration(statement)

        elif statement_type == "Assignment":
            self.analyze_assignment(statement)

       
        elif statement_type == "Block":
            # Create a new scope for the block.
            self.symbol_table.enter_scope("block")

            try:
                for item in statement.get("statements", []):
                    self.analyze_statement(item)
            finally:
                # Always exit the block scope.
                self.symbol_table.exit_scope()

        elif statement_type == "ExpressionStatement":
            self.analyze_expression(statement.get("expression"))

        elif statement_type == "PrintStatement":
            for argument in statement.get("arguments", []):
                self.analyze_expression(argument)

        elif statement_type == "IfStatement":
            self.analyze_if_statement(statement)

        elif statement_type == "ForStatement":
            self.analyze_for_statement(statement)

        else:
            self.error(
                f"Semantic analysis not yet implemented for: {statement_type}"
            )

    def analyze_declaration(self, statement):
        """Check and register a variable declaration."""
        name = statement.get("name")
        data_type = statement.get("data_type")
        initializer = statement.get("initializer")

        if not name or not data_type:
            self.error("Invalid variable declaration.")
            return

        if data_type not in {"Integer", "Float", "String"}:
            self.error(
                f"Declaration of type '{data_type}' is not yet supported."
            )
            return

        try:
            # Check whether the variable already exists in this scope.
            if name in self.symbol_table.current_scope():
                self.error(f"Variable '{name}' is already declared.")
                return

            # Use a valid default value for an uninitialized variable.
            defaults = {
                "Integer": 0,
                "Float": 0.0,
                "String": ""
            }

            value = defaults[data_type]

            if initializer is not None:
                expression = self.analyze_expression(initializer)

                if expression is None:
                    return

                if not self.is_compatible(data_type, expression.data_type):
                    self.error(
                        f"Cannot initialize {data_type} variable '{name}' "
                        f"with {expression.data_type}."
                    )
                    return

                value = expression.value

                if data_type == "Float" and expression.data_type == "Integer":
                    value = float(value)

            self.symbol_table.add(name, data_type, value)

        except Exception as error:
            self.error(str(error))

    def analyze_assignment(self, statement):
        """Check whether an assignment uses a compatible type."""
        target = statement.get("target")
        value_node = statement.get("value")

        if not isinstance(target, dict) or target.get("type") != "Identifier":
            self.error("Only simple variable assignments are supported so far.")
            return

        name = target.get("name")

        try:
            symbol = self.symbol_table.search(name)
            expression = self.analyze_expression(value_node)

            if expression is None:
                return

            if not self.is_compatible(symbol.data_type, expression.data_type):
                self.error(
                    f"Cannot assign {expression.data_type} to "
                    f"{symbol.data_type} variable '{name}'."
                )
                return

            new_value = expression.value

            if symbol.data_type == "Float" and expression.data_type == "Integer":
                new_value = float(new_value)

            self.symbol_table.update(name, new_value)

        except Exception as error:
            self.error(str(error))

    def analyze_update(self, statement):
        """Validate increment operations such as i++."""
        target = statement.get("target")
        operator = statement.get("operator")

        if not isinstance(target, dict) or target.get("type") != "Identifier":
            self.error("Invalid update target.")
            return

        if operator != "++":
            self.error(f"Unsupported update operator: {operator}")
            return

        name = target.get("name")

        try:
            symbol = self.symbol_table.search(name)

            if symbol.data_type not in {"Integer", "Float"}:
                self.error(
                    f"Cannot apply {operator} to "
                    f"{symbol.data_type} variable '{name}'."
                )

        except Exception as error:
            self.error(str(error))

    def is_compatible(self, expected_type, actual_type):
        """Determine whether one type can be assigned to another."""
        if expected_type == actual_type:
            return True

        # Integer values can safely be assigned to Float variables.
        if expected_type == "Float" and actual_type == "Integer":
            return True

        return False

    def analyze_expression(self, expression):
        """Determine the type and value of an expression."""
        if not isinstance(expression, dict):
            self.error("Invalid expression in AST.")
            return None

        expression_type = expression.get("type")

        if expression_type == "Literal":
            return self.analyze_literal(expression)

        if expression_type == "Identifier":
            return self.analyze_identifier(expression)

        if expression_type == "BinaryExpression":
            return self.analyze_binary_expression(expression)

        if expression_type == "UnaryExpression":
            return self.analyze_unary_expression(expression)

        self.error(
            f"Expression analysis not yet implemented for: {expression_type}"
        )
        return None

    def analyze_literal(self, expression):
        """Convert lexer literals into semantic types and Python values."""
        token_type = expression.get("data_type")
        value = expression.get("value")

        if token_type == "INTEGER_LITERAL":
            return ExpressionInfo("Integer", int(value))

        if token_type == "FLOAT_LITERAL":
            return ExpressionInfo("Float", float(value))

        if token_type == "STRING_LITERAL":
            return ExpressionInfo("String", value[1:-1])

        if token_type == "BOOLEAN_LITERAL":
            return ExpressionInfo("Boolean", value == "true")

        if token_type == "NULL_LITERAL":
            return ExpressionInfo("Null", None)

        self.error(f"Unknown literal type: {token_type}")
        return None

    def analyze_identifier(self, expression):
        """Retrieve the type and value of an existing variable."""
        name = expression.get("name")

        try:
            symbol = self.symbol_table.search(name)
            return ExpressionInfo(symbol.data_type, symbol.value)

        except Exception as error:
            self.error(str(error))
            return None

    def analyze_binary_expression(self, expression):
        """Check the types used in binary operations."""
        left = self.analyze_expression(expression.get("left"))
        right = self.analyze_expression(expression.get("right"))

        if left is None or right is None:
            return None

        operator = expression.get("operator")

        numeric_types = {"Integer", "Float"}

        # Arithmetic operations.
        if operator in {"+", "-", "*", "/", "%"}:
            if operator == "+" and left.data_type == right.data_type == "String":
                return ExpressionInfo(
                    "String",
                    left.value + right.value
                )

            if left.data_type not in numeric_types or right.data_type not in numeric_types:
                self.error(
                    f"Operator '{operator}' requires numeric operands."
                )
                return None

            result_type = (
                "Float"
                if "Float" in {left.data_type, right.data_type} or operator == "/"
                else "Integer"
            )

            if left.value is not None and right.value is not None:
                try:
                    operations = {
                        "+": lambda: left.value + right.value,
                        "-": lambda: left.value - right.value,
                        "*": lambda: left.value * right.value,
                        "/": lambda: left.value / right.value,
                        "%": lambda: left.value % right.value
                    }

                    result = operations[operator]()

                    if result_type == "Integer":
                        result = int(result)

                    return ExpressionInfo(result_type, result)

                except ZeroDivisionError:
                    self.error("Division by zero.")
                    return None

            return ExpressionInfo(result_type)

        # Comparison operations.
        if operator in {"==", "!=", ">", "<", ">=", "<="}:
            if operator in {">", "<", ">=", "<="}:
                if left.data_type not in numeric_types or right.data_type not in numeric_types:
                    self.error(
                        f"Operator '{operator}' requires numeric operands."
                    )
                    return None

            elif left.data_type != right.data_type:
                self.error("Cannot compare values of different types.")
                return None

            return ExpressionInfo("Boolean")

        # Logical operations.
        if operator in {"&&", "||"}:
            if left.data_type != "Boolean" or right.data_type != "Boolean":
                self.error(
                    f"Logical operator '{operator}' requires Boolean operands."
                )
                return None

            return ExpressionInfo("Boolean")

        self.error(f"Unsupported binary operator: {operator}")
        return None

    def analyze_unary_expression(self, expression):
        """Check unary operations."""
        operand = self.analyze_expression(expression.get("operand"))

        if operand is None:
            return None

        operator = expression.get("operator")

        if operator == "-":
            if operand.data_type not in {"Integer", "Float"}:
                self.error("Unary '-' requires a numeric operand.")
                return None

            value = -operand.value if operand.value is not None else None
            return ExpressionInfo(operand.data_type, value)

        if operator == "!":
            if operand.data_type != "Boolean":
                self.error("Logical '!' requires a Boolean operand.")
                return None

            value = not operand.value if operand.value is not None else None
            return ExpressionInfo("Boolean", value)

        self.error(f"Unsupported unary operator: {operator}")
        return None
    
    def analyze_for_statement(self, statement):
        """Validate and analyse a for loop."""

        self.symbol_table.enter_scope("for_loop")

        try:
            # Analyse the initializer.
            initializer = statement.get("initializer")

            if initializer is not None:
                self.analyze_statement(initializer)

            # Check that the loop condition is Boolean.
            condition = self.analyze_expression(
                statement.get("condition")
            )

            if condition is not None and condition.data_type != "Boolean":
                self.error(
                    "For loop condition must evaluate to Boolean, "
                    f"got {condition.data_type}."
                )

            # Analyse the update expression.
            update = statement.get("update")

            if update is not None:
                if update.get("type") == "UpdateStatement":
                    self.analyze_update(update)
                else:
                    self.analyze_statement(update)

            # Analyse the loop body.
            body = statement.get("body")

            if body is not None:
                self.analyze_statement(body)

        finally:
            self.symbol_table.exit_scope()

    def analyze_if_statement(self, statement):
        """Validate and analyse an if-else statement."""

        condition = self.analyze_expression(
            statement.get("condition")
        )

        if condition is None:
            return

        if condition.data_type != "Boolean":
            self.error(
                "If condition must evaluate to Boolean, "
                f"got {condition.data_type}."
            )
            return

        # Analyse the true branch.
        then_branch = statement.get("then_branch")

        if then_branch is not None:
            self.analyze_statement(then_branch)

        # Analyse the optional false branch.
        else_branch = statement.get("else_branch")

        if else_branch is not None:
            self.analyze_statement(else_branch)
