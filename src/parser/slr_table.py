
from src.parser.bottom_up_grammar import (
    PRODUCTIONS,
    TERMINALS,
    NON_TERMINALS
)

from src.parser.grammar_utils import (
    compute_first,
    compute_follow
)

from src.parser.lr0_states import generate_states


def build_slr_table():

    states, transitions = generate_states()

    first = compute_first()
    follow = compute_follow(first)

    action = {}
    goto_table = {}
    conflicts = []

    def add_action(state, symbol, new_action):

        key = (state, symbol)

        if key in action and action[key] != new_action:
            conflicts.append(
                (state, symbol, action[key], new_action)
            )
        else:
            action[key] = new_action

    # Shift actions and GOTO entries
    for (state, symbol), target in transitions.items():

        if symbol in TERMINALS:
            add_action(state, symbol, ("shift", target))

        elif symbol in NON_TERMINALS:
            goto_table[(state, symbol)] = target

    # Reduce and accept actions
    for state_index, state in enumerate(states):

        for production_index, dot in sorted(state):

            lhs, rhs = PRODUCTIONS[production_index]

            if dot != len(rhs):
                continue

            if production_index == 0:
                add_action(state_index, "$", ("accept", None))

            else:
                for terminal in sorted(follow[lhs]):

                    add_action(
                        state_index,
                        terminal,
                        ("reduce", production_index)
                    )

    return action, goto_table, conflicts


def display_table(action, goto_table):

    states, _ = generate_states()

    terminals = sorted(TERMINALS)
    non_terminals = sorted(NON_TERMINALS - {"S'"})

    symbols = terminals + non_terminals

    print(f"{'State':<7}", end="")

    for symbol in symbols:
        print(f"{symbol:<18}", end="")

    print()
    print("-" * (7 + 18 * len(symbols)))

    for state in range(len(states)):

        print(f"{state:<7}", end="")

        for terminal in terminals:

            entry = action.get((state, terminal))

            value = ""

            if entry:
                operation, target = entry

                if operation == "shift":
                    value = f"s{target}"

                elif operation == "reduce":
                    value = f"r{target}"

                elif operation == "accept":
                    value = "acc"

            print(f"{value:<18}", end="")

        for symbol in non_terminals:

            target = goto_table.get((state, symbol), "")

            print(f"{target:<18}", end="")

        print()


if __name__ == "__main__":

    action, goto_table, conflicts = build_slr_table()

    print("ZARA SLR(1) PARSING TABLE\n")

    display_table(action, goto_table)

    print("\nSUMMARY")
    print("ACTION entries:", len(action))
    print("GOTO entries:", len(goto_table))
    print("Conflicts:", len(conflicts))

    if conflicts:

        print("\nDETECTED CONFLICTS")

        for conflict in conflicts:
            print(conflict)

    else:
        print("Grammar is SLR(1).")
