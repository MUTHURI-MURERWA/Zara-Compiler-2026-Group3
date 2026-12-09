# Grammar for the Zara bottom-up parser

START_SYMBOL = "Program"

PRODUCTIONS = [
    ("S'", ("Program",)),

    ("Program", ("StatementList",)),

    ("StatementList", ("Statement", "StatementList")),
    ("StatementList", ()),

    ("Statement", ("Declaration",)),
    ("Statement", ("Assignment",)),
    ("Statement", ("PrintStatement",)),

    ("Declaration", ("DATA_TYPE", "IDENTIFIER", "Initializer", ";")),

    ("Initializer", ("=", "Expression")),
    ("Initializer", ()),

    ("Assignment", ("Postfix", "=", "Expression", ";")),

    ("PrintStatement", ("print", "(", "Arguments", ")", ";")),

    ("Expression", ("LogicalOr",)),

    ("LogicalOr", ("LogicalOr", "||", "LogicalAnd")),
    ("LogicalOr", ("LogicalAnd",)),

    ("LogicalAnd", ("LogicalAnd", "&&", "Equality")),
    ("LogicalAnd", ("Equality",)),

    ("Equality", ("Equality", "==", "Comparison")),
    ("Equality", ("Equality", "!=", "Comparison")),
    ("Equality", ("Comparison",)),

    ("Comparison", ("Comparison", ">", "Additive")),
    ("Comparison", ("Comparison", "<", "Additive")),
    ("Comparison", ("Comparison", ">=", "Additive")),
    ("Comparison", ("Comparison", "<=", "Additive")),
    ("Comparison", ("Additive",)),

    ("Additive", ("Additive", "+", "Term")),
    ("Additive", ("Additive", "-", "Term")),
    ("Additive", ("Term",)),

    ("Term", ("Term", "*", "Unary")),
    ("Term", ("Term", "/", "Unary")),
    ("Term", ("Term", "%", "Unary")),
    ("Term", ("Unary",)),

    ("Unary", ("!", "Unary")),
    ("Unary", ("-", "Unary")),
    ("Unary", ("Factor",)),

    ("Factor", ("(", "Expression", ")")),
    ("Factor", ("INTEGER_LITERAL",)),
    ("Factor", ("FLOAT_LITERAL",)),
    ("Factor", ("Postfix",)),
    ("Factor", ("STRING_LITERAL",)),
    ("Factor", ("BOOLEAN_LITERAL",)),
    ("Factor", ("NULL_LITERAL",)),

    ("Statement", ("IfStatement",)),

    ("IfStatement", ("if", "(", "Expression", ")", "Block", "ElsePart")),

    ("ElsePart", ("else", "Block")),
    ("ElsePart", ()),

    ("Block", ("{", "StatementList", "}")),

    ("Statement", ("ForStatement",)),
    ("Statement", ("DoWhileStatement",)),
    ("Statement", ("UpdateStatement",)),

# For loop
    ("ForStatement", (
    "for", "(", "ForInit", ";",
    "Expression", ";", "ForUpdate", ")", "Block")
    ),

    ("ForInit", ("DATA_TYPE", "IDENTIFIER", "Initializer")),
    ("ForInit", ("IDENTIFIER", "=", "Expression")),
    ("ForInit", ()),

    ("ForUpdate", ("IDENTIFIER", "UpdateTail")),
    ("ForUpdate", ()),

    ("UpdateTail", ("=", "Expression")),
    ("UpdateTail", ("++",)),
    ("UpdateTail", ("--",)),

# Increment and decrement statements
    ("UpdateStatement", ("Postfix", "++", ";")),
    ("UpdateStatement", ("Postfix", "--", ";")),

# Do-while loop
    ("DoWhileStatement", (
    "do", "Block", "while", "(", "Expression", ")", ";")
    ),

    ("Statement", ("FunctionDeclaration",)),
    ("Statement", ("ReturnStatement",)),

# Function declarations
    ("FunctionDeclaration", (
    "function", "DATA_TYPE", "IDENTIFIER",
    "(", "Parameters", ")", "Block")
    ),

# Function parameters
    ("Parameters", ("Parameter", "ParameterTail")),
    ("Parameters", ()),

    ("Parameter", ("DATA_TYPE", "IDENTIFIER")),

    ("ParameterTail", (",", "Parameter", "ParameterTail")),
    ("ParameterTail", ()),

# Return statement
    ("ReturnStatement", ("return", "Expression", ";")),
    # Function calls, indexing and member access
    ("Postfix", ("IDENTIFIER",)),
    ("Postfix", ("Postfix", "(", "Arguments", ")")),
    ("Postfix", ("Postfix", "[", "Expression", "]")),
    ("Postfix", ("Postfix", ".", "IDENTIFIER")),

    # Array literals and input
    ("Factor", ("[", "Arguments", "]")),
    ("Factor", ("input", "(", "Arguments", ")")),

    # Arguments
    ("Arguments", ("Expression", "ArgumentTail")),
    ("Arguments", ()),

    ("ArgumentTail", (",", "Expression", "ArgumentTail")),
    ("ArgumentTail", ()),

    # Standalone function and method calls
    ("Statement", ("ExpressionStatement",)),
    ("ExpressionStatement", ("Postfix", ";")),

]

NON_TERMINALS = {
    lhs for lhs, rhs in PRODUCTIONS
}

TERMINALS = {
    symbol
    for lhs, rhs in PRODUCTIONS
    for symbol in rhs
    if symbol not in NON_TERMINALS
}

TERMINALS.add("$")


if __name__ == "__main__":
    print("Zara Bottom-Up Grammar\n")

    for index, (lhs, rhs) in enumerate(PRODUCTIONS):
        body = " ".join(rhs) if rhs else "ε"
        print(f"{index}: {lhs} -> {body}")

    print("\nNon-terminals:", sorted(NON_TERMINALS))
    print("Terminals:", sorted(TERMINALS))
    print("Total productions:", len(PRODUCTIONS))