
from src.parser.bottom_up_grammar import (
    PRODUCTIONS,
    NON_TERMINALS,
    TERMINALS,
    START_SYMBOL
)

EPSILON = "ε"


def first_of_sequence(sequence, first):
    result = set()

    for symbol in sequence:
        result.update(first[symbol] - {EPSILON})

        if EPSILON not in first[symbol]:
            return result

    result.add(EPSILON)
    return result


def compute_first():
    first = {
        symbol: set()
        for symbol in NON_TERMINALS
    }

    for terminal in TERMINALS:
        first[terminal] = {terminal}

    changed = True

    while changed:
        changed = False

        for lhs, rhs in PRODUCTIONS:
            before = len(first[lhs])

            first[lhs].update(
                first_of_sequence(rhs, first)
            )

            if len(first[lhs]) != before:
                changed = True

    return first


def compute_follow(first):
    follow = {
        symbol: set()
        for symbol in NON_TERMINALS
    }

    follow[START_SYMBOL].add("$")
    follow["S'"].add("$")

    changed = True

    while changed:
        changed = False

        for lhs, rhs in PRODUCTIONS:

            for index, symbol in enumerate(rhs):

                if symbol not in NON_TERMINALS:
                    continue

                before = len(follow[symbol])

                remaining = rhs[index + 1:]

                remaining_first = first_of_sequence(
                    remaining, first
                )

                follow[symbol].update(
                    remaining_first - {EPSILON}
                )

                if EPSILON in remaining_first:
                    follow[symbol].update(follow[lhs])

                if len(follow[symbol]) != before:
                    changed = True

    return follow


if __name__ == "__main__":
    first = compute_first()
    follow = compute_follow(first)

    print("FIRST SETS\n")

    for symbol in sorted(NON_TERMINALS):
        print(f"FIRST({symbol}) = {sorted(first[symbol])}")

    print("\nFOLLOW SETS\n")

    for symbol in sorted(NON_TERMINALS):
        print(f"FOLLOW({symbol}) = {sorted(follow[symbol])}")
