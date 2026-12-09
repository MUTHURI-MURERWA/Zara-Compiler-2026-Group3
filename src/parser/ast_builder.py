class ASTBuilderError(Exception):
    pass


def node(kind, **fields):
    return {"type": kind, **fields}


def identifier(token):
    return node("Identifier", name=token.value)


def declaration(data_type, name, initializer):
    return node(
        "VariableDeclaration",
        data_type=data_type.value,
        name=name.value,
        initializer=initializer
    )


def validate_target(target):
    if target["type"] not in (
        "Identifier", "IndexExpression", "MemberAccess"
    ):
        raise ASTBuilderError("Invalid assignment or update target")


def assignment(target, value):
    validate_target(target)
    return node("Assignment", target=target, value=value)


def update(target, operator):
    validate_target(target)
    return node(
        "UpdateStatement",
        operator=operator,
        target=target
    )


def build_ast(lhs, rhs, values):
    v = values

    if lhs == "Program":
        return node("Program", statements=v[0])

    if lhs == "StatementList":
        return [v[0]] + v[1] if rhs else []

    if lhs == "Statement":
        return v[0]

    if lhs == "Declaration":
        return declaration(v[0], v[1], v[2])

    if lhs == "Initializer":
        return v[1] if rhs else None

    if lhs == "Assignment":
        return assignment(v[0], v[2])

    if lhs == "PrintStatement":
        return node("PrintStatement", arguments=v[2])

    if lhs in (
        "Expression", "LogicalOr", "LogicalAnd",
        "Equality", "Comparison", "Additive", "Term"
    ):
        if len(rhs) == 1:
            return v[0]

        return node(
            "BinaryExpression",
            operator=v[1].value,
            left=v[0],
            right=v[2]
        )

    if lhs == "Unary":
        if len(rhs) == 1:
            return v[0]

        return node(
            "UnaryExpression",
            operator=v[0].value,
            operand=v[1]
        )

    if lhs == "Factor":
        if rhs == ("Postfix",):
            return v[0]

        if rhs[0] == "(":
            return v[1]

        if rhs[0] == "[":
            return node("ArrayLiteral", elements=v[1])

        if rhs[0] == "input":
            return node(
                "CallExpression",
                callee=node("Identifier", name="input"),
                arguments=v[2]
            )

        return node(
            "Literal",
            data_type=v[0].type,
            value=v[0].value
        )

    if lhs == "Block":
        return node("Block", statements=v[1])

    if lhs == "IfStatement":
        return node(
            "IfStatement",
            condition=v[2],
            then_branch=v[4],
            else_branch=v[5]
        )

    if lhs == "ElsePart":
        return v[1] if rhs else None

    if lhs == "ForStatement":
        return node(
            "ForStatement",
            initializer=v[2],
            condition=v[4],
            update=v[6],
            body=v[8]
        )

    if lhs == "ForInit":
        if not rhs:
            return None

        if rhs[0] == "DATA_TYPE":
            return declaration(v[0], v[1], v[2])

        return assignment(identifier(v[0]), v[2])

    if lhs == "ForUpdate":
        if not rhs:
            return None

        target = identifier(v[0])
        operator, value = v[1]

        if operator == "=":
            return assignment(target, value)

        return update(target, operator)

    if lhs == "UpdateTail":
        return (
            v[0].value,
            v[1] if len(rhs) == 2 else None
        )

    if lhs == "UpdateStatement":
        return update(v[0], v[1].value)

    if lhs == "DoWhileStatement":
        return node(
            "DoWhileStatement",
            body=v[1],
            condition=v[4]
        )

    if lhs == "FunctionDeclaration":
        return node(
            "FunctionDeclaration",
            return_type=v[1].value,
            name=v[2].value,
            parameters=v[4],
            body=v[6]
        )

    if lhs in ("Parameters", "Arguments"):
        return [v[0]] + v[1] if rhs else []

    if lhs in ("ParameterTail", "ArgumentTail"):
        return [v[1]] + v[2] if rhs else []

    if lhs == "Parameter":
        return node(
            "Parameter",
            data_type=v[0].value,
            name=v[1].value
        )

    if lhs == "ReturnStatement":
        return node("ReturnStatement", value=v[1])

    if lhs == "Postfix":
        if len(rhs) == 1:
            return identifier(v[0])

        if rhs[1] == "(":
            return node(
                "CallExpression",
                callee=v[0],
                arguments=v[2]
            )

        if rhs[1] == "[":
            return node(
                "IndexExpression",
                array=v[0],
                index=v[2]
            )

        if rhs[1] == ".":
            return node(
                "MemberAccess",
                object=v[0],
                member=v[2].value
            )

    if lhs == "ExpressionStatement":
        return node("ExpressionStatement", expression=v[0])

    raise ASTBuilderError(
        f"Unhandled production: {lhs} -> {rhs}"
    )