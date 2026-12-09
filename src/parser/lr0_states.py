
from src.parser.bottom_up_grammar import PRODUCTIONS

from src.parser.lr0 import (
    closure,
    goto,
    display_state
)


def generate_states():

    initial_state = closure({(0, 0)})

    states = [initial_state]

    state_ids = {
        initial_state: 0
    }

    transitions = {}

    index = 0

    while index < len(states):

        current_state = states[index]

        symbols = set()

        for production_index, dot in current_state:

            lhs, rhs = PRODUCTIONS[production_index]

            if dot < len(rhs):
                symbols.add(rhs[dot])

        for symbol in sorted(symbols):

            next_state = goto(current_state, symbol)

            if not next_state:
                continue

            if next_state not in state_ids:

                state_ids[next_state] = len(states)

                states.append(next_state)

            transitions[(index, symbol)] = state_ids[next_state]

        index += 1

    return states, transitions


if __name__ == "__main__":

    states, transitions = generate_states()

    for index, state in enumerate(states):

        print(f"\nSTATE I{index}")
        print("-" * 40)

        display_state(state)

    print("\nTRANSITIONS")
    print("-" * 40)

    for (state, symbol), target in sorted(transitions.items()):

        print(f"I{state} -- {symbol} --> I{target}")

    print("\nSUMMARY")
    print("Total states:", len(states))
    print("Total transitions:", len(transitions))
