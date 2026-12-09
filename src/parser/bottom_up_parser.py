
from src.lexer.lexer import Lexer
from src.parser.bottom_up_grammar import PRODUCTIONS, TERMINALS
from src.parser.slr_table import build_slr_table
from src.parser.ast_builder import build_ast, ASTBuilderError


class BottomUpParserError(Exception):
    pass


class BottomUpParser:

    def __init__(self, tokens):

        self.tokens = list(tokens)

        self.action, self.goto_table, conflicts = build_slr_table()

        if conflicts:
            raise BottomUpParserError(
                "Cannot parse using a table with conflicts."
            )

        self.trace = []

    def token_symbol(self, token):

        if token.type in TERMINALS:
            return token.type

        return token.value

    def parse(self):

        symbols = [
            self.token_symbol(token)
            for token in self.tokens
        ]

        symbols.append("$")

        state_stack = [0]
        symbol_stack = []
        value_stack = []

        position = 0
        self.trace = []

        while True:

            state = state_stack[-1]
            current = symbols[position]

            entry = self.action.get((state, current))

            self.trace.append({
                "states": state_stack.copy(),
                "symbols": symbol_stack.copy(),
                "input": symbols[position:],
                "action": entry
            })

            if entry is None:

                expected = sorted(
                    symbol
                    for (s, symbol) in self.action
                    if s == state
                )

                if position < len(self.tokens):

                    token = self.tokens[position]

                    location = (
                        f"line {token.line}, "
                        f"column {token.column}"
                    )

                else:
                    location = "end of input"

                raise BottomUpParserError(
                    f"Syntax error at {location}: "
                    f"Unexpected {current}. "
                    f"Expected one of {expected}"
                )

            operation, target = entry

            if operation == "shift":

                value_stack.append(self.tokens[position])
                symbol_stack.append(current)
                state_stack.append(target)

                position += 1

            elif operation == "reduce":

                lhs, rhs = PRODUCTIONS[target]

                count = len(rhs)

                values = value_stack[-count:] if count else []

                try:
                    ast_value = build_ast(lhs, rhs, values)
                except ASTBuilderError as error:
                    raise BottomUpParserError(str(error)) from error

                if count:
                    del value_stack[-count:]
                    del symbol_stack[-count:]
                    del state_stack[-count:]

                next_state = self.goto_table[
                    (state_stack[-1], lhs)
                ]

                value_stack.append(ast_value)
                symbol_stack.append(lhs)
                state_stack.append(next_state)

            elif operation == "accept":

                return value_stack[-1]

    def display_trace(self):

        for step, entry in enumerate(self.trace, start=1):

            print(f"\nSTEP {step}")
            print("State stack:", entry["states"])
            print("Symbol stack:", entry["symbols"])
            print("Remaining input:", " ".join(entry["input"]))

            action = entry["action"]

            if action is None:
                print("Action: ERROR")
                continue

            operation, target = action

            if operation == "shift":
                print(f"Action: SHIFT to I{target}")

            elif operation == "reduce":

                lhs, rhs = PRODUCTIONS[target]

                print(
                    f"Action: REDUCE by {target}: "
                    f"{lhs} -> {' '.join(rhs)}"
                )

            elif operation == "accept":
                print("Action: ACCEPT")


if __name__ == "__main__":

    source = "Integer x = 10 - 2 * 3;"

    tokens = Lexer(source).tokenize()
    parser = BottomUpParser(tokens)

    print("Source:", source)

    try:

        import json

        ast = parser.parse()
        parser.display_trace()
        print(json.dumps(ast, indent=4))

        print("\nPROGRAM PARSED SUCCESSFULLY!")

    except BottomUpParserError as error:

        parser.display_trace()
        print(error)
