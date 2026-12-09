
from src.parser.bottom_up_grammar import (
    PRODUCTIONS,
    NON_TERMINALS
)


def closure(items):
    result = set(items)

    changed = True

    while changed:
        changed = False

        for production_index, dot in list(result):

            lhs, rhs = PRODUCTIONS[production_index]

            if dot >= len(rhs):
                continue

            symbol = rhs[dot]

            if symbol in NON_TERMINALS:

                for index, (left, right) in enumerate(PRODUCTIONS):

                    if left == symbol:

                        new_item = (index, 0)

                        if new_item not in result:
                            result.add(new_item)
                            changed = True

    return frozenset(result)


def goto(items, symbol):
    moved_items = set()

    for production_index, dot in items:

        lhs, rhs = PRODUCTIONS[production_index]

        if dot < len(rhs) and rhs[dot] == symbol:

            moved_items.add(
                (production_index, dot + 1)
            )

    return closure(moved_items)


def format_item(item):
    production_index, dot = item

    lhs, rhs = PRODUCTIONS[production_index]

    symbols = list(rhs)
    symbols.insert(dot, "•")

    return f"{lhs} -> {' '.join(symbols)}"


def display_state(items):
    for item in sorted(items):
        print(format_item(item))


if __name__ == "__main__":

    initial_state = closure({(0, 0)})

    print("INITIAL STATE I0\n")
    display_state(initial_state)

    print("\nTotal items:", len(initial_state))

    print("\nGOTO(I0, INTEGER_LITERAL)\n")
    display_state(goto(initial_state, "INTEGER_LITERAL"))

    print("\nGOTO(I0, Expression)\n")
    display_state(goto(initial_state, "Expression"))
